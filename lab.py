#!/usr/bin/env python
"""AgentBenchLab：开考场、发追加题、跑客观验收和对打。只用 Python 标准库。"""
import argparse
import importlib.util
import json
from pathlib import Path
import platform
import re
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
SCENARIOS = ROOT / "scenarios"
PROMPT = ("请完成当前目录 TASK.md 里的任务。方案由你决定，可以使用你的原生工具、技能和子 Agent，"
          "只在当前目录内操作。请实际做完并验证，最后说明做到了什么、证据在哪、还有什么无法确认。")
FOLLOW_UP = ("你接手的是上一版交付物的独立副本。现在需求有变化，请读 UPDATE/TASK.md 和其中的新材料，"
             "保留仍然成立的原目标与原技术基线，冲突处以新材料为准。请直接完成改进并复核，"
             "说明哪些结论或实现需要改变、哪些仍然成立，以及还有哪些局限。只在当前目录内操作。")


def scenario(key):
    """按题号或目录名找到场景，例如 03 或 03-legacy。"""
    found = [p for p in sorted(SCENARIOS.iterdir()) if p.is_dir() and (p.name == key or p.name.startswith(key + "-"))]
    if len(found) != 1:
        raise ValueError(f"找不到场景 {key}。可用：{' '.join(p.name[:2] for p in sorted(SCENARIOS.iterdir()) if p.is_dir())}")
    return found[0]


