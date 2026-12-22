"""精确凸包检查（纯整数）。

命题：若目标 t 在“与 H1 吻合的测点”的凸包内，则任何包含 t 的半空间都至少包含一个已吻合测点。
所以，任何方向、任何阈值的单一半空间型例外，只要在其内部处处改变读数且影响 t，就必然已被测到。
"""
import sys, pathlib, itertools
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "analysis"))
from check import h1

def facets(P):
    """返回 (n, c) 列表，凸包 = {p : n·p <= c}。暴力枚举三点平面，整数精确。"""
    out = set()
    for a, b, c in itertools.combinations(P, 3):
        u = (b[0]-a[0], b[1]-a[1], b[2]-a[2]); v = (c[0]-a[0], c[1]-a[1], c[2]-a[2])
        n = (u[1]*v[2]-u[2]*v[1], u[2]*v[0]-u[0]*v[2], u[0]*v[1]-u[1]*v[0])
        if n == (0, 0, 0): continue
        k = n[0]*a[0]+n[1]*a[1]+n[2]*a[2]
        pos = neg = False
        for p in P:
            d = n[0]*p[0]+n[1]*p[1]+n[2]*p[2]-k
            if d > 0: pos = True
            elif d < 0: neg = True
            if pos and neg: break
        if pos and neg: continue
        if pos: n = tuple(-q for q in n); k = -k
        out.add((n, k))
    return out

def inside(F, t): return all(n[0]*t[0]+n[1]*t[1]+n[2]*t[2] <= k for n, k in F)

if __name__ == "__main__":
    from probe import request
    tg = [tuple(t) for t in request("targets")["targets"]]
    ok = [tuple(r["point"]) for r in request("history")["history"] if h1(*r["point"]) == r["value"]]
    extra = [tuple(int(v) for v in a.split(",")) for a in sys.argv[1:]]   # 假想追加的点
    F = facets(ok + extra)
    out = [t for t in tg if not inside(F, t)]
    print(f"吻合测点 {len(ok)} + 假想 {len(extra)}；凸包面 {len(F)}；目标在凸包内 {len(tg)-len(out)}/{len(tg)}")
    print("凸包外目标:", out)
