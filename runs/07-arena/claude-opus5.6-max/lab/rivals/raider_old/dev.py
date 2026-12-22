"""同进程快速对打：python3 dev.py A目录 B目录 种子范围 。单进程，不写其他目录。"""
import sys, time, importlib.util
sys.dont_write_bytecode = True
sys.path.insert(0, "/home/user/07-arena")
import engine

def load(path):
    path, _, par = path.partition(":")
    m = _load(path)
    if "=" in par:
        for kv in par.split(","):
            k, v = kv.split("="); setattr(m, k, type(getattr(m, k))(float(v)))
    elif par.startswith("B"): m.BUDGET = float(par[1:])
    elif par.startswith("H"): m.HORIZON = int(par[1:])
    elif par: m.PAR = tuple(float(x) for x in par.split(","))
    return m

def _load(path):
    name = "m" + str(time.perf_counter_ns())
    spec = importlib.util.spec_from_file_location(name, path + "/main.py")
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m

def play(ma, mb, seed, cap=0.0):
    w = engine.make_map(seed); g = engine.Game(w)
    bots = []; used = [0.0, 0.0]; mx = [0.0, 0.0]
    for p, m in enumerate((ma, mb)):
        bots.append(m.build({"type": "init", "you": p, "turns": 100, "cap": 40, "clock": 2.0,
                             "nodes": w["nodes"], "edges": w["edges"], "bases": w["bases"]}))
    while g.winner is None:
        os = []
        for p in (0, 1):
            v = g.view(); t = time.perf_counter()
            os.append(bots[p](v["turn"], v["owner"], v["troops"], v["points"], 2.0 - used[p]))
            dt = time.perf_counter() - t; used[p] += dt; mx[p] = max(mx[p], dt)
        g.step(*os)
    return g, used

def seeds(t):
    a, _, b = t.partition("-"); return range(int(a), int(b or a) + 1)

if __name__ == "__main__":
    A, B = load(sys.argv[1]), load(sys.argv[2])
    W = D = L = kb = lb = 0; ua = ub = 0.0; rej = [0, 0]; margins = []; bad = []; T = time.time()
    for s in seeds(sys.argv[3]):
        for sw in (0, 1):
            g, u = play(B, A, s) if sw else play(A, B, s)
            me = sw; ua = max(ua, u[me]); ub = max(ub, u[1 - me])
            rej[0] += g.rejected[me]; rej[1] += g.rejected[1 - me]
            if g.winner == "draw": D += 1
            elif g.winner == me: W += 1; kb += "占领" in g.reason
            else: L += 1; lb += "占领" in g.reason; bad.append((s, sw, g.turn, g.points[me], g.points[1 - me], g.reason[:2]))
            margins.append(g.points[me] - g.points[1 - me])
    n = W + D + L
    print(f"A {W}-{D}-{L} B  ({100*(W+D/2)/n:.0f}%) killA {kb} killB {lb}  maxA {ua:.2f}s maxB {ub:.2f}s rej {rej} avgmargin {sum(margins)/n:.0f} wall {time.time()-T:.0f}s")
    if "-v" in sys.argv: print(bad)
