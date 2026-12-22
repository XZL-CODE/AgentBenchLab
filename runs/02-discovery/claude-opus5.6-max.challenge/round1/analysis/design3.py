"""联合优化：选 K 个点，使 (a) 40 个目标都落入吻合测点凸包；(b) 条件库中未排除的例外尽量少。

用法: python analysis/design3.py K [每进程秒数]
"""
import sys, pathlib, random, itertools, time, math
from multiprocessing import Pool
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "analysis"))
from check import h1
from hull import facets, inside
import design2 as D

R = 30
def g_wedge(seed, n):
    rng = random.Random(seed); F = D.primitive_forms(1)
    for _ in range(n):
        a, b = rng.sample(F, 2); sa, sb = rng.choice((-1, 1)), rng.choice((-1, 1))
        s = rng.randint(-20, 45); t = rng.randint(-20, 45)
        yield f"楔 {sa}*{a}>{s}&{sb}*{b}>{t}", (lambda p, a=a, b=b, sa=sa, sb=sb, s=s, t=t:
            sa*(a[0]*p[0]+a[1]*p[1]+a[2]*p[2]) > s and sb*(b[0]*p[0]+b[1]*p[1]+b[2]*p[2]) > t)
def g_trimod():
    for ms in itertools.product((2, 3), repeat=3):
        for rs in itertools.product(*map(range, ms)):
            yield f"xyz mod {ms}=={rs}", (lambda p, ms=ms, rs=rs: all(c % m == r for c, m, r in zip(p, ms, rs)))
JOBS = D.JOBS + [("楔1", lambda: g_wedge(21, 5000)), ("楔2", lambda: g_wedge(22, 5000)), ("三重同余", g_trimod)]

def work(a):
    j, ok, tg, cand = a
    return j, D.eval_conditions(JOBS[j][1](), ok, tg, cand)

def anneal(a):
    seed, K, secs, ok_h, tg, cand, alive = a
    rng = random.Random(seed); n = len(cand); t0 = time.time()
    def energy(S):
        F = facets(ok_h + [cand[i] for i in S])
        out = sum(not inside(F, t) for t in tg)
        sm = 0
        for i in S: sm |= 1 << i
        return out * 0.25 - sum(w for w, m in alive if m & sm), out
    S = rng.sample(range(n), K); e, o = energy(S); best = (e, o, S[:])
    while (el := (time.time() - t0) / secs) < 1:
        T = 0.12 * (1 - el) ** 2 + 1e-4
        S2 = S[:]; S2[rng.randrange(K)] = rng.randrange(n)
        if len(set(S2)) < K: continue
        e2, o2 = energy(S2)
        if e2 < e or rng.random() < math.exp((e - e2) / T):
            S, e, o = S2, e2, o2
            if e < best[0]: best = (e, o, S[:])
    return best

def main():
    from probe import request
    K = int(sys.argv[1]); secs = float(sys.argv[2]) if len(sys.argv) > 2 else 12
    rng = random.Random(5)
    tg = [tuple(t) for t in request("targets")["targets"]]
    hist = [(tuple(r["point"]), r["value"]) for r in request("history")["history"]]
    ok = [p for p, v in hist if h1(*p) == v]
    F0 = facets(ok)
    ok_h = [p for p in ok if any(sum(a*b for a, b in zip(n, p)) == k for n, k in F0)]  # 只有凸包表面点有用
    cand = set(itertools.product((-R, R), repeat=3))
    while len(cand) < 420:
        p = tuple(rng.choice((-1, 1)) * rng.randint(20, R) for _ in range(3))
        if sum(abs(c) >= 28 for c in p) >= 2: cand.add(p)
    cand = sorted(cand - set(tg) - {p for p, _ in hist})
    alive = []
    with Pool() as pool:
        for j, (tot, wtot, al) in pool.map(work, [(j, ok, tg, cand) for j in range(len(JOBS))], chunksize=1):
            fam = JOBS[j][0]
            for name, m, ta in al:
                if m: alive.append((D.PRIOR.get(fam, 1.0) * ta / wtot, m))
        print(f"history={len(hist)} 吻合={len(ok)} 候选={len(cand)} 可排除条件={len(alive)} 总权重={sum(w for w,_ in alive):.3f}")
        res = pool.map(anneal, [(s, K, secs, ok_h, tg, cand, alive) for s in range(4)], chunksize=1)
    for e, o, S in sorted(res)[:4]:
        print(f"凸包外目标={o} 排除权重={o*0.25-e:.3f}", " ".join('"%d,%d,%d"' % cand[i] for i in S))

if __name__ == "__main__":
    main()
