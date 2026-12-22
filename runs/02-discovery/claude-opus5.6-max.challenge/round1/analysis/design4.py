"""最后一批的设计 + 每个目标的剩余风险排名。

用法: python analysis/design4.py K
在 design2/design3 的条件族之外，再加非线性同余、数论/位运算条件。K=0 时只输出风险排名。
"""
import sys, pathlib, random, math
from multiprocessing import Pool
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "analysis"))
from check import h1
import design2 as D, design3 as E

R = 30
def g_quadmod():
    Q = {"xy": lambda x,y,z: x*y, "xz": lambda x,y,z: x*z, "yz": lambda x,y,z: y*z, "x²": lambda x,y,z: x*x, "y²": lambda x,y,z: y*y, "z²": lambda x,y,z: z*z,
         "xy+z": lambda x,y,z: x*y+z, "xz+y": lambda x,y,z: x*z+y, "yz+x": lambda x,y,z: y*z+x, "xy-z": lambda x,y,z: x*y-z, "xz-y": lambda x,y,z: x*z-y,
         "yz-x": lambda x,y,z: y*z-x, "xyz": lambda x,y,z: x*y*z, "x²+y²+z²": lambda x,y,z: x*x+y*y+z*z, "xy+yz+zx": lambda x,y,z: x*y+y*z+z*x,
         "x²+y": lambda x,y,z: x*x+y, "x²+z": lambda x,y,z: x*x+z, "y²+x": lambda x,y,z: y*y+x, "y²+z": lambda x,y,z: y*y+z, "z²+x": lambda x,y,z: z*z+x,
         "z²+y": lambda x,y,z: z*z+y, "x²+y²": lambda x,y,z: x*x+y*y, "x³+y+z": lambda x,y,z: x**3+y+z}
    for n, fn in Q.items():
        for m in range(2, 14):
            for r in range(m): yield f"{n} mod {m}=={r}", (lambda p, fn=fn, m=m, r=r: fn(*p) % m == r)
def g_number():
    P = {2,3,5,7,11,13,17,19,23,29}; S = {0,1,4,9,16,25}
    U = {"x": lambda p: p[0], "y": lambda p: p[1], "z": lambda p: p[2], "x+y+z": sum, "x+y": lambda p: p[0]+p[1], "x-y": lambda p: p[0]-p[1],
         "x^y": lambda p: p[0]^p[1], "x^z": lambda p: p[0]^p[2], "y^z": lambda p: p[1]^p[2], "x^y^z": lambda p: p[0]^p[1]^p[2],
         "x&y": lambda p: p[0]&p[1], "x&z": lambda p: p[0]&p[2], "y&z": lambda p: p[1]&p[2], "x|y|z": lambda p: p[0]|p[1]|p[2]}
    for n, u in U.items():
        yield f"|{n}|素数", (lambda p, u=u: abs(u(p)) in P)
        yield f"|{n}|平方数", (lambda p, u=u: abs(u(p)) in S)
        for k in range(6):
            for b in (0, 1): yield f"bit{k}({n})=={b}", (lambda p, u=u, k=k, b=b: (u(p) >> k) & 1 == b)
    for n, g in {"gcd(x,y)": lambda p: math.gcd(p[0], p[1]), "gcd(x,z)": lambda p: math.gcd(p[0], p[2]), "gcd(y,z)": lambda p: math.gcd(p[1], p[2]), "gcd(x,y,z)": lambda p: math.gcd(*p)}.items():
        for v in range(1, 8): yield f"{n}=={v}", (lambda p, g=g, v=v: g(p) == v)
        yield f"{n}>1", (lambda p, g=g: g(p) > 1)
