"""In-process duel harness: python duel.py A.py B.py seeds [-v]. Each file must expose Bot(init).act(msg)."""
import importlib.util, sys, time
sys.path.insert(0, "/home/user/07-arena")
sys.dont_write_bytecode = True
import engine
CACHE = {}
def load(path):
    path, _, kv = path.partition("@")
    key = path + "@" + kv
    if key in CACHE: return CACHE[key]
    spec = importlib.util.spec_from_file_location("m%d" % len(CACHE), path)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    if kv:
        for part in kv.split(","):
            k, v = part.split("=")
            if k not in m.P: raise SystemExit("unknown param " + k)
            m.P[k] = float(v)
    CACHE[key] = m
    return m
def play(ma, mb, seed):
    w = engine.make_map(seed); g = engine.Game(w)
    bots = []; clk = [0.0, 0.0]
    for p, m in enumerate((ma, mb)):
        bots.append(m.Bot({"type": "init", "you": p, "turns": engine.TURNS, "cap": engine.CAP, "clock": 2.0,
                           "nodes": w["nodes"], "edges": w["edges"], "bases": w["bases"]}))
    trace = []
    while g.winner is None:
        o = []
        for p in (0, 1):
            s = g.view(); s["type"] = "turn"; s["clock"] = 2.0 - clk[p]
            t = time.process_time(); r = bots[p].act(s); clk[p] += time.process_time() - t
            o.append(r)
        g.step(*o)
        trace.append(tuple(sum(g.value[i] for i in range(g.n) if g.owner[i] == p) for p in (0, 1)))
    return g, clk, trace
def seeds(t):
    out = []
    for part in t.split(","):
        a, _, b = part.partition("-"); out += range(int(a), int(b or a) + 1)
    return out
def duel(a, b, sd, verbose=False):
    ma, mb = load(a), load(b)
    W = D = L = kb = lb = 0; mx = [0.0, 0.0]; lost = []; ex = [0, 0]; rej = [0, 0]; ln = 0
    for s in sd:
        for sw in (0, 1):
            g, clk, tr = play(mb, ma, s) if sw else play(ma, mb, s)
            me = sw
            r = g.winner
            for k in (0, 1):
                mx[k] = max(mx[k], clk[me ^ k]); rej[k] += g.rejected[me ^ k]
            ln += g.turn
            q = min(24, len(tr) - 1)
            ex[0] += tr[q][me]; ex[1] += tr[q][1 - me]
            if r == "draw": D += 1
            elif r == me: W += 1; kb += g.reason.startswith("占领")
            else: L += 1; lb += g.reason.startswith("占领"); lost.append((s, sw, g.turn, g.points[me], g.points[1 - me]))
    N = W + D + L
    print(f"{a.split('/')[-1]} vs {b.split('/')[-1]}: W{W} D{D} L{L} ({(W+D/2)/N:.1%}) base+{kb} base-{lb} prod@25 {ex[0]/N:.1f}/{ex[1]/N:.1f} avglen {ln/N:.0f} cpu {mx[0]:.2f}/{mx[1]:.2f} rej {rej}", flush=True)
    if verbose: print("lost:", lost)
    return W, D, L
if __name__ == "__main__":
    duel(sys.argv[1], sys.argv[2], seeds(sys.argv[3]), "-v" in sys.argv)
