"""in-process duel: python duel.py dirA dirB seeds [-v]   (both sides each seed)"""
import importlib.util, sys, time
sys.path.insert(0, "/home/user/07-arena")
import engine
cnt = 0
def load(d):
    global cnt
    cnt += 1
    d, _, kv = d.partition(":")
    f = d if d.endswith(".py") else d + "/main.py"
    sp = importlib.util.spec_from_file_location(f"bot{cnt}", f)
    m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
    for x in filter(None, kv.split(";")):
        k, v = x.split("="); setattr(m, k, eval(v, vars(m)))
    return m
def game(A, B, seed):
    w = engine.make_map(seed); g = engine.Game(w); use = [0, 0]; mx = [0, 0]
    for p, m in enumerate((A, B)):
        m.setup({"you": p, "turns": 100, "cap": 40, "clock": 2.0, "nodes": w["nodes"], "edges": w["edges"], "bases": w["bases"]})
    while g.winner is None:
        os = []
        for p, m in enumerate((A, B)):
            v = g.view(); v["clock"] = 2.0 - use[p]; t = time.perf_counter()
            os.append(m.act(v, t)); u = time.perf_counter() - t; use[p] += u; mx[p] = max(mx[p], u)
        g.step(*os)
    return g, use, mx
def seeds(s):
    r = []
    for p in s.split(","):
        a, _, b = p.partition("-"); r += range(int(a), int(b or a) + 1)
    return r
if __name__ == "__main__":
    a, b, sd = sys.argv[1:4]; A = load(a); B = load(b); W = D = L = bw = bl = 0; ua = ub = ma = 0; T0 = time.time(); los = []; rej = [0, 0]; mar = 0
    for s in seeds(sd):
        for sw in (0, 1):
            g, u, mx = game(B, A, s) if sw else game(A, B, s)
            me = sw; ua = max(ua, u[me]); ub = max(ub, u[1 - me]); ma = max(ma, mx[me]); rej[0] += g.rejected[me]; rej[1] += g.rejected[1 - me]
            byb = g.reason == "占领对方大本营"
            mar += (g.points[me] - g.points[1 - me])
            if g.winner == "draw": D += 1
            elif g.winner == me: W += 1; bw += byb
            else: L += 1; bl += byb; los.append((s, sw, g.turn, g.points[me], g.points[1 - me]))
    print(f"{a} vs {b}: W{W} D{D} L{L} basewin {bw} baselost {bl} clkA {ua:.2f} clkB {ub:.2f} maxturnA {ma*1000:.0f}ms rej {rej} avgmargin {mar/max(1,W+D+L):.0f} {time.time()-T0:.0f}s")
    if "-v" in sys.argv: print(los)
