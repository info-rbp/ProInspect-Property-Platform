#!/usr/bin/env python3
"""Operator CLI. No shell evaluation of private configuration or printing child output."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import secrets
import subprocess
import time

ROOT = Path(__file__).resolve().parents[1]
LOCAL = ROOT / '.local'
PROJECT = 'proinspect-frappe'
REPO = 'ghcr.io/info-rbp/proinspect-frappe'
SITE = 'test-frappe.proinspect.systems'
LOCK = json.loads((ROOT.parent / 'frappe/sources.lock.json').read_text())
APPS = ([a['name'] for a in LOCK['apps']] +
        [a['name'] for a in LOCK.get('localApps', [])])
SERVICES = ['backend', 'flow', 'websocket', 'frontend', 'queue-short', 'queue-long', 'scheduler']
WRITERS = ['frontend', 'websocket', 'scheduler', 'queue-short', 'queue-long']


def ensure(condition, message):
    if not condition:
        raise SystemExit(message)


def run(*cmd, data=None, timeout=1800):
    result = subprocess.run(cmd, input=data or '', text=True, capture_output=True, timeout=timeout)
    if result.returncode:
        # Restrict diagnostics to frame locations and exception types, never messages or arguments.
        output = result.stdout + result.stderr
        errors = re.findall(r'^([\w.]+(?:Error|Exception)):', output, re.M)
        frames = re.findall(r'^\s*File "[^"]+", line \d+, in \S+', output, re.M)
        # In-image checks report fixed labels through SystemExit('Failed: <label>'); only short label text is kept.
        labels = re.findall(r'^Failed: ([\w .:/-]{1,80})$', output, re.M)
        raise RuntimeError(f'{Path(cmd[0]).name} exited {result.returncode} {errors[-3:]} {frames[-4:]} {labels[-3:]}')
    return result.stdout.strip()


def digest(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda: f.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def validate(config, ci=False):
    services = config['services']
    backend = services['backend']
    expected = 'proinspect-frappe_sites'
    if ci:
        ensure(re.fullmatch('pi-ci-[0-9a-f]{20}', config['name']) and
               backend['image'] == 'proinspect/frappe:ci-arm64' and backend['platform'] == 'linux/arm64'
               and all(not svc.get('ports') and not svc.get('network_mode')
                       and all(mount['type'] == 'volume' and mount['source'] in config['volumes']
                               for mount in svc.get('volumes', [])) for svc in services.values()) and
               all(not v.get('external') and v['name'].startswith(config['name'] + '_')
                   for group in ('networks', 'volumes') for v in config[group].values()), 'CI isolation')
    else:
        ensure(config['name'] == PROJECT and config['volumes']['sites']['name'] == expected
               and config['volumes']['sites']['external']
               and config['networks']['default']['name'] == 'proinspect-runtime-frappe'
               and config['networks']['default']['external'], 'Development identity')
        ensure(re.fullmatch(re.escape(REPO) + '@sha256:[a-f0-9]{64}', backend['image']), 'Digest required')
    for key in SERVICES + ['configurator']:
        service = services[key]
        ensure(service['image'] == backend['image'] and service['platform'] == backend['platform']
               and not service.get('privileged') and not service.get('pid'), key)
        mounts = {v['source']: v['target'] for v in service['volumes']}
        ensure(mounts['sites'] == '/home/frappe/frappe-bench/sites', key)
        if key not in ('frontend', 'websocket'):
            ensure(mounts['flow-runtime'] == '/home/frappe/frappe-bench/flow-server', key)
        if key != 'frontend' or ci:
            ensure(not service.get('ports'), key)
    if not ci:
        port, = services['frontend']['ports']
        ensure(port['host_ip'] == '127.0.0.1' and port['target'] == 8080
               and port['published'] != '8080', 'Loopback port')
    return backend['image']


class Stack:
    def __init__(self, env, project=PROJECT, file=ROOT / 'compose.frappe.yaml', site=SITE):
        self.site = site
        self.env = env
        self.ci = project != PROJECT
        self.cmd = ['docker', 'compose', '-p', project, '--env-file', str(env), '-f', str(file)]
        conf = json.loads(self.dc('config', '--format', 'json'))
        self.image = validate(conf, self.ci)
        if not self.ci:
            self.port = int(conf['services']['frontend']['ports'][0]['published'])
        self.platform = conf['services']['backend']['platform']
        ensure(conf['services']['frontend']['environment']['FRAPPE_SITE_NAME_HEADER'] == site, 'Wrong site')

    def dc(self, *args, **kwargs):
        return run(*self.cmd, *args, **kwargs)

    def execute(self, *args, service='backend', **kwargs):
        return self.dc('exec', '-T', service, *args, **kwargs)

    def probe(self, mode, service='backend', site=None):
        return self.execute('env/bin/python', '/opt/phase1.py', mode, site or self.site,
                            service=service, timeout=100)

    def bench(self, *args, site=None):
        return self.execute('bench', '--site', site or self.site, *args)

    def privileged_bench(self, *args, admin=False):
        source = self.env if self.ci else ROOT / '.env'
        password, = [s.split('=', 1)[1] for s in source.read_text().splitlines()
                     if s.startswith('MARIADB_ROOT_PASSWORD=')]
        ensure(re.fullmatch('[a-zA-Z0-9]+', password), 'Expected generated root credential')
        data = password + '\n'
        script = 'read -r db; '
        if admin:
            script += 'read -r admin; set -- "$@" --admin-password "$admin"; '
            data += (secrets.token_hex(32) if self.ci else (LOCAL / 'frappe-admin').read_text().strip()) + '\n'
        self.execute('sh', '-ec', script + 'exec bench "$@" --db-root-password "$db"',
                     'bench', *args, data=data)

    def new(self, site):
        self.execute('test', '!', '-e', 'sites/' + site)
        self.privileged_bench('new-site', site, '--mariadb-user-host-login-scope=%', admin=True)

    def install(self):
        for app in APPS[1:]:
            if app not in json.loads(self.probe('apps')):
                print('Installing', app, flush=True)
                self.bench('install-app', app)
        self.probe('records')

    def identity(self):
        meta = json.loads(run('docker', 'image', 'inspect', self.image, '--format',
                              '{{json .}}'))
        ensure(meta['Os'] + '/' + meta['Architecture'] == self.platform, 'Architecture mismatch')
        if not self.ci:
            ensure(self.image in meta['RepoDigests'], 'Registry identity mismatch')
        return meta['Id']

    def up(self, *services):
        self.dc('up', '-d', '--no-deps', '--pull', 'never', *services)

    def assert_backend(self, expected=None):
        ident = self.dc('ps', '-q', 'backend')
        ensure(ident, 'Backend must be running')
        if expected:
            ensure(run('docker', 'inspect', '-f', '{{.Image}}', ident) == expected, 'Wrong backend image')
        volumes = json.loads(run('docker', 'inspect', '-f', '{{json .Mounts}}', ident))
        ensure(any(v.get('Name') == 'proinspect-frappe_sites'
                   and v['Destination'] == '/home/frappe/frappe-bench/sites' for v in volumes),
               'Unexpected sites volume')

    def start(self, maintenance=False):
        self.identity()
        self.dc('run', '--rm', '--no-deps', 'configurator')
        self.up('flow')
        self.wait(lambda: self.probe('socket', 'flow'))
        self.up('backend')
        if not maintenance:
            self.up(*WRITERS)

    def wait(self, check):
        for i in range(30):
            try:
                return check()
            except RuntimeError:
                if i == 29:
                    raise
                time.sleep(4)

    def health(self):
        image_id = self.identity()
        for name in SERVICES:
            ident = self.dc('ps', '-q', name)
            ensure(ident and run('docker', 'inspect', '-f', '{{.Image}}', ident) == image_id,
                   'Unexpected image or stopped service: ' + name)
        for service in ('flow', 'backend', 'queue-long', 'queue-short', 'scheduler'):
            print('Flow socket', service, flush=True)
            self.probe('socket', service)
        self.probe('scheduler', 'scheduler')
        self.probe('health')
        self.probe('http', 'flow')
        if not self.ci:
            from http.client import HTTPConnection
            conn = HTTPConnection('127.0.0.1', self.port, timeout=10)
            try:
                conn.request('GET', '/api/method/ping', headers={'Host': self.site})
                result = conn.getresponse()
                ensure(result.status == 200 and json.loads(result.read())['message'] == 'pong', 'Host ping')
            finally:
                conn.close()
        print('Healthy', self.site, image_id)

    def backup(self, base):
        folder = base / (time.strftime('%Y%m%d-%H%M%S') + '-' + secrets.token_hex(4))
        folder.mkdir(parents=True, mode=0o700)
        tmp = self.execute('mktemp', '-d')
        ensure(re.fullmatch(r'/tmp/tmp\.[a-zA-Z0-9]+', tmp), 'Temporary directory')
        try:
            self.bench('backup', '--ignore-backup-conf', '--with-files', '--backup-path', tmp)
            self.execute('sh', '-ec', '''
                cd sites
                site="$1"
                archive="$2/flow-config.tar"
                set -- common_site_config.json "$1/site_config.json"
                if test -d flow-server; then set -- "$@" flow-server; fi
                if test -d "$site/private/flow"; then set -- "$@" "$site/private/flow"; fi
                tar cf "$archive" "$@"
            ''', 'backup', self.site, tmp)
            self.dc('cp', 'backend:' + tmp + '/.', str(folder))
        finally:
            self.execute('rm', '-rf', '--', tmp)
        files = {p.name: digest(p) for p in folder.iterdir() if p.is_file() and p.stat().st_size}
        ident = self.dc('ps', '-q', 'backend')
        current = run('docker', 'inspect', '-f', '{{.Image}}', ident)
        (folder / 'manifest.json').write_text(json.dumps(dict(site=self.site, image=current, files=files)))
        self.verify(folder)
        print('Backup verified', folder.name, current)
        return folder

    def verify(self, folder):
        manifest = json.loads((folder / 'manifest.json').read_text())
        ensure(manifest['site'] == self.site, 'Wrong source site')
        for name, checksum in manifest['files'].items():
            ensure(Path(name).name == name and digest(folder / name) == checksum, 'Backup checksum')
        names = list(manifest['files'])
        db, = [n for n in names if n.endswith('-database.sql.gz')]
        public, = [n for n in names if n.endswith('-files.tar') and not n.endswith('-private-files.tar')]
        private, = [n for n in names if n.endswith('-private-files.tar')]
        ensure('flow-config.tar' in names and any(n.endswith('-site_config_backup.json') for n in names),
               'Missing configuration')
        return db, public, private

    def restore(self, folder, site, legacy=False):
        db, public, private = self.verify(folder)
        ensure(json.loads((folder / 'manifest.json').read_text())['image'] == self.identity(),
               'Recovery requires matching image')
        tmp = self.execute('mktemp', '-d')
        ensure(re.fullmatch(r'/tmp/tmp\.[a-zA-Z0-9]+', tmp), 'Temporary directory')
        try:
            for name in (db, public, private, 'flow-config.tar'):
                with (folder / name).open('rb') as src:
                    result = subprocess.run([*self.cmd, 'exec', '-T', 'backend', 'sh', '-ec',
                                             'umask 077; cat > "$1"', 'restore', tmp + '/' + name],
                                            stdin=src, capture_output=True)
                    ensure(result.returncode == 0, 'Restore copy failed')
            self.privileged_bench('--site', site, 'restore', tmp + '/' + db, '--force',
                                  '--non-interactive', '--with-public-files', tmp + '/' + public,
                                  '--with-private-files', tmp + '/' + private)
            if not self.ci:
                self.execute('tar', 'xf', tmp + '/flow-config.tar', '-C', 'sites')
        finally:
            self.execute('rm', '-rf', '--', tmp)
        if not self.ci:
            self.execute('test', '-f', 'sites/' + site + '/site_config.json')
        if legacy:
            expected = json.dumps([app['name'] for app in LOCK['apps']])
            self.execute('env', 'PROINSPECT_EXPECTED_APPS=' + expected,
                         'env/bin/python', '-', 'records', site,
                         data=(ROOT.parent / 'frappe/phase1.py').read_text())
        else:
            self.probe('records', site=site)

    def migrate(self):
        before = set(json.loads(self.probe('doctypes')))
        output = self.execute('env', 'CI=1', 'bench', '--site', self.site, 'migrate')
        for app in APPS:
            ensure('Updating DocTypes for ' + app in output, 'Missing migration: ' + app)
        ensure(before <= set(json.loads(self.probe('doctypes'))), 'Removed DocTypes')
        self.probe('records')


def legacy_command(stack):
    previous = json.loads((ROOT.parent / 'frappe/verified-build.json').read_text())
    ensure(stack.image == REPO + '@' + previous['digest'], 'Select historical digest')
    old = LOCAL / 'frappe_docker'
    cmd = ['docker', 'compose', '-p', PROJECT, '--env-file', str(old / 'proinspect.env'),
           '-f', str(old / 'compose.yaml'), '-f', str(old / 'compose.proinspect.yaml')]
    config = json.loads(run(*cmd, 'config', '--format', 'json'))
    ensure(config['volumes']['sites']['name'] == 'proinspect-frappe_sites'
           and config['networks']['default']['name'] == 'proinspect-runtime-frappe', 'Legacy resources')
    target = stack.identity()
    for name in ['backend', *WRITERS]:
        svc = config['services'][name]
        ensure(run('docker', 'image', 'inspect', svc['image'], '-f', '{{.Id}}') == target,
               'Retained local tag does not match original image')
    return cmd


def main():
    os.chdir(ROOT)
    os.umask(0o077)
    parser = argparse.ArgumentParser()
    parser.add_argument('mode', nargs='?', default='plan', choices=[
        'plan', 'init', 'validate', 'status', 'shared', 'pull', 'start', 'inspect', 'new',
        'install', 'migrate', 'health', 'backup', 'upgrade', 'rollback', 'restore'])
    parser.add_argument('--apply', action='store_true')
    parser.add_argument('--recovery-tested', action='store_true')
    parser.add_argument('--schema-compatible', action='store_true')
    parser.add_argument('--confirm-site')
    parser.add_argument('--backup-id')
    parser.add_argument('--legacy', action='store_true')
    args = parser.parse_args()
    mode = args.mode
    ensure(not args.legacy or mode == 'restore', '--legacy is only for first-cutover recovery')
    if mode == 'plan':
        print(PROJECT, SITE, 'external proinspect-frappe_sites on proinspect-runtime-frappe')
        print('init -> validate -> pull -> shared -> backup -> upgrade -> health')
        return
    if mode not in ('validate', 'status', 'inspect', 'health'):
        ensure(args.apply, 'Requires --apply')
    env = LOCAL / 'frappe.env'
    run('docker', 'compose', 'version')
    if mode == 'init':
        run('bash', 'scripts/init.sh')
        for path, value in [(env, Path('frappe.env.example').read_text()),
                            (LOCAL / 'frappe-admin', secrets.token_hex(32) + '\n')]:
            if not path.exists():
                with path.open('x') as stream:
                    stream.write(value)
        return
    stack = Stack(env)
    shared = ['docker', 'compose', '-p', 'proinspect-runtime', '--env-file', '.env', '-f', 'compose.yaml']
    run(*shared, 'config', '--quiet')
    run('docker', 'info', '--format', '{{.ServerVersion}}')
    run('docker', 'volume', 'inspect', 'proinspect-frappe_sites', '-f', '{{.Name}}')
    if mode == 'shared':
        run(*shared, 'up', '-d', '--no-recreate', '--pull', 'never', '--wait',
            'mariadb', 'redis-cache', 'redis-queue', 'mailpit')
        return
    run('docker', 'network', 'inspect', 'proinspect-runtime-frappe', '-f', '{{.Name}}')
    if mode == 'validate':
        run('python3', '../frappe/lock.py', 'audit')
        print('Configuration valid', stack.image)
        return
    if mode == 'status':
        print(stack.dc('ps', '--format', 'table {{.Service}}\t{{.Image}}\t{{.State}}'))
        return
    if mode == 'pull':
        run('docker', 'pull', '--platform', stack.platform, stack.image)
        print(stack.identity())
        return
    base = LOCAL / 'backups/frappe'
    if mode not in ('new', 'start'):
        stack.assert_backend(stack.identity() if mode in ('install', 'migrate', 'health') else None)
    if mode == 'backup':
        stack.backup(base)
        return
    if mode == 'inspect':
        print(stack.execute('env/bin/python', '-', 'apps', SITE, data=(ROOT.parent / 'frappe/phase1.py').read_text()))
        return
    target = stack.identity()
    if mode == 'health':
        return stack.health()
    if mode in ('upgrade', 'migrate', 'restore'):
        ensure(args.recovery_tested, 'Rehearse recovery first and supply --recovery-tested')
    if mode == 'rollback':
        ensure(args.schema_compatible, 'Image rollback requires --schema-compatible')
    if mode == 'restore':
        ensure(args.confirm_site == SITE and re.fullmatch(r'\d{8}-\d{6}-[a-f0-9]{8}', args.backup_id or ''),
               'Require --confirm-site and --backup-id')
        folder = base / args.backup_id
        stack.verify(folder)
        ensure(json.loads((folder / 'manifest.json').read_text())['image'] == target, 'Wrong recovery image')
    if mode in ('upgrade', 'rollback', 'migrate', 'restore'):
        # Fail before touching the stack if the selected image predates these tools.
        if args.legacy:
            old = legacy_command(stack)
        else:
            stack.dc('run', '--rm', '--no-deps', '--entrypoint', 'test', 'backend', '-f', '/opt/phase1.py')
        stack.dc('stop', *WRITERS)
        stack.bench('set-maintenance-mode', 'on')
        if stack.dc('ps', '-q', 'flow'):
            stack.dc('stop', 'flow')
        stack.backup(base)
        stack.dc('stop', 'backend')
        if args.legacy:
            run(*old, 'up', '-d', '--no-deps', '--pull', 'never', 'backend')
            stack.assert_backend(target)
            stack.restore(folder, SITE, legacy=True)
            stack.bench('set-maintenance-mode', 'off')
            run(*old, 'up', '-d', '--no-deps', '--pull', 'never', *WRITERS)
            stack.wait(lambda: stack.execute('env/bin/python', '-', 'http', SITE,
                       data=(ROOT.parent / 'frappe/phase1.py').read_text()))
            (LOCAL / 'frappe-deployed.json').write_text(json.dumps(dict(image=stack.image, id=target, legacy=True)))
            print('Historical site and HTTP checks passed. Flow remains degraded on the historical image.')
            return
        stack.start(maintenance=True)
        if mode == 'restore':
            stack.dc('stop', 'flow')
            stack.restore(folder, SITE)
            stack.up('flow')
        elif mode in ('upgrade', 'migrate'):
            stack.install()
            stack.migrate()
        elif mode != 'rollback':
            stack.migrate()
        stack.bench('set-maintenance-mode', 'off')
        stack.up(*WRITERS)
    elif mode == 'start':
        # Refuse implicit upgrades via ordinary start.
        previous = stack.dc('ps', '-aq', 'backend')
        if previous:
            ensure(run('docker', 'inspect', '-f', '{{.Image}}', previous) == target, 'Use upgrade')
        stack.start()
    elif mode in ('new', 'install'):
        if mode == 'new':
            ensure(args.confirm_site == SITE, 'Confirm new site')
            stack.dc('run', '--rm', '--no-deps', '--entrypoint', 'test', 'backend', '!', '-e', 'sites/' + SITE)
            stack.start(maintenance=True)
            stack.new(SITE)
        else:
            stack.backup(base)
        stack.install()
        if mode == 'new':
            stack.bench('enable-scheduler')
            stack.up(*WRITERS)
    stack.wait(stack.health)
    (LOCAL / 'frappe-deployed.json').write_text(json.dumps(dict(image=stack.image, id=target)))


if __name__ == '__main__':
    main()
