"""剩余不确定性。只用免费操作，约数秒。

(1) 孤立度：随机抽取包含某目标的局部区域（边长 6–40 的盒、半径 6–26 的球各半），
    统计其中没有任何测点的比例。它衡量“只在目标附近生效的局部例外会漏掉”的机会，不是出错概率。
(2) 仍未排除的例外条件：每族列出影响目标最多的几条。
"""
import sys, pathlib, random
from multiprocessing import Pool
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "analysis"))
import design2 as D, design4 as G
from check import h1
N = 3000

def isolation(a):
    i, t, ok = a; rng = random.Random(1000 + i); miss = 0
    for k in range(N):
        if k % 2:
            lo = []; hi = []
            for c in t:
                w = rng.randint(6, 40); s = rng.randint(0, w); lo.append(c - s); hi.append(c - s + w)
            hit = any(lo[0] <= p[0] <= hi[0] and lo[1] <= p[1] <= hi[1] and lo[2] <= p[2] <= hi[2] for p in ok)
        else:
            r = rng.randint(6, 26)
            while True:
                d = [rng.randint(-r, r) for _ in range(3)]
                if d[0]**2 + d[1]**2 + d[2]**2 <= r*r: break
            c = [x + y for x, y in zip(t, d)]
            hit = any((p[0]-c[0])**2 + (p[1]-c[1])**2 + (p[2]-c[2])**2 <= r*r for p in ok)
        miss += not hit
    return i, miss / N

def fam(a):
    j, ok, tg = a
    return j, D.eval_conditions(G.JOBS[j][1](), ok, tg, tg)

if __name__ == "__main__":
    from probe import request
    tg = [tuple(t) for t in request("targets")["targets"]]
    hist = [(r["seq"], tuple(r["point"]), r["value"]) for r in request("history")["history"]]
    ok = [p for _, p, v in hist if h1(*p) == v]; seq = {p: s for s, p, _ in hist}
    with Pool() as pool:
        iso = dict(pool.map(isolation, [(i, t, ok) for i, t in enumerate(tg)]))
        fams = pool.map(fam, [(j, ok, tg) for j in range(len(G.JOBS))], chunksize=1)
    print("(1) 孤立度排名（目标序号从 1 起）；全体均值 %.1f%%" % (100 * sum(iso.values()) / len(iso)))
    for i in sorted(iso, key=lambda i: -iso[i]):
        q = min(ok, key=lambda p: max(abs(a-b) for a, b in zip(p, tg[i])))
        print(f"  目标{i+1:>3} {str(tg[i]):>16} 预测 {h1(*tg[i]):>5}  孤立度 {iso[i]:6.1%}  最近测点 #{seq[q]} {q} 距离 {max(abs(a-b) for a, b in zip(q, tg[i]))}")
    print("(2) 未排除的例外")
    for j, (tot, wtot, al) in fams:
        al.sort(key=lambda a: -a[2]); name = G.JOBS[j][0]
        print(f"  {name}: {len(al)}/{tot}", "；".join(f"{n} → {ta} 个目标" for n, _, ta in al[:3]))
