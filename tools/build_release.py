"""Build independent setup/reference ZIPs and a reproducible source archive."""
import hashlib
import json
from pathlib import Path
import re
import sys
import zipfile

if sys.version_info < (3, 10):
    raise SystemExit('Python 3.10+ is required. On Windows use py -3 -B tools/build_release.py')

ROOT = Path(__file__).resolve().parent.parent
DOCS = ['README.md', 'LICENSE', 'NOTICE.md', 'DISCLAIMER.md', 'THIRD-PARTY-NOTICES.md',
        'CONTRIBUTING.md', 'SECURITY.md', 'CHANGELOG.md']
RUNTIME = ['tools/user_setup.py', 'tools/bundle_entry.py', 'tools/install_chinese.py',
           'tools/make_export_font.py', 'tests/fixture.mdj', 'tests/first_use_runtime.py',
           'tests/combined_model_workflow.js', 'tests/expanded_model_workflow.js',
           'tests/expanded_classic_extension.js']
UPDATE_RUNTIME = ['tools/localization_update.py', '匹配新版汉化.cmd',
                  'match-updated-localization.sh']
UPDATE_CATALOGS = [
    'localization/catalogs/supplement-zh-CN.json',
    'localization/original-interface/StarUML-ZH-CN/staruml-zh-cn/zh-CN.json']
SOURCE = ['.gitignore', '.gitattributes', 'tools/build_release.py', 'tests/test_release.py',
          'tests/test_localization_update.py']
FORBIDDEN = {'.exe', '.dll', '.asar', '.deb', '.dmg', '.ttf', '.ttc', '.so', '.key', '.pyc', '.log'}
REMOVED_MACOS_ASSET = re.compile(
    r'^staruml-\d+\.\d+\.\d+-macos-(?:x64|arm64)-reference\.zip$')


def sha(data):
    return hashlib.sha256(data).hexdigest()


def encoded(data):
    return (json.dumps(data, ensure_ascii=False, indent=2) + '\n').encode('utf-8')


def read(name):
    path = ROOT / name
    for p in [path, *path.parents]:
        if p == ROOT.parent:
            break
        if p.is_symlink() or (p.exists() and getattr(p.lstat(), 'st_file_attributes', 0) & 0x400):
            raise ValueError('Linked publication path: ' + name)
    if not path.resolve().is_relative_to(ROOT):
        raise ValueError('External publication path')
    return path.read_bytes()


def tree(folder):
    return {p.relative_to(ROOT).as_posix(): read(p.relative_to(ROOT).as_posix())
            for p in sorted((ROOT / folder).rglob('*'))
            if p.is_file() and '__pycache__' not in p.parts}


def audit(files):
    for name, data in files.items():
        parts = Path(name).parts
        if Path(name).is_absolute() or '..' in parts or '\\' in name:
            raise ValueError('Unsafe archive path: ' + name)
        if Path(name).suffix.lower() in FORBIDDEN or set(parts) & {
                'workspace', 'downloads', 'dependencies', '.git', '__pycache__'}:
            raise ValueError('Private or binary file in publication: ' + name)
        text = data.decode('utf-8')
        if re.search(r'(?i)[a-z]:[\\/](?:Users|codexProject|CodexChat|StarUML)[\\/]', text):
            raise ValueError('Developer path in publication: ' + name)
        if name.endswith(('.py', '.js')) and name != 'tools/build_release.py':
            if any(marker in text for marker in ('staruml-local.cjs', 'activationCode(', 'fix_v4_pdf.cjs')):
                raise ValueError('Non-public dependency: ' + name)
        if name.endswith('.md'):
            for link in re.findall(r'\]\(([^\s)]+)\)', text):
                if '://' in link or link.startswith('#'):
                    continue
                path = (ROOT / Path(name).parent / link.split('#', 1)[0]).resolve()
                if not path.is_relative_to(ROOT) or path.relative_to(ROOT).as_posix() not in files:
                    raise ValueError('Broken documentation link: ' + name + ' -> ' + link)


