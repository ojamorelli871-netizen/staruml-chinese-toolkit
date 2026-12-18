"""Run published functionality checks against freshly prepared release-local versions."""
import argparse
import json
import os
from pathlib import Path
import shutil
import signal
import subprocess
import sys
import time

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tools'))
import user_setup as setup
import install_chinese


def fingerprints(directory):
    return {p.relative_to(directory).as_posix(): setup.digest(p)
            for p in directory.rglob('*') if p.is_file()}


def classic(version, binary, profile, output, env):
    extension = profile / 'extensions/user/zz-expanded-validation'
    extension.mkdir()
    for source, name in [('expanded_classic_extension.js', 'main.js'),
                         ('combined_model_workflow.js', 'baseline.js'),
                         ('expanded_model_workflow.js', 'expanded.js')]:
        shutil.copyfile(ROOT / 'tests' / source, extension / name)
    shutil.copyfile(install_chinese.SOURCE / 'staruml-zh-cn/zh-CN.json', extension / 'words.json')
    (extension / 'package.json').write_text(json.dumps({'name': 'expanded-validation', 'version': '1.0.0',
        'main': 'main.js', 'order': 11000, 'engines': {'staruml': '>=4.0.0 <8.0.0'}}))
    (extension / 'config.json').write_text(json.dumps({'output': str(output)}))
    command = [str(binary), str(ROOT / 'tests/fixture.mdj'), '--user-data-dir=' + str(profile)]
    command += setup.config(version)['launchSwitches']
    with (output / 'runtime.log').open('wb') as log:
        options = {'cwd': binary.parent, 'env': env, 'stdout': log, 'stderr': log}
        if os.name == 'nt':
            options['creationflags'] = subprocess.CREATE_NO_WINDOW
        else:
            options.update(start_new_session=True, preexec_fn=setup.no_core)
        process = subprocess.Popen(command, **options)
        deadline = time.monotonic() + 150
        while process.poll() is None and time.monotonic() < deadline and not (output / 'complete.txt').exists():
            time.sleep(.3)
        completed = (output / 'complete.txt').exists()
        if process.poll() is None:
            if os.name == 'nt':
                subprocess.run(['taskkill', '/PID', str(process.pid), '/T', '/F'], capture_output=True)
            else:
                os.killpg(process.pid, signal.SIGTERM)
            try:
                process.wait(timeout=8)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait(timeout=8)
    path = output / 'workflow.json'
    report = json.loads(path.read_text(encoding='utf-8')) if path.exists() else {
        'checks': [], 'exports': [], 'error': 'Application did not produce a report; see runtime.log'}
    report['completed'] = completed
    report['checks'].append({'case': 'startup:exact-version', 'passed': report.get('version') == version})
    report['checks'].append({'case': 'workflow:completed', 'passed': completed})
    observed = report.get('runtime', {}).get('extension', '')
    report['checks'].append({'case': 'startup:release-local-extension',
                            'passed': Path(observed).resolve() == extension.resolve() if observed else False})
    return report


def native(version, binary, profile, output, env):
    # Use only the vendor's existing authorization flow; never provision a key.
    def run(args, name):
        result = subprocess.run([str(binary)] + [str(x) for x in args], cwd=binary.parent,
            env=env, capture_output=True, timeout=100, preexec_fn=setup.no_core)
        (output / (name + '.log')).write_bytes(result.stdout + result.stderr)
        if result.returncode:
            raise RuntimeError(name + ' failed: ' + str(result.returncode))
    script = (ROOT / 'tests/combined_model_workflow.js').read_text(encoding='utf-8') + '\n' + \
             (ROOT / 'tests/expanded_model_workflow.js').read_text(encoding='utf-8')
    template = output / 'create.ejs'
    template.write_text('<% ' + script + '\nconst report={version:app.version,checks:[]};let project=null;'
        'const record=(name,passed,detail)=>report.checks.push(Object.assign({case:name,passed},detail||{}));'
        'try{combinedModelWorkflow(app,record);report.created=expandedModelWorkflow(app,record);'
        'project=JSON.parse(app.repository.writeObject(app.project.getProject()));}'
        'catch(error){report.error=String(error.stack||error);} %><%- JSON.stringify({report,project}) %>', encoding='utf-8')
    bundle = output / 'created-bundle.json'
    run(['ejs', ROOT / 'tests/fixture.mdj', '-t', template, '-o', bundle], 'create')
    data = json.loads(bundle.read_text(encoding='utf-8'))
    report = data['report']
    report['exports'] = []
    if not data['project']:
        raise RuntimeError(report.get('error', 'Application did not create a project'))
    model = output / 'expanded-model.mdj'
    model.write_text(json.dumps(data['project'], ensure_ascii=False, indent=2), encoding='utf-8')
    reopen = output / 'reopen.ejs'
    reopen.write_text('<% ' + (ROOT / 'tests/expanded_model_workflow.js').read_text(encoding='utf-8') +
                      ' %><%- JSON.stringify(expandedSnapshot(app)) %>', encoding='utf-8')
    snapshot = output / 'reopened.json'
    run(['ejs', model, '-t', reopen, '-o', snapshot], 'reopen')
    report['checks'].append({'case': 'project:reopen-all-model-fields-new-process',
        'passed': json.loads(snapshot.read_text(encoding='utf-8')) == report['created'].pop('snapshot')})
    report['checks'].append({'case': 'startup:exact-version', 'passed': report['version'] == version})
    for diagram in report['created']['diagrams']:
        entry = dict(diagram)
        for fmt in ('svg', 'png'):
            path = output / (entry['type'] + '.' + fmt)
            run(['image', model, '-f', fmt, '-s', '@' + entry['type'], '-o', path], entry['type'] + '-' + fmt)
            entry[fmt] = str(path)
        report['exports'].append(entry)
    run(['pdf', model, '-o', output / 'all-diagrams.pdf'], 'pdf')
    report['completed'] = True
    report['localizationScope'] = 'Translated resource JSON and helper; some native property panels/dialogs remain English.'
    return report


