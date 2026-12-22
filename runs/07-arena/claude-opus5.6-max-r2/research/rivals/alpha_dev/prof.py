import sys, time
sys.dont_write_bytecode = True
sys.path.insert(0, "/home/user/07-arena/research/rivals/alpha_dev")
import duel, engine
m = duel.load(sys.argv[1], "mx")
its = int(sys.argv[2]) if len(sys.argv) > 2 else 12
tot = 0; roll = 0; turns = 0; mx = 0
for s in (1, 2, 3, 4):
    w = engine.make_map(s); g = engine.Game(w)
    init = {"nodes": w["nodes"], "edges": w["edges"], "bases": w["bases"]}
    b = [m.Bot(dict(init, you=k), iters=its) for k in (0, 1)]
    while g.winner is None:
        o = []
        for x in b:
            v = g.view(); c = time.process_time(); r = x.turn(v, 0); c = time.process_time() - c
            tot += c; turns += 1; mx = max(mx, c); o.append([list(q) for q in r])
        g.step(*o)
    print(s, g.winner, g.reason, g.turn, g.points, "rejected", g.rejected)
    roll += sum(getattr(x, "count", 0) for x in b)
print(f"cpu/turn {1000*tot/turns:.2f} ms  max {1000*mx:.1f} ms  rollouts/turn {roll/turns:.1f}  us/rollout {1e6*tot/max(1,roll):.0f}")
