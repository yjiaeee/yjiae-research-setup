"""Stage a local workflow, review exact changes, then install the approved draft."""
import argparse
from hashlib import sha256
import json
import os
import runpy
from pathlib import Path
import shutil
import tempfile

ASSETS = Path(__file__).resolve().parents[1] / "assets"
MODULES = sorted(p.name for p in (ASSETS / "optional").iterdir() if p.is_dir())


def require(condition, message):
    if not condition:
        raise SystemExit(message)


def absolute(path):
    path = Path(path).expanduser()
    require(path.is_absolute(), f"请使用绝对路径：{path}")
    return Path(os.path.abspath(path))


def digest(path):
    require(not path.is_symlink(), f"请确认符号链接的实际目标：{path}")
    if not path.exists():
        return None
    require(path.is_file(), f"目标不是文件：{path}")
    return sha256(path.read_bytes()).hexdigest()


def mapping(plan, name):
    if name in ("AGENTS.md", "PROFILE.md"):
        return Path(plan[name])
    asset = Path(name)
    require(asset.parts[0] == "METHODS" and not asset.drive and ".." not in asset.parts, "方法路径无效")
    root = Path(plan["METHODS"])
    target = root.joinpath(*asset.parts[1:])
    require(target.resolve().is_relative_to(root.resolve()), f"方法文件超出目录：{target}")
    return target


def prepare(args, stage):
    agents, profile, methods = map(absolute, (args.agents, args.profile, args.methods))
    require(agents.name == "AGENTS.md" and profile.suffix.lower() == ".md", "请指定 AGENTS.md 和独立的自画像 .md 文件")
    paths = [p.resolve() for p in (agents, profile, methods, stage)]
    require(all(not x.is_relative_to(y) for i,x in enumerate(paths) for j,y in enumerate(paths) if i != j),
            "草稿、规则、自画像、方法库须互不包含")
    require(not stage.exists(), "草稿目录已存在，请选择新目录")
    generated = {}
    if args.answers:
        reader = runpy.run_path(str(Path(__file__).with_name("preferences.py")))["read"]
        summary, chosen, figures = reader(args.answers)
        if args.modules is None:
            args.modules = chosen
        if "plot" in args.modules:
            generated = {"METHODS/" + key: text.encode() for key, text in figures.items()}
    args.modules = args.modules or []
    plan = {"AGENTS.md": str(agents), "PROFILE.md": str(profile), "METHODS": str(methods), "before": {}, "kept": {}}
    inputs = {"AGENTS.md": ASSETS/"templates/AGENTS.md.in", "PROFILE.md": ASSETS/"templates/PROFILE.md.in"}
    for folder in [ASSETS/"core"] + [ASSETS/"optional"/key for key in args.modules]:
        for source in sorted(folder.rglob("*")):
            if source.is_file() and source.suffix in {".md", ".py", ".html"}:
                inputs["METHODS/" + source.relative_to(folder).as_posix()] = source
    stage.mkdir(parents=True, mode=0o700)
    if args.answers:
        (stage/"answers.md").write_bytes(("# 问卷资料（仅用于核对，未授权读历史或写入）\n\n" + summary).encode())
        inputs.update(dict.fromkeys(generated))
    for name, source in inputs.items():
        target = mapping(plan, name)
        old = digest(target)
        content = generated[name] if name in generated else source.read_bytes()
        if name == "AGENTS.md":
            content = content.decode().replace("{{PROFILE}}", str(profile)).replace("{{METHODS}}", str(methods)).encode()
            (stage/"suggested.md").write_bytes(content)
        if old and name in generated and old != sha256(content).hexdigest():
            candidate = stage/"candidates"/name
            candidate.parent.mkdir(parents=True, exist_ok=True)
            candidate.write_bytes(content)
            print("已有绘图设置保留在草稿中，请核对新增候选", candidate)
        if old and name not in generated and name.startswith("METHODS/") and name not in ("METHODS/METHODS.md", "METHODS/README.md"):
            plan["kept"][name] = old
            if old != digest(source):
                print("保留本机同名文件，需核对兼容性", target)
            continue
        plan["before"][name] = old
        dest = stage/"draft"/name
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(target.read_bytes() if old else content)
    (stage/"plan.json").write_text(json.dumps(plan, ensure_ascii=False, indent=2), encoding="utf-8")
    print("仅创建临时草稿", stage, "可选模块", args.modules)


