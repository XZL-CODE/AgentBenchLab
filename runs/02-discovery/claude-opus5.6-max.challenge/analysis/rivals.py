"""竞争假设清点：只用前 N 条记录时，还有多少种写法能精确解释全部读数？

用法: python analysis/rivals.py                         各阶段汇总，约 20 秒
      python analysis/rivals.py --stress                压力测试：允许第三条折线，方向放宽到 13 个，约 5 秒
      python analysis/rivals.py --at N "x,y,z" ...      只看第 N 条之后的状态，并比较候选点能排除多少竞争解
四个假设类，系数一律为整数：
  旧式   C + A*vk + P*min(vi,vj) + Q*max(vi,vj) + D*max(0, vm-T)，变量角色可任意置换（|系数| <= 30）
  基本   线性 + 至多两条折线 max(0, u-s)，u 取 13 个 {-1,0,1} 方向，s 任意
  扩展   同上，非线性项换成大库：复合折线、阶跃、同余、二次项；另加系数 <=3 的一般方向折线
  三折线 线性 + x=y 折线 + 另两条折线（单变量或两两差）
只用免费的 targets / history。
"""
import sys, pathlib, itertools, random
from multiprocessing import Pool
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "analysis"))
from decode import library, decode, value, show, solve, null_rows, projector, gcd  # noqa: E402
from laws import h2  # noqa: E402

DMAX, LMAX = 20, 30
_r = random.Random(3); REF = [tuple(_r.randint(-30, 30) for _ in range(3)) for _ in range(80)]  # 判断两个解是否同一函数


def narrow(H, cmax=30):
    """旧公式只换数字、换变量角色。返回解的列表。"""
    out = []
    for k in range(3):
        i, j = [a for a in range(3) if a != k]
        rows = [[1, p[k], min(p[i], p[j]), max(p[i], p[j])] for p, _ in H]
        for m in range(3):
            for T in range(-30, 30):
                ramp = [max(0, p[m] - T) for p, _ in H]
                for D in range(-cmax, cmax + 1):
                    if D == 0 and (m or T > -30): continue
                    s = solve(rows, [v - D*r for (_, v), r in zip(H, ramp)])
                    if s and all(a.denominator == 1 and abs(a) <= cmax for a in s[1:]) and s[0].denominator == 1:
                        out.append((tuple(map(int, s)), "xyz"[k], "xyz"[m], T, D))
    return out


def general(pts, K=3):
    lib = []
    for u in itertools.product(range(-K, K + 1), repeat=3):
        if not any(u) or next(c for c in u if c) < 0 or gcd(gcd(abs(u[0]), abs(u[1])), abs(u[2])) != 1: continue
        vs = [sum(a*b for a, b in zip(u, p)) for p in pts]
        for s in range(min(vs), max(vs)):      # 其余阈值在测点上看不出折线，见 risk.py 的越界量
            lib.append((f"max(0,({u[0]},{u[1]},{u[2]})·p{-s:+d})", lambda p, u=u, s=s: max(0, u[0]*p[0] + u[1]*p[1] + u[2]*p[2] - s)))
    return lib


def simple_atoms():
    F = {}
    for i in range(3):
        for s in range(-30, 30): F[f"max(0,{'xyz'[i]}{-s:+d})"] = lambda p, i=i, s=s: max(0, p[i] - s)
    for i, j in ((0, 1), (0, 2), (1, 2)):
        for s in range(-59, 60): F[f"max(0,{'xyz'[i]}-{'xyz'[j]}{-s:+d})"] = lambda p, i=i, j=j, s=s: max(0, p[i] - p[j] - s)
    return F


CREASE = lambda p: max(0, p[0] - p[1])
CAP = lambda p: max(0, p[2] - 17)


