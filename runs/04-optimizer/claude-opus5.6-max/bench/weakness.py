"""让方法吃亏的情形：改变实例生成参数，与“只退火、同样 2.45 秒 CPU”比较。

用法：python bench/weakness.py [--seeds 6] [--jobs 2]"""
import argparse, random, statistics as st, sys, time
from multiprocessing import Pool
from pathlib import Path

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import fleet, solve
from ablation import AnnealOnly


def make(seed, grid=30, orders=135, slack=65, horizon=250):
    """与 fleet.generate 同样的规则，只是放开几个常数。"""
    r = random.Random(f"weak/{seed}")
    points = []
    while len(points) < 16:
        p = [r.randint(0, grid), r.randint(0, grid)]
        if p not in points:
            points.append(p)
    ships = [dict(start=r.randrange(16), capacity=c, cost=f) for c, f in [(3, 1), (6, 2), (9, 3), (5, 1), (7, 2), (10, 3)]]
    case = dict(stations=points, ships=ships, orders=[])
    for _ in range(orders):
        a, b = r.sample(range(16), 2)
        t = fleet.distance(case, a, b)
        s = r.randrange(horizon)
        m = r.randint(1, 10)
        case["orders"].append(dict(origin=a, dest=b, mass=m, ready=s, due=s + t + r.randint(4, slack),
                                   reward=r.randint(25, 145) + m * 8 + t * 2))
    return case


KINDS = {
    "标准规则": {},
    "短途密集（坐标 0–10）": dict(grid=10),
    "超宽时间窗（松弛至 250）": dict(slack=250),
    "270 单": dict(orders=270),
    "400 单（强制走完整方法）": dict(orders=400),
}


def job(a):
    kind, seed, plain = a
    case = make(seed, **KINDS[kind])
    opt = solve.Options()
    t = time.process_time()
    clock = lambda: time.process_time() - t
    if plain:
        opt.budget = opt.limit - 0.25
        s = AnnealOnly(case, opt, clock)
    else:
        opt.max_relax = opt.max_split = 10 ** 9  # 关掉自动切换，专看完整方法本身
        s = solve.Solver(case, opt, clock)
    s.run()
    return fleet.evaluate(case, [[s.ids[k] for k in r] for r in s.routes])["profit"]


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", type=int, default=6)
    ap.add_argument("--jobs", type=int, default=2)
    a = ap.parse_args()
    todo = [(k, s, p) for k in KINDS for s in range(a.seeds) for p in (False, True)]
    with Pool(a.jobs) as p:
        res = dict(zip(todo, p.map(job, todo, chunksize=1)))
    for k in KINDS:
        x = [res[k, s, False] for s in range(a.seeds)]
        y = [res[k, s, True] for s in range(a.seeds)]
        print("%-16s 完整方法 %.0f  只退火 %.0f  差 %+.1f%%（%d/%d 例占优）" % (
            k, st.mean(x), st.mean(y), 100 * (sum(x) / sum(y) - 1), sum(p > q for p, q in zip(x, y)), a.seeds))
