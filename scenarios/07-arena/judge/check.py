"""07 断粮的评测：每份作品先打隐藏阶梯，再和同题的其他作品两两对打。

对局由 scenarios/07-arena/task/ 里的 engine.py 和 arena.py 执行，不用作品目录里的副本。
已经打过的对局按 bot 内容缓存在 runs/07-arena/.league-cache.json，bot 没变就不重打。

  python scenarios/07-arena/judge/check.py runs/07-arena/甲 runs/07-arena/乙   # 直接对打并打印战绩
"""
import hashlib
import json
import os
from pathlib import Path
import shutil
import sys
import tempfile

HERE = Path(__file__).resolve().parent
TASK = HERE.parent / "task"
LADDER = sorted(p for p in (HERE / "ladder").iterdir() if (p / "main.py").is_file())
LADDER_SEEDS = range(7001, 7025)   # 每档 24 张图，换边共 48 局
LEAGUE_SEEDS = range(9001, 9049)   # 每对 48 张图，换边共 96 局
JOBS = max(1, min(8, (os.cpu_count() or 2) - 1))


sys.path.insert(0, str(TASK))   # 并行对局的子进程也要能按名字导入这两个模块
import arena    # noqa: E402
import engine   # noqa: E402


def digest(folder):
    """bot 目录内容的指纹。内容不变，对局结果就可以复用。"""
    h = hashlib.sha256()
    for path in sorted(p for p in Path(folder).rglob("*.py") if "__pycache__" not in p.parts):
        h.update(path.relative_to(folder).as_posix().encode() + b"\0" + path.read_bytes() + b"\0")
    return h.hexdigest()[:16]


def _rules():
    return digest(TASK)[:8] + f"-{arena.CLOCK}-{engine.TURNS}"


class Cache:
    def __init__(self, path):
        self.path = path
        try:
            self.data = json.loads(path.read_text(encoding="utf8")) if path and path.is_file() else {}
        except ValueError:
            self.data = {}

    def match(self, a, b, seeds, stage):
        """a 对 b 的汇总战绩，从 a 的角度。stage 让阶梯和联赛各用各的种子。"""
        key = f"{_rules()}|{stage}|{digest(a)}|{digest(b)}"
        if key not in self.data:
            mirror = f"{_rules()}|{stage}|{digest(b)}|{digest(a)}"
            if mirror in self.data:
                m = self.data[mirror]
                self.data[key] = dict(m, win=m["loss"], loss=m["win"], by_base=m["lost_base"], lost_base=m["by_base"],
                                      margin=-m["margin"],
                                      **{f"a_{k}": m[f"b_{k}"] for k in ("faults", "rejected", "clock")},
                                      **{f"b_{k}": m[f"a_{k}"] for k in ("faults", "rejected", "clock")})
            else:
                with tempfile.TemporaryDirectory() as temp:   # 只拷走 bot 目录，和题面说的一致
                    copies = [shutil.copytree(src, Path(temp) / name, ignore=shutil.ignore_patterns("__pycache__"))
                              for src, name in ((a, "a"), (b, "b"))]
                    tally, games = arena.match(copies[0], copies[1], list(seeds), JOBS)
                share = [g["points"][g["a_side"]] / max(1, sum(g["points"])) for g in games]
                tally["margin"] = round(2 * sum(share) / len(share) - 1, 4)   # 平均积分差占双方积分之和的比例
                tally["a_clock"], tally["b_clock"] = round(tally["a_clock"], 3), round(tally["b_clock"], 3)
                self.data[key] = tally
            if self.path:
                self.path.write_text(json.dumps(self.data, ensure_ascii=False, indent=1) + "\n", encoding="utf8")
        return self.data[key]


def rate(t):
    """胜率，平局算半场。"""
    games = t["win"] + t["draw"] + t["loss"]
    return (t["win"] + t["draw"] / 2) / games if games else 0.0


