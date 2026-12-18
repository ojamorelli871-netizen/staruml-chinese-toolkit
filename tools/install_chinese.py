"""Install the imported Chinese interface and helper into an explicit user profile."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import sys
import tempfile

if hasattr(sys.stdout,'reconfigure'):sys.stdout.reconfigure(encoding='utf-8')
if hasattr(sys.stderr,'reconfigure'):sys.stderr.reconfigure(encoding='utf-8')

ROOT=Path(__file__).resolve().parent.parent
SOURCE=ROOT/'localization/original-interface/StarUML-ZH-CN'
HELPER=ROOT/'localization/helper/staruml-chinese-helper'
sys.path.insert(0,str(SOURCE))
import setup_zh
import resource_copy

def install(major,user):
    user=setup_zh.project_path(user)
    if user.name!='user' or user.parent.name!='extensions':raise ValueError('User directory must end in extensions/user')
    for parent in [user.parent.parent,user.parent,user]:setup_zh.plain(parent)
    expected=setup_zh.fingerprints(HELPER)
    target=user/'staruml-chinese-helper'
    if target.exists() and setup_zh.fingerprints(target)!=expected:raise ValueError('Existing Chinese helper differs; move it outside extensions/user before installing')
    if major<8:print(setup_zh.manage('install',major,user,SOURCE))
    user.mkdir(parents=True,exist_ok=True)
    if not target.exists():
        with tempfile.TemporaryDirectory(prefix='combined-zh-stage-',dir=user.parent) as temporary:
            staged=Path(temporary)/'staruml-chinese-helper'
            shutil.copytree(HELPER,staged)
            if setup_zh.fingerprints(staged)!=expected:raise ValueError('Helper copy hash mismatch')
            staged.rename(target)
    print('Chinese helper 1.0.1 installed: '+str(target))

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--major',type=int,choices=[4,5,6,7,8],required=True)
    parser.add_argument('--user-dir',type=Path,required=True,help='Explicit StarUML/extensions/user directory')
    parser.add_argument('--v8-source',type=Path)
    parser.add_argument('--v8-output',type=Path)
    args=parser.parse_args()
    if bool(args.v8_source)!=bool(args.v8_output):raise ValueError('Supply both --v8-source and --v8-output')
    if args.v8_source:
        if args.major!=8:raise ValueError('Resource copies apply only to V8')
        source=args.v8_source.expanduser().resolve()
        dest=args.v8_output.expanduser().resolve()
        if any(source.rglob('*.local-mode.json')):raise ValueError('Use an original vendor package as the copy source; modified application sources are unsupported')
        changes=resource_copy.plan(source)
        binaries=[p for p in [source/'staruml',source/'StarUML.exe',source/'StarUML'] if p.is_file()]
        before={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in binaries}
        resource_copy.make_copy(source,dest,changes)
        if any(hashlib.sha256((dest/name).read_bytes()).hexdigest()!=digest for name,digest in before.items()):raise ValueError('Executable changed while localizing')
        print('Translated application copy: '+str(dest))
        print('Translated JSON files: '+str(len(changes)))
    install(args.major,args.user_dir.expanduser().resolve())
    print('Restart the target application with the same user profile.')

if __name__=='__main__':
    try:main()
    except (ValueError,OSError,KeyError,shutil.Error) as error:
        print('Installation stopped: '+str(error),file=sys.stderr)
        raise SystemExit(1)
