"""方法的弱点：把每单的松弛时间放大若干倍（其余与生成器一致），看收益、与可证上界的差距如何恶化。
用法: python bench/weakness.py 种子范围 [--jobs 3]   每例限时 2.2 秒（与正式运行相同的自适应流程）"""
import argparse, os, sys, time
from concurrent.futures import ProcessPoolExecutor
sys.dont_write_bytecode = True
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import fleet, solve


def one(job):
    seed, factor = job
    raw = fleet.generate(seed)
    for o in raw["orders"]:
        trip = fleet.distance(raw, o["origin"], o["dest"])
        o["due"] = o["ready"] + trip + factor * (o["due"] - o["ready"] - trip)
    case = solve.Case(raw)
    routes, log = solve.search(case, time.perf_counter() + 2.2)
    ships, inf = [solve.Ship(case, i) for i in range(case.M)], float("inf")
    for sh in ships:
        sh.stop = inf
    p = solve.Prices(case)
    p.improve([solve.Ship(case, i, solve.GRAIN) for i in range(case.M)], 8, .12, .017, inf)
    p.improve(ships, 24, .017, .0012, inf)
    bound = (sum(p.pi) + sum(sh.dp(p.pi) for sh in ships)) // solve.SC
    return factor, fleet.evaluate(raw, routes)["profit"], fleet.evaluate(raw, fleet.baseline(raw))["profit"], bound


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("seeds"); ap.add_argument("--jobs", type=int, default=3)
    a = ap.parse_args()
    lo, _, hi = a.seeds.partition("-")
    factors = (1, 2, 4, 8)
    with ProcessPoolExecutor(a.jobs) as ex:
        res = list(ex.map(one, [(s, f) for f in factors for s in range(int(lo), int(hi or lo) + 1)]))
    for f in factors:
        r = [x for x in res if x[0] == f]
        n = len(r)
        p, b, u = (sum(x[k] for x in r) / n for k in (1, 2, 3))
        print(f"松弛×{f}: 本方法 {p:.0f}  示范 {b:.0f}  提升 {100 * (p / b - 1):.1f}%  可证上界 {u:.0f}  距上界 {100 * (1 - p / u):.1f}%")
