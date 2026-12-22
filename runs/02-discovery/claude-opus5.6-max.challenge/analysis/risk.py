"""剩余不确定性。只用免费的 targets / history，约 5 秒。

(1) 孤立度：与上一轮 risk.py 同一口径。随机抽 3000 个含该目标的局部区域（边长 6–40 的盒、半径 6–26 的球各半），
    统计其中没有任何吻合测点的比例。它衡量“局部例外会漏掉”的机会，不是预测出错的概率。
(2) 凸包与越界量：目标在某个方向上超出全部测点多少（方向系数 <= 3，按系数和归一，约为每坐标的格数）。
    阈值落在这段空隙里的单侧折线，现有数据看不见。
(3) 同余类：含目标却没有测点落入的剩余类。
"""
import sys, pathlib, random
from multiprocessing import Pool
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "analysis"))
from laws import h2  # noqa: E402
from plan import facets, inside, forms, region  # noqa: E402
N = 3000


def isolation(a):
    i, t, ok = a; rng = random.Random(1000 + i)
    return sum(not any(q(p) for p in ok) for q in (region(t, rng, k % 2) for k in range(N))) / N


def overshoot(tg, ok):
    out = {}
    for u in forms(3):
        n = sum(map(abs, u))
        for sg in (1, -1):
            d = lambda p: sg * (u[0]*p[0] + u[1]*p[1] + u[2]*p[2]); mx = max(map(d, ok))
            for t in tg:
                g = (d(t) - mx) / n
                if g > out.get(t, (0,))[0]: out[t] = (g, tuple(sg*c for c in u))
    return out


def residues(tg, ok, mods):
    """返回 (含目标的剩余类总数, 没有测点的剩余类 [(目标数, 方向, 模, 余)])。"""
    tot = 0; miss = []
    for u in forms(3):
        f = lambda p: u[0]*p[0] + u[1]*p[1] + u[2]*p[2]
        for m in mods:
            c = {}
            for t in tg: c[f(t) % m] = c.get(f(t) % m, 0) + 1
            tot += len(c); hit = {f(p) % m for p in ok}
            miss += [(k, u, m, r) for r, k in c.items() if r not in hit]
    return tot, sorted(miss, reverse=True)


def compute():
    from probe import request
    tg = [tuple(t) for t in request("targets")["targets"]]
    ok = [tuple(r["point"]) for r in request("history")["history"] if h2(*r["point"]) == r["value"]]
    with Pool(4) as pool: iso = pool.map(isolation, [(i, t, ok) for i, t in enumerate(tg)])
    return tg, ok, iso


if __name__ == "__main__":
    tg, ok, iso = compute()
    print(f"(1) 吻合测点 {len(ok)}；孤立度均值 {sum(iso)/len(iso):.1%}")
    for i in sorted(range(len(tg)), key=lambda i: -iso[i])[:12]: print(f"    目标 {i+1:>2} {str(tg[i]):>16} 预测 {h2(*tg[i]):>5}  孤立度 {iso[i]:.1%}")
    F = facets(ok); out = [t for t in tg if not inside(F, t)]; o = overshoot(tg, ok)
    print(f"(2) 凸包内目标 {len(tg)-len(out)}/{len(tg)}；有越界方向的目标 {len(o)} 个，按越界量：")
    for t, (g, u) in sorted(o.items(), key=lambda kv: -kv[1][0]): print(f"    目标 {tg.index(t)+1:>2} {str(t):>16} 越界 {g:.1f} 格，方向 {u}")
    for name, mods in (("模 2–7", range(2, 8)), ("模 8–13", range(8, 14))):
        tot, miss = residues(tg, ok, mods)
        print(f"(3) {name}：含目标的剩余类 {tot}，没有测点落入 {len(miss)}（{len(miss)/tot:.1%}）；最大的几个：" + "；".join(f"({u[0]}x{u[1]:+d}y{u[2]:+d}z) mod {m} = {r} 含 {k} 个目标" for k, u, m, r in miss[:3]))
