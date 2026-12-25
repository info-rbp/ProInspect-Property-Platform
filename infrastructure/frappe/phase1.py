"""In-image checks. Run with env/bin/python from the bench root."""
import fcntl
import json
import os
from pathlib import Path
import socket
import stat
import sys

ROOT = Path('/home/frappe/frappe-bench')
RUNTIME = ROOT / 'flow-server'
_MANIFEST = None


def manifest():
    global _MANIFEST
    if _MANIFEST is None:
        path = Path(__file__).resolve().parent / 'sources.lock.json'
        _MANIFEST = json.loads(path.read_text())
    return _MANIFEST


def intended_apps():
    data = manifest()
    return ([app['name'] for app in data['apps']] +
            [app['name'] for app in data.get('localApps', [])])


def require(ok, label):
    if not ok:
        raise SystemExit('Failed: ' + label)


def expected_apps():
    """Expected installed apps; legacy stdin restores restrict to upstream apps."""
    override = os.environ.get('PROINSPECT_EXPECTED_APPS')
    if override is not None:
        names = json.loads(override)
        require(isinstance(names, list) and all(isinstance(name, str) and name for name in names),
                'expected application list')
        return names
    return intended_apps()


def guard(folder):
    """Keep the advisory lease across exec. Never signal a recorded PID."""
    meta = folder.lstat()
    require(stat.S_ISDIR(meta.st_mode) and meta.st_uid == os.getuid(), 'runtime owner')
    folder.chmod(0o700)
    lease = os.open(folder / '.supervisor', os.O_RDWR | os.O_CREAT | os.O_NOFOLLOW, 0o600)
    fcntl.flock(lease, fcntl.LOCK_EX | fcntl.LOCK_NB)
    os.set_inheritable(lease, True)
    pid, uds = folder / 'daemon.pid', folder / 'flow.sock'
    owned = os.read(lease, 64) == b'proinspect-flow-v1'
    for path, valid in ((pid, stat.S_ISREG), (uds, stat.S_ISSOCK)):
        if os.path.lexists(path):
            info = path.lstat()
            require(owned and valid(info.st_mode) and info.st_uid == os.getuid()
                    and info.st_nlink == 1, 'unknown Flow state')
    with socket.socket(socket.AF_UNIX) as client:
        client.settimeout(2)
        try:
            client.connect(str(uds))
        except (FileNotFoundError, ConnectionRefusedError):
            pass
        else:
            raise SystemExit('Flow listener already present')
    if not owned:
        os.ftruncate(lease, 0)
        os.lseek(lease, 0, 0)
        os.write(lease, b'proinspect-flow-v1')
    pid.unlink(missing_ok=True)
    uds.unlink(missing_ok=True)
    return lease


def health():
    from frappe.flow.daemon.client import DaemonClient
    uds = RUNTIME / 'flow.sock'
    info = uds.lstat()
    require(stat.S_ISSOCK(info.st_mode) and info.st_uid == os.getuid()
            and not info.st_mode & 0o077, 'socket permissions')
    with DaemonClient(str(uds)) as client:
        require(client.healthz().get('ok') is True, 'Flow healthz')


def http(site, routes=False):
    import httpx
    headers = {'X-Frappe-Site-Name': site, 'Host': site}
    with httpx.Client(headers=headers, timeout=20, trust_env=False) as client:
        for server in ['backend:8000', 'frontend:8080']:
            result = client.get('http://' + server + '/api/method/ping')
            require(result.status_code == 200 and result.json()['message'] == 'pong', server)
        result = client.get('http://websocket:9000/socket.io/?EIO=4&transport=polling')
        require(result.status_code == 200 and result.text.startswith('0{'), 'socket.io')
        if routes:
            for route in ['desk', 'hrms', 'crm', 'helpdesk', 'insights']:
                result = client.get('http://frontend:8080/' + route)
                print(route, result.status_code)
                require(result.status_code in (200, 301, 302, 303, 307, 308, 401, 403), route)


async def event_check(url, site):
    from flow_harness.server.redis_sink import RedisEventSink
    from redis.asyncio import Redis
    channel = f'harness:{site}:acceptance'
    sink = RedisEventSink(url)
    async with Redis.from_url(url) as redis, redis.pubsub() as sub, sink.lifespan(None):
        await sub.subscribe(channel)
        require(await sub.get_message(timeout=5), 'event subscription')
        sink('acceptance', {'site': site, 'type': 'test'})
        event = await sub.get_message(timeout=5)
        require(event and json.loads(event['data'])['session_id'] == 'acceptance', 'Redis event')


def verify_image():
    """Check the in-image application set without a site or database."""
    import importlib
    from importlib.metadata import version

    data = manifest()
    for app in data['apps'] + data.get('localApps', []):
        name = app['name']
        require((ROOT / 'apps' / name).is_dir(), 'application directory: ' + name)
        importlib.import_module(name)
        print('Verified application:', name, flush=True)
    for app in data.get('localApps', []):
        actual = version(app['name'])
        require(actual == app['version'], 'local application version: ' + app['name'])
    print('Full intended application set verified', flush=True)


