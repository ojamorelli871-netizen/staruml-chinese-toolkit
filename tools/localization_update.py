"""Match reviewed Chinese UI terms to a user-selected StarUML V8 installation.

The tool is deliberately local-only: it never downloads or updates StarUML, edits
the selected installation, patches an executable, or installs a background task.
All generated files stay below this toolkit's workspace directory.
"""
import argparse
import copy
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import time
import uuid

ROOT = Path(os.path.abspath(str(Path(__file__).parent.parent)))
WORKSPACE = ROOT / 'workspace/localization-updates'
BASE = ROOT / 'localization/original-interface/StarUML-ZH-CN/staruml-zh-cn/zh-CN.json'
EXTRA = ROOT / 'localization/catalogs/supplement-zh-CN.json'
KINDS = ('menus', 'toolbox', 'preferences', 'quickedits')
ADAPTER = 'v8-json-v1'
MAX_JSON = 16 * 1024 * 1024
MAX_CATALOG_BYTES = 1024 * 1024
MAX_CATALOG_TERMS = 10000


def read_json(path):
    def unique(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError('Duplicate JSON key: ' + key)
            result[key] = value
        return result
    if path.stat().st_size > MAX_JSON:
        raise ValueError('JSON file too large: ' + str(path))
    return json.loads(path.read_text(encoding='utf-8-sig'), object_pairs_hook=unique)


def digest(path):
    h = hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def canonical(value):
    return hashlib.sha256(json.dumps(value, ensure_ascii=False, sort_keys=True,
                                     separators=(',', ':')).encode('utf-8')).hexdigest()


def ordinary(path):
    if path.is_symlink() or getattr(path.lstat(), 'st_file_attributes', 0) & 0x400:
        raise ValueError('Links are not supported: ' + str(path))


def checked_path(path):
    path = Path(os.path.abspath(str(Path(path).expanduser())))
    for parent in reversed((path,) + tuple(path.parents)):
        if parent.exists() or parent.is_symlink():
            ordinary(parent)
    return path


def on_c_drive(path):
    text = str(path).replace('\\', '/').lower()
    return path.drive.lower() == 'c:' or re.match(r'^c:/', text) is not None or \
        text == '/mnt/c' or text.startswith('/mnt/c/')


def project_root():
    root = checked_path(ROOT)
    if on_c_drive(root):
        raise ValueError('Keep this toolkit outside C: before running the update matcher')
    return root


def project_output(path):
    root = project_root()
    output = checked_path(path)
    allowed = checked_path(root / 'workspace')
    try:
        output.relative_to(allowed)
    except ValueError as error:
        raise ValueError('Generated output must stay within this project workspace') from error
    if output == allowed:
        raise ValueError('Choose a dedicated directory below the project workspace')
    return output


def tree_state(source):
    """Metadata is used for change detection, never as a copy-integrity check."""
    state = []
    for folder, dirs, files in os.walk(str(source), followlinks=False):
        for name in sorted(dirs + files):
            path = Path(folder) / name
            ordinary(path)
            stat = path.stat()
            if path.is_file():
                state.append((path.relative_to(source).as_posix(), stat.st_size,
                              stat.st_mtime_ns, stat.st_ctime_ns))
    return sorted(state)


def resource_paths(source):
    roots = [source / 'resources/default']
    for category in ('essential', 'default', 'lang'):
        parent = source / 'extensions' / category
        if parent.is_dir():
            roots.extend(sorted(p for p in parent.iterdir() if p.is_dir()))
    result = []
    for root in roots:
        for kind in KINDS:
            directory = root / kind
            if directory.is_dir():
                result.extend(sorted(directory.rglob('*.json')))
    return sorted(set(result))


def display_fields(data, kind):
    """Yield only known display slots; opaque command/model data is untouched."""
    def obj(value):
        if not isinstance(value, dict):
            raise ValueError('Expected an object in ' + kind)
        return value

    def array(value):
        if not isinstance(value, list):
            raise ValueError('Expected an array in ' + kind)
        return value

    def field(value, key, path):
        obj(value)
        if key in value:
            if not isinstance(value[key], str):
                raise ValueError('Expected display text at ' + str(path + [key]))
            yield value, key, path + [key]

    def entries(items, path):
        for index, item in enumerate(array(items)):
            obj(item)
            here = path + [index]
            yield from field(item, 'label', here)
            if 'submenu' in item:
                yield from entries(item['submenu'], here + ['submenu'])

    def options(items, path):
        for index, item in enumerate(array(items)):
            if isinstance(item, dict) and 'value' in item:
                yield from field(item, 'text', path + [index])

    def component(item, path):
        yield from field(item, 'hint', path)
        if 'items' in item:
            yield from options(item['items'], path + ['items'])

    if kind == 'menus':
        obj(data)
        if not {'menu', 'context-menu'} & set(data):
            raise ValueError('Unrecognized menu structure')
        if 'menu' in data:
            yield from entries(data['menu'], ['menu'])
        for name, items in obj(data.get('context-menu', {})).items():
            yield from entries(items, ['context-menu', name])
    elif kind == 'toolbox':
        for index, group in enumerate(array(data)):
            yield from field(group, 'label', [index])
            for child, item in enumerate(array(group['items'])):
                yield from field(item, 'label', [index, 'items', child])
    elif kind == 'preferences':
        yield from field(data, 'name', [])
        for name, item in obj(data['schema']).items():
            path = ['schema', name]
            yield from field(item, 'text', path)
            yield from field(item, 'description', path)
            if 'default-button' in item:
                yield from field(item['default-button'], 'text', path + ['default-button'])
            if item.get('type') != 'font' and 'options' in item:
                yield from options(item['options'], path + ['options'])
    elif kind == 'quickedits':
        obj(data)
        if not {'components', 'quickedits'} & set(data):
            raise ValueError('Unrecognized quick-edit structure')
        for index, item in enumerate(array(data.get('components', []))):
            yield from component(item, ['components', index])
        for index, group in enumerate(array(data.get('quickedits', []))):
            for child, item in enumerate(array(obj(group).get('components', []))):
                yield from component(item, ['quickedits', index, 'components', child])
    else:
        raise ValueError('Unsupported resource type: ' + kind)


def tokens(text):
    return sorted(re.findall(r'\$?\{[A-Za-z_0-9][A-Za-z_0-9.]*\}|%(?:\d+\$)?[sdif]', text))


def catalogs(paths):
    words, hashes, overrides = {}, [], []
    total_bytes = 0
    for path in paths:
        path = checked_path(path)
        total_bytes += path.stat().st_size
        if total_bytes > MAX_CATALOG_BYTES:
            raise ValueError('Catalogs exceed the combined 1 MiB limit; use only StarUML UI terms')
        data = read_json(path)
        if not isinstance(data, dict) or not isinstance(data.get('ui'), dict):
            raise ValueError('Catalog requires a ui object: ' + str(path))
        hashes.append({'file': path.name, 'sha256': digest(path)})
        for english, chinese in data['ui'].items():
            if not isinstance(english, str) or not isinstance(chinese, str) or not english or not chinese:
                raise ValueError('Catalog entries must be nonempty strings')
            if tokens(english) != tokens(chinese):
                raise ValueError('Translation changed placeholders: ' + english)
            if english in words and words[english] != chinese:
                overrides.append(english)
            words[english] = chinese
        if len(words) > MAX_CATALOG_TERMS:
            raise ValueError('Too many catalog terms; keep only terms used by StarUML')
    return words, hashes, sorted(set(overrides))


def scan(source, catalog_paths):
    source = checked_path(source)
    if not source.is_dir() or any(part.lower().endswith('.app') for part in source.parts):
        raise ValueError('Use a Windows/Linux V8 installation directory')
    before = tree_state(source)
    if any(name.endswith('.zh-update-manifest.json') for name, *_ in before):
        raise ValueError('Use the original application, not a translated output')
    if any(name.endswith(('.local-mode.json', '.local-mode.original')) for name, *_ in before):
        raise ValueError('Use an original installation without modification backups')
    binaries = [p for p in source.iterdir()
                if p.is_file() and p.name.lower() in ('staruml.exe', 'staruml')]
    marker = source / 'resources/default/menus/win32.json'
    if (not binaries or not marker.is_file() or
            'project:export-staruml-v7' not in marker.read_text(encoding='utf-8-sig')):
        raise ValueError('V8 resource layout not recognized; adapter update required')
    if not (source / 'extensions/essential/uml/toolbox/uml.json').is_file():
        raise ValueError('UML toolbox is missing; adapter update required')
    words, hashes, overrides = catalogs(catalog_paths)
    resources, pending, labels, changes = {}, {}, {}, {}
    counts = {'files': 0, 'displayOccurrences': 0, 'translatedOccurrences': 0,
              'keptOccurrences': 0, 'unmatchedOccurrences': 0}
    for path in resource_paths(source):
        rel = path.relative_to(source).as_posix()
        resources[rel] = digest(path)
        data = read_json(path)
        patched = copy.deepcopy(data)
        changes_here = 0
        try:
            kind = next(parent.name for parent in path.parents if parent.name in KINDS)
            for parent, key, location in display_fields(patched, kind):
                old = parent[key]
                pointer = '/' + '/'.join(str(value).replace('~', '~0').replace('/', '~1')
                                         for value in location)
                labels[rel + '#' + pointer] = old
                counts['displayOccurrences'] += 1
                if old in words:
                    parent[key] = words[old]
                    if old != words[old]:
                        changes_here += 1
                        counts['translatedOccurrences'] += 1
                    else:
                        counts['keptOccurrences'] += 1
                elif re.search('[A-Za-z]', old):
                    counts['unmatchedOccurrences'] += 1
                    pending.setdefault(old, []).append({'file': rel, 'pointer': pointer})
                else:
                    counts['keptOccurrences'] += 1
        except (ValueError, KeyError, TypeError) as error:
            raise ValueError('Resource adapter mismatch in ' + rel + ': ' + str(error)) from error
        counts['files'] += 1
        if changes_here:
            changes[rel] = patched
    binary_hashes = {path.name: digest(path) for path in binaries}
    if tree_state(source) != before:
        raise ValueError('Application is changing; retry after its update completes')
    used_words = {text: words[text] for text in set(labels.values()) if text in words}
    identity = {'adapter': ADAPTER, 'resources': resources, 'translations': used_words,
                'binaries': binary_hashes, 'tree': before}
    report = {'schema': 1, 'adapter': ADAPTER, 'selectedSource': str(source),
              'fingerprint': canonical(identity), 'resources': resources,
              'binaries': binary_hashes, 'catalogs': hashes, 'overriddenTerms': overrides,
              'catalogTermsLoaded': len(words), 'catalogTermsUsed': len(used_words),
              'usedTranslations': used_words, 'counts': counts,
              'changedFiles': len(changes), 'labels': labels,
              'unmatched': [{'source': word, 'locations': pending[word]}
                            for word in sorted(pending)],
              'validation': 'resource-structure-only; runtime and user verification still required'}
    return report, changes, before


def write_json(path, value):
    path = checked_path(path)
    # Every caller writes a generated file. Keep it below the project workspace.
    project_output(path.parent if path.parent != ROOT / 'workspace' else path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_name(path.name + '.' + uuid.uuid4().hex + '.tmp')
    with temp.open('x', encoding='utf-8', newline='\n') as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2)
        stream.write('\n')
    os.replace(str(temp), str(path))


def delta(previous, report):
    old = previous.get('labels', {}) if previous else {}
    new = report['labels']
    return {'added': [{'location': key, 'source': new[key]} for key in sorted(new.keys() - old.keys())],
            'removed': [{'location': key, 'source': old[key]} for key in sorted(old.keys() - new.keys())],
            'changed': [{'location': key, 'before': old[key], 'after': new[key]}
                        for key in sorted(new.keys() & old.keys()) if new[key] != old[key]]}


def check_separate(source, output):
    if source == output or source in output.parents or output in source.parents:
        raise ValueError('Output must be outside the source installation')


def verified_current(output, fingerprint):
    pointer = output / 'current.json'
    if not pointer.exists():
        return None
    info = read_json(pointer)
    if info.get('fingerprint') != fingerprint:
        return None
    name = info.get('directory', '')
    if not name or Path(name).name != name or name in ('.', '..'):
        raise ValueError('Invalid output directory in current.json')
    dest = checked_path(output / name)
    manifest = read_json(dest / '.zh-update-manifest.json')
    if manifest.get('fingerprint') != fingerprint:
        raise ValueError('Output manifest mismatch')
    expected = manifest['files']
    for rel in expected:
        path = Path(rel)
        if path.is_absolute() or '..' in path.parts or '\\' in rel or ':' in rel:
            raise ValueError('Invalid path in output manifest')
    actual = {name for name, *_ in tree_state(dest)} - {'.zh-update-manifest.json'}
    if actual != set(expected):
        raise ValueError('Current output was modified; use a new output root')
    for rel, expected_hash in expected.items():
        if digest(dest / rel) != expected_hash:
            raise ValueError('Current output was modified: ' + rel)
    return dest


def rebuild(source, output, report, changes, before):
    source, output = checked_path(source), project_output(output)
    check_separate(source, output)
    output.mkdir(parents=True, exist_ok=True)
    lock = output / '.update.lock'
    with lock.open('x', encoding='ascii') as stream:
        stream.write(str(os.getpid()))
    try:
        current = verified_current(output, report['fingerprint'])
        if current:
            return current, False
        if tree_state(source) != before:
            raise ValueError('Source changed since scan; retry')
        name = 'zh-' + report['fingerprint'][:12] + '-' + uuid.uuid4().hex[:8]
        staging = output / ('.building-' + name)
        dest = output / name
        staging.mkdir()
        hashes = {}
        for folder, dirs, _ in os.walk(str(source), followlinks=False):
            for dirname in dirs:
                origin = Path(folder) / dirname
                checked_path(origin)
                (staging / origin.relative_to(source)).mkdir(parents=True, exist_ok=True)
        for rel, *_ in before:
            origin, target = source / rel, staging / rel
            checked_path(origin)
            target.parent.mkdir(parents=True, exist_ok=True)
            original_hash = digest(origin)
            shutil.copy2(str(origin), str(target))
            if digest(target) != original_hash:
                raise ValueError('Copy integrity check failed: ' + rel)
            if rel in changes:
                write_json(target, changes[rel])
                if read_json(target) != changes[rel]:
                    raise ValueError('Translated resource verification failed: ' + rel)
            hashes[rel] = digest(target)
        if tree_state(source) != before:
            raise ValueError('Source changed while copying; previous output retained')
        for rel, value in report['resources'].items():
            if digest(source / rel) != value:
                raise ValueError('Source resources changed while copying')
        for rel, value in report['binaries'].items():
            if hashes.get(rel) != value:
                raise ValueError('Executable changed while copying')
        write_json(staging / '.zh-update-manifest.json',
                   {'schema': 1, 'fingerprint': report['fingerprint'], 'files': hashes,
                    'validation': report['validation']})
        staging.rename(dest)
        write_json(output / 'current.json', {'schema': 1, 'directory': name,
                                             'fingerprint': report['fingerprint'],
                                             'validation': report['validation']})
        return dest, True
    finally:
        lock.unlink()


def run_once(source, output, catalog_paths, build=False):
    source, output = checked_path(source), project_output(output)
    check_separate(source, output)
    report, changes, before = scan(source, catalog_paths)
    previous = read_json(output / 'scan.json') if (output / 'scan.json').is_file() else None
    report['delta'] = delta(previous, report)
    used_words = report.pop('usedTranslations')
    write_json(output / 'catalog-used.json', {'schema': 1, 'ui': used_words})
    write_json(output / 'pending-translations.json', {'schema': 1, 'entries': report['unmatched']})
    write_json(output / 'scan.json', report)
    result = {'status': 'scanned', 'counts': report['counts'],
              'unmatchedTerms': len(report['unmatched']), 'report': str(output / 'scan.json')}
    if build:
        dest, created = rebuild(source, output, report, changes, before)
        result.update(status='built' if created else 'unchanged', directory=str(dest))
    return result


def signature(source, catalog_paths):
    source = checked_path(source)
    return canonical([tree_state(source),
                      [(str(path), digest(checked_path(path))) for path in catalog_paths]])


def launch(directory, arguments, runtime_root):
    directory = checked_path(Path(directory))
    runtime_root = project_output(Path(runtime_root))
    wanted = 'staruml.exe' if sys.platform == 'win32' else 'staruml'
    matches = [path for path in directory.iterdir()
               if path.is_file() and path.name.lower() == wanted]
    if len(matches) != 1:
        raise ValueError('No executable for this OS; run Linux applications inside Linux/WSL')
    environment = os.environ.copy()
    for key, name in {'APPDATA': 'config', 'LOCALAPPDATA': 'local',
                      'XDG_CONFIG_HOME': 'config', 'XDG_CACHE_HOME': 'cache',
                      'XDG_DATA_HOME': 'data', 'TEMP': 'tmp', 'TMP': 'tmp',
                      'TMPDIR': 'tmp'}.items():
        target = checked_path(runtime_root / name)
        target.mkdir(parents=True, exist_ok=True)
        environment[key] = str(target)
    process = subprocess.Popen([str(matches[0])] + list(arguments), cwd=str(directory),
                               shell=False, env=environment)
    return process.pid


def watch(source, output, catalog_paths, interval=10, settle=10, build=False, emit=print):
    output = project_output(output)
    last, candidate, since = None, None, 0.0
    while True:
        try:
            current = signature(source, catalog_paths)
            now = time.monotonic()
            if current != candidate:
                candidate, since = current, now
            elif current != last and now - since >= settle:
                result = run_once(source, output, catalog_paths, build)
                emit(json.dumps(result, ensure_ascii=False))
                last = current
        except (OSError, ValueError, TypeError, KeyError, RecursionError) as error:
            emit(json.dumps({'status': 'waiting', 'error': str(error)}, ensure_ascii=False))
        time.sleep(interval)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command', choices=('scan', 'build', 'watch', 'launch'))
    parser.add_argument('source', type=Path,
                        help='User-selected original StarUML directory; it is read only')
    parser.add_argument('--output', type=Path, default=WORKSPACE,
                        help='Project-local reports and candidate copies')
    parser.add_argument('--dictionary', type=Path, action='append', default=[],
                        help='Additional local JSON catalog; later files win')
    parser.add_argument('--auto-build', action='store_true',
                        help='Watch only: build after the user-selected source changes and stabilizes')
    parser.add_argument('--interval', type=float, default=10)
    parser.add_argument('--settle', type=float, default=10)
    parser.add_argument('--app-arg', action='append', default=[],
                        help='Launch only: argument passed verbatim to StarUML')
    args = parser.parse_args()
    if args.interval < 1 or args.settle < 1:
        parser.error('interval and settle must be at least 1 second')
    project_root()
    source, output = checked_path(args.source), project_output(args.output)
    check_separate(source, output)
    paths = [BASE, EXTRA] + args.dictionary
    if args.command == 'watch':
        watch(source, output, paths, args.interval, args.settle, args.auto_build)
    else:
        result = run_once(source, output, paths, args.command in ('build', 'launch'))
        if args.command == 'launch':
            result['pid'] = launch(result['directory'], args.app_arg, output / 'runtime')
        print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8')
    try:
        main()
    except KeyboardInterrupt:
        print('Stopped.')
    except (OSError, ValueError, TypeError, KeyError, RecursionError) as error:
        print('Localization update stopped: ' + str(error), file=sys.stderr)
        sys.exit(1)
