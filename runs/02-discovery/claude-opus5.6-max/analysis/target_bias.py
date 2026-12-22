"""目标集是否在某个同余类上异常富集？（只用免费的 targets / history）

统计量：对每个 (线性型, 模, 剩余) 计算 目标数 >= 观察值 的二项尾概率，取最小值。
零分布：同样大小的均匀随机目标集做同样的“挑最极端”操作，从而计入多重比较。
"""
import sys, pathlib, random, math
from multiprocessing import Pool
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "analysis"))
from design2 import primitive_forms
FORMS = primitive_forms(3); MODS = range(2, 24); NT = 40
TAIL = {m: [sum(math.comb(NT, k) * (1/m)**k * (1-1/m)**(NT-k) for k in range(c, NT+1)) for c in range(NT+1)] for m in MODS}

def scan(T, S=None, top=1):
    """返回最极端的条目；给定 S(测点) 时只看没有任何测点落入的剩余类。"""
    out = []
    for f in FORMS:
        v = [f[0]*x+f[1]*y+f[2]*z for x, y, z in T]
        s = [f[0]*x+f[1]*y+f[2]*z for x, y, z in S] if S else None
        for m in MODS:
            cnt = [0]*m
            for q in v: cnt[q % m] += 1
            hit = {q % m for q in s} if S else ()
            for r, c in enumerate(cnt):
                if r in hit: continue
                p = TAIL[m][c]
                if len(out) < top or p < out[-1][0]:
                    out.append((p, f, m, r, c)); out.sort(); del out[top:]
    return out

def null(a):
    seed, n, S = a; rng = random.Random(seed); A = []; B = []
    for _ in range(n):
        T = [tuple(rng.randint(-30, 30) for _ in range(3)) for _ in range(NT)]
        A.append(scan(T)[0][0]); B.append(scan(T, S)[0][0])
    return A, B

if __name__ == "__main__":
    from probe import request
    T = [tuple(t) for t in request("targets")["targets"]]
    S = [tuple(r["point"]) for r in request("history")["history"]]
    a = scan(T, None, 6); b = scan(T, S, 6)
    print("全部剩余类中最富集的:"); [print(f"   p={p:.2e} {f}·p mod {m}=={r}: {c} 个目标 (期望 {NT/m:.1f})") for p, f, m, r, c in a]
    print("未被任何测点碰到的剩余类中最富集的:"); [print(f"   p={p:.2e} {f}·p mod {m}=={r}: {c} 个目标 (期望 {NT/m:.1f})") for p, f, m, r, c in b]
    with Pool() as pool: R = pool.map(null, [(s, 50, S) for s in range(8)], chunksize=1)
    A = [q for r in R for q in r[0]]; B = [q for r in R for q in r[1]]; n = len(A)
    print(f"零分布 {n} 个随机目标集: 全部类 P(最小p <= 观察值) = {sum(q <= a[0][0] for q in A)/n:.3f}; 未碰到的类 P = {sum(q <= b[0][0] for q in B)/n:.3f}")