def archive(path, files):
    audit(files)
    all_files = dict(files)
    all_files['SHA256SUMS.json'] = encoded({n: sha(d) for n, d in sorted(files.items())})
    with zipfile.ZipFile(path, 'w', compression=zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for name, data in sorted(all_files.items()):
            info = zipfile.ZipInfo(name, (2026, 12, 18, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.create_system = 3
            info.external_attr = (0o100755 if name.endswith('.sh') else 0o100644) << 16
            z.writestr(info, data)
    with zipfile.ZipFile(path) as z:
        if z.testzip() or any(z.read(n) != d for n, d in all_files.items()):
            raise ValueError('Archive verification failed')
    return {'filename': path.name, 'sha256': sha(path.read_bytes()),
            'bytes': path.stat().st_size, 'files': len(all_files)}


def entry(system, action):
    if system == 'windows':
        return ('@echo off\r\nsetlocal\r\ncd /d "%~dp0"\r\n'
                'set "STARUML_PYTHON=python"\r\n'
                'py -3 -B -c "import sys; sys.exit(0 if sys.version_info >= (3,10) else 1)" >nul 2>nul\r\n'
                'if not errorlevel 1 set "STARUML_PYTHON=py -3"\r\n'
                '%STARUML_PYTHON% -B tools\\bundle_entry.py ' + action + ' %*\r\n'
                'if errorlevel 1 goto failed\r\n' + ('pause\r\n' if action in ('prepare', 'diagnose') else '') +
                'exit /b 0\r\n:failed\r\necho See INSTALL.md and the error above.\r\npause\r\nexit /b 1\r\n').encode('ascii')
    return ('#!/usr/bin/env bash\nset -euo pipefail\ncd -- "$(dirname -- "${BASH_SOURCE[0]}")"\n'
            'exec python3 -B tools/bundle_entry.py ' + action + ' "$@"\n').encode('ascii')


def guide(spec):
    pkg = spec['package']
    text = '# ' + spec['version'] + ' / ' + spec['platform'] + ' / ' + spec['architecture'] + '\n\n'
    text += '先读 [免责声明](DISCLAIMER.md)。本包不提供 StarUML 许可证，保留原厂授权流程。\n\n'
    text += '原厂文件：`' + pkg['filename'] + '`；[原厂下载](' + pkg['url'].replace(' ', '%20') + ')。\n\n'
    text += 'SHA-256：`' + pkg['sha256'] + '`；字节数：' + str(pkg['size']) + '。\n\n'
    if spec['status'] != 'supported':
        return (text + '**仅参考资料，不提供安装与启动入口。**\n\n' + spec['reason'] + '\n').encode('utf-8')
    doc = 'INSTALL-WINDOWS.md' if spec['platform'] == 'windows' else 'INSTALL-LINUX.md'
    text += '[完整安装教程](docs/' + doc + ') · [校验](docs/DOWNLOAD.md) · [验收](docs/VALIDATION.md)。\n\n'
    text += '本 ZIP 独立包含工具，无需叠加其他 ZIP。解压到非 C 盘新目录；不继承旧配置或授权。\n\n'
    text += '## 基础依赖\n\n' + '\n'.join('- ' + line for line in spec['requirements']) + '\n\n'
    text += ('准备 Python 和 7-Zip 后运行 `install.cmd`，成功后运行 `start.cmd`。\n\n'
             if spec['platform'] == 'windows' else '执行 `bash install.sh`，成功后执行 `bash start.sh`。\n\n')
    text += '人工模型与配置：`workspace/' + spec['platform'] + '/' + spec['version'] + '/sessions/manual/`。\n\n'
    text += '汉化范围：' + spec['localization'] + '。人工验收：**待用户验收**。查看模式不能记为建模通过。\n'
    return text.encode('utf-8')


def main():
    if ROOT.drive.lower() == 'c:' or str(ROOT).lower().startswith('/mnt/c/'):
        raise ValueError('Keep source and build output outside C:')
    output = ROOT / 'dist'
    for p in (output, ROOT):
        if p.is_symlink() or (p.exists() and getattr(p.lstat(), 'st_file_attributes', 0) & 0x400):
            raise ValueError('Linked output directory')
    output.mkdir(exist_ok=True)
    # macOS profiles are no longer published because no matching test host is
    # available. Remove only the exact old filenames produced by this builder.
    for path in output.iterdir():
        if path.is_file() and REMOVED_MACOS_ASSET.fullmatch(path.name):
            if path.is_symlink() or getattr(path.lstat(), 'st_file_attributes', 0) & 0x400:
                raise ValueError('Linked obsolete asset: ' + path.name)
            path.unlink()
    docs = {n: read(n) for n in DOCS}
    docs.update(tree('docs'))
    runtime = {n: read(n) for n in RUNTIME}
    runtime.update(tree('localization'))
    specs = [json.loads(p.read_text(encoding='utf-8')) for p in sorted((ROOT / 'profiles').glob('*/*.json'))]
    assets = []
    for spec in specs:
        supported = spec['status'] == 'supported'
        kind = 'setup' if supported else 'reference'
        files = dict(docs)
        name = 'profiles/' + spec['platform'] + '/' + spec['version'] + '.json'
        files[name] = read(name)
        files['INSTALL.md'] = guide(spec)
        if supported:
            files.update(runtime)
            files['profiles/dependencies.json'] = read('profiles/dependencies.json') if spec['platform'] == 'linux' else encoded({})
            files['bundle.json'] = encoded({'schema': 1, 'version': spec['version'], 'platform': spec['platform'],
                'architecture': spec['architecture'], 'kind': kind, 'authorization': 'vendor-original', 'manualAcceptance': 'pending-user'})
            files['FIRST-USE.md'] = b'# First use\n\nRead [INSTALL.md](INSTALL.md).\n'
            for label, action in [('install', 'prepare'), ('start', 'start'), ('diagnose', 'diagnose')]:
                files[label + ('.cmd' if spec['platform'] == 'windows' else '.sh')] = entry(spec['platform'], action)
        filename = 'staruml-' + spec['version'] + '-' + spec['platform'] + '-' + spec['architecture'] + '-' + kind + '.zip'
        assets.append(dict(archive(output / filename, files), platform=spec['platform'], version=spec['version'],
                           architecture=spec['architecture'], kind=kind, status=spec['status'], reason=spec['reason']))
    update_files = dict(docs)
    update_files.update({name: read(name) for name in UPDATE_RUNTIME + UPDATE_CATALOGS})
    update_files['tests/test_localization_update.py'] = read('tests/test_localization_update.py')
    update_files['bundle.json'] = encoded({
        'schema': 1, 'kind': 'localization-adapter', 'platforms': ['windows', 'linux'],
        'resourceFamily': 'v8-json', 'updatesStarUML': False,
        'manualAcceptance': 'required-per-fingerprint'})
    assets.append(dict(archive(output / 'staruml-v8-localization-adapter.zip', update_files),
                       kind='localization-adapter', platform='windows-linux', version='v8-json',
                       architecture='any', status='supported',
                       reason='User-selected V8 resource matching; does not update StarUML'))
    source = dict(docs, **runtime)
    source.update({n: read(n) for n in SOURCE})
    source.update({n: read(n) for n in UPDATE_RUNTIME})
    source.update(tree('profiles'))
    source.update(tree('.github'))
    assets.append(dict(archive(output / 'staruml-repository-source.zip', source), kind='source'))
    (output / 'release-index.json').write_bytes(encoded({'schema': 1, 'version': '0.2.0-rc.3',
        'authorization': 'vendor-original', 'manualAcceptance': 'pending-user', 'assets': assets}))
    (output / 'SHA256SUMS.txt').write_text(''.join(a['sha256'] + '  ' + a['filename'] + '\n' for a in assets), encoding='utf-8')
    print(json.dumps({'assets': len(assets), 'sourceFiles': len(source), 'bytes': sum(a['bytes'] for a in assets)}))


if __name__ == '__main__':
    main()
