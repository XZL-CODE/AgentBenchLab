import sys
from duel import load, engine
a, b, seed = load(sys.argv[1]), load(sys.argv[2]), int(sys.argv[3])
lo, hi = (int(x) for x in sys.argv[4].split("-"))
w = engine.make_map(seed); g = engine.Game(w)
bots = [m.Bot({"type":"init","you":p,"turns":100,"cap":40,"nodes":w["nodes"],"edges":w["edges"],"bases":w["bases"]}) for p, m in enumerate((a, b))]
print("adj", {i: g.adj[i] for i in range(g.n)}); print("val", g.value)
while g.winner is None:
    o = []
    for p in (0, 1):
        s = g.view(); o.append(bots[p].act(s))
    if lo <= g.turn <= hi:
        pr = [sum(g.value[i] for i in range(g.n) if g.owner[i] == p) for p in (0, 1)]
        tr = [sum(g.troops[i] for i in range(g.n) if g.owner[i] == p) for p in (0, 1)]
        print(f"T{g.turn} prod{pr} tr{tr} pts{g.points}", " ".join(f"{i}{'AB.'[g.owner[i]]}{g.troops[i]}" for i in range(g.n)))
        print("   A", " ".join(f"{x}>{y}:{k}" for x, y, k in o[0]), " | B", " ".join(f"{x}>{y}:{k}" for x, y, k in o[1]))
    g.step(*o)
print(g.winner, g.reason, g.turn, g.points)