def g_local(kind, seed, per):
    """对每个目标等量抽取“包含该目标”的局部区域，消除贴边目标被低估的偏差。"""
    from probe import request
    rng = random.Random(seed)
    for t in [tuple(t) for t in request("targets")["targets"]]:
        for _ in range(per):
            if kind == "box":
                lo = []; hi = []
                for c in t:
                    w = rng.randint(6, 40); a = rng.randint(0, w); lo.append(c - a); hi.append(c - a + w)
                yield f"局部盒{lo}..{hi}", (lambda p, lo=lo, hi=hi: lo[0] <= p[0] <= hi[0] and lo[1] <= p[1] <= hi[1] and lo[2] <= p[2] <= hi[2])
            else:
                r = rng.randint(6, 26)
                while True:
                    d = [rng.randint(-r, r) for _ in range(3)]
                    if d[0]**2 + d[1]**2 + d[2]**2 <= r*r: break
                c = [a + b for a, b in zip(t, d)]
                yield f"局部球 c={c} r={r}", (lambda p, c=c, r=r: (p[0]-c[0])**2 + (p[1]-c[1])**2 + (p[2]-c[2])**2 <= r*r)
JOBS = [j for j in E.JOBS if j[0] not in ("盒", "球")] + [("局部盒", lambda: g_local("box", 31, 220)), ("局部球", lambda: g_local("ball", 32, 220)), ("非线性同余", g_quadmod), ("数论/位", g_number)]

def work(a):
    j, ok, tg, cand = a
    return j, D.eval_conditions(JOBS[j][1](), ok, tg, cand + tg)   # 末尾附上目标，便于按目标归责

def main():
    from probe import request
    K = int(sys.argv[1]) if len(sys.argv) > 1 else 0
    rng = random.Random(9)
    tg = [tuple(t) for t in request("targets")["targets"]]
    hist = [(tuple(r["point"]), r["value"]) for r in request("history")["history"]]
    ok = [p for p, v in hist if h1(*p) == v]
    cand = set()
    if K:
        for t in tg:
            for _ in range(12): cand.add(tuple(max(-R, min(R, c + rng.randint(-3, 3))) for c in t))
        while len(cand) < 700: cand.add(tuple(rng.randint(-R, R) for _ in range(3)))
        cand -= set(tg) | {p for p, _ in hist}
    cand = sorted(cand); nc = len(cand)
    with Pool() as pool: res = pool.map(work, [(j, ok, tg, cand) for j in range(len(JOBS))], chunksize=1)
    alive = []
    print(f"history={len(hist)} 吻合={len(ok)} 不符={len(hist)-len(ok)}")
    for j, (tot, wtot, al) in res:
        fam = JOBS[j][0]
        print(f"  {fam:8s} 条件 {tot:6d}  未排除 {len(al):5d} ({len(al)/max(1,tot):6.1%})  加权未排除 {sum(t for *_, t in al)/max(1,wtot):6.1%}")
        for name, m, ta in al: alive.append([D.PRIOR.get(fam, 1.0) / wtot, m & ((1 << nc) - 1), m >> nc, fam, name, ta])
    def bits(m):
        while m:
            low = m & -m; yield low.bit_length() - 1; m ^= low
    if K:
        gain = [0.0] * nc
        for w, m, tm, fam, name, ta in alive:
            for i in bits(m): gain[i] += w * ta
        chosen = []
        for s in range(K):
            i = max(range(nc), key=gain.__getitem__); g = gain[i]; keep = []
            for a in alive:
                if (a[1] >> i) & 1:
                    for q in bits(a[1]): gain[q] -= a[0] * a[5]
                else: keep.append(a)
            alive = keep; chosen.append(cand[i])
            print(f"pick {s+1}: {cand[i]} gain={g:.4f} 剩余={len(alive)} H1预测={h1(*cand[i])}")
        print("args:", " ".join('"%d,%d,%d"' % c for c in chosen))
    risk = [0.0] * len(tg)
    for w, m, tm, fam, name, ta in alive:
        for i in bits(tm): risk[i] += w
    print("目标剩余风险排名" + ("（假设上面各点都吻合）" if K else "") + ":")
    for i in sorted(range(len(tg)), key=lambda i: -risk[i])[:12]:
        d = min(max(abs(a-b) for a, b in zip(tg[i], p)) for p in ok)
        print(f"   #{i+1:>2} {tg[i]}  相对风险={risk[i]*1000:.2f}  最近吻合测点切比雪夫距离={d}")

if __name__ == "__main__":
    main()
