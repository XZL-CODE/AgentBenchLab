import sys, duel, engine
a, b, s, sw = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); lo, hi = int(sys.argv[5]), int(sys.argv[6])
A = duel.load(a); B = duel.load(b); P = (B, A) if sw else (A, B)
w = engine.make_map(s); g = engine.Game(w); n = g.n
for p, m in enumerate(P):
    m.setup({"you": p, "turns": 100, "cap": 40, "clock": 2.0, "nodes": w["nodes"], "edges": w["edges"], "bases": w["bases"]})
print("val", list(enumerate(g.value))); print("adj", {i: x for i, x in enumerate(g.adj)}); print("bases", g.bases, "me(A)=", sw)
import time
while g.winner is None:
    os = []
    for p, m in enumerate(P):
        v = g.view(); v["clock"] = 2.0; os.append(m.act(v, time.perf_counter()))
    if lo <= g.turn <= hi:
        inc = [sum(g.value[i] for i in g.supplied(p)) for p in (0, 1)]; T = [sum(t for o, t in zip(g.owner, g.troops) if o == p) for p in (0, 1)]
        print(f"T{g.turn} pts{g.points} inc{inc} trp{T} | " + " ".join(f"{i}{'ab.'[o]}{t}" for i, (o, t) in enumerate(zip(g.owner, g.troops))))
        for p in (0, 1): print("     ", "ab"[p], "(me)" if p == sw else "", " ".join(f"{x}>{y}:{k}" for x, y, k in os[p]))
    g.step(*os)
print(g.winner, g.reason, g.points, g.turn)
