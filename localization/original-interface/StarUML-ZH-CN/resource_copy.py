"""Build a translated copy from a Windows/Linux StarUML 8 installation.
The original tree is read-only. Only documented, separately shipped UI JSON
in the copy is changed. No elevated privileges, binary patching or downloads.
"""
import argparse
import json
import os
from pathlib import Path
import shutil
import sys

HERE = Path(__file__).resolve().parent
BUNDLED = {
    "essential": "aws azure bpmn c4 common dfd erd flowchart gcp mindmap sysml uml wireframe",
    "default": "alignment diagram-generator diagram-layout diagram-thumbnails find html-export markdown mermaid minimap relationship-view robustness script-console staruml-v1 xmi",
    "lang": "c cpp csharp dart ddl go java javascript kotlin php python ruby rust swift typescript",
}


def candidates():
    for platform in ("win32", "linux", "darwin"):
        yield Path("resources/default/menus") / (platform + ".json")
    yield Path("resources/default/preferences/default.json")
    for category, names in BUNDLED.items():
        for name in names.split():
            for kind in ("menus", "toolbox", "preferences", "quickedits"):
                stem = "menu" if name == "xmi" else name
                yield Path("extensions") / category / name / kind / (stem + ".json")


def translate(data, kind, words):
    """Walk only display fields. Never recurse into command-arg, defaults or values."""
    count = 0

    def label(obj, key):
        nonlocal count
        old = obj.get(key)
        if isinstance(old, str) and old in words and words[old] != old:
            obj[key] = words[old]
            count += 1

    def menu(entries):
        for item in entries:
            label(item, "label")
            menu(item.get("submenu", []))

    def component(item):
        label(item, "hint")
        for option in item.get("items", []):
            if isinstance(option, dict) and "value" in option:
                label(option, "text")

    if kind == "menus":
        menu(data.get("menu", []))
        for entries in data.get("context-menu", {}).values():
            menu(entries)
    elif kind == "toolbox":
        for group in data:
            label(group, "label")
            for item in group["items"]:
                label(item, "label")
    elif kind == "preferences":
        label(data, "name")
        for item in data["schema"].values():
            label(item, "text")
            label(item, "description")
            label(item.get("default-button", {}), "text")
            for opt in item.get("options", []):
                if isinstance(opt, dict) and "value" in opt:
                    label(opt, "text")
    elif kind == "quickedits":
        for item in data.get("components", []):
            component(item)
        for group in data.get("quickedits", []):
            for item in group.get("components", []):
                component(item)
    return count


def read_json(path):
    def unique(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError("JSON 键重复，无法安全转换 " + str(path) + " " + key)
            result[key] = value
        return result
    return json.loads(path.read_text(encoding="utf-8-sig"), object_pairs_hook=unique)


def plan(source):
    words = read_json(HERE / "staruml-zh-cn/zh-CN.json")["ui"]
    if any(part.lower().endswith(".app") for part in source.parts):
        raise ValueError("请在 macOS 上使用用户扩展，勿更改签名应用包。")
    if not any((source / f).is_file() for f in ("StarUML.exe", "staruml", "StarUML")):
        raise ValueError("请选择包含 StarUML 主程序的安装目录。")
    marker = source / "resources/default/menus/win32.json"
    if not marker.is_file() or "project:export-staruml-v7" not in marker.read_text(encoding="utf-8-sig"):
        raise ValueError("未识别到 StarUML 8 的独立菜单文件。请改用用户扩展。")
    if not (source / "extensions/essential/uml/toolbox/uml.json").is_file():
        raise ValueError("未找到 UML 工具箱资源。")
    changes = {}
    for rel in candidates():
        path = source / rel
        if not path.is_file():
            continue
        if path.resolve() != path:
            raise ValueError("跳过操作，资源位于链接中 " + str(path))
        obj = read_json(path)
        n = translate(obj, rel.parent.name, words)
        if n:
            changes[rel] = (n, obj)
    if not changes:
        raise ValueError("未找到可翻译的界面文字，或资源已汉化。")
    return changes


def make_copy(source, dest, changes):
    from setup_zh import project_path
    dest = project_path(dest)
    source, dest = source.resolve(), dest.resolve()
    if dest == source or source in dest.parents or dest in source.parents:
        raise ValueError("输出目录必须位于原安装目录之外。")
    if dest.exists() or dest.is_symlink():
        raise ValueError("为避免覆盖，输出目录必须尚不存在。")
    # Refuse symlinks and Windows junctions rather than following links outside the app.
    for folder, dirs, files in os.walk(str(source)):
        for name in dirs + files:
            p = Path(folder) / name
            if p.is_symlink() or getattr(p.lstat(), "st_file_attributes", 0) & 0x400:
                raise ValueError("安装目录包含链接，请改用扩展 " + str(p))
    shutil.copytree(str(source), str(dest), symlinks=True)
    for rel, (_, data) in changes.items():
        target = dest / rel
        if target.resolve() != target or target.is_symlink():
            raise ValueError("资源目标不是普通文件 " + str(rel))
        raw = (json.dumps(data, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
        # Replace only in the new copy, including when source JSON was read-only.
        temp = target.with_name(target.name + ".zh-cn.tmp")
        with temp.open("xb") as f:
            f.write(raw)
        os.replace(str(temp), str(target))
        if read_json(target) != data:
            raise ValueError("写入验证失败 " + str(rel))


def main():
    parser = argparse.ArgumentParser(description="StarUML 8 资源汉化。省略 --output 时只检查，不写文件。")
    parser.add_argument("source", type=Path, help="包含 StarUML 主程序的目录")
    parser.add_argument("--output", type=Path, help="新的副本目录，不能已存在")
    args = parser.parse_args()
    source = args.source.expanduser().resolve()
    changes = plan(source)
    print("找到 %d 个可翻译文件，涉及 %d 处显示文字。" % (len(changes), sum(n for n, _ in changes.values())))
    if args.output:
        dest = args.output.expanduser().absolute()
        make_copy(source, dest, changes)
        print("完成。请从新目录启动 StarUML。恢复英文时启动原程序即可。", dest)
    else:
        print("当前为预览。添加 --output 和新目录可创建中文版副本。")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, TypeError, KeyError, AttributeError, shutil.Error) as err:
        print("未完成，请勿使用未完成的副本。原安装目录未写入。", err, file=sys.stderr)
        sys.exit(1)
