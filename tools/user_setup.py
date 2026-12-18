"""Prepare and launch a version from a downloaded release, with project-local state."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
from urllib.parse import quote
from xml.sax.saxutils import escape

if sys.version_info < (3, 10):
    raise SystemExit('Python 3.10+ is required. On Windows try: py -3 tools/user_setup.py ...')
sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parent.parent
SYSTEM = {'win32': 'windows', 'linux': 'linux', 'darwin': 'macos'}.get(sys.platform, sys.platform)
if ROOT.drive.lower() == 'c:' or str(ROOT).lower().startswith('/mnt/c/'):
    raise SystemExit('Keep this project outside C:. All generated files must stay in its directory.')


def storage_guard():
    temporary = local('workspace/setup-tmp')
    temporary.mkdir(parents=True, exist_ok=True)
    tempfile.tempdir = str(temporary)
    for key in ('TEMP', 'TMP', 'TMPDIR'):
        os.environ[key] = str(temporary)


def check_environment(env):
    keys = ('APPDATA', 'LOCALAPPDATA', 'XDG_CONFIG_HOME', 'XDG_CACHE_HOME',
            'XDG_DATA_HOME', 'TEMP', 'TMP', 'TMPDIR')
    for key in keys:
        if not Path(env[key]).resolve().is_relative_to(ROOT):
            raise ValueError('Refusing external writable directory: ' + key)


def digest(path):
    value = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            value.update(block)
    return value.hexdigest()


def local(relative):
    candidate = ROOT / relative
    for parent in [candidate, *candidate.parents]:
        if parent == ROOT.parent:
            break
        if parent.is_symlink() or (parent.exists() and getattr(parent.lstat(), 'st_file_attributes', 0) & 0x400):
            raise ValueError('Linked writable paths are unsupported: ' + str(parent))
    result = candidate.resolve()
    if not result.is_relative_to(ROOT):
        raise ValueError('Path must remain within this project: ' + str(relative))
    return result


def config(version, system=SYSTEM):
    path = local('profiles/' + system + '/' + version + '.json')
    if not path.is_file():
        raise ValueError('No exact-version configuration: ' + system + '/' + version)
    return json.loads(path.read_text(encoding='utf-8'))


def base(version):
    return local('workspace/' + SYSTEM + '/' + version)


def paths(version, session='manual'):
    if session not in ('manual', 'automated'):
        raise ValueError('Unknown session')
    folder = base(version) / 'sessions' / session
    folder = local(folder)
    profile = local(folder / ('StarUML' if SYSTEM == 'windows' else 'config/StarUML'))
    return folder, profile


def environment(version, session='manual'):
    storage_guard()
    folder, profile = paths(version, session)
    env = os.environ.copy()
    # Inherited application/runtime injection must not select a developer profile.
    for key in ('NODE_OPTIONS', 'NODE_PATH', 'ELECTRON_RUN_AS_NODE', 'ELECTRON_NO_ASAR',
                'STARUML_APP_PATH', 'FONTCONFIG_FILE', 'FONTCONFIG_PATH', 'LD_PRELOAD',
                'LD_LIBRARY_PATH'):
        env.pop(key, None)
    mapping = {'HOME': 'home', 'USERPROFILE': 'home', 'APPDATA': 'roaming',
               'LOCALAPPDATA': 'local', 'XDG_CONFIG_HOME': 'config',
               'XDG_CACHE_HOME': 'cache', 'XDG_DATA_HOME': 'data',
               'TEMP': 'tmp', 'TMP': 'tmp', 'TMPDIR': 'tmp'}
    if SYSTEM == 'windows':
        # Windows known-folder APIs cannot resolve an invented USERPROFILE tree.
        # APPDATA/LOCALAPPDATA and Electron's explicit user-data-dir isolate writes.
        mapping.pop('USERPROFILE')
        mapping.pop('HOME')
    for key, sub in mapping.items():
        directory = local(folder / sub)
        directory.mkdir(parents=True, exist_ok=True)
        env[key] = str(directory)
    env['PYTHONDONTWRITEBYTECODE'] = '1'
    if SYSTEM == 'linux':
        deps = local('dependencies/linux/root')
        env['LD_LIBRARY_PATH'] = str(deps / 'usr/lib/x86_64-linux-gnu')
        fontconfig = folder / 'fonts.conf'
        # Do not include system fonts: this exercises only the declared portable fonts.
        fontconfig.write_text('<?xml version="1.0"?><!DOCTYPE fontconfig SYSTEM "fonts.dtd">'
            '<fontconfig><dir>' + escape(str(deps / 'usr/share/fonts')) + '</dir><cachedir>' +
            escape(str(folder / 'font-cache')) + '</cachedir>'
            '<alias><family>Arial</family><prefer><family>Liberation Sans</family>'
            '<family>WenQuanYi Micro Hei</family></prefer></alias>'
            '<alias><family>sans-serif</family><prefer><family>WenQuanYi Micro Hei</family>'
            '</prefer></alias></fontconfig>', encoding='utf-8')
        env['FONTCONFIG_FILE'] = str(fontconfig)
        if int(version.split('.')[0]) == 8:
            import make_export_font
            make_export_font.configure(fontconfig, local('dependencies/linux'))
    check_environment(env)
    return env


def run(command, env=None, cwd=None, timeout=180):
    options = {'env': env, 'cwd': cwd or ROOT, 'capture_output': True, 'timeout': timeout}
    if os.name == 'nt':
        options['creationflags'] = subprocess.CREATE_NO_WINDOW
    result = subprocess.run([str(x) for x in command], **options)
    if result.returncode:
        raise RuntimeError('Command failed: ' + str(command[0]) + '\n' +
                           (result.stdout + result.stderr).decode('utf-8', errors='replace')[-2500:])
    return result.stdout.decode('utf-8', errors='replace')


def download(url, destination, expected):
    destination.parent.mkdir(parents=True, exist_ok=True)
    if not destination.exists():
        print('Downloading ' + destination.name, flush=True)
        request = urllib.request.Request(quote(url, safe=':/%'), headers={'User-Agent': 'StarUML-local-setup/1'})
        temporary = destination.with_name(destination.name + '.part')
        for attempt in range(3):
            try:
                with urllib.request.urlopen(request, timeout=60) as response, temporary.open('wb') as output:
                    shutil.copyfileobj(response, output)
                break
            except (OSError, urllib.error.URLError):
                if attempt == 2:
                    raise
                print('Download connection interrupted; retrying ' + destination.name, flush=True)
                time.sleep(1 + attempt)
        if digest(temporary) != expected:
            raise ValueError('Download hash differs from the version manifest: ' + destination.name)
        temporary.replace(destination)
    if digest(destination) != expected:
        raise ValueError('Package hash mismatch: ' + str(destination))
    return destination


def linux_dependencies(env):
    lock = json.loads(local('profiles/dependencies.json').read_text())['linux']
    if not shutil.which('apt-get') or not shutil.which('dpkg-deb'):
        raise ValueError('This Linux configuration requires Ubuntu 24.04 x64, apt-get and dpkg-deb.')
    cache = local('dependencies/linux/packages')
    output = local('dependencies/linux/root')
    marker = local('dependencies/linux/manifest.json')
    cache.mkdir(parents=True, exist_ok=True)
    if marker.exists():
        previous = json.loads(marker.read_text())
        if previous['requestedPackages'] == lock['packages'] and all(
                (cache / p['filename']).is_file() and digest(cache / p['filename']) == p['sha256']
                for p in previous['packages']) and output.exists():
            return
        raise ValueError('Linux dependency cache changed; use a new release extraction.')
    print('Preparing project-local Linux libraries and open-source fonts', flush=True)
    run(['apt-get', 'download'] + lock['packages'], env, cache, timeout=300)
    records = []
    for package in sorted(cache.glob('*.deb')):
        run(['dpkg-deb', '-x', package, output], env)
        records.append({'filename': package.name, 'sha256': digest(package)})
    marker.write_text(json.dumps({'requestedPackages': lock['packages'], 'packages': records}, indent=2))


def prepare(version, package=None, seven_zip=None):
    spec = config(version)
    if spec['status'] != 'supported':
        raise ValueError(spec['reason'])
    if platform.machine().lower() not in ('amd64', 'x86_64'):
        raise ValueError('This configuration is for x64 only.')
    folder = base(version)
    receipt = folder / 'prepared.json'
    if receipt.exists():
        raise ValueError('This version is already prepared. Use start/check; repeat acceptance in a new release extraction.')
    if (folder / 'application').exists() or (folder / 'unpacked').exists():
        raise ValueError('Partial setup exists; preserve it for diagnosis and use a new release extraction.')
    archive_spec = spec['package']
    destination = local('downloads/' + version + '/' + archive_spec['filename'])
    source_kind = 'official-download'
    if package:
        package = Path(package).resolve()
        if digest(package) != archive_spec['sha256']:
            raise ValueError('Provided package does not match this exact version/platform.')
        destination.parent.mkdir(parents=True, exist_ok=True)
        if destination.resolve() != package:
            if destination.exists() and digest(destination) != archive_spec['sha256']:
                raise ValueError('Existing download differs; refusing to overwrite it.')
            if not destination.exists():
                shutil.copyfile(package, destination)
        source_kind = 'explicit-original-package-cache'
    else:
        download(archive_spec['url'], destination, archive_spec['sha256'])
    env = environment(version)
    if SYSTEM == 'windows':
        seven = Path(seven_zip).resolve() if seven_zip else local('dependencies/7zip/7z.exe')
        if not seven.is_file():
            raise ValueError('Place 7z.exe and 7z.dll in dependencies/7zip, or provide --seven-zip. See FIRST-USE.md.')
        run([seven, 'x', '-y', '-bb0', '-bd', '-bso0', '-bsp0', '-o' + str(folder / 'unpacked'), destination], env)
        payloads = list((folder / 'unpacked').rglob('app-64.7z'))
        if len(payloads) != 1:
            raise ValueError('Expected exactly one x64 application archive (app-64.7z).')
        appdir = folder / 'application'
        run([seven, 'x', '-y', '-bb0', '-bd', '-bso0', '-bsp0', '-o' + str(appdir), payloads[0]], env)
        binary = appdir / 'StarUML.exe'
    else:
        linux_dependencies(env)
        run(['dpkg-deb', '-x', destination, folder / 'unpacked'], env)
        original = folder / 'unpacked/opt/StarUML'
        appdir = folder / 'application'
        if int(version[0]) == 8:
            import make_export_font
            make_export_font.prepare(local('dependencies/linux'))
            import install_chinese
            changes = install_chinese.resource_copy.plan(original)
            install_chinese.resource_copy.make_copy(original, appdir, changes)
            settings_path = appdir / 'resources/default/preferences/default.json'
            settings = json.loads(settings_path.read_text(encoding='utf-8'))
            settings['schema']['view.font']['default'] = spec['defaultDiagramFont']
            settings['schema']['theme.default']['default'] = spec['defaultTheme']
            settings_path.write_text(json.dumps(settings, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
        else:
            shutil.copytree(original, appdir, symlinks=True)
        binary = appdir / 'staruml'
        missing = run(['ldd', binary], env)
        if 'not found' in missing:
            raise ValueError('Missing base OS dependencies:\n' + missing)
    if not binary.is_file():
        raise ValueError('Application executable was not extracted.')
    major = int(version.split('.')[0])
    _, manual_profile = paths(version)
    payload = binary if major == 8 else appdir / 'resources/app.asar'
    original_payload = original / 'staruml' if major == 8 else payload
    original_hash = digest(original_payload)
    if digest(payload) != original_hash:
        raise ValueError('Application executable/payload differs from the original package.')
    import install_chinese
    install_chinese.install(major, manual_profile / 'extensions/user')
    model = folder / 'sessions/manual/manual-test.mdj'
    shutil.copyfile(ROOT / 'tests/fixture.mdj', model)
    if spec.get('defaultDiagramFont'):
        model.write_text(model.read_text(encoding='utf-8').replace('Arial;13;0', spec['defaultDiagramFont'] + ';13;0'), encoding='utf-8')
    payload = binary if major == 8 else appdir / 'resources/app.asar'
    record = {'schema': 1, 'version': version, 'platform': SYSTEM, 'source': source_kind,
              'packageSha256': digest(destination), 'configurationSha256': digest(ROOT / 'profiles' / SYSTEM / (version + '.json')),
              'binary': binary.relative_to(ROOT).as_posix(), 'payload': payload.relative_to(ROOT).as_posix(),
              'payloadSha256': digest(payload), 'manualProfile': manual_profile.relative_to(ROOT).as_posix(),
              'manualModel': model.relative_to(ROOT).as_posix(), 'manualAcceptance': 'pending-user'}
    record['authorization'] = 'vendor-original; user-provided license or official trial required'
    record['originalPayloadSha256'] = original_hash
    record['originalPayloadUnchanged'] = True
    record['executableSha256'] = digest(binary)
    if major == 8:
        record['exportFont'] = make_export_font.verify(local('dependencies/linux'))
    receipt.write_text(json.dumps(record, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps(record, ensure_ascii=False, indent=2), flush=True)
    return record


def check(version):
    spec = config(version)
    if spec['status'] != 'supported':
        raise ValueError(spec['reason'])
    record = json.loads((base(version) / 'prepared.json').read_text(encoding='utf-8'))
    if record['version'] != version or record['platform'] != SYSTEM:
        raise ValueError('Prepared version/platform mismatch')
    if record.get('originalPayloadSha256') != record['payloadSha256']:
        raise ValueError('Original application payload proof is missing or differs.')
    if digest(local(record['binary'])) != record.get('executableSha256'):
        raise ValueError('Application executable changed after preparation.')
    if digest(local(record['payload'])) != record['payloadSha256']:
        raise ValueError('Application changed after preparation; revalidate in a new extraction.')
    if digest(ROOT / 'profiles' / SYSTEM / (version + '.json')) != record['configurationSha256']:
        raise ValueError('Version configuration changed after preparation.')
    if int(version.split('.')[0]) == 8:
        import make_export_font
        if make_export_font.verify(local('dependencies/linux')) != record['exportFont']:
            raise ValueError('PDF compatibility font changed after preparation.')
    user = local(record['manualProfile']) / 'extensions/user'
    expected = {'staruml-chinese-helper'} | ({'staruml-zh-cn'} if int(version[0]) < 8 else set())
    if {p.name for p in user.iterdir()} != expected:
        raise ValueError('Unexpected/missing manual-profile extensions.')
    import install_chinese
    for name in expected:
        original = install_chinese.HELPER if name == 'staruml-chinese-helper' else install_chinese.SOURCE / name
        if install_chinese.setup_zh.fingerprints(user / name) != install_chinese.setup_zh.fingerprints(original):
            raise ValueError('Localization extension differs: ' + name)
    return record


def start(version):
    record = check(version)
    binary = local(record['binary'])
    command = [str(binary), str(local(record['manualModel']))]
    spec = config(version)
    if int(version[0]) < 8:
        command.append('--user-data-dir=' + str(local(record['manualProfile'])))
    command += spec['launchSwitches']
    env = environment(version)
    options = {'cwd': binary.parent, 'env': env}
    log = (base(version) / 'manual-launch.log').open('ab')
    options.update(stdout=log, stderr=log)
    if os.name == 'nt':
        options['creationflags'] = subprocess.CREATE_NO_WINDOW
    else:
        options['start_new_session'] = True
        options['preexec_fn'] = no_core
    try:
        process = subprocess.Popen(command, **options)
    finally:
        log.close()
    print(json.dumps({'pid': process.pid, 'version': version, 'profile': record['manualProfile'],
                      'manualAcceptance': 'pending-user'}, ensure_ascii=False))


def no_core():
    import resource
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))


def main():
    storage_guard()
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command', choices=['list', 'prepare', 'check', 'start'])
    parser.add_argument('--version')
    parser.add_argument('--package', type=Path, help='Optional original installer, verified against the exact version hash')
    parser.add_argument('--seven-zip', type=Path, help='Windows only: declared 7-Zip prerequisite')
    args = parser.parse_args()
    if args.command == 'list':
        for path in sorted((ROOT / 'profiles' / SYSTEM).glob('*.json')):
            row = json.loads(path.read_text(encoding='utf-8'))
            print(row['version'], row['status'], row.get('reason', ''))
        return
    if not args.version:
        parser.error('--version is required')
    if args.command == 'prepare':
        prepare(args.version, args.package, args.seven_zip)
    elif args.command == 'check':
        print(json.dumps(check(args.version), ensure_ascii=False, indent=2))
    else:
        start(args.version)


if __name__ == '__main__':
    try:
        main()
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as error:
        print('Setup stopped: ' + str(error), file=sys.stderr)
        raise SystemExit(1)
