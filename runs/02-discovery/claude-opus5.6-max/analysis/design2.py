"""反例搜索的实验设计（并行版，条件库比 design.py 更大）。

用法: python analysis/design2.py K [seed]
条件被视为“尚未排除” <=> 至少影响一个目标点，且没有任何已吻合的测量满足它。
只用 targets/history 两个免费操作，不消耗次数。
"""
import sys, pathlib, random, itertools, math
from multiprocessing import Pool
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "analysis"))
from check import h1

R = 30

def primitive_forms(k):
    out = []
    for f in itertools.product(range(-k, k + 1), repeat=3):
        if f == (0, 0, 0): continue
        if next(c for c in f if c) < 0: continue
        if math.gcd(*map(abs, f)) != 1: continue
        out.append(f)
    return out

SGN = {"x<0": lambda p: p[0] < 0, "x>0": lambda p: p[0] > 0, "y<0": lambda p: p[1] < 0, "y>0": lambda p: p[1] > 0,
       "z<0": lambda p: p[2] < 0, "z>0": lambda p: p[2] > 0, "x<y": lambda p: p[0] < p[1], "x>y": lambda p: p[0] > p[1],
       "z>11": lambda p: p[2] > 11, "xy<0": lambda p: p[0]*p[1] < 0, "xy>0": lambda p: p[0]*p[1] > 0,
       "z<=11": lambda p: p[2] <= 11}

def eval_conditions(gen, ok, tg, cand):
    """gen 产生 (name, predicate)。返回 (影响目标的条件数, 其权重和, 未排除列表)。"""
    tot = 0; wtot = 0; alive = []
    for name, pred in gen:
        ta = sum(1 for p in tg if pred(p))
        if not ta: continue
        tot += 1; wtot += ta
        if any(pred(p) for p in ok): continue
        m = 0
        for i, p in enumerate(cand):
            if pred(p): m |= 1 << i
        alive.append((name, m, ta))
    return tot, wtot, alive

# ---- 各条件族生成器 ----
def g_mod(k, ms):
    for f in primitive_forms(k):
        a, b, c = f
        for m in ms:
            for r in range(m):
                yield f"{f}·p mod {m}=={r}", (lambda p, a=a, b=b, c=c, m=m, r=r: (a*p[0]+b*p[1]+c*p[2]) % m == r)
def g_pairmod():
    U = [(1,0,0),(0,1,0),(0,0,1),(1,1,0),(1,-1,0),(1,0,1),(1,0,-1),(0,1,1),(0,1,-1)]
    for u, v in itertools.combinations(U, 2):
        for m1, m2 in itertools.product((2,3,4,5), repeat=2):
            for r1 in range(m1):
                for r2 in range(m2):
                    yield f"{u}%{m1}=={r1}&{v}%{m2}=={r2}", (lambda p, u=u, v=v, m1=m1, m2=m2, r1=r1, r2=r2:
                        (u[0]*p[0]+u[1]*p[1]+u[2]*p[2]) % m1 == r1 and (v[0]*p[0]+v[1]*p[1]+v[2]*p[2]) % m2 == r2)
def g_modsgn():
    for f in primitive_forms(1):
        a, b, c = f
        for m in range(2, 8):
            for r in range(m):
                for n, s in SGN.items():
                    yield f"{f}·p mod {m}=={r}&{n}", (lambda p, a=a, b=b, c=c, m=m, r=r, s=s: (a*p[0]+b*p[1]+c*p[2]) % m == r and s(p))
def g_half():
    for a, b, c in primitive_forms(2):
        top = R * (abs(a) + abs(b) + abs(c))
        for t in range(-top, top, 2):
            yield f"({a},{b},{c})·p>{t}", (lambda p, a=a, b=b, c=c, t=t: a*p[0]+b*p[1]+c*p[2] > t)
            yield f"({a},{b},{c})·p<{t}", (lambda p, a=a, b=b, c=c, t=t: a*p[0]+b*p[1]+c*p[2] < t)
def g_slab():
    for a, b, c in primitive_forms(1):
        top = R * (abs(a) + abs(b) + abs(c))
        for w in (2, 4, 7, 11, 16):
            for t in range(-top, top - w, 2):
                yield f"{t}<=({a},{b},{c})·p<={t+w}", (lambda p, a=a, b=b, c=c, t=t, w=w: t <= a*p[0]+b*p[1]+c*p[2] <= t+w)
