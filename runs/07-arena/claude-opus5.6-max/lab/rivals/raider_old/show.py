import sys
sys.dont_write_bytecode = True
from dev import load, engine
A, B, s = load(sys.argv[1]), load(sys.argv[2]), int(sys.argv[3])
lo, hi = (int(x) for x in (sys.argv[4] if len(sys.argv) > 4 else "0-99").split("-"))
w = engine.make_map(s); g = engine.Game(w)
print("bases", w["bases"], "val", [n["value"] for n in w["nodes"]])
print("adj", {i: a for i, a in enumerate(g.adj)})
bots = [m.build({"type": "init", "you": p, "turns": 100, "cap": 40, "clock": 2.0, "nodes": w["nodes"], "edges": w["edges"], "bases": w["bases"]}) for p, m in enumerate((A, B))]
hist = []
while g.winner is None:
    v = g.view()
    os = [bots[p](v["turn"], list(v["owner"]), list(v["troops"]), v["points"], 1.5) for p in (0, 1)]
    prod = [sum(g.value[i] for i in g.supplied(p)) for p in (0, 1)]
    tot = [sum(t for o, t in zip(g.owner, g.troops) if o == p) for p in (0, 1)]
    hist.append(f"T{v['turn']} prod {prod} troops {tot} pts {v['points']}\n   " + " ".join(f"{i}{'AB.'[o]}{t}" for i, (o, t) in enumerate(zip(v['owner'], v['troops']))) + f"\n   A {os[0]}\n   B {os[1]}")
    g.step(*os)
for t, h in enumerate(hist):
    if lo <= t <= hi or t >= len(hist) - 5: print(h)
print(g.winner, g.reason, g.turn, g.points)
