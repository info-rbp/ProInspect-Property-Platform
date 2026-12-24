"""Offline regression checks, with no Docker service or site dependencies."""
import json
import os
from pathlib import Path
import socket
import subprocess
import sys
import tempfile
from types import SimpleNamespace
import unittest

from phase1 import guard
from lock import load_lock, normalize_distribution, validate_manifest

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / 'runtime/scripts'))
from frappe import Stack, validate


class Tests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(dir='/tmp')
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)

    def patch(self, name, success=True):
        p = subprocess.run([sys.executable, ROOT / 'patches' / f'fix_helpdesk_{name}.py', self.root],
                           capture_output=True)
        self.assertEqual(p.returncode == 0, success, p.stderr)

    def test_email(self):
        path = self.root / 'apps/helpdesk/studio/helpdesk/components/ticket/PortalEmailContent.vue'
        utils = self.root / 'apps/frappe/ui/src/components/ActivityTimeline/utils.ts'
        for f in (path, utils):
            f.parent.mkdir(parents=True)
        utils.write_text('')
        utils.with_name('emailCss.ts').write_text('export function applyCssToIframe() {}')
        path.write_text("import { helper, applyCssToIframe } from '@framework/ui/components/ActivityTimeline/utils';")
        self.patch('email_import')
        fixed = path.read_text()
        self.assertIn('emailCss', fixed)
        self.assertIn('helper', fixed)
        self.patch('email_import')
        self.assertEqual(fixed, path.read_text())
        path.write_text('unknown')
        self.patch('email_import', False)

    def test_tag(self):
        path = self.root / 'apps/helpdesk/helpdesk/setup/install.py'
        path.parent.mkdir(parents=True)
        path.write_text('def get_custom_fields():\n return {"Tag": [{"fieldname": "color", '
                        '"fieldtype":"Select", "options":"Red"}, {"fieldname":"app"}]}')
        self.patch('tag_color')
        fixed = path.read_text()
        self.patch('tag_color')
        self.assertEqual(fixed, path.read_text())
        standard = SimpleNamespace(fieldtype='Select', options='Red\nBlue')
        db = SimpleNamespace(get_value=lambda *a, **k: standard, exists=lambda *a: False)
        def reject(message):
            raise ValueError(message)
        scope = dict(frappe=SimpleNamespace(db=db, throw=reject))
        exec(fixed, scope)
        fields = scope['get_custom_fields']
        self.assertEqual(fields()['Tag'], [{'fieldname': 'app'}])
        standard.options = 'Gray'
        self.assertRaises(ValueError, fields)
        standard.options = 'Red'
        db.exists = lambda *a: True
        self.assertRaises(ValueError, fields)
        db.get_value = lambda *a, **k: None
        self.assertEqual(len(fields()['Tag']), 2)
        path.write_text(fixed.replace('Reuse', 'Broken'))
        self.patch('tag_color', False)

    def test_lock_and_stale_socket(self):
        lease = guard(self.root)
        self.assertRaises(BlockingIOError, guard, self.root)
        os.close(lease)
        pid = self.root / 'daemon.pid'
        pid.write_text(str(os.getpid()))
        uds = self.root / 'flow.sock'
        with socket.socket(socket.AF_UNIX) as listener:
            listener.bind(str(uds))
            listener.listen()
            self.assertRaises(SystemExit, guard, self.root)
            self.assertTrue(pid.exists())
        # A failed guard exits its process in the container. Simulate a new process
        # by using a second runtime directory for the stale-listener case.
        folder = self.root / 'stale'
        folder.mkdir()
        os.close(guard(folder))
        with socket.socket(socket.AF_UNIX) as stale:
            stale.bind(str(folder / 'flow.sock'))
        (folder / 'daemon.pid').write_text(str(os.getpid()))
        os.close(guard(folder))
        self.assertFalse((folder / 'daemon.pid').exists())
        self.assertFalse((folder / 'flow.sock').exists())

    def test_unknown_pid(self):
        pid = self.root / 'daemon.pid'
        pid.write_text('1')
        self.assertRaises(SystemExit, guard, self.root)
        self.assertTrue(pid.exists())

    def test_backup_gate(self):
        stack = Stack.__new__(Stack)
        stack.site = 'test.invalid'
        names = ['s-database.sql.gz', 's-files.tar', 's-private-files.tar',
                 's-site_config_backup.json', 'flow-config.tar']
        import hashlib
        for name in names:
            (self.root / name).write_bytes(b'test')
        (self.root / 'manifest.json').write_text(json.dumps(dict(site=stack.site, files={
            name: hashlib.sha256(b'test').hexdigest() for name in names})))
        self.assertEqual(stack.verify(self.root), tuple(names[:3]))
        (self.root / names[0]).write_bytes(b'changed')
        self.assertRaises(SystemExit, stack.verify, self.root)

    def test_ci_refuses_external_network(self):
        self.assertRaises(SystemExit, validate, dict(name='pi-ci-' + 'a'*20,
                          services={'backend': dict(image='proinspect/frappe:ci-arm64', platform='linux/arm64')},
                          networks={'default': dict(external=True)}, volumes={}), True)

    def test_manifest_generalizes_future_apps_and_local_apps(self):
        def manifest(apps, locals_):
            return {
                'apps': apps,
                'localApps': locals_,
                'flow': {'sha': apps[0]['sha'], 'version': '0.1.31'},
            }

        def upstream(name, sha, requires):
            return {'name': name, 'url': 'https://github.com/frappe/' + name, 'sha': sha,
                    'version': '1.2.3', 'requires': requires}

        apps = [upstream('frappe', 'a' * 40, []), upstream('future_app', 'b' * 40, ['frappe'])]
        locals_ = [{'name': 'local_app', 'path': 'services/frappe/local_app',
                    'version': '0.2.0', 'requires': ['frappe', 'future_app']}]
        lock = manifest(apps, locals_)
        apps_json = json.dumps([
            {'url': 'https://github.com/frappe/future_app', 'branch': 'pi-' + 'b' * 40}
        ])
        python_lock = 'frappe==1.2.3\nfuture_app==1.2.3\nfrappe-flow==0.1.31\n'
        self.assertEqual(validate_manifest(lock, apps_json, python_lock),
                         ['frappe', 'future_app', 'local_app'])
        self.assertEqual(normalize_distribution('Local_App==0.2.0'), ('local-app', '0.2.0'))

    def test_lock_allows_non_frappe_upstream_owner(self):
        def lock_with(name, url):
            return {
                'apps': [
                    {'name': 'frappe', 'url': 'https://github.com/frappe/frappe',
                     'sha': 'a' * 40, 'version': '16.68.0', 'requires': []},
                    {'name': name, 'url': url, 'sha': 'b' * 40,
                     'version': '1.0.0', 'requires': ['frappe']},
                ],
                'localApps': [],
                'flow': {'sha': 'a' * 40, 'version': '0.1.31'},
            }

        au = lock_with('erpnext_australian_localisation',
                       'https://github.com/Arus-Info/ERPNext-Australian-Localisation')
        self.assertEqual(validate_manifest(au), ['frappe', 'erpnext_australian_localisation'])
        self.assertRaises(SystemExit, validate_manifest,
                          lock_with('erpnext', 'https://github.com/Arus-Info/ERPNext-Australian-Localisation'))

    def test_real_lock_validates_with_apps_and_python_locks(self):
        lock = load_lock()
        names = validate_manifest(lock, (ROOT / 'apps.json').read_text(),
                                  (ROOT / 'python.lock').read_text())
        self.assertIn('erpnext_australian_localisation', names)
        self.assertIn('builder', names)
        python_lock = (ROOT / 'python.lock').read_text()
        required = [
            'builder==1.40.1',
            'erpnext_australian_localisation==16.3.4',
            'duckdb==1.4.3',
            'litellm==1.103.11',
            'boto3==1.45.8',
            'botocore==1.45.8',
            'jsmin==3.0.1',
            'csscompressor==0.9.5',
            'json_repair==0.64.10',
            'openai==2.54.0',
            'tiktoken==0.14.0',
            'tokenizers==0.23.3',
            'huggingface_hub==2.8.0',
            's3transfer==0.19.5',
            'fastuuid==0.14.0',
            'h2==4.4.1',
            'hpack==4.2.0',
            'hyperframe==6.2.1',
            'importlib_metadata==8.9.0',
            'jmespath==1.1.0',
            'jsonschema==4.26.0',
            'pydantic-settings==2.16.4',
            'python-dotenv==1.2.4',
            'truststore==0.10.5',
            'zipp==4.1.2',
            'rpds-py==2026.9.1',
            'referencing==0.37.0',
        ]
        for pin in required:
            self.assertIn(pin + '\n', python_lock, pin)
        lock['localApps'][0]['requires'] = ['missing_app']
        self.assertRaises(SystemExit, validate_manifest, lock)

    def test_legacy_expected_apps_can_exclude_local_apps(self):
        import os
        from unittest import mock
        import phase1

        with mock.patch.dict(os.environ, {'PROINSPECT_EXPECTED_APPS': json.dumps(['frappe', 'erpnext'])}):
            self.assertEqual(phase1.expected_apps(), ['frappe', 'erpnext'])
        with mock.patch.dict(os.environ, {}, clear=True):
            self.assertEqual(phase1.expected_apps(), phase1.intended_apps())
            self.assertIn('proinspect_connect', phase1.intended_apps())
        with mock.patch.dict(os.environ, {'PROINSPECT_EXPECTED_APPS': 'not-json'}):
            self.assertRaises(Exception, phase1.expected_apps)

    def test_au_company_hooks_patch(self):
        target = self.root / 'apps/erpnext_australian_localisation/erpnext_australian_localisation/overrides/company.py'
        target.parent.mkdir(parents=True)
        target.write_text('import frappe\n\n\ndef initial_company_setup():\n    pass\n')
        subprocess.run([sys.executable, ROOT / 'patches' / 'fix_erpnext_australian_localisation_company_hooks.py', str(self.root)],
                       check=True, capture_output=True)
        source = target.read_text()
        self.assertNotIn('import frappe', source)
        for name in ('initial_company_setup', 'after_insert', 'on_update',
                      'create_simpler_bas_report_setup', 'update_aulocalisation_settings'):
            self.assertIn('def ' + name, source)
        subprocess.run([sys.executable, ROOT / 'patches' / 'fix_erpnext_australian_localisation_company_hooks.py', str(self.root)],
                       check=True, capture_output=True)
        scope = {}
        exec(source, scope)
        for name in ('initial_company_setup', 'after_insert', 'on_update',
                      'create_simpler_bas_report_setup', 'update_aulocalisation_settings'):
            self.assertTrue(callable(scope[name]), name)

    def test_au_company_hooks_patch_flat_layout(self):
        target = self.root / 'apps/erpnext_australian_localisation/overrides/company.py'
        target.parent.mkdir(parents=True)
        target.write_text('def initial_company_setup():\n    pass\n')
        subprocess.run([sys.executable, ROOT / 'patches' / 'fix_erpnext_australian_localisation_company_hooks.py', str(self.root)],
                       check=True, capture_output=True)
        source = target.read_text()
        self.assertIn('Inert stub installed by the ProInspect patch set', source)
        subprocess.run([sys.executable, ROOT / 'patches' / 'fix_erpnext_australian_localisation_company_hooks.py', str(self.root)],
                       check=True, capture_output=True)
        self.assertIn('Inert stub installed by the ProInspect patch set', target.read_text())

    def test_au_company_hooks_missing_target(self):
        p = subprocess.run([sys.executable, ROOT / 'patches' / 'fix_erpnext_australian_localisation_company_hooks.py', self.root],
                           capture_output=True)
        self.assertNotEqual(p.returncode, 0, p.stderr)


if __name__ == '__main__':
    unittest.main()