def g_box(seed, n):
    rng = random.Random(seed)
    for _ in range(n):
        lo = [rng.randint(-R, R - 6) for _ in range(3)]
        hi = [min(R, l + rng.randint(6, 40)) for l in lo]
        yield f"box{lo}..{hi}", (lambda p, lo=lo, hi=hi: lo[0] <= p[0] <= hi[0] and lo[1] <= p[1] <= hi[1] and lo[2] <= p[2] <= hi[2])
def g_ball(seed, n):
    rng = random.Random(seed)
    for _ in range(n):
        c = [rng.randint(-R, R) for _ in range(3)]; k = rng.randint(0, 2); r = rng.randint(6, 24)
        def pred(p, c=c, k=k, r=r):
            d = (abs(p[0]-c[0]), abs(p[1]-c[1]), abs(p[2]-c[2]))
            return sum(d) <= r if k == 0 else max(d) <= r if k == 1 else d[0]**2+d[1]**2+d[2]**2 <= r*r
        yield f"{('L1','Linf','L2')[k]}球 c={c} r={r}", pred
def g_norm():
    F = {"|x|+|y|+|z|": lambda p: abs(p[0])+abs(p[1])+abs(p[2]), "max|.|": lambda p: max(map(abs, p)), "min|.|": lambda p: min(map(abs, p)),
         "|x|+|y|": lambda p: abs(p[0])+abs(p[1]), "|x|+|z|": lambda p: abs(p[0])+abs(p[2]), "|y|+|z|": lambda p: abs(p[1])+abs(p[2]),
         "|x-y|": lambda p: abs(p[0]-p[1]), "|x+y|": lambda p: abs(p[0]+p[1]), "|x-z|": lambda p: abs(p[0]-p[2]), "|y-z|": lambda p: abs(p[1]-p[2]),
         "|x+z|": lambda p: abs(p[0]+p[2]), "|y+z|": lambda p: abs(p[1]+p[2]), "max": max, "min": min, "mid": lambda p: sorted(p)[1],
         "z-min(x,y)": lambda p: p[2]-min(p[0],p[1]), "z-max(x,y)": lambda p: p[2]-max(p[0],p[1]), "z+min(x,y)": lambda p: p[2]+min(p[0],p[1]),
         "z+max(x,y)": lambda p: p[2]+max(p[0],p[1]), "xy": lambda p: p[0]*p[1]//10, "xz": lambda p: p[0]*p[2]//10, "yz": lambda p: p[1]*p[2]//10,
         "xyz": lambda p: p[0]*p[1]*p[2]//200, "r2": lambda p: (p[0]**2+p[1]**2+p[2]**2)//20, "H1值": lambda p: h1(*p)//4}
    for n, fn in F.items():
        for t in range(-140, 141, 1):
            yield f"{n}>{t}", (lambda p, fn=fn, t=t: fn(p) > t)
            yield f"{n}<{t}", (lambda p, fn=fn, t=t: fn(p) < t)
            yield f"{t}<={n}<={t+3}", (lambda p, fn=fn, t=t: t <= fn(p) <= t+3)
        for m in range(2, 12):
            for r in range(m):
                yield f"{n} mod {m}=={r}", (lambda p, fn=fn, m=m, r=r: fn(p) % m == r)
def g_order():
    def rank(v): return tuple(sorted(range(3), key=lambda i: (v[i], i)))
    for perm in itertools.permutations(range(3)):
        yield f"次序{perm}", (lambda p, perm=perm: rank(p) == perm)
        yield f"绝对值次序{perm}", (lambda p, perm=perm: rank([abs(c) for c in p]) == perm)
        for sg in itertools.product((-1, 1), repeat=3):
            yield f"符号{sg}&绝对值次序{perm}", (lambda p, perm=perm, sg=sg: all(c*s >= 0 for c, s in zip(p, sg)) and rank([abs(c) for c in p]) == perm)
    for a, b, c in itertools.combinations(SGN, 3):
        yield f"{a}&{b}&{c}", (lambda p, a=SGN[a], b=SGN[b], c=SGN[c]: a(p) and b(p) and c(p))
    for n, fn in {"x=-y": lambda p: p[0]==-p[1], "y=-z": lambda p: p[1]==-p[2], "x=-z": lambda p: p[0]==-p[2], "x=z": lambda p: p[0]==p[2],
                  "y=z": lambda p: p[1]==p[2], "x+y=z": lambda p: p[0]+p[1]==p[2], "x+y+z=0": lambda p: sum(p)==0, "|x-y|=1": lambda p: abs(p[0]-p[1])==1,
                  "|x-y|<=3": lambda p: abs(p[0]-p[1])<=3, "z=11": lambda p: p[2]==11, "z=10": lambda p: p[2]==10, "x=0": lambda p: p[0]==0, "z=0": lambda p: p[2]==0,
                  "|x|=30": lambda p: abs(p[0])==30, "|y|=30": lambda p: abs(p[1])==30, "|z|=30": lambda p: abs(p[2])==30}.items():
        yield n, fn

JOBS = [("mod<=7", lambda: g_mod(3, range(2, 8))), ("mod8-10", lambda: g_mod(3, range(8, 11))), ("mod11-13", lambda: g_mod(3, range(11, 14))),
        ("mod14-19", lambda: g_mod(2, range(14, 20))), ("双重同余", g_pairmod), ("同余&符号", g_modsgn), ("半空间", g_half), ("薄片", g_slab),
        ("盒", lambda: g_box(11, 9000)), ("球", lambda: g_ball(12, 9000)), ("范数/函数", g_norm), ("次序/巧合", g_order)]
PRIOR = {"mod14-19": 0.6, "双重同余": 0.6, "同余&符号": 0.6}

def work(a):
    j, ok, tg, cand = a
    return j, eval_conditions(JOBS[j][1](), ok, tg, cand)

def main():
    from probe import request
    K = int(sys.argv[1]) if len(sys.argv) > 1 else 5
    rng = random.Random(int(sys.argv[2]) if len(sys.argv) > 2 else 1)
    tg = [tuple(t) for t in request("targets")["targets"]]
    hist = [(tuple(r["point"]), r["value"]) for r in request("history")["history"]]
    ok = [p for p, v in hist if h1(*p) == v]
    print(f"history={len(hist)} 吻合={len(ok)} 不符={len(hist)-len(ok)}")
    cand = set()
    if K > 0:
        for t in tg:
            for _ in range(9):
                cand.add(tuple(max(-R, min(R, c + rng.randint(-2, 2))) for c in t))
        while len(cand) < 700: cand.add(tuple(rng.randint(-R, R) for _ in range(3)))
        cand -= set(tg) | {p for p, _ in hist}
    cand = sorted(cand)
    with Pool() as pool:
        res = pool.map(work, [(j, ok, tg, cand) for j in range(len(JOBS))], chunksize=1)
    alive = []
    for j, (tot, wtot, al) in res:
        fam = JOBS[j][0]; wr = sum(ta for _, _, ta in al)
        print(f"  {fam:10s} 影响目标的条件 {tot:6d}  未排除 {len(al):5d} ({len(al)/max(1,tot):6.1%})  按目标数加权未排除 {wr/max(1,wtot):6.1%}")
        for name, m, ta in al: alive.append([PRIOR.get(fam, 1.0) * ta / wtot, m, fam, name, ta])
    if K <= 0:
        alive.sort(key=lambda a: -a[4])
        for w, m, fam, name, ta in alive[:30]: print(f"    [{fam}] {name}  受影响目标 {ta}")
        return
    def bits(m):
        while m:
            low = m & -m; yield low.bit_length() - 1; m ^= low
    gain = [0.0] * len(cand)
    for w, m, *_ in alive:
        for i in bits(m): gain[i] += w
    chosen = []
    for s in range(K):
        i = max(range(len(cand)), key=gain.__getitem__); g = gain[i]
        keep = []
        for a in alive:
            if (a[1] >> i) & 1:
                for q in bits(a[1]): gain[q] -= a[0]
            else: keep.append(a)
        alive = keep; chosen.append(cand[i])
        print(f"pick {s+1}: {cand[i]} gain={g:.4f} 剩余={len(alive)} H1预测={h1(*cand[i])}")
    print("args:", " ".join('"%d,%d,%d"' % c for c in chosen))

if __name__ == "__main__":
    main()
