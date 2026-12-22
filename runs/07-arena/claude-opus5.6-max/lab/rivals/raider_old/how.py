"""统计失守前 k 回合的兵力/产能比，区分偷家与碾压"""
import sys
sys.dont_write_bytecode = True
from dev import load, engine, seeds
A, B = load(sys.argv[1]), load(sys.argv[2])
for s in seeds(sys.argv[3]):
    w = engine.make_map(s); g = engine.Game(w)
    bots = [m.build({"type": "init", "you": p, "turns": 100, "cap": 40, "clock": 2.0, "nodes": w["nodes"], "edges": w["edges"], "bases": w["bases"]}) for p, m in enumerate((A, B))]
    H = []
    while g.winner is None:
        v = g.view()
        H.append(([sum(t for o, t in zip(g.owner, g.troops) if o == p) for p in (0, 1)], [sum(g.value[i] for i in g.supplied(p)) for p in (0, 1)]))
        g.step(*[bots[p](v["turn"], list(v["owner"]), list(v["troops"]), v["points"], 1.5) for p in (0, 1)])
    W = g.winner
    print(s, "win", W, g.reason[:4], "T", g.turn, "pts", g.points, " ".join(f"[-{k}: tr {H[-k][0]} pr {H[-k][1]}]" for k in (1, 3, 5, 8, 12) if len(H) >= k))
