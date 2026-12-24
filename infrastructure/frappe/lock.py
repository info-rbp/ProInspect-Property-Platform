"""Lock, probe and build support for the candidate Frappe bench.

The application set is derived from sources.lock.json: `apps` lists pinned
upstream Frappe applications in dependency/installation order and `localApps`
lists ProInspect applications packaged from this repository. No immutable app
count or exact application list is hardcoded here.
"""
import ast
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tomllib

HERE = Path(__file__).resolve().parent
LOCK_FILE = HERE / 'sources.lock.json'
APP_NAME = re.compile(r'[a-z][a-z0-9_]*')
VERSION = re.compile(r'[0-9A-Za-z][0-9A-Za-z.+-]*')


def load_lock():
    lock = json.loads(LOCK_FILE.read_text())
    return lock


def require(ok, label):
    if not ok:
        raise SystemExit('Lock mismatch: ' + label)


def upstream_apps(lock):
    return lock['apps']


def local_apps(lock):
    return lock.get('localApps', [])


def intended_app_names(lock):
    return [app['name'] for app in upstream_apps(lock)] + [app['name'] for app in local_apps(lock)]


def normalize_distribution(spec):
    """Return (PEP 503 normalised name, version) for a name==version pin."""
    name, separator, version = spec.partition('==')
    if not separator or not name or not version:
        raise ValueError('Invalid distribution pin: ' + spec)
    return re.sub(r'[-_.]+', '-', name).lower(), version


def parse_python_pins(text):
    pins = [line for line in text.splitlines() if line]
    require(all(VERSION.fullmatch(p.split('==', 1)[1]) and p.count('==') == 1 for p in pins),
            'Python pins')
    return pins


def validate_local_source(source, app):
    """Verify a local app's declared identity matches its lock entry."""
    name, version = app['name'], app['version']
    source = Path(source)
    require(source.is_dir(), 'local app source missing: ' + name)
    pyproject = source / 'pyproject.toml'
    package_init = source / name / '__init__.py'
    hooks = source / name / 'hooks.py'
    require(pyproject.is_file() and package_init.is_file() and hooks.is_file(),
            'local app layout: ' + name)
    project = tomllib.loads(pyproject.read_text()).get('project', {})
    require(project.get('name') == name, 'local app name: ' + name)
    require(project.get('version') == version, 'local app pyproject version: ' + name)
    tree = ast.parse(package_init.read_text())
    versions = [ast.literal_eval(node.value) for node in tree.body
                if isinstance(node, ast.Assign)
                and any(getattr(target, 'id', '') == '__version__' for target in node.targets)]
    require(versions == [version], 'local app __version__: ' + name)
    require(re.search(r'^app_name\s*=\s*["\']' + re.escape(name) + r'["\']',
                      hooks.read_text(), re.M) is not None, 'local app hooks.app_name: ' + name)


def upstream_repo_name(name):
    """Normalise an application name the same way PEP 503 normalises distributions."""
    return re.sub(r'[-_.]+', '-', name).lower()


def valid_upstream_url(name, url):
    """Allow any GitHub owner for non-frappe apps, while normalising repo names."""
    prefix = 'https://github.com/'
    if not isinstance(url, str) or not url.startswith(prefix):
        return False
    parts = url[len(prefix):].split('/')
    if len(parts) != 2 or not parts[0] or not parts[1]:
        return False
    owner, repo = parts
    if not re.fullmatch(r'[A-Za-z0-9-]+', owner):
        return False
    return re.sub(r'[-_.]+', '-', repo).lower() == upstream_repo_name(name)


