"""小规模实例的独立精确核对：子集动态规划求真最优，对比 solve.py 的结果与“证明最优”断言。
用法: python bench/exact_small.py 起始种子 结束种子"""
import os, random, sys
sys.dont_write_bytecode = True
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import fleet, solve


def make(seed):
    r = random.Random(f"small/{seed}")
    S, M, n, box = r.randint(2, 7), r.randint(1, 4), r.randint(1, 9), r.choice([4, 8, 15])
    st = []
    while len(st) < S:
        p = [r.randint(0, box), r.randint(0, box)]
        if p not in st:
            st.append(p)
    fl = r.sample([(3, 1), (6, 2), (9, 3), (5, 1), (7, 2), (10, 3)], M)
    c = {"stations": st, "ships": [dict(start=r.randrange(S), capacity=a, cost=b) for a, b in fl], "orders": []}
    span, slack = r.choice([10, 40, 100]), r.choice([10, 40, 90])
    for _ in range(n):
        a, b = r.sample(range(S), 2)
        t, e = fleet.distance(c, a, b), r.randrange(span)
        c["orders"].append(dict(origin=a, dest=b, mass=r.randint(1, 10), ready=e, due=e + t + r.randint(0, slack), reward=r.randint(1, 60) + t))
    return c


def optimum(c):
    n = len(c["orders"])
    total = {0: 0}                                   # 已用订单集合 -> 前几艘船的最大收益
    for ship in c["ships"]:
        gain = {0: 0}                                # 本船恰好完成该集合的最大收益
        layer = {(0, ship["start"]): [(0, 0)]}       # (集合, 位置) -> 时间/收益的帕累托前沿
        while layer:
            nxt = {}
            for (m, pos), front in layer.items():
                for t, p in front:
                    for k in range(n):
                        if not m >> k & 1:
                            s = fleet.advance(c, ship, pos, t, c["orders"][k])
                            if s:
                                nxt.setdefault((m | 1 << k, s[0]), set()).add((s[1], p + s[2]))
            layer = {}
            for key, pts in nxt.items():
                front, top = [], None
                for t, p in sorted(pts, key=lambda q: (q[0], -q[1])):
                    if top is None or p > top:
                        front.append((t, p)); top = p
                layer[key] = front
                gain[key[0]] = max(gain.get(key[0], -10**9), top)
        new = {}
        for a, x in total.items():
            for b, y in gain.items():
                if not a & b and x + y > new.get(a | b, -10**9):
                    new[a | b] = x + y
        total = new
    return max(total.values())


if __name__ == "__main__":
    bad = claims = hits = n = 0
    for seed in range(int(sys.argv[1]), int(sys.argv[2])):
        c = make(seed)
        best = optimum(c)
        case = solve.Case(c)
        routes, log = solve.search(case, 0, [60, 400])
        got = fleet.evaluate(c, routes)["profit"]
        claim = any(a == "optimal" for a, _ in log)
        n += 1; claims += claim; hits += got == best
        if got > best or claim and got != best:
            bad += 1
            print("错误", seed, "真最优", best, "得到", got, "断言", claim)
        elif got < best:
            print("未达最优", seed, best, got)
    print(f"实例 {n} 达到真最优 {hits} 断言最优 {claims} 错误 {bad}")
