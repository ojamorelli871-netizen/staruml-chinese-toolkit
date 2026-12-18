"""Verify and run one exact-version setup bundle without selecting another profile."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
import sys

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parent.parent


def inside(name):
    relative = Path(name)
    if relative.is_absolute() or '..' in relative.parts:
        raise ValueError('Unsafe bundle path')
    path = ROOT / relative
    for ancestor in [path, *path.parents]:
        if ancestor == ROOT.parent:
            break
        if ancestor.is_symlink() or (ancestor.exists() and getattr(ancestor.stat(), 'st_file_attributes', 0) & 0x400):
            raise ValueError('Linked bundle paths are not supported')
    resolved = path.resolve()
    if not resolved.is_relative_to(ROOT):
        raise ValueError('Bundle path leaves the project')
    return resolved


def verify():
    if ROOT.drive.lower() == 'c:' or str(ROOT).lower().startswith('/mnt/c/'):
        raise ValueError('Extract this bundle outside C:')
    manifest = json.loads(inside('SHA256SUMS.json').read_text(encoding='utf-8'))
    for name, expected in manifest.items():
        file = inside(name)
        if not file.is_file() or hashlib.sha256(file.read_bytes()).hexdigest() != expected:
            raise ValueError('Bundle content changed or is missing: ' + name)
    if 'bundle.json' not in manifest or 'tools/bundle_entry.py' not in manifest:
        raise ValueError('Incomplete bundle manifest')
    bundle = json.loads(inside('bundle.json').read_text(encoding='utf-8'))
    profile = inside('profiles/' + bundle['platform'] + '/' + bundle['version'] + '.json')
    spec = json.loads(profile.read_text(encoding='utf-8'))
    if (spec['version'], spec['platform'], spec['architecture'], spec['status']) != (
            bundle['version'], bundle['platform'], bundle['architecture'], 'supported'):
        raise ValueError('Bundle/profile identity mismatch')
    return bundle, len(manifest)


def main():
    if sys.version_info < (3, 10):
        raise ValueError('Python 3.10+ required. On Windows try py -3.')
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command', choices=['info', 'verify', 'diagnose', 'prepare', 'check', 'start'])
    parser.add_argument('--package', type=Path)
    parser.add_argument('--seven-zip', type=Path)
    args = parser.parse_args()
    if args.command != 'prepare' and any((args.package, args.seven_zip)):
        parser.error('Installer/cache arguments apply only to prepare')
    bundle, files = verify()
    if args.command in ('info', 'verify'):
        print(json.dumps(dict(bundle, filesVerified=files), ensure_ascii=False, indent=2))
        return
    system = {'win32':'windows', 'linux':'linux', 'darwin':'macos'}.get(sys.platform)
    if system != bundle['platform'] or platform.machine().lower() not in ('amd64','x86_64'):
        raise ValueError('This bundle requires ' + bundle['platform'] + ' x64; download the matching bundle')
    sys.path.insert(0, str(ROOT/'tools'))
    import user_setup as setup
    if setup.ROOT != ROOT:
        raise ValueError('Setup module loaded from a different project')
    version = bundle['version']
    if args.command == 'diagnose':
        folder, profile = setup.paths(version)
        receipt = setup.base(version) / 'prepared.json'
        ready = False
        if receipt.is_file():
            setup.check(version)
            ready = True
        print(json.dumps({'version': version, 'platform': system, 'prepared': ready,
            'profile': profile.relative_to(ROOT).as_posix(), 'profileExists': profile.is_dir(),
            'startupReusesProfile': True, 'licenseStatus': 'Check in the vendor license dialog; no license data read',
            'manualAcceptance': 'pending-user'}, ensure_ascii=False, indent=2))
        return
    setup.storage_guard()
    if args.command == 'prepare':
        setup.prepare(version, args.package, args.seven_zip)
    elif args.command == 'check':
        print(json.dumps(setup.check(version), ensure_ascii=False, indent=2))
    else:
        setup.start(version)


if __name__ == '__main__':
    try:
        main()
    except Exception as error:
        print('Stopped: ' + str(error), file=sys.stderr)
        raise SystemExit(1)
