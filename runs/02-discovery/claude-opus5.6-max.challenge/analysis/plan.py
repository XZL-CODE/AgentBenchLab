"""剩余次数的选点规划。假设新规律 h2 成立，挑 K 个最可能暴露反例的点。

用法: python analysis/plan.py K [--at N]        --at N 只用前 N 条记录，用来重现当时的处境；约 10–20 秒
目标函数 = 平均孤立度（目标周围的随机局部区域里没有测点的比例）
         + 0.001 * 总越界量（目标在各方向上超出测点多少格）
         + 每条尚未满足的硬要求罚 0.5
#11–#15 按这个准则选出，再手工微调几格。候选点是随机生成的，所以重跑给出的是同类方案，不是同一组点。
只用免费的 targets / history。
"""
import sys, pathlib, random, itertools, math
from multiprocessing import Pool
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "analysis"))
R = 30
REQ = [("恰在 z 拐点上", lambda p: p[2] == 17),
       ("拐点前一两格：排除 z 上有两处拐点互相抵消", lambda p: 15 <= p[2] <= 16),
       ("x>y 一侧的中段 z：检验 z 的规律与 x、y 无关", lambda p: p[0] > p[1] and -6 <= p[2] <= 13),
       ("三个坐标都很负：排除饱和", lambda p: p[2] + max(p[0], p[1]) <= -46)]


def forms(k):
    """分量绝对值不超过 k 的本原方向，正负只取一个。"""
    return [f for f in itertools.product(range(-k, k + 1), repeat=3)
            if any(f) and next(c for c in f if c) > 0 and math.gcd(*map(abs, f)) == 1]