def three(H, F, fixed=CREASE, d0s=range(-15, 16)):
    """线性 + d0*fixed + 另两条取自 F 的折线。返回 [(描述, 函数)]。对每个 d0 做哈希配对，再精确求解。"""
    pts = [p for p, _ in H]; vals = [v for _, v in H]
    dot, visible = projector(null_rows([[1]*len(pts)] + [[p[i] for p in pts] for i in range(3)])); W = {}
    for n, f in F.items():
        v = [f(p) for p in pts]
        if visible(v): W.setdefault(dot(v), []).append(n)
    r = dot(vals); C = dot([fixed(p) for p in pts]); D = [d for d in range(-12, 13) if d]; tab = {}
    for w in W:
        for d in D: tab.setdefault(tuple(d*a for a in w), []).append((w, d))
    out = []
    for d0 in d0s:
        rr = tuple(a - d0*b for a, b in zip(r, C))
        for w in W:
            for d in D:
                for w2, d2 in tab.get(tuple(a - d*b for a, b in zip(rr, w)), ()):
                    if w2 < w: continue
                    for a, b in itertools.product(W[w], W[w2]):
                        if w2 == w and b <= a: continue
                        s = solve([[1, *p] for p in pts], [v - d0*fixed(p) - d*F[a](p) - d2*F[b](p) for v, p in zip(vals, pts)])
                        if s and all(q.denominator == 1 and abs(q) <= 15 for q in s[1:]):
                            s = tuple(map(int, s))
                            out.append((f"{s[0]} {s[1]:+d}x {s[2]:+d}y {s[3]:+d}z {d0:+d}*固定折线 {d:+d}*{a} {d2:+d}*{b}",
                                        lambda p, s=s, d0=d0, a=a, d=d, b=b, d2=d2: s[0] + s[1]*p[0] + s[2]*p[1] + s[3]*p[2] + d0*fixed(p) + d*F[a](p) + d2*F[b](p)))
    return out


def _stress(a):
    """压力测试的一个分片：固定折线 + 任意两条 13 方向折线，用全部记录。"""
    which, d0s = a; from probe import request
    H = [(tuple(r["point"]), r["value"]) for r in request("history")["history"]]; tg = [tuple(t) for t in request("targets")["targets"]]
    fs = three(H, dict(library(maxs=88)), {"x=y": CREASE, "z>17": CAP}[which], d0s)
    return [(sum(f(q) != h2(*q) for q in tg), which, n, [(tg.index(q) + 1, h2(*q), f(q)) for q in tg if f(q) != h2(*q)]) for n, f in fs]


def stage(N, detail=False):
    from probe import request
    H = [(tuple(r["point"]), r["value"]) for r in request("history")["history"]][:N]
    tg = [tuple(t) for t in request("targets")["targets"]]; pts = [p for p, _ in H]; vals = [v for _, v in H]; want = [h2(*q) for q in tg]
    res = {"N": N}
    if N <= 5: res["旧式"] = len(narrow(H))
    if N < 7: return res, []
    B = library(); E = library(True); G = general(pts); F = dict(B + E + G)
    sb = decode(pts, vals, B, DMAX, True, LMAX); se = decode(pts, vals, E, DMAX, True, LMAX) + decode(pts, vals, G, DMAX, True, LMAX)
    U = {}
    for s in sb + se: U.setdefault(tuple(value(s, q, F) for q in tg + REF), s)
    res["基本解"] = [show(s) for s in sb] if len(sb) <= 3 else len(sb)
    res["全部两项解"] = len(sb) + len(se); res["不同函数"] = len(U); res["不同目标预测"] = len({k[:40] for k in U})
    if N >= 9:
        fs = [f for _, f in three(H, simple_atoms())]; P = {tuple(f(q) for q in tg) for f in fs}
        res["三折线解"] = len(fs); res["会改动目标的三折线解"] = sum(any(f(q) != w for q, w in zip(tg, want)) for f in fs)
        res["受影响目标"] = sum(any(p[i] != want[i] for p in P) for i in range(40))
    return res, [(lambda p, s=s: value(s, p, F)) for s in U.values()] if detail else []


def _stage(N): return stage(N)[0]


if __name__ == "__main__":
    a = sys.argv[1:]
    if a and a[0] == "--at":
        res, U = stage(int(a[1]), True); print(res)
        for c in a[2:]:
            p = tuple(int(v) for v in c.split(",")); print(f"   {p}: 若新规律成立，读数应为 {h2(*p)}，竞争函数由 {len(U)} 个减到 {sum(f(p) == h2(*p) for f in U)} 个")
    elif a and a[0] == "--stress":
        jobs = [("x=y", list(range(k, 16, 6))) for k in range(-15, -9)] + [("z>17", list(range(k, 13, 5))) for k in range(-12, -7)]
        with Pool(4) as pool: R = sum(pool.map(_stress, jobs, chunksize=1), [])
        print(f"与全部读数吻合的三折线写法 {len(R)} 个，其中会改动目标的 {sum(k > 0 for k, *_ in R)} 个：")
        for k, which, n, ch in sorted(R, key=lambda r: -r[0]):
            if k: print(f"   [固定折线 {which}] {n}\n      改动 {k} 个目标 (序号, 本报告预测, 该写法预测): {ch}")
    else:
        from probe import request
        n = request("history")["used"]
        with Pool(4) as pool:
            for r in pool.imap(_stage, [k for k in (4, 7, 8, 9, 10, 11, 13, 14, 15) if k <= n], chunksize=1): print(r)
