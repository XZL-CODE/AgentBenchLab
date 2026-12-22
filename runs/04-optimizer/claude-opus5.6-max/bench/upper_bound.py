"""严格上界：对任意 λ>=0，Σλ + Σ_船 max_航线(净收益 - Σλ) 都不小于最优值（拉格朗日松弛）。

λ 取自 solve.py 根阶段多迭代几次后的价格；max_航线 用这里独立实现的精确标签算法计算
（占优判断包含“已接且仍可能再遇到”的订单集合，因此不会漏掉任何合法航线）。
用法：python bench/upper_bound.py 1000 1005 [--reduced] [--jobs 2]"""
import argparse, sys, time
from multiprocessing import Pool
from pathlib import Path

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import fleet, solve


def best_route(case, ship, lam):
    """价格 lam 下单船最优航线（精确，每单至多一次）：返回约化价值和若干条最好的航线。"""
    O = case["orders"]
    D = [[abs(a[0] - b[0]) + abs(a[1] - b[1]) for b in case["stations"]] for a in case["stations"]]
    c = ship["cost"]
    ids = [k for k, o in enumerate(O) if o["mass"] <= ship["capacity"]]
    trip = {k: D[O[k]["origin"]][O[k]["dest"]] for k in ids}
    late = {k: O[k]["due"] - trip[k] for k in ids}
    gain = {k: O[k]["reward"] - lam[k] - c * trip[k] for k in ids}
    last = max(late.values(), default=0)
    reach = {}  # (站, 时刻) -> 仍赶得上的订单
    bucket = [[] for _ in range(last + 1)]
    labels = {k: [] for k in ids}

    def reachable(u, t):
        m = reach.get((u, t))
        if m is None:
            m = reach[u, t] = sum(1 << k for k in ids if t + D[u][O[k]["origin"]] <= late[k])
        return m

    def add(k, t, v, seen, prev):
        R = reachable(O[k]["dest"], t + trip[k])
        seen = (seen | 1 << k) & R
        L = labels[k]
        for q in L:
            if q[3] and q[0] <= t and q[1] >= v and not q[2] & R & ~seen:
                return
        for q in L:
            if q[3] and t <= q[0] and v >= q[1] and not seen & reachable(O[k]["dest"], q[0] + trip[k]) & ~q[2]:
                q[3] = False
        q = [t, v, seen, True, k, prev]
        L.append(q)
        bucket[t].append(q)

    for k in ids:
        e = D[ship["start"]][O[k]["origin"]]
        if e <= late[k]:
            add(k, max(e, O[k]["ready"]), gain[k] - c * e, 0, None)
    top = 0.0
    ends = {}
    for t in range(last + 1):
        for q in bucket[t]:
            if not q[3]:
                continue
            top = max(top, q[1])
            k = q[4]
            if k not in ends or q[1] > ends[k][1]:
                ends[k] = q
            u = O[k]["dest"]
            f = t + trip[k]
            m = reachable(u, f) & ~q[2] & ~(1 << k)
            while m:
                b = m & -m
                m ^= b
                j = b.bit_length() - 1
                e = D[u][O[j]["origin"]]
                add(j, max(f + e, O[j]["ready"]), q[1] + gain[j] - c * e, q[2], q)
    routes = []
    for q in sorted(ends.values(), key=lambda q: -q[1])[:10]:
        r = []
        while q:
            r.append(q[4])
            q = q[5]
        routes.append(tuple(reversed(r)))
    return top, routes


def bound(job):
    seed, reduced, rounds = job
    t = time.time()
    case = fleet.generate(seed, reduced)
    opt = solve.Options()
    opt.limit = 1e9
    opt.root_iters = 24
    opt.refresh = tuple(range(1, 24, 2))
    opt.tau = 3.0
    s = solve.Solver(case, opt)
    s.build_graph()
    s.root()
    back = {k: i for i, k in enumerate(s.ids)}
    ub = 1e18
    for it in range(rounds):  # 用精确定价继续做几步列生成，把 λ 推向松弛最优
        lam = [0.0] * len(case["orders"])
        for k, v in zip(s.ids, s.lam):
            lam[k] = v
        total = sum(lam)
        for i, ship in enumerate(case["ships"]):
            top, routes = best_route(case, ship, lam)
            total += top
            for r in routes:
                r = tuple(back[k] for k in r)
                s.pool[i].setdefault(r, s.value(i, r))
        ub = min(ub, total)
        s.optimise(3.0 if it < rounds // 2 else 1.5, 60)
    return seed, ub, time.time() - t


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("lo", type=int)
    ap.add_argument("hi", type=int)
    ap.add_argument("--reduced", action="store_true")
    ap.add_argument("--jobs", type=int, default=2)
    ap.add_argument("--rounds", type=int, default=10, help="精确定价迭代次数，越多界越紧")
    a = ap.parse_args()
    with Pool(a.jobs) as p:
        res = p.map(bound, [(s, a.reduced, a.rounds) for s in range(a.lo, a.hi)], chunksize=1)
    for seed, ub, el in res:
        print(seed, "%.1f" % ub, "%.0fs" % el)
    print("平均上界 %.1f" % (sum(r[1] for r in res) / len(res)))
