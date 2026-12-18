"""Check publication boundaries, exact profiles, refusal paths and independent rebuild."""
import ast
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import zipfile

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tools'))
import build_release as build


def main():
    index = json.loads((ROOT / 'dist/release-index.json').read_text(encoding='utf-8'))
    assert not any(asset.get('platform') == 'macos' for asset in index['assets'])
    assert not list((ROOT / 'profiles/macos').glob('*.json'))
    work = ROOT / 'tests/package-checks'
    work.mkdir(parents=True, exist_ok=True)
    rows = []
    for asset in index['assets']:
        path = ROOT / 'dist' / asset['filename']
        assert build.sha(path.read_bytes()) == asset['sha256']
        with zipfile.ZipFile(path) as z:
            names = z.namelist()
            manifest = json.loads(z.read('SHA256SUMS.json'))
            assert len(names) == len(set(names)) and set(names) == set(manifest) | {'SHA256SUMS.json'}
            files = {n: z.read(n) for n in manifest}
            assert all(build.sha(files[n]) == h for n, h in manifest.items())
            build.audit(files)
            for name, data in files.items():
                if name.endswith('.py'):
                    ast.parse(data, filename=name)
            if asset['kind'] not in ('source', 'localization-adapter'):
                profile_name = 'profiles/' + asset['platform'] + '/' + asset['version'] + '.json'
                spec = json.loads(files[profile_name])
                assert spec['architecture'] == asset['architecture']
                assert '-' + spec['architecture'] + '-' in asset['filename']
            if asset['kind'] == 'reference':
                assert not any(n.startswith(('tools/', 'tests/', 'localization/')) for n in names)
                assert not any(n in names for n in ('bundle.json', 'install.cmd', 'install.sh'))
                rows.append({'filename': path.name, 'kind': 'reference', 'passed': True})
                continue
            with tempfile.TemporaryDirectory(prefix='fresh package ', dir=work) as temp:
                folder = Path(temp)
                for name in names:
                    assert (folder / name).resolve().is_relative_to(folder)
                z.extractall(folder)
                env = dict(os.environ, TEMP=temp, TMP=temp, TMPDIR=temp, PYTHONDONTWRITEBYTECODE='1', PYTHONUTF8='1')
                def run(*args):
                    p = subprocess.run([sys.executable, '-B', *args], cwd=folder, env=env,
                        capture_output=True, timeout=120)
                    return p.returncode, (p.stdout + p.stderr).decode('utf-8', errors='replace')
                if asset['kind'] == 'source':
                    code, detail = run('tools/build_release.py')
                    assert code == 0, detail
                    for other in index['assets']:
                        assert build.sha((folder / 'dist' / other['filename']).read_bytes()) == other['sha256']
                    rows.append({'filename': path.name, 'kind': 'source', 'passed': True, 'independentRebuildIdentical': True})
                    continue
                if asset['kind'] == 'localization-adapter':
                    assert json.loads(files['bundle.json'])['updatesStarUML'] is False
                    assert 'tools/localization_update.py' in names
                    assert '匹配新版汉化.cmd' in names
                    assert 'match-updated-localization.sh' in names
                    assert not any(n.startswith(('profiles/', 'workspace/', 'dist/')) for n in names)
                    code, detail = run('-m', 'unittest', 'discover', '-s', 'tests',
                                       '-p', 'test_localization_update.py', '-v')
                    assert code == 0, detail
                    smoke = folder / 'workspace/package-smoke/source'
                    menu = smoke / 'resources/default/menus/win32.json'
                    toolbox = smoke / 'extensions/essential/uml/toolbox/uml.json'
                    menu.parent.mkdir(parents=True)
                    toolbox.parent.mkdir(parents=True)
                    (smoke / 'staruml').write_bytes(b'package smoke executable fixture')
                    menu.write_text(json.dumps({'menu': [
                        {'label': 'File', 'command': 'project:export-staruml-v7'},
                        {'label': 'Package Update New Label', 'command': 'fixture:unchanged'}
                    ]}), encoding='utf-8')
                    toolbox.write_text(json.dumps([
                        {'label': 'Class', 'items': [{'label': 'Class', 'type': 'UMLClass'}]}
                    ]), encoding='utf-8')
                    source_binary = build.sha((smoke / 'staruml').read_bytes())
                    code, detail = run('tools/localization_update.py', 'build', str(smoke))
                    assert code == 0, detail
                    result = json.loads(detail)
                    candidate = Path(result['directory'])
                    translated = json.loads((candidate / menu.relative_to(smoke)).read_text(encoding='utf-8'))
                    assert translated['menu'][0]['label'] == '文件'
                    assert translated['menu'][0]['command'] == 'project:export-staruml-v7'
                    assert translated['menu'][1]['label'] == 'Package Update New Label'
                    assert translated['menu'][1]['command'] == 'fixture:unchanged'
                    assert build.sha((candidate / 'staruml').read_bytes()) == source_binary
                    assert build.sha((smoke / 'staruml').read_bytes()) == source_binary
                    pending = json.loads((folder / 'workspace/localization-updates/pending-translations.json').read_text(encoding='utf-8'))
                    assert any(item['source'] == 'Package Update New Label' for item in pending['entries'])
                    code, detail = run('tools/localization_update.py', 'build', str(smoke))
                    assert code == 0 and json.loads(detail)['status'] == 'unchanged', detail
                    rows.append({'filename': path.name, 'kind': 'localization-adapter',
                                 'passed': True, 'updatesStarUML': False,
                                 'freshPackageSmoke': 'passed',
                                 'manualAcceptance': 'required-per-fingerprint'})
                    continue
                profiles = [n for n in names if n.startswith('profiles/') and n != 'profiles/dependencies.json']
                assert profiles == ['profiles/' + asset['platform'] + '/' + asset['version'] + '.json']
                code, detail = run('tools/bundle_entry.py', 'verify')
                assert code == 0, detail
                assert json.loads(detail)['authorization'] == 'vendor-original'
                current = {'win32': 'windows', 'linux': 'linux', 'darwin': 'macos'}.get(sys.platform)
                if current == asset['platform']:
                    code, detail = run('tools/bundle_entry.py', 'diagnose')
                    assert code == 0 and json.loads(detail)['startupReusesProfile'], detail
                    assert not (folder / 'workspace').exists()
                if current != asset['platform']:
                    code, detail = run('tools/bundle_entry.py', 'prepare')
                    assert code != 0 and 'requires ' + asset['platform'] in detail, detail
                    assert not (folder / 'workspace').exists()
                code, detail = run('tools/bundle_entry.py', 'start', '--package', 'unused')
                assert code != 0 and 'only to prepare' in detail, detail
                fixture = folder / 'tests/fixture.mdj'
                fixture.write_bytes(fixture.read_bytes() + b' ')
                code, detail = run('tools/bundle_entry.py', 'prepare')
                assert code != 0 and 'content changed' in detail, detail
                assert not (folder / 'workspace').exists()
                fixture.write_bytes(files['tests/fixture.mdj'])
                code, detail = run('-c', "import sys; from pathlib import Path; sys.path.insert(0,'tools'); import bundle_entry as b; b.ROOT=Path('C:/bundle') if sys.platform=='win32' else Path('/mnt/c/bundle'); b.verify()")
                assert code != 0 and 'outside C:' in detail, detail
                code, detail = run('-c', "import sys; sys.path.insert(0,'tools'); import user_setup as s; s.local('../escape')")
                assert code != 0 and 'within this project' in detail, detail
                rows.append({'filename': path.name, 'kind': 'setup', 'passed': True,
                    'checks': ['hashes', 'single-exact-profile', 'syntax', 'documentation-links',
                               'corruption-refused', 'C-drive-refused', 'external-write-path-refused', 'vendor-original-authorization']})
    report = {'platform': sys.platform, 'passed': True, 'assets': rows,
              'scope': 'Packaging and refusal tests; no application GUI or manual acceptance'}
    (ROOT / 'dist/PACKAGE-VALIDATION.json').write_bytes(build.encoded(report))
    print(json.dumps({'passed': True, 'assets': len(rows), 'sourceRebuild': 'identical', 'platform': sys.platform}))


if __name__ == '__main__':
    main()