def validate(version):
    receipt = setup.check(version)
    folder, profile = setup.paths(version, 'automated')
    if folder.exists():
        raise ValueError('Automated profile already exists. Start again from a newly extracted release ZIP.')
    output = setup.base(version) / 'results'
    if output.exists():
        raise ValueError('Test output already exists. Start from a newly extracted release ZIP.')
    manual = setup.paths(version, 'manual')[0]
    before = fingerprints(manual)
    env = setup.environment(version, 'automated')
    output.mkdir()
    install_chinese.install(int(version[0]), profile / 'extensions/user')
    binary = setup.local(receipt['binary'])
    try:
        report = (native if int(version[0]) == 8 else classic)(version, binary, profile, output, env)
    except Exception as error:
        report = {'checks': [], 'exports': [], 'error': str(error), 'completed': False}
    report.update(version=version, platform=setup.SYSTEM, scenario='release-first-use',
        prepared=receipt, manualAcceptance='pending-user', emptyAutomatedProfileAtStart=True,
        baselineOS=platform_description(),
        archive=(json.loads((ROOT / 'FIRST-USE-ORIGIN.json').read_text()) if (ROOT / 'FIRST-USE-ORIGIN.json').exists() else None))
    report['checks'].append({'case': 'isolation:manual-session-unchanged', 'passed': before == fingerprints(manual)})
    report['checks'].append({'case': 'isolation:application-unchanged-by-test',
                            'passed': setup.digest(setup.local(receipt['payload'])) == receipt['payloadSha256']})
    for entry in report.get('exports', []):
        for fmt in ('svg', 'png'):
            file = output / (entry['type'] + '.' + fmt)
            data = file.read_bytes() if file.exists() else b''
            valid = data.startswith(b'\x89PNG\r\n\x1a\n') if fmt == 'png' else b'<svg' in data and b'</svg>' in data
            report['checks'].append({'case': 'export:' + entry['type'] + ':' + fmt, 'passed': bool(valid), 'bytes': len(data)})
            entry[fmt] = file.relative_to(ROOT).as_posix()
    pdf = output / 'all-diagrams.pdf'
    data = pdf.read_bytes() if pdf.exists() else b''
    report['checks'].append({'case': 'export:pdf-file', 'passed': data.startswith(b'%PDF-') and data.rstrip().endswith(b'%%EOF')})
    report['totals'] = {'passed': sum(c['passed'] is True for c in report['checks']),
                        'failed': sum(c['passed'] is False for c in report['checks']),
                        'skipped': sum(c['passed'] is None for c in report['checks'])}
    report['passed'] = not report.get('error') and report.get('completed') and report['totals']['failed'] == 0
    (output / 'workflow.json').write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps({'version': version, 'platform': setup.SYSTEM, 'passed': report['passed'],
                      'totals': report['totals'], 'error': report.get('error'), 'diagrams': len(report.get('exports', []))}, ensure_ascii=False), flush=True)
    return report['passed']


def platform_description():
    import platform
    return platform.platform()


if __name__ == '__main__':
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--versions', nargs='+', required=True)
    args = parser.parse_args()
    success = True
    for version in args.versions:
        success = validate(version) and success
    raise SystemExit(0 if success else 1)
