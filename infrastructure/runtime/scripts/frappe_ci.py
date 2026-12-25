"""Disposable acceptance project. Never load operator configuration."""
import os
from pathlib import Path
import secrets
import tempfile
import sys

from frappe import LOCK, ROOT, Stack, ensure

IMAGE = 'proinspect/frappe:ci-arm64'


def isolated(directory):
    project = 'pi-ci-' + secrets.token_hex(10)
    site = 'test-ci.localhost'
    env = directory / 'ci.env'
    env.write_text(f'FRAPPE_IMAGE={IMAGE}\nFRAPPE_SITE={site}\n'
                   f'MARIADB_ROOT_PASSWORD={secrets.token_hex(32)}\n'
                   f'MARIADB_IMAGE={LOCK["images"]["mariadb:11.8"]}\n'
                   f'REDIS_IMAGE={LOCK["images"]["redis:8.6-alpine"]}\n')
    source = (ROOT / 'compose.frappe.yaml').read_text()
    source = source.split('\nvolumes:')[0].replace('name: proinspect-frappe', 'name: ' + project)
    source = '\n'.join(line for line in source.splitlines() if not line.startswith('    ports:'))
    shared = (ROOT / 'compose.yaml').read_text()
    for service, following in [('mariadb', 'postgres'), ('redis-cache', 'redis-queue'),
                               ('redis-queue', 'mailpit')]:
        section = shared.split('\n  ' + service + ':\n', 1)[1].split('\n  ' + following + ':\n', 1)[0]
        source += '\n  ' + service + ':\n' + section.replace('networks: [frappe]', 'networks: [default]')
    file = directory / 'ci.yaml'
    file.write_text(source + '\nvolumes:\n  sites:\n  flow-runtime:\n  mariadb-data:\n  redis-queue-data:\n')
    return Stack(env, project, file, site)


def acceptance(stack, directory):
    print('Candidate', stack.identity(), flush=True)
    stack.dc('up', '-d', '--wait', '--wait-timeout', '240', 'mariadb', 'redis-cache', 'redis-queue')
    stack.start(maintenance=True)
    stack.new(stack.site)
    stack.install()
    stack.install()  # second pass must be a no-op
    stack.bench('enable-scheduler')
    stack.backup(directory)
    stack.migrate()
    stack.up('websocket', 'frontend', 'queue-short', 'queue-long', 'scheduler')
    stack.wait(stack.health)
    stack.probe('jobs')
    stack.probe('integration', 'flow')
    print(stack.probe('specifications'), flush=True)
    if any(app['name'] == 'doc_intelligence' for app in LOCK['apps']):
        print(stack.probe('doc-intelligence'), flush=True)
    if any(app['name'] == 'docstudio' for app in LOCK['apps']):
        stack.bench('set-config', 'allow_tests', 'true')
        for module in ('docstudio.tests.test_docx_export', 'docstudio.tests.test_save_and_permissions'):
            stack.bench('run-tests', '--app', 'docstudio', '--module', module)
            print('DOCSTUDIO_ACCEPTANCE:', module, flush=True)
        stack.bench('set-config', 'allow_tests', 'false')
    stack.dc('restart', 'flow')
    stack.wait(stack.health)
    folder = stack.backup(directory)
    restore_site = 'test-restore.localhost'
    stack.new(restore_site)
    stack.restore(folder, restore_site)
    ensure(stack.probe('doctypes', site=restore_site) == stack.probe('doctypes'), 'Restored schema')
    ensure(stack.probe('specification-restore', site=restore_site) == stack.probe('specification-restore'), 'Restored approved content checksum')
    stack.health()


if __name__ == '__main__':
    os.umask(0o077)
    os.chdir(ROOT)
    with tempfile.TemporaryDirectory() as tmp:
        directory = Path(tmp)
        stack = isolated(directory)
        if sys.argv[1:] == ['--validate']:
            print('Isolated configuration valid')
            sys.exit(0)
        ensure(sys.argv[1:] == ['--apply'] and os.getenv('GITHUB_ACTIONS') == 'true'
               and os.getenv('RUNNER_ARCH') == 'ARM64', 'Requires ARM64 Actions runner')
        try:
            acceptance(stack, directory)
        except BaseException:
            print(stack.dc('ps', '-a', '--format', 'table {{.Service}}\t{{.State}}\t{{.ExitCode}}'))
            import re
            logs = stack.dc('logs', '--no-color', '--tail', '100')
            print('Service error types:', sorted(set(re.findall(r'\b[A-Za-z]+(?:Error|Exception):', logs))))
            raise
        finally:
            stack.dc('down', '--volumes', '--timeout', '30')