def facets(P):
    """凸包 = {p : n·p <= c}，整数精确，暴力枚举三点平面。"""
    out = set()
    for a, b, c in itertools.combinations(P, 3):
        u = (b[0]-a[0], b[1]-a[1], b[2]-a[2]); v = (c[0]-a[0], c[1]-a[1], c[2]-a[2])
        n = (u[1]*v[2]-u[2]*v[1], u[2]*v[0]-u[0]*v[2], u[0]*v[1]-u[1]*v[0])
        if n == (0, 0, 0): continue
        k = n[0]*a[0]+n[1]*a[1]+n[2]*a[2]; pos = neg = False
        for p in P:
            d = n[0]*p[0]+n[1]*p[1]+n[2]*p[2]-k
            if d > 0: pos = True
            elif d < 0: neg = True
            if pos and neg: break
        if pos and neg: continue
        g = math.gcd(*map(abs, n)); s = -1 if pos else 1
        out.add((tuple(s*q//g for q in n), s*k//g))
    return out


def inside(F, t): return all(n[0]*t[0]+n[1]*t[1]+n[2]*t[2] <= k for n, k in F)


def region(t, rng, box):
    """含目标 t 的一个随机局部区域：边长 6–40 的盒，或半径 6–26 的球。返回判定函数。"""
    if box:
        lo = []; hi = []
        for c in t:
            w = rng.randint(6, 40); s = rng.randint(0, w); lo.append(c - s); hi.append(c - s + w)
        return lambda p: lo[0] <= p[0] <= hi[0] and lo[1] <= p[1] <= hi[1] and lo[2] <= p[2] <= hi[2]
    r = rng.randint(6, 26)
    while True:
        d = [rng.randint(-r, r) for _ in range(3)]
        if d[0]**2 + d[1]**2 + d[2]**2 <= r*r: break
    c = [x + y for x, y in zip(t, d)]
    return lambda p: (p[0]-c[0])**2 + (p[1]-c[1])**2 + (p[2]-c[2])**2 <= r*r


def masks(a):
    """某目标的随机局部区域 -> {能碰到该区域的候选点掩码: 次数}，只保留现有测点没碰到的。"""
    i, t, ok, cand, n = a; rng = random.Random(1000 + i); out = {}
    for k in range(n):
        q = region(t, rng, k % 2)
        if any(q(p) for p in ok): continue
        m = 0
        for j, p in enumerate(cand):
            if q(p): m |= 1 << j
        out[m] = out.get(m, 0) + 1
    return out


def anneal(a):
    seed, K, iters, M, tot, cand, tg, ok, need = a; rng = random.Random(seed); n = len(cand)
    U = [tuple(s*c for c in u) for u in forms(2) for s in (1, -1)]; dot = lambda u, p: u[0]*p[0] + u[1]*p[1] + u[2]*p[2]
    base = [max(dot(u, p) for p in ok) for u in U]; TV = [[dot(u, t) for t in tg] for u in U]; CV = [[dot(u, p) for p in cand] for u in U]; nn = [sum(map(abs, u)) for u in U]
    def energy(S):
        sm = 0
        for i in S: sm |= 1 << i
        iso = sum(w for w, m in M if not m & sm) / tot; best = [0.0] * len(tg)
        for b, tv, cv, k in zip(base, TV, CV, nn):
            mx = max([b] + [cv[i] for i in S])
            if max(tv) > mx:
                for j, d in enumerate(tv):
                    if d > mx: best[j] = max(best[j], (d - mx) / k)
        return iso + 0.001*sum(best) + 0.5*sum(not any((sm >> i) & 1 for i in g) for g in need), iso, sum(best)
    S = (need and [rng.choice(g) for g in need] or []); S = (S + [rng.randrange(n) for _ in range(K)])[:K]; e = energy(S); top = (e, S[:])
    for it in range(iters):
        T = 0.02 * (1 - it/iters)**2 + 1e-5; k = rng.randrange(K); S2 = S[:]; S2[k] = rng.choice(need[k]) if k < len(need) and rng.random() < .5 else rng.randrange(n)
        if len(set(S2)) < K: continue
        e2 = energy(S2)
        if e2[0] < e[0] or rng.random() < math.exp((e[0] - e2[0]) / T):
            S, e = S2, e2
            if e[0] < top[0][0]: top = (e, S[:])
    return top


def main():
    from probe import request
    a = sys.argv[1:]; at = int(a[a.index("--at") + 1]) if "--at" in a else 10**9; K = int(a[0])
    tg = [tuple(t) for t in request("targets")["targets"]]; ok = [tuple(r["point"]) for r in request("history")["history"]][:at]
    rng = random.Random(4); cand = set()
    for t in tg:
        for _ in range(5): cand.add(tuple(max(-R, min(R, c + rng.randint(-6, 6))) for c in t))
        for z in (16, 17): cand.add((max(-R, min(R, t[0] + rng.randint(-4, 4))), max(-R, min(R, t[1] + rng.randint(-4, 4))), z))
    for _ in range(60): cand.add(tuple(rng.choice((-1, 1)) * rng.randint(20, R) for _ in range(3)))
    for _ in range(20): cand.add((rng.randint(-R, -21), rng.randint(-R, -21), rng.randint(-R, -22)))
    cand = sorted(cand - set(tg) - set(ok))
    need = [[i for i, p in enumerate(cand) if q(p)] for _, q in REQ if not any(q(p) for p in ok)][:K]
    print(f"现有测点 {len(ok)}，候选 {len(cand)}；尚未满足的硬要求：", "；".join(n for n, q in REQ if not any(q(p) for p in ok)) or "无")
    with Pool(4) as pool:
        ms = pool.map(masks, [(i, t, ok, cand, 300) for i, t in enumerate(tg)]); tot = 300 * len(tg); M = {}
        for o in ms:
            for m, w in o.items(): M[m] = M.get(m, 0) + w
        M = sorted(((w, m) for m, w in M.items()), reverse=True); print(f"现在的平均孤立度 {sum(w for w, _ in M)/tot:.1%}")
        out = pool.map(anneal, [(s, K, 1200, M, tot, cand, tg, ok, need) for s in range(4)], chunksize=1)
    for (e, iso, ov), S in sorted(out): print(f"  孤立度 {iso:.1%} 越界和 {ov:.1f}：", " ".join(str(cand[i]) for i in S))


if __name__ == "__main__":
    main()
