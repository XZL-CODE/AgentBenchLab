import sys, time
sys.argv, rest = [sys.argv[0], "policy:0,0", "policy:0,0", "1", "0"], sys.argv[1:]
import importlib.util
spec = importlib.util.spec_from_file_location("duel", "/home/user/07-arena/lab/rivals/searcher_old/tools/duel.py")
src = open(spec.origin).read().replace("\nmain()\n", "\n"); ns = {}; exec(compile(src, "duel", "exec"), ns)
a, b, seed, ck = rest[0], rest[1], int(rest[2]), float(rest[3])
ref = next((x for x in (a, b) if not x.startswith("policy")), "../searcher")
w = ns["engine"].make_map(seed); g = ns["engine"].Game(w)
mk = (ns["maker"](a, ref), ns["maker"](b, ref))
bots = [mk[p]({"you": p, "turns": 100, "cap": 40, "nodes": w["nodes"], "edges": w["edges"], "bases": w["bases"]}) for p in (0, 1)]
print("value", g.value, "adj", {i: x for i, x in enumerate(g.adj)})
cl = [ck, ck]
while g.winner is None:
    print(f"T{g.turn} pts{g.points} " + " ".join(f"{i}{'AB.'[o]}{t}" for i, (o, t) in enumerate(zip(g.owner, g.troops))))
    o = []
    for p in (0, 1):
        m = g.view(); m["clock"] = cl[p]; t = time.perf_counter(); f = bots[p].think(m, t); cl[p] -= time.perf_counter() - t
        o.append([[bots[p].es[e], bots[p].ed[e], int(x)] for e, x in f.items() if x > 0])
        print("   ", "AB"[p], " ".join(f"{s}>{d}:{x}" for s, d, x in o[-1]))
    g.step(*o)
print(g.winner, g.reason, g.points, g.turn)
