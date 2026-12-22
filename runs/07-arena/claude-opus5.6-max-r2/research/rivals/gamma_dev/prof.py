import duel, engine, time, sys
m = duel.load(sys.argv[1]); w = engine.make_map(3); g = engine.Game(w)
m.setup({"you": 0, "turns": 100, "cap": 40, "clock": 2.0, "nodes": w["nodes"], "edges": w["edges"], "bases": w["bases"]})
own, tr = list(g.owner), list(g.troops); S = []
for t in range(30):
    S.append((own, tr)); o0 = m.plan(own, tr, 0, m.DEF, 100 - t); o1 = m.plan(own, tr, 1, m.DEF, 100 - t); own, tr, a, b, r = m.step(own, tr, o0, o1)
    if r >= 0: break
print(len(S), "states n", m.N)
best = [9e9] * 3
for _ in range(15):
    t = time.perf_counter()
    for own, tr in S: m.plan(own, tr, 0, m.DEF, 60)
    best[0] = min(best[0], time.perf_counter() - t); t = time.perf_counter()
    for own, tr in S: m.step(own, tr, [], [])
    best[1] = min(best[1], time.perf_counter() - t); t = time.perf_counter()
    for own, tr in S: m.supply(own, 0)
    best[2] = min(best[2], time.perf_counter() - t)
print("plan us %.1f step us %.1f supply us %.1f" % tuple(1e6 * x / len(S) for x in best))