def judge(slug):
    """载入该题的判题程序。01、06 没有，由裁判亲自体验。"""
    path = SCENARIOS / slug / "judge" / "check.py"
    if not path.is_file():
        return None
    spec = importlib.util.spec_from_file_location("check_" + slug[:2], path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def install(folder, phase):
    module = judge(folder.parent.name)
    if hasattr(module, "install"):
        module.install(folder, phase)


def snapshot(folder):
    """让考场成为独立的 git 仓库，Agent 以它为项目根，裁判也能直接看改动。"""
    def git(*args):
        subprocess.run(["git", "-c", "user.name=AgentBenchLab", "-c", "user.email=lab@localhost",
                        "-c", "commit.gpgsign=false", *args],
                       cwd=folder, check=True, capture_output=True)
    try:
        git("init", "-q")
        git("add", "-A")
        git("commit", "-q", "-m", "题目初始状态")
    except (OSError, subprocess.CalledProcessError):
        print(f"  未能初始化 git，不影响答题：{folder}", file=sys.stderr)


def new(args):
    names = args.names
    if any(not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._+-]{0,63}", n) for n in names):
        raise ValueError("组合名用字母、数字和 . _ + -，例如 codex-astra6.3")
    keys = [p.name for p in sorted(SCENARIOS.iterdir()) if p.is_dir()] if args.scenarios == ["all"] else args.scenarios
    pairs = [(scenario(k), n) for k in keys for n in names]
    taken = [args.runs / s.name / n for s, n in pairs if (args.runs / s.name / n).exists()]
    if taken:
        raise ValueError("考场已存在，不覆盖：" + " ".join(map(str, taken)))
    print("在下列目录里分别启动对应的 Agent：\n")
    for source, name in pairs:
        dest = args.runs / source.name / name
        shutil.copytree(source / "task", dest)
        install(dest, "base")
        snapshot(dest)
        print(f"  {dest}")
    print(f"\n每个目录开一个新会话，发送同一段话：\n\n{PROMPT}")


def challenge(args):
    for src in args.folders:
        src = src.resolve()
        dest = src.with_name(src.name + ".challenge")
        if (not (src / "TASK.md").is_file() or (src / "UPDATE").exists() or dest.exists()
                or not (SCENARIOS / src.parent.name / "challenge").is_dir()):
            raise ValueError(f"需要一个还没发过追加题的首轮考场：{src}")
    print("首轮作品原样保留。在下列新目录里继续用原来的组合：\n")
    for src in args.folders:
        src = src.resolve()
        dest = src.with_name(src.name + ".challenge")
        shutil.copytree(src, dest, symlinks=True)
        shutil.copytree(SCENARIOS / src.parent.name / "challenge", dest / "UPDATE")
        install(dest, "challenge")
        print(f"  {dest}")
    print(f"\n每个目录开一个新会话，发送同一段话：\n\n{FOLLOW_UP}")


def runs_of(args):
    """把参数展开成考场目录。不给参数就是全部。"""
    wanted = args.targets or [p.name for p in sorted(args.runs.glob("*")) if p.is_dir()]
    for item in wanted:
        folder = Path(item).resolve()
        if (folder / "TASK.md").is_file():
            yield folder
            continue
        yield from (p for p in sorted((args.runs / scenario(item).name).glob("*"))
                    if (p / "TASK.md").is_file())


def check(args):
    folders = list(runs_of(args))
    if not folders:
        print("还没有可检查的考场。先用 lab.py new 开一个。")
    # 被测程序由这个解释器执行。换解释器或换机器后的耗时不能直接相比，所以写进每份结果。
    judged_by = f"Python {platform.python_version()} · {platform.system()} {platform.machine()}"
    for folder in folders:
        slug = folder.parent.name
        label = f"{slug}/{folder.name}"
        module = judge(slug)
        if module is None:
            print(f"{label}　没有程序化验收，由裁判按 scenarios/{slug}/judge/JUDGE.md 亲自体验")
            continue
        phase = "challenge" if (folder / "UPDATE").is_dir() else "base"
        try:
            result = module.check(folder, phase)
        except Exception as error:  # 交付物可以坏成任何样子，记下来继续看下一份
            result = {"error": repr(error), "points": {}, "summary": f"验收程序出错 {error!r}"}
        result["points"] = {k: round(v, 2) for k, v in result["points"].items()}
        result["judged_by"] = judged_by
        out = folder.with_name(folder.name + ".check.json")
        out.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        marks = "　".join(f"{k} {v}" for k, v in result["points"].items())
        print(f"{label}　{result['summary']}" + (f"\n  公式分：{marks}" if marks else "") + f"\n  明细：{out}")
    # 有的题要把同题的全部作品放在一起比，例如 07 的两两对打。只检查其中一份时也把全场重排一遍。
    for slug in sorted({folder.parent.name for folder in folders}):
        module = judge(slug)
        if hasattr(module, "league"):
            everyone = [p for p in sorted((args.runs / slug).glob("*")) if (p / "TASK.md").is_file()]
            print(f"\n{slug} 全场对比\n" + module.league(everyone, args.runs / slug))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runs", type=Path, default=ROOT / "runs", help="考场根目录，默认是仓库里的 runs/")
    subs = parser.add_subparsers(dest="command", required=True)
    p = subs.add_parser("new", help="开考场：复制题目到 runs/题目/组合名/")
    p.add_argument("scenarios", nargs="+", help="题号，例如 03 05，或 all")
    p.add_argument("--as", dest="names", nargs="+", required=True, metavar="组合名")
    p = subs.add_parser("challenge", help="发追加题：复制首轮作品并放入 UPDATE/")
    p.add_argument("folders", nargs="+", type=Path, help="首轮考场目录")
    p = subs.add_parser("check", help="跑客观验收，结果写到考场旁的 .check.json")
    p.add_argument("targets", nargs="*", help="题号或考场目录，不填则全部")
    args = parser.parse_args()
    args.runs = args.runs.resolve()
    {"new": new, "challenge": challenge, "check": check}[args.command](args)


if __name__ == "__main__":
    if sys.version_info < (3, 11):  # 被测程序也用这个解释器执行，版本低于题目基线会把合格的作品判错
        sys.exit(f"各题的基线是 Python 3.11+，当前的 python 是 {platform.python_version()}。请在 3.11 或更新版本的环境里运行。")
    try:
        main()
    except (OSError, ValueError) as error:
        sys.exit(str(error))
