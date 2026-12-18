"""Offline installer and reversible user-level upgrade for StarUML 4–8."""
import argparse
from datetime import datetime
import hashlib
import json
import os
from pathlib import Path
import shutil
import sys
import tempfile

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parents[2]


def project_path(path):
    if PROJECT.drive.lower() == 'c:' or str(PROJECT).lower().startswith('/mnt/c/'):
        raise ValueError('Keep the project outside C:')
    candidate = path.absolute()
    if not candidate.resolve().is_relative_to(PROJECT):
        raise ValueError('Write directory must be inside this project')
    for parent in [candidate, *candidate.parents]:
        if parent == PROJECT.parent:
            break
        plain(parent)
    return candidate

LEGACY = {
    "main.js": "d315490b90398436ed3436b6172519c7f0ca123d2a68ab52c39bb3fc9a76bacb",
    "package.json": "8270eb1197fa477e464e407bf89689fb9dda54344f18998b5126500ad9fb5508",
    "zh-CN.json": "0d84df30696b5dade05f286fafaeee70c88f8fd06378ee52afc494058f9a9767",
}


def default_dir(platform, home, env):
    if platform == "win32":
        base = Path(env.get("APPDATA") or (home / "AppData/Roaming"))
    elif platform == "darwin":
        base = home / "Library/Application Support"
    elif platform.startswith("linux"):
        base = Path(env.get("XDG_CONFIG_HOME") or (home / ".config"))
        if not base.is_absolute():
            base = home / ".config"
    else:
        raise ValueError("无法判断平台，请通过 --user-dir 指定扩展目录。")
    return base / "StarUML/extensions/user"


def plain(path):
    if path.is_symlink() or (path.exists() and getattr(path.lstat(), "st_file_attributes", 0) & 0x400):
        raise ValueError("发现链接或联接，已停止 " + str(path))


def fingerprints(root):
    plain(root)
    if not root.is_dir():
        raise ValueError("不是扩展目录 " + str(root))
    result = {}
    for p in root.iterdir():
        plain(p)
        if p.is_dir():
            children = fingerprints(p)
            if not children:
                raise ValueError("包含未知空目录 " + str(p))
            result.update({p.name + "/" + f: digest for f, digest in children.items()})
        elif p.is_file():
            result[p.name] = hashlib.sha256(p.read_bytes()).hexdigest()
        else:
            raise ValueError("无效文件 " + str(p))
    return result


def manage(action, major, user, directory=HERE):
    user = project_path(user)
    if major not in (4, 5, 6, 7, 8):
        raise ValueError("支持主版本 4 至 8。")
    name = "staruml-zh-cn-v8" if major == 8 else "staruml-zh-cn"
    source, target = directory / name, user / name
    expected = json.loads((directory / "manifest.json").read_text(encoding="utf-8"))[name]
    if user.name != "user" or user.parent.name != "extensions":
        raise ValueError("扩展目录必须以 extensions/user 结尾。")
    for folder in (user.parent.parent, user.parent, user, target):
        plain(folder)
    if action == "install" and fingerprints(source) != expected:
        raise ValueError("安装包不完整或被修改，请重新解压。")
    old = None
    if target.exists():
        current = fingerprints(target)
        if current != expected and not (name == "staruml-zh-cn" and current == LEGACY):
            raise ValueError("同名扩展已修改或版本未知。请先将该文件夹移出 user 目录备份 " + str(target))
        if action == "install" and current == expected:
            return "已安装当前版本。"
        storage = user.parent / "zh-cn-backups"
        plain(storage)
        storage.mkdir(exist_ok=True)
        old = storage / (name + "-" + datetime.now().strftime("%Y%m%d-%H%M%S-%f"))
        if old.exists():
            raise ValueError("备份目录已存在。")
    if action == "remove":
        if old is None:
            return "此扩展未安装。"
        target.rename(old)
        return "已停用，重启后生效。备份位置 " + str(old)
    if action != "install":
        raise ValueError("操作无效。")
    user.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="zh-cn-stage-", dir=str(user.parent)) as stage:
        copy = Path(stage) / name
        shutil.copytree(str(source), str(copy))
        if fingerprints(copy) != expected:
            raise ValueError("副本校验失败。")
        if old:
            target.rename(old)
        try:
            if target.exists():
                raise ValueError("检测到目录被其他程序占用。")
            copy.rename(target)
        except Exception:
            if old and not target.exists():
                old.rename(target)
            raise
    return "安装成功，请重启 StarUML。目录 " + str(target) + ("\n旧版本备份 " + str(old) if old else "")


def main():
    p = argparse.ArgumentParser(description="当前用户安装或停用简体中文扩展，不需要管理员权限。")
    p.add_argument("action", choices=("install", "remove"), nargs="?")
    p.add_argument("major", type=int, nargs="?", help="StarUML 主版本号，例如 7 或 8")
    p.add_argument("--user-dir", type=Path, required=True, help="指定项目内以 extensions/user 结尾的路径")
    args = p.parse_args()
    act = args.action
    if act is None:
        print("1  安装或升级简体中文\n2  停用并备份简体中文")
        act = {"1": "install", "2": "remove"}.get(input("请选择 [1/2] ").strip())
        if act is None:
            raise ValueError("已取消。")
    major = args.major if args.major is not None else int(input("请输入 StarUML 主版本号 [4/5/6/7/8] ").strip())
    user = args.user_dir or default_dir(sys.platform, Path.home(), os.environ)
    print(manage(act, major, user.expanduser().absolute()))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, KeyError, EOFError, shutil.Error) as err:
        print("操作失败。", err, file=sys.stderr)
        sys.exit(1)