def validate_manifest(lock, apps_json_text=None, python_lock_text=None):
    apps = lock.get('apps')
    require(isinstance(apps, list) and apps, 'apps manifest')
    require(apps[0].get('name') == 'frappe', 'frappe must be the first upstream app')
    seen = set()
    names = []
    for app in apps:
        name, sha, url = app['name'], app['sha'], app['url']
        require(isinstance(name, str) and APP_NAME.fullmatch(name), 'app name')
        require(name not in seen, 'duplicate app: ' + name)
        require(isinstance(sha, str) and re.fullmatch('[0-9a-f]{40}', sha), name)
        require(isinstance(url, str) and valid_upstream_url(name, url), name)
        require(isinstance(app.get('version'), str) and VERSION.fullmatch(app['version']), name)
        requires = app.get('requires')
        require(isinstance(requires, list) and all(isinstance(dep, str) for dep in requires), name)
        require(set(requires) <= seen, name)
        seen.add(name)
        names.append(name)

    locals_ = lock.get('localApps', [])
    require(isinstance(locals_, list), 'localApps manifest')
    for app in locals_:
        name = app['name']
        require(isinstance(name, str) and APP_NAME.fullmatch(name), 'local app name')
        require(name not in seen, 'duplicate app: ' + name)
        require(isinstance(app.get('version'), str) and VERSION.fullmatch(app['version']), name)
        path = app.get('path', '')
        require(isinstance(path, str) and path and not path.startswith('/')
                and '..' not in path.split('/') and '\\' not in path, 'local app path: ' + name)
        requires = app.get('requires')
        require(isinstance(requires, list) and all(isinstance(dep, str) for dep in requires), name)
        require(set(requires) <= seen, name)
        seen.add(name)
        names.append(name)

    require(lock.get('flow', {}).get('sha') == apps[0]['sha'], 'Flow')
    if apps_json_text is not None:
        require(json.loads(apps_json_text) ==
                [dict(url=app['url'], branch='pi-' + app['sha']) for app in apps[1:]],
                'apps.json')
    if python_lock_text is not None:
        pins = parse_python_pins(python_lock_text)
        require(all(app['name'] + '==' + app['version'] in pins for app in apps),
                'application constraints')
        require('frappe-flow==' + lock['flow']['version'] in pins, 'Flow constraint')
        pin_names = {normalize_distribution(pin)[0] for pin in pins}
        require(all(normalize_distribution(app['name'] + '==' + app['version'])[0] not in pin_names
                    for app in locals_), 'local app must not duplicate a python.lock pin')
    return names


def git(*args):
    return subprocess.check_output(['git', *args], text=True).strip()