def inspect(stage):
    record = (stage/"plan.json").read_bytes()
    plan = json.loads(record)
    stamp = sha256(record)
    jobs = []
    for name, saved in plan["kept"].items():
        target = mapping(plan, name)
        require(digest(target) == saved, f"保留的同名方法已变更，请重新核对：{target}")
    for name, old in plan["before"].items():
        draft = stage/"draft"/name
        target = mapping(plan, name)
        require(digest(target) == old, f"原件已变更，请重新生成草稿：{target}")
        new = digest(draft)
        if new is None:
            require(name.startswith("METHODS/") and not old and name not in ("METHODS/METHODS.md", "METHODS/README.md"),
                    f"缺少必要草稿：{name}")
            continue
        if name.endswith(".md") and (old != new or name == "AGENTS.md"):
            try:
                text = draft.read_text(encoding="utf-8-sig")
            except UnicodeDecodeError:
                raise SystemExit(f"请核实源编码，只将草稿另存为 UTF-8 并重新预览：{name}") from None
            require(text.strip() and "{{待确认" not in text, f"请完成草稿：{name}")
            if name == "AGENTS.md":
                for key in ("PROFILE.md", "METHODS"):
                    require(Path(plan[key]).as_posix() in text.replace("\\", "/"),
                            f"请先合并规则，核对 AGENTS.md 是否写入实际路径：{plan[key]}")
        stamp.update(json.dumps([name, str(target.resolve()), new]).encode())
        if old != new:
            jobs.append((name, draft, target, old, new))
    tag = stamp.hexdigest()[:20]
    return jobs, tag, Path(plan["AGENTS.md"]).parent/"research-backups"/tag


def put(target, source):
    target.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=target.parent, delete=False) as fp:
        tmp = Path(fp.name)
    try:
        shutil.copyfile(source, tmp)
        if target.exists():
            shutil.copymode(target, tmp)
        os.replace(tmp, target)
    finally:
        tmp.unlink(missing_ok=True)


def install(jobs, backup):
    touched = []
    try:
        for name, draft, target, old, new in jobs:
            if digest(target) != old or digest(draft) != new:
                raise ValueError(f"文件已变更：{name}")
            if old:
                dest = backup/name
                dest.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
                shutil.copy2(target, dest)
                if digest(dest) != old:
                    raise ValueError(f"备份校验失败：{name}")
            put(target, draft)
            touched.append((name, target, old, new))
            if digest(target) != new:
                raise ValueError(f"回读失败：{name}")
    except BaseException:
        for name, target, old, new in reversed(touched):
            if digest(target) != new:
                print("检测到并发更改，保留当前文件并人工核对", target)
            elif old:
                put(target, backup/name)
            else:
                target.unlink()
        raise
    print("写入并校验", len(touched), "个文件")
    if backup.exists():
        print("原件备份", backup)


def main():
    parser = argparse.ArgumentParser()
    commands = parser.add_subparsers(dest="action", required=True)
    for action in ("prepare", "preview", "apply"):
        cmd = commands.add_parser(action)
        cmd.add_argument("stage", type=absolute)
        if action == "prepare":
            for arg in ("agents", "profile", "methods"):
                cmd.add_argument("--"+arg, required=True, type=absolute)
            cmd.add_argument("--answers", type=absolute, help="本地问卷 JSON 的绝对路径")
            cmd.add_argument("--modules", nargs="*", choices=MODULES)
        if action == "apply":
            cmd.add_argument("--confirm", required=True)
    args = parser.parse_args()
    if args.action == "prepare":
        return prepare(args, args.stage)
    jobs, stamp, backup = inspect(args.stage)
    if not jobs:
        print("无差异，未写入。")
        return
    if args.action == "preview":
        for _, _, target, old, _ in jobs:
            print("更新" if old else "新增", target)
        if any(j[3] for j in jobs):
            print("备份目录", backup)
        print("预览编号", stamp)
        return
    require(args.confirm == stamp, "预览编号不匹配，请重新预览并确认")
    require(not backup.exists(), f"备份已存在，停止以免覆盖：{backup}")
    install(jobs, backup)


if __name__ == "__main__":
    main()
