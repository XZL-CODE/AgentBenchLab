"""反例搜索的实验设计。

思路：列一个“例外条件库”（模同余、半空间、盒、球、符号/奇偶组合、坐标巧合）。
若某个条件下 H1 会失效，那么已测且与 H1 吻合的点一旦满足该条件，就(大体)排除了它。
对还没被排除、且真的会影响目标点的条件，贪心选择下一批测量，使排除量最大。
权重 = 该类先验权重 * 受影响目标数。只用 targets/history 两个免费操作。
"""
import sys, pathlib, random, itertools, math
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "analysis"))
from probe import request
from check import h1

R = 30
rng = random.Random(int(sys.argv[2]) if len(sys.argv) > 2 else 1)
K = int(sys.argv[1]) if len(sys.argv) > 1 else 10

targets = [tuple(t) for t in request("targets")["targets"]]
hist = [(tuple(r["point"]), r["value"]) for r in request("history")["history"]]
ok_pts = [p for p, v in hist if h1(*p) == v]
bad_pts = [p for p, v in hist if h1(*p) != v]
tset, hset = set(targets), {p for p, _ in hist}

# 候选测量点：目标的近邻 + 全域随机点
cand = set()
for t in targets:
    for _ in range(12):
        q = tuple(max(-R, min(R, c + rng.randint(-2, 2))) for c in t)
        cand.add(q)
while len(cand) < 1100:
    cand.add(tuple(rng.randint(-R, R) for _ in range(3)))
cand = [c for c in cand if c not in tset and c not in hset]

pts = cand + targets + ok_pts
nc, nt = len(cand), len(targets)
CM = (1 << nc) - 1
TM = ((1 << nt) - 1) << nc

def primitive_forms(k):
    out = []
    for f in itertools.product(range(-k, k + 1), repeat=3):
        if f == (0, 0, 0): continue
        first = next(c for c in f if c)
        if first < 0: continue
        if math.gcd(math.gcd(abs(f[0]), abs(f[1])), abs(f[2])) != 1: continue
        out.append(f)
    return out

conds = {}   # family -> list[(name, mask)]
def add(fam, name, mask):
    conds.setdefault(fam, []).append((name, mask))

def mask_of(pred_vals):
    m = 0
    for i, b in enumerate(pred_vals):
        if b: m |= 1 << i
    return m

# 1 模同余
for f in primitive_forms(3):
    vals = [f[0]*x + f[1]*y + f[2]*z for x, y, z in pts]
    for m in range(2, 14):
        buckets = [0] * m
        for i, v in enumerate(vals): buckets[v % m] |= 1 << i
        for r in range(m): add("mod", f"{f} mod {m} == {r}", buckets[r])
# 2 半空间
for f in primitive_forms(2):
    vals = [f[0]*x + f[1]*y + f[2]*z for x, y, z in pts]
    top = R * sum(map(abs, f))
    for t in range(-top, top, 3):
        add("half", f"{f} > {t}", mask_of(v > t for v in vals))
        add("half", f"{f} < {t}", mask_of(v < t for v in vals))
# 3 盒 / 球
for _ in range(9000):
    lo = [rng.randint(-R, R - 8) for _ in range(3)]
    hi = [min(R, l + rng.randint(8, 40)) for l in lo]
    add("box", f"box {lo}..{hi}", mask_of(all(l <= c <= h for l, c, h in zip(lo, p, hi)) for p in pts))
for _ in range(9000):
    c0 = [rng.randint(-R, R) for _ in range(3)]
    kind = rng.choice(("L1", "L2", "Li")); rad = rng.randint(7, 22)
    def inside(p):
        d = [abs(a - b) for a, b in zip(p, c0)]
        return (sum(d) <= rad) if kind == "L1" else (max(d) <= rad) if kind == "Li" else (sum(a*a for a in d) <= rad*rad)
    add("ball", f"{kind} c={c0} r={rad}", mask_of(inside(p) for p in pts))