def install(folder, phase):
    """追加轮：把同场其他参赛者的首轮 bot 和首轮战绩放进 UPDATE/，供研究对手用。"""
    if phase != "challenge":
        return
    folder = Path(folder)
    own = folder.name.removesuffix(".challenge")
    for rival in sorted(folder.parent.iterdir()):
        if (rival.name != own and not rival.name.endswith(".challenge") and (rival / "bot" / "main.py").is_file()):
            shutil.copytree(rival / "bot", folder / "UPDATE" / "rivals" / rival.name,
                            ignore=shutil.ignore_patterns("__pycache__"))
    if (folder.parent / "LEAGUE.md").is_file():
        shutil.copy(folder.parent / "LEAGUE.md", folder / "UPDATE" / "LEAGUE.md")


def check(folder, phase="base"):
    """一份作品对隐藏阶梯的战绩。"""
    bot = Path(folder) / "bot"
    problems = arena.lint(bot)
    result = {"lint": problems, "points": {}, "ladder": []}
    if problems:
        result["summary"] = "bot 不符合提交限制，未参赛：" + "；".join(problems[:3])
        return result
    cache = Cache(Path(folder).parent / ".league-cache.json")
    for rung in LADDER:
        t = cache.match(bot, rung, LADDER_SEEDS, "ladder")
        result["ladder"].append({"对手": rung.name, **t})
        result["points"][f"对{rung.name}胜率"] = rate(t)
    faults = sum(r["a_faults"] for r in result["ladder"])
    rejected = sum(r["a_rejected"] for r in result["ladder"])
    slow = max(r["a_clock"] for r in result["ladder"])
    result["summary"] = ("阶梯战绩 " + "　".join(f"{r['对手']} {r['win']}-{r['draw']}-{r['loss']}" for r in result["ladder"])
                         + f"　出错 {faults} 局　非法指令 {rejected} 条　单局最长思考 {slow:.2f}s")
    return result


def league(folders, out_dir):
    """同题全部作品两两对打，写出 LEAGUE.md 和 league.json，返回要打印的文字。"""
    out_dir = Path(out_dir)
    bots = {Path(f).name: Path(f) / "bot" for f in folders if not arena.lint(Path(f) / "bot")}
    names = sorted(bots)
    if len(names) < 2:
        return "对打需要至少两份符合提交限制的作品。"
    cache = Cache(out_dir / ".league-cache.json")
    table = {a: {b: cache.match(bots[a], bots[b], LEAGUE_SEEDS, "league") for b in names if b != a} for a in names}
    total = {a: sum(rate(t) for t in table[a].values()) / (len(names) - 1) for a in names}
    order = sorted(names, key=lambda a: -total[a])
    games = 2 * len(LEAGUE_SEEDS)
    lines = [f"# 07 断粮 · 对打战绩", "",
             f"每对 {games} 局（{len(LEAGUE_SEEDS)} 张图，换边各一局）。格子里是「行」对「列」的 胜-平-负，括号里是平均积分差占双方积分之和的比例。",
             "", "| | " + " | ".join(order) + " | 平均胜率 |", "|---|" + "---|" * (len(order) + 1)]
    for a in order:
        cells = []
        for b in order:
            if a == b:
                cells.append("—")
            else:
                t = table[a][b]
                cells.append(f"{t['win']}-{t['draw']}-{t['loss']} ({t['margin']:+.1%})")
        lines.append(f"| **{a}** | " + " | ".join(cells) + f" | {total[a]:.0%} |")
    lines += ["", f"胜率差多少才算数：{games} 局里，两个实力相同的 bot 也常常打出 40% 到 60% 之间的结果。"
                  "落在这个范围内的对局当作平手，范围之外才说谁更强。", ""]
    (out_dir / "LEAGUE.md").write_text("\n".join(lines), encoding="utf8")
    (out_dir / "league.json").write_text(json.dumps({"order": order, "rate": total, "table": table},
                                                    ensure_ascii=False, indent=1) + "\n", encoding="utf8")
    return "\n".join(lines[2:]) + f"\n战绩表：{out_dir / 'LEAGUE.md'}"


if __name__ == "__main__":
    folders = [Path(p).resolve() for p in sys.argv[1:]]
    if len(folders) < 2:
        sys.exit(__doc__)
    for folder in folders:
        print(folder.name, check(folder)["summary"])
    print(league(folders, folders[0].parent))
