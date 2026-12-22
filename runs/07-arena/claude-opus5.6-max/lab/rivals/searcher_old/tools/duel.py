"""进程内对打：python duel.py A目录 B目录 起始种子 结束种子 [每局时钟]。带 policy:alpha,beta 可当对手（纯走子策略，无搜索）。"""
import importlib.util, sys, time
sys.path.insert(0, "/home/user/07-arena")
sys.dont_write_bytecode = True
import engine

def load(path):
    path, _, opts = path.partition("@")
    spec = importlib.util.spec_from_file_location("m" + str(abs(hash(path + opts))), path + "/main.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    for kv in filter(None, opts.split(",")):
        k, v = kv.split("="); assert k in mod.PARAM; mod.PARAM[k] = float(v)
    return mod.Brain

class Fixed:
    """只用走子策略、不做搜索的对手。"""
    def __init__(self, msg, cls, st):
        self.b = cls(msg); self.st = st; self.es, self.ed = self.b.es, self.b.ed
    def think(self, msg, start):
        b = self.b; m = [0, 0]
        for i, o in enumerate(msg["owner"]):
            if o >= 0: m[o] |= 1 << i
        me = b.me
        return b.policy(me, msg["owner"], msg["troops"], m[me], m[1 - me], b.ones, *self.st, b.turns - msg["turn"])

def maker(spec, ref):
    if spec.startswith("policy:"):
        st, _, opts = spec[7:].partition("@")
        st = tuple(float(x) for x in st.split(","))
        cls = load(ref.partition("@")[0] + "@" + opts)
        return lambda msg: Fixed(msg, cls, st)
    return load(spec)

def game(mk, seed, clock):
    w = engine.make_map(seed); g = engine.Game(w)
    bots = [mk[p]({"you": p, "turns": 100, "cap": 40, "nodes": w["nodes"], "edges": w["edges"], "bases": w["bases"]}) for p in (0, 1)]
    ck = list(clock); worst = [0, 0]
    while g.winner is None:
        o = []
        for p in (0, 1):
            m = g.view(); m["clock"] = ck[p]
            t = time.perf_counter()
            f = bots[p].think(m, t)
            t = time.perf_counter() - t
            ck[p] -= t + 0.0002; worst[p] = max(worst[p], t)
            if ck[p] < 0: print("超时", seed, p)
            o.append([[bots[p].es[e], bots[p].ed[e], int(x)] for e, x in f.items() if x > 0])
        g.step(*o)
    return g, [a - c for a, c in zip(clock, ck)], bots

def main():
    a, b, lo, hi = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); ck = [float(x) for x in sys.argv[5].split(',')] if len(sys.argv) > 5 else [2.0]; ck = (ck[0], ck[-1])
    ref = next((x for x in (a, b) if not x.startswith('policy')), '../searcher')
    A, B = maker(a, ref), maker(b, ref)
    W = D = L = 0; bb = lb = 0; mx = [0, 0]; rej = [0, 0]; roll = [0, 0]; detail = []
    t0 = time.time()
    for seed in range(lo, hi + 1):
        for side in (0, 1):
            g, used, bots = game((A, B) if side == 0 else (B, A), seed, ck if side == 0 else ck[::-1])
            r = "D" if g.winner == "draw" else "W" if g.winner == side else "L"
            W += r == "W"; D += r == "D"; L += r == "L"
            bb += r == "W" and "占领" in g.reason; lb += r == "L" and "占领" in g.reason
            mx = [max(mx[0], used[side]), max(mx[1], used[1 - side])]
            rej = [rej[0] + g.rejected[side], rej[1] + g.rejected[1 - side]]
            s = getattr(bots[side], "stat", None)
            if s: roll = [roll[0] + s[0], roll[1] + s[1]]
            detail.append(f"{seed}{'ab'[side]}{r}{g.turn}:{g.points[side]}-{g.points[1-side]}")
    print(f"{a.split('/')[-1]} vs {b.split('/')[-1]}  W{W} D{D} L{L} base+{bb} base-{lb} used {mx[0]:.2f}/{mx[1]:.2f} rej {rej} rolls/turn {roll[0]/max(1,roll[1]):.0f}  {time.time()-t0:.0f}s")
    if len(sys.argv) > 6: print("  " + " ".join(x for x in detail if "L" in x or "D" in x))

main()