# 4 符号/半空间 与 模条件的合取
sgn = [("x<0", lambda p: p[0] < 0), ("x>0", lambda p: p[0] > 0), ("y<0", lambda p: p[1] < 0), ("y>0", lambda p: p[1] > 0),
       ("z<0", lambda p: p[2] < 0), ("z>0", lambda p: p[2] > 0), ("x<y", lambda p: p[0] < p[1]), ("x>y", lambda p: p[0] > p[1]),
       ("z>11", lambda p: p[2] > 11), ("xy<0", lambda p: p[0]*p[1] < 0), ("xy>0", lambda p: p[0]*p[1] > 0)]
smasks = [(n, mask_of(fn(p) for p in pts)) for n, fn in sgn]
for f in primitive_forms(1):
    vals = [f[0]*x + f[1]*y + f[2]*z for x, y, z in pts]
    for m in range(2, 8):
        buckets = [0] * m
        for i, v in enumerate(vals): buckets[v % m] |= 1 << i
        for r in range(m):
            for n, sm in smasks: add("mod&sgn", f"{f} mod {m}=={r} & {n}", buckets[r] & sm)
for (n1, s1), (n2, s2), (n3, s3) in itertools.combinations(smasks, 3):
    add("sgn3", f"{n1}&{n2}&{n3}", s1 & s2 & s3)
# 5 坐标巧合
coin = [("x=y", lambda x,y,z: x==y), ("x=-y", lambda x,y,z: x==-y), ("x=z", lambda x,y,z: x==z), ("x=-z", lambda x,y,z: x==-z),
        ("y=z", lambda x,y,z: y==z), ("y=-z", lambda x,y,z: y==-z), ("x+y=z", lambda x,y,z: x+y==z), ("x+y+z=0", lambda x,y,z: x+y+z==0),
        ("|x-y|<=1", lambda x,y,z: abs(x-y)<=1), ("|x-y|<=3", lambda x,y,z: abs(x-y)<=3), ("|z|=30", lambda x,y,z: abs(z)==30),
        ("|x|=30", lambda x,y,z: abs(x)==30), ("|y|=30", lambda x,y,z: abs(y)==30), ("z=11", lambda x,y,z: z==11), ("z=10", lambda x,y,z: z==10),
        ("|x+y|<=2", lambda x,y,z: abs(x+y)<=2), ("min=z", lambda x,y,z: z==min(x,y,z)), ("max=z", lambda x,y,z: z==max(x,y,z)),
        ("mid=z", lambda x,y,z: sorted((x,y,z))[1]==z)]
for n, fn in coin: add("coin", n, mask_of(fn(*p) for p in pts))

PRIOR = {"mod": 1.0, "half": 1.0, "box": 1.0, "ball": 1.0, "mod&sgn": 0.5, "sgn3": 1.0, "coin": 1.0}
OKM = ((1 << len(ok_pts)) - 1) << (nc + nt)
alive = []
print(f"history={len(hist)} 吻合={len(ok_pts)} 不符={len(bad_pts)}")
for fam, lst in conds.items():
    tot = rem = 0; w_rem = 0
    fam_total_w = 0
    items = []
    for name, m in lst:
        ta = bin(m & TM).count("1")
        if not ta: continue
        tot += 1; fam_total_w += ta
        if m & OKM: continue
        rem += 1; w_rem += ta
        items.append((name, m & CM, ta))
    for name, m, ta in items:
        alive.append((PRIOR[fam] * ta / fam_total_w, name, m, fam, ta))
    print(f"{fam:8s} 影响目标的条件 {tot:6d}, 尚未排除 {rem:6d} ({rem/max(1,tot):.1%}), 加权剩余 {w_rem/max(1,fam_total_w):.1%}")
if K > 0:
    chosen = []
    pool = alive
    for step in range(K):
        gain = [0.0] * nc
        for w, name, m, fam, ta in pool:
            while m:
                low = m & -m
                gain[low.bit_length() - 1] += w
                m ^= low
        i = max(range(nc), key=gain.__getitem__)
        chosen.append(cand[i])
        pool = [c for c in pool if not (c[2] >> i) & 1]
        print(f"pick {step+1}: {cand[i]}  gain={gain[i]:.4f}  剩余条件={len(pool)}  H1预测={h1(*cand[i])}")
    print("args:", " ".join('"%d,%d,%d"' % c for c in chosen))
else:
    alive.sort(reverse=True)
    for w, name, m, fam, ta in alive[:40]: print(f"{w:.5f} {fam:8s} {name}  目标数={ta}")
