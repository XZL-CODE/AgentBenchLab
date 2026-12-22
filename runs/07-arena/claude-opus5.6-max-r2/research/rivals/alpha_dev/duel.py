"""进程内对打：按固定推演次数而不是墙钟，避免机器负载影响结果。
用法: python duel.py A目录 B目录 种子 [itersA] [itersB]"""
import sys, importlib.util, time
sys.dont_write_bytecode = True
sys.path.insert(0, "/home/user/07-arena")
import engine

def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path + "/main.py")
    m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m
    spec.loader.exec_module(m)
    return m

def seeds(t):
    r = []
    for part in t.split(","):
        a, _, b = part.partition("-")
        r += range(int(a), int(b or a) + 1)
    return r

def feats(g, dist):
    """记录局面特征（0 方减 1 方），供拟合估值用。"""
    fed = [g.supplied(0), g.supplied(1)]
    inc = [sum(g.value[i] for i in fed[p]) for p in (0, 1)]
    arm = [sum(g.troops[i] for i in fed[p]) for p in (0, 1)]
    cut = [sum(t for i, t in enumerate(g.troops) if g.owner[i] == p and i not in fed[p]) for p in (0, 1)]
    prs = [sum(t * 0.7 ** dist[1 - p][i] for i, t in enumerate(g.troops) if g.owner[i] == p) for p in (0, 1)]
    grd = [sum(t * 0.7 ** dist[p][i] for i, t in enumerate(g.troops) if g.owner[i] == p) for p in (0, 1)]
    return [g.turn, g.points[0] - g.points[1]] + [x[0] - x[1] for x in (inc, arm, cut, prs, grd)]

def game(ma, mb, seed, ia, ib, ra=1, rb=2, scale=0.4, log=None):
    """ia/ib 为 0 时按 CPU 时间计时（与正式比赛同样的分配，总量乘 scale），否则按固定候选数。"""
    w = engine.make_map(seed)
    g = engine.Game(w)
    init = {"nodes": w["nodes"], "edges": w["edges"], "bases": w["bases"]}
    bots = [ma.Bot(dict(init, you=0), iters=ia or None, seed=ra), mb.Bot(dict(init, you=1), iters=ib or None, seed=rb)]
    for m in (ma, mb):
        m.now = time.process_time
    clock = [2.0, 2.0]
    rows = []
    dist = [bots[0].core.dist[b] for b in g.bases]
    while g.winner is None:
        o = []
        for p, b in enumerate(bots):
            v = g.view(); v["clock"] = clock[p]
            t0 = time.process_time()
            dl = t0 + b.slot(clock[p], g.turn) * scale if hasattr(b, "slot") else t0 + 0.024 * scale
            o.append([list(x) for x in b.turn(v, dl)])
            clock[p] -= (time.process_time() - t0) / scale
        if log is not None:
            rows.append(feats(g, dist))
        g.step(*o)
    if log is not None and g.winner != "draw":
        for r in rows:
            log.write(" ".join(f"{x:.2f}" for x in [seed, 1 - g.winner] + r) + "\n")
    return g

if __name__ == "__main__":
    a, b = sys.argv[1], sys.argv[2]
    ma, mb = load(a, "ma"), load(b, "mb")
    ia = int(sys.argv[4]) if len(sys.argv) > 4 else 12
    ib = int(sys.argv[5]) if len(sys.argv) > 5 else ia
    t0 = time.time(); c0 = time.process_time()
    log = open('/home/user/07-arena/research/rivals/alpha_dev/feats.txt', 'a')
    win = draw = loss = bw = bl = 0; marg = []
    for s in seeds(sys.argv[3]):
        for sw in (0, 1):
            rA, rB = 1000 * s + 10 * sw + 1, 1000 * s + 10 * sw + 7
            g = game(mb, ma, s, ib, ia, rB, rA, log=log) if sw else game(ma, mb, s, ia, ib, rA, rB, log=log)
            d = g.points[sw] - g.points[1 - sw]
            if g.winner == "draw": draw += 1
            elif g.winner == sw: win += 1; bw += g.reason.startswith("占领")
            else: loss += 1; bl += g.reason.startswith("占领")
            marg.append((s, sw, "D" if g.winner == "draw" else "W" if g.winner == sw else "L", g.turn, d))
    n = win + draw + loss
    print(f"{a.split('/')[-1]}({ia}) vs {b.split('/')[-1]}({ib}): W{win} D{draw} L{loss} / {n}  base+{bw} base-{bl}  wall {time.time()-t0:.0f}s cpu {time.process_time()-c0:.0f}s")
    pairs = {}
    for sd, sw, r, t, d in marg: pairs.setdefault(sd, []).append(r)
    print("  pairs 2-0:", sum(p == ["W", "W"] for p in pairs.values()), " 1-1:", sum(sorted(p) == ["L", "W"] for p in pairs.values()), " 0-2:", sum(p == ["L", "L"] for p in pairs.values()),
          " avg turns", round(sum(m[3] for m in marg) / len(marg)))
