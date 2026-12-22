"""消融对照：固定工作量（不看时钟），结果与机器快慢无关，可逐位复现。
用法: python bench/ablation.py 种子范围 [--jobs 3] [--fleet f|r] [--split] [--out 结果.csv]"""
import argparse, csv, os, sys, time
from concurrent.futures import ProcessPoolExecutor
sys.dont_write_bytecode = True
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import fleet, solve

FULL = [60, 600]
VARIANTS = {                       # 名称: (集束计划, 改动)
    "完整方法": (FULL, {}),
    "去掉排序惩罚": (FULL, {"penalty": False}),
    "去掉对偶定价(价格全零)": (FULL, {"price": False}),
    "宽度减到1/4": ([60, 150], {}),
    "换价格再搜两次": (FULL + [600, 600], {}),
}
SPLIT = {                          # --split：总宽度同为 2400 时如何分配
    "完整方法": ([60] + [600] * 4, {}),
    "1次×2400": ([60, 2400], {}),
    "16次×150": ([60] + [150] * 16, {}),
}


def one(job):
    seed, red, name, split = job
    plan, change = (SPLIT if split else VARIANTS)[name]
    solve.Beam.idle = solve.PEN_IDLE * solve.SC if change.get("penalty", True) else 0
    solve.Beam.clash = solve.PEN_CLASH * solve.SC if change.get("penalty", True) else 0
    keep = solve.Prices.improve
    if not change.get("price", True):
        solve.Prices.improve = lambda self, *a, **k: None
    raw = fleet.generate(seed, red)
    t = time.process_time()
    try:
        routes, log = solve.search(solve.Case(raw), 0, plan)
    finally:
        solve.Prices.improve = keep
    return seed, name, fleet.evaluate(raw, routes)["profit"], time.process_time() - t


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("seeds"); ap.add_argument("--jobs", type=int, default=3)
    ap.add_argument("--fleet", choices="fr", default="f"); ap.add_argument("--out")
    ap.add_argument("--split", action="store_true")
    a = ap.parse_args()
    if a.split:
        VARIANTS = SPLIT
    lo, _, hi = a.seeds.partition("-")
    seeds = range(int(lo), int(hi or lo) + 1)
    jobs = [(s, a.fleet == "r", v, a.split) for s in seeds for v in VARIANTS]
    res, cpu = {}, dict.fromkeys(VARIANTS, 0.0)
    with ProcessPoolExecutor(a.jobs) as ex:
        for s, v, p, t in ex.map(one, jobs):
            res[s, v] = p
            cpu[v] += t
    base = {s: fleet.evaluate(c, fleet.baseline(c))["profit"] for s in seeds for c in [fleet.generate(s, a.fleet == "r")]}
    n = len(seeds)
    print(f"实例 {n} 个（种子 {a.seeds}，{'缩编' if a.fleet == 'r' else '常规'}），示范贪心平均 {sum(base.values()) / n:.1f}")
    for v in VARIANTS:
        d = [res[s, v] - res[s, "完整方法"] for s in seeds]
        print(f"  {v:14s} 平均 {sum(res[s, v] for s in seeds) / n:9.1f}  相对完整方法 {sum(d) / n:+8.1f}  更好/持平/更差 {sum(x > 0 for x in d)}/{sum(x == 0 for x in d)}/{sum(x < 0 for x in d)}  最差 {min(d):+d}  CPU {cpu[v] / n:.2f}s")
    if a.out:
        with open(a.out, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["seed", "greedy", *VARIANTS])
            w.writerows([s, base[s], *(res[s, v] for v in VARIANTS)] for s in seeds)
