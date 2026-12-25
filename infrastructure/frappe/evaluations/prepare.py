"""Append exactly one isolated evaluation app to a throwaway 13-app baseline.

This script is not called by shared build or operator deployment. It will refuse
any checkout other than the historical approved candidate inventory and an
explicit CI evaluation profile. No shared image may be published by this job.
"""
import argparse
import json
from pathlib import Path
import os

PROFILES = {
    'frappoint': {
        'app': dict(name='frappoint',url='https://github.com/navariltd/frappoint',ref='version-16',version='0.0.1',sha='13fb43ad7e4d0fe7de6f40ab7ab8f686f2d513b2',requires=['frappe','erpnext','hrms','payments']),
        'pins': ['frappoint==0.0.1'],
        'tests': ['frappoint.tests.test_booking_transaction_service','frappoint.frappoint.api.test_slot_availability','frappoint.frappoint.services.test_availability_projector'],
    },
    'frappe_appointment': {
        'app': dict(name='frappe_appointment',url='https://github.com/rtCamp/frappe-appointment',ref='v1.3.5',version='1.3.5',sha='20b8a2af10bab58b07b06dcfd5ed1921244b34fe',requires=['frappe']),
        'pins': ['frappe_appointment==1.3.5','ics==0.7.2','tatsu==5.16.0','arrow==1.4.0'],
        'tests': ['frappe_appointment.tests.doctype.test_appointment_group_availability','frappe_appointment.tests.overrides.test_event_permissions','frappe_appointment.tests.overrides.test_leave_application_override'],
    },
}


def prepare(root, profile):
    cfg = PROFILES[profile]
    if os.getenv('GITHUB_ACTIONS') != 'true' or os.getenv('RUNNER_ARCH') != 'ARM64':
        raise SystemExit('Only run on the disposable ARM64 evaluation runner')
    folder = root / 'infrastructure/frappe'
    path = folder / 'sources.lock.json'
    lock = json.loads(path.read_text())
    expected = ['frappe','erpnext','hrms','crm','telephony','helpdesk','insights','wiki','payments','lms','erpnext_australian_localisation','builder']
    if [row['name'] for row in lock['apps']] != expected or [row['name'] for row in lock['localApps']] != ['proinspect_connect']:
        raise SystemExit('Evaluation requires the historical 13-application candidate inputs')
    lock['apps'].append(cfg['app'])
    path.write_text(json.dumps(lock, indent=2)+'\n')
    (folder/'apps.json').write_text(json.dumps([dict(url=a['url'],branch='pi-'+a['sha']) for a in lock['apps'][1:]],indent=2)+'\n')
    pins = folder/'python.lock'
    content = pins.read_text().splitlines()
    if any(p.split('==')[0] in {c.split('==')[0] for c in content} for p in cfg['pins']):
        raise SystemExit('Unexpected existing evaluation dependency')
    pins.write_text('\n'.join(content+cfg['pins'])+'\n')
    print('Isolated profile:', profile)


if __name__ == '__main__':
    p=argparse.ArgumentParser();p.add_argument('--root', type=Path,required=True);p.add_argument('--app',choices=PROFILES,required=True);a=p.parse_args();prepare(a.root,a.app)
