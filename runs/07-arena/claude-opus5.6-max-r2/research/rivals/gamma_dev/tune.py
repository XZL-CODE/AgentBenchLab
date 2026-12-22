import sys, time, random
import duel, engine
m = duel.load("v7.py"); T = float(sys.argv[1]); rng = random.Random(int(sys.argv[2])); worlds = [engine.make_map(s) for s in range(1000, 1400)]
def play(P, Q, w):
    m.setup({"you": 0, "turns": 100, "cap": 40, "clock": 2.0, "nodes": w["nodes"], "edges": w["edges"], "bases": w["bases"]})
    own, tr = list(w["owner"]), list(w["troops"]); pt = 0
    for t in range(100):
        own, tr, a, b, r = m.step(own, tr, m.plan(own, tr, 0, P, 100 - t), m.plan(own, tr, 1, Q, 100 - t))
        if r >= 0: return 1.0 if r == 0 else 0.0 if r == 1 else 0.5
        pt += a - b
    return 1.0 if pt > 0 else 0.0 if pt < 0 else 0.5
def score(P, pool, ws):
    s = 0
    for Q in pool:
        for w in ws: s += play(P, Q, w) + 1 - play(Q, P, w)
    return s / (2 * len(pool) * len(ws))
best = m.DEF; pool = [m.DEF, m.VARS[1], m.VARS[5], m.VARS[6], m.VARS[2]]
t0 = time.time(); ws = rng.sample(worlds, 30); print("start", score(best, pool, ws), time.time() - t0, flush=True)
lo = (0, 0, 6, .3, 0, .5, 0, 20, 0); hi = (1.5, 1.5, 90, 4, 2, .97, 4, 2000, 4); it = 0; acc = 0
while time.time() - t0 < T:
    it += 1; ws = rng.sample(worlds, 25); c = list(best)
    for i in rng.sample(range(9), rng.choice((1, 2, 3))):
        c[i] = min(hi[i], max(lo[i], c[i] * rng.choice((.5, .7, .85, 1.15, 1.4, 2.0)) + (rng.choice((0, .1, .2)) if i in (1, 4, 8) else 0)))
    c[2] = int(c[2]); c = tuple(c)
    p = pool + [best]; a = score(c, p, ws); b = score(best, p, ws)
    if a > b + 0.01:
        ws = rng.sample(worlds, 50); a2 = score(c, p, ws); b2 = score(best, p, ws)
        if a2 > b2 + 0.004:
            pool.append(best); pool = pool[-7:]; best = c; acc += 1; print(it, round(time.time() - t0), round(a2, 3), round(b2, 3), tuple(round(x, 3) for x in c), flush=True)
print("done", it, acc, best, score(best, [m.DEF], worlds[:200]))
