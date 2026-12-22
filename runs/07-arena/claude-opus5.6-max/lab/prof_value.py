import sys, os, random, time, cProfile, pstats
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..")); sys.path.insert(1, os.path.join(HERE, "..", "bot")); sys.dont_write_bytecode = True
import engine, brain, search
from weights import VALUE
vnet = brain.Net(VALUE[0], "value"); P = time.process_time; states = []
for sd in range(1, 9):
    m = engine.make_map(sd); g = engine.Game(m); b = brain.Brain({"you": 0, "nodes": m["nodes"], "edges": m["edges"], "bases": m["bases"]}, []); sm = search.Sim(b); v = search.Value(vnet, b, 0)
    while g.winner is None and g.turn < 60:
        m0, m1 = sm.masks(g.owner); states.append((v, g.owner[:], g.troops[:], m0, m1, g.points[:], g.turn)); g.step([list(o) for o in sm.policy(g.owner, g.troops, m0, m1, 0, g.turn, search.PARS[0])], [list(o) for o in sm.policy(g.owner, g.troops, m1, m0, 1, g.turn, search.PARS[2])])
def timeit(f, reps=3):
    best = 1e9
    for _ in range(reps):
        t = P(); [f(s) for s in states]; best = min(best, (P() - t) / len(states) * 1e6)
    return best
print("状态", len(states), "平均据点", sum(len(s[1]) for s in states) / len(states))
print("整个 value %.0f us" % timeit(lambda s: s[0](*s[1:])))
real = brain.Net.value_of; box = []
brain.Net.value_of = lambda self, H, adj, mine: 0.0
print("  特征+输入层 %.0f us" % timeit(lambda s: s[0](*s[1:])))
brain.Net.value_of = lambda self, H, adj, mine: box.append((self, H, adj, mine)) or 0.0
[s[0](*s[1:]) for s in states]; it = list(box)
t = min((lambda t0: ([n.trunk(H, a) for n, H, a, m in it], P() - t0)[1])(P()) for _ in range(3)); print("  trunk %.0f us" % (t / len(it) * 1e6))
b = states[0][0].b
print("  两次 bfs %.0f us" % timeit(lambda s: (s[0].b._bfs(s[4]), s[0].b._bfs(((1 << s[0].n) - 1) & ~s[3]))))
print("  两次 flood %.1f us" % timeit(lambda s: (s[0].b.flood(1 << s[0].mb, s[3]), s[0].b.flood(1 << s[0].ob, s[4]))))