def check(mode):
    lock = load_lock()
    apps = upstream_apps(lock)
    locals_ = local_apps(lock)
    validate_manifest(lock)
    if mode == 'prepare':
        for app in apps:
            name, sha, url = app['name'], app['sha'], app['url']
            mirror = '/tmp/pi-' + name
            git('init', '--bare', mirror)
            git('-C', mirror, 'fetch', '--depth=1', url, sha)
            require(git('-C', mirror, 'rev-parse', 'FETCH_HEAD') == sha, name)
            git('-C', mirror, 'update-ref', 'refs/heads/pi-' + sha, sha)
            git('config', '--file', '/tmp/pi.gitconfig', '--add',
                'url.file://' + mirror + '.insteadOf', url)
            git('config', '--file', '/tmp/pi.gitconfig', '--add',
                'url.file://' + mirror + '.insteadOf', url + '.git')
        for app in apps:
            print(app['name'], app['sha'])
        return

    if mode == 'verify':
        validate_manifest(lock, (HERE / 'apps.json').read_text(), (HERE / 'python.lock').read_text())
        for app in apps:
            name, sha = app['name'], app['sha']
            path = Path('apps') / name
            require(git('-C', str(path), 'rev-parse', 'HEAD') == sha, name)
            tree = ast.parse((path / name / '__init__.py').read_text())
            versions = [ast.literal_eval(node.value) for node in tree.body if isinstance(node, ast.Assign)
                        and any(getattr(target, 'id', '') == '__version__' for target in node.targets)]
            require(versions == [app['version']], name + ' version')
            print(name, sha)
        for app in locals_:
            name = app['name']
            path = Path('apps') / name
            require(path.is_dir(), 'local app directory ' + name)
            validate_local_source(path, app)
            print(name, app['version'])
        pins = parse_python_pins((HERE / 'python.lock').read_text())
        expected = {normalize_distribution(pin) for pin in pins}
        expected.update(normalize_distribution(app['name'] + '==' + app['version']) for app in locals_)
        installed_raw = subprocess.check_output(['env/bin/python', '-c',
            'import importlib.metadata as m;print(*[d.name+"=="+d.version for d in m.distributions()],sep=chr(10))'],
            text=True).splitlines()
        installed = {normalize_distribution(line) for line in installed_raw}
        require(installed == expected, 'Python distribution set: ' + str(expected ^ installed))
        for app in locals_:
            version = subprocess.check_output(['env/bin/python', '-c',
                'from importlib.metadata import version; print(version(%r))' % app['name']], text=True)
            require(version.strip() == app['version'], 'local app package version: ' + app['name'])
        version = subprocess.check_output(['env/bin/python', '-c',
            'from importlib.metadata import version; print(version("frappe-flow"))'], text=True)
        require(version.strip() == lock['flow']['version'], 'Flow package')
        print('Verified all intended applications:', ', '.join(intended_app_names(lock)))
        return

    if mode == 'audit':
        require((HERE / 'frappe-docker-revision.txt').read_text().strip() == lock['docker']['sha'], 'docker')
        recipe = (HERE / 'Containerfile').read_text()
        require('FRAPPE_BRANCH=pi-' + apps[0]['sha'] in recipe, 'framework')
        require(re.search(r'COPY(?:\s+--\S+)*\s+local-apps\s+/tmp/local-apps', recipe) is not None,
                'Containerfile must copy local-apps')
        require('/tmp/lock.py install-local-apps' in recipe, 'Containerfile must install local apps')
        require('/tmp/lock.py build-apps' in recipe, 'Containerfile must build app assets from lock')
        require(re.search(r'COPY(?:\s+--\S+)*\s+sources\.lock\.json\s+/opt/sources\.lock\.json', recipe)
                is not None, 'Containerfile must copy sources.lock.json for runtime probes')
        for tag, image in lock['images'].items():
            require(re.fullmatch(r'.+@sha256:[a-f0-9]{64}', image), tag)
            if tag.startswith('frappe/'):
                require('FROM ' + image + ' AS' in recipe, tag)
        validate_manifest(lock, (HERE / 'apps.json').read_text(), (HERE / 'python.lock').read_text())
        for app in locals_:
            validate_local_source(HERE.parents[1] / app['path'], app)
            print('Local application:', app['name'], app['version'])
        for app in apps:
            print(app['name'], app['sha'])
        return

    raise SystemExit('Lock mismatch: mode')


def install_local_apps():
    lock = load_lock()
    validate_manifest(lock)
    for app in local_apps(lock):
        name = app['name']
        source = Path('/tmp/local-apps') / name
        require(source.is_dir(), 'local app source: ' + name)
        validate_local_source(source, app)
        destination = Path('apps') / name
        require(not destination.exists(), 'local app already exists: ' + name)
        shutil.copytree(source, destination)
        subprocess.run([
            str(Path('env/bin/pip').resolve()), 'install', '--no-deps', '--no-cache-dir',
            '--disable-pip-version-check', '-e', str(destination)
        ], check=True)
        print('Installed local app', name, flush=True)


def build_apps():
    lock = load_lock()
    validate_manifest(lock)
    upstream = upstream_apps(lock)
    locals_ = local_apps(lock)
    for app in upstream + locals_:
        name = app['name']
        path = Path('apps') / name
        require(path.is_dir(), 'application directory: ' + name)
        if app in locals_ and not (path / 'package.json').is_file():
            print('Skipping asset build for local app without package.json:', name, flush=True)
            continue
        print('Building assets for application:', name, flush=True)
        subprocess.run(['bench', 'build', '--app', name], check=True)


if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit('Lock mismatch: expected exactly one mode')
    mode = sys.argv[1]
    require(mode in ('audit', 'prepare', 'verify', 'install-local-apps', 'build-apps'), 'mode')
    if mode == 'install-local-apps':
        install_local_apps()
    elif mode == 'build-apps':
        build_apps()
    else:
        check(mode)