def main(mode, site=None):
    if mode == 'verify-image':
        return verify_image()
    if mode == 'serve':
        conf = json.loads((ROOT / 'sites/common_site_config.json').read_text())
        require(conf.get('flow_server_manager') == 'supervisor'
                and conf.get('flow_server_url') == 'http://backend:8000'
                and conf.get('flow_redis_url') == 'redis://redis-queue:6379', 'supervision')
        os.umask(0o077)
        guard(RUNTIME)
        os.execvp('bench', ['bench', 'flow-server', 'serve'])
    if mode == 'socket':
        return health()
    if mode == 'http':
        return http(site, True)
    import frappe
    os.chdir(ROOT / 'sites')
    frappe.init(site=site)
    frappe.connect()
    installed = frappe.get_installed_apps()
    if mode == 'apps':
        print(json.dumps(installed))
        return
    if mode == 'doctypes':
        print(json.dumps(sorted(frappe.get_all('DocType', pluck='name'))))
        return
    if mode == 'scheduler':
        from frappe.utils.scheduler import is_scheduler_inactive, is_schduler_process_running
        require(is_schduler_process_running() and not is_scheduler_inactive(), 'scheduler')
        return
    require(set(installed) == set(expected_apps()), 'installed apps')
    require(frappe.db.sql('select 1')[0][0] == 1, 'MariaDB')
    from helpdesk.consts import DEFAULT_SLA, DEFAULT_ARTICLE_CATEGORY
    for dt, name in [('HD Service Level Agreement', DEFAULT_SLA),
                     ('HD Article Category', DEFAULT_ARTICLE_CATEGORY),
                     ('HD Ticket Priority', 'High'), ('HD Ticket Status', 'Open')]:
        # HD Article Category uses a hashed name; its default is identified by category_name.
        key = {'category_name': name} if dt == 'HD Article Category' else name
        require(frappe.db.exists(dt, key), dt)
    require(frappe.get_meta('Tag').get_field('color').fieldtype == 'Select'
            and not frappe.db.exists('Custom Field', {'dt': 'Tag', 'fieldname': 'color'}), 'Tag.color')
    if mode == 'records':
        return
    if mode == 'doc-intelligence':
        require(site == 'test-ci.localhost', 'CI only')
        from proinspect_connect.setup.doc_intelligence_acceptance import run
        return run()
    if mode == 'au-localisation':
        require(site == 'test-ci.localhost', 'CI only')
        from erpnext_australian_localisation.overrides.company import (
            create_simpler_bas_report_setup, initial_company_setup, after_insert, on_update,
        )
        counts = {name: frappe.db.count(name) for name in ('Company', 'AU Simpler BAS Report Setup', 'AU BAS Report')}
        for _ in range(2):
            initial_company_setup()
            create_simpler_bas_report_setup('synthetic-company', 'synthetic-chart')
            after_insert(frappe._dict(name='synthetic-company'))
            on_update(frappe._dict(name='synthetic-company'))
        require(counts == {name: frappe.db.count(name) for name in counts}, 'AU company hooks did not mutate records')
        print('AU_LOCALISATION_ACCEPTANCE: repeat hooks leave existing records unchanged')
        return
    if mode == 'specifications':
        require(site == 'test-ci.localhost', 'CI only')
        from proinspect_connect.setup.specification_acceptance import run
        return run()
    if mode == 'specification-restore':
        require(site in ('test-ci.localhost', 'test-restore.localhost'), 'CI only')
        from proinspect_connect.core.document_control import require_snapshot
        doc = frappe.get_doc('PI Controlled Document', {'document_id': 'PI-01-9999', 'status': 'Published'})
        snapshot = frappe.get_doc('PI Specification Snapshot', doc.approved_snapshot)
        require_snapshot(doc.as_dict(), snapshot.as_dict())
        print(doc.content_sha256)
        return
    if mode == 'integration':
        import asyncio
        import httpx
        from frappe.flow.daemon import lifecycle
        require(site == 'test-ci.localhost', 'CI only')
        asyncio.run(event_check(lifecycle._redis_url(), site))
        url = lifecycle.callback_url()
        require(url == 'http://backend:8000/api/method/frappe.flow.daemon.callback.callback', 'callback URL')
        headers = {'X-Frappe-Site-Name': site}
        with httpx.Client(trust_env=False, timeout=15) as client:
            for token, expected in [('', 401), (frappe.conf.flow_server_secret, 417)]:
                headers['X-Harness-Token'] = token
                result = client.post(url, headers=headers, json={'callback_type': 'acceptance'})
                require(result.status_code == expected, 'callback authentication and dispatch')
        return
    if mode == 'jobs':
        import time
        jobs = [frappe.enqueue('frappe.ping', queue=q, is_async=True) for q in ('short', 'long')]
        for _ in range(60):
            if all(job.get_status(refresh=True) == 'finished' for job in jobs):
                return
            time.sleep(1)
        raise SystemExit('Queue jobs timed out')
    require(mode == 'health', 'check name')
    from frappe.flow.daemon import lifecycle
    from frappe.utils.background_jobs import get_workers, get_queue
    from redis import Redis
    tenant = lifecycle.tenant_template()
    require(lifecycle.supervised() and frappe.conf.flow_server_secret
            and tenant['callback_hosts'] == ['backend:8000']
            and tenant['callback_headers'] == {'X-Frappe-Site-Name': '{site}'}
            and lifecycle._redis_url() == frappe.conf.redis_queue, 'Flow tenant')
    for url in (frappe.conf.redis_queue, frappe.conf.redis_cache):
        require(Redis.from_url(url).ping(), 'Redis')
    require(len(get_workers()) >= 2, 'workers')
    for name in ('long', 'short', 'default'):
        require(get_workers(get_queue(name)), name)
    health()
    http(site)


if __name__ == '__main__':
    main(*sys.argv[1:])
