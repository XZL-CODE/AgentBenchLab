"""同一台机器上串行复跑全部作品，记录每轮每例的净收益、耗时和错误，再汇总成表。

在仓库根目录运行，须在空闲的机器上：
  python3.11 runs/04-optimizer/_judge/2026-12-22/rounds.py run 结果.json [轮数，默认 3]
  python3.11 runs/04-optimizer/_judge/2026-12-22/rounds.py show 结果.json
每个种子上各份作品轮流跑，机器快慢的漂移对大家一样。判题用仓库里的 check.py 和 fleet.py。
"""
import importlib.util, json, pathlib, platform, sys, time
ROOT = pathlib.Path(__file__).resolve().parents[4]
spec = importlib.util.spec_from_file_location("check04", ROOT / "scenarios/04-optimizer/judge/check.py")
check = importlib.util.module_from_spec(spec); spec.loader.exec_module(check)
WORKS = sorted(p for p in (ROOT / "runs/04-optimizer").iterdir() if (p / "solve.py").is_file())
DENSE = (5360, 5182, 5323, 5669, 5799, 5071, 5806, 5925)
BOUND = json.loads((ROOT / "runs/04-optimizer/_regrade-py3.11/extra.json").read_text(encoding="utf8"))["拉格朗日上界"]["各例"]
SETS = {"验收": [(check.SEED + i, i >= 8) for i in range(12)], "高密度六船": [(s, False) for s in DENSE], "高密度四船": [(s, True) for s in DENSE]}


def run(target, rounds):
    code = {w.name: (w / "solve.py").read_bytes() for w in WORKS}
    rows, began = [], time.time()
    for r in range(rounds):
        for group, cases in SETS.items():
            if group == "高密度四船" and r:
                continue
            for k, (seed, reduced) in enumerate(cases):
                names = list(code)
                shift = (k + r) % len(names)
                for name in names[shift:] + names[:shift]:
                    c = check.run_case(code[name], seed, 3, reduced)
                    rows.append(dict(round=r + 1, group=group, work=name, seed=seed, valid=c["valid"], profit=c.get("profit", 0), baseline=c["baseline"],
                                     loose=c["upper_bound"], ms=c["elapsed_ms"], error=c.get("error", "")))
            pathlib.Path(target).write_text(json.dumps(dict(python=platform.python_version(), machine=platform.machine(), rows=rows), ensure_ascii=False), encoding="utf8")
            print(f"第 {r + 1} 轮 {group} 完成，累计 {time.time() - began:.0f} 秒", flush=True)


def show(source):
    data = json.loads(pathlib.Path(source).read_text(encoding="utf8")); rows = data["rows"]
    names = sorted({x["work"] for x in rows}); print("Python", data["python"], data["machine"])
    for group, cases in SETS.items():
        part = [x for x in rows if x["group"] == group]
        if not part:
            continue
        print(f"\n### {group}\n\n| 种子 | 贪心 | " + " | ".join(names) + " | 上界 |\n|---|---:|" + "---:|" * (len(names) + 1))
        first = {(x["seed"], x["work"]): x for x in part if x["round"] == 1}
        for seed, reduced in cases:
            got = [first[seed, n]["profit"] for n in names]
            print(f"| {seed} | {first[seed, names[0]]['baseline']} | " + " | ".join(f"**{g}**" if g == max(got) else str(g) for g in got) + f" | {BOUND.get(f'{seed}/{4 if reduced else 6}', '')} |")
        total = {n: sum(first[s, n]["profit"] for s, _ in cases) for n in names}
        bound = sum(BOUND.get(f"{s}/{4 if red else 6}", 0) for s, red in cases)
        print(f"| 合计 | {sum(first[s, names[0]]['baseline'] for s, _ in cases)} | " + " | ".join(str(total[n]) for n in names) + f" | {bound or ''} |")
        if bound:
            print("| 占上界 | | " + " | ".join(f"{100 * total[n] / bound:.2f}%" for n in names) + " | |")
        for n in names:
            mine = [x for x in part if x["work"] == n]; ms = [x["ms"] for x in mine]
            by = {}
            for x in mine:
                by.setdefault(x["seed"], []).append(x["profit"])
            moved = {s: v for s, v in by.items() if len(set(v)) > 1}
            worst = max(((max(v) - min(v)) / max(v) for v in moved.values()), default=0)
            print(f"- {n}：{len(mine)} 次，无效 {sum(not x['valid'] for x in mine)}，平均 {sum(ms) / len(ms) / 1000:.2f} 秒，最长 {max(ms) / 1000:.2f} 秒；轮间收益有变动的 {len(moved)} 例，最大 {100 * worst:.2f}%"
                  + "".join(f"；种子 {x['seed']} {x['error']}" for x in mine if x["error"]))


if __name__ == "__main__":
    if sys.argv[1] == "run":
        run(sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 3)
    show(sys.argv[2])
