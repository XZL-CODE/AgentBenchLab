"""对完全不动的对手独自扩张，比较第 6/10/14 回合的产能、兵力、积分（低噪声的开局指标）"""
import sys, time
sys.dont_write_bytecode = True
from dev import load, engine, seeds
for path in sys.argv[2:]:
    M = load(path); acc = {}; n = 0; roll = 0; T = time.time()
    for s in seeds(sys.argv[1]):
        w = engine.make_map(s); g = engine.Game(w)
        b = M.build({"type": "init", "you": 0, "turns": 100, "cap": 40, "clock": 2.0, "nodes": w["nodes"], "edges": w["edges"], "bases": w["bases"]})
        n += 1
        for t in range(14):
            v = g.view()
            g.step(b(v["turn"], v["owner"], v["troops"], v["points"], 1.5), [])
            if g.winner is not None: break
            if g.turn in (6, 10, 14):
                a = acc.setdefault(g.turn, [0, 0, 0])
                a[0] += sum(g.value[i] for i in g.supplied(0)); a[1] += sum(x for o, x in zip(g.owner, g.troops) if o == 0); a[2] += g.points[0]
        if hasattr(b, "mem"): roll += b.mem.get("n", 0)
    print(f"{path:45s}", {t: [round(x / n, 1) for x in a] for t, a in acc.items()}, "rollouts/turn", round(roll / n / 14, 1), f"{time.time()-T:.0f}s")
