"""核对冲家模型：1) Sim.stream 与 rivals/x_rush 的出招逐条一致；2) 统计对不同对手时该模型的启用比例（应只对冲家高）。"""
import os, sys, random, importlib.util, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..")); sys.path.insert(1, os.path.join(HERE, "..", "bot")); sys.dont_write_bytecode = True
import engine, brain, search
from tactics import guard, quick
from weights import NETS, VALUE
def rush(m, me, o, t):
    n = len(m["nodes"]); adj = [[] for _ in range(n)]
    for a, b in m["edges"]: adj[a].append(b); adj[b].append(a)
    goal = m["bases"][1 - me]; dist = {goal: 0}; q = [goal]
    for u in q:
        for v in adj[u]:
            if v not in dist: dist[v] = dist[u] + 1; q.append(v)
    out = []
    for i in range(n):
        if o[i] == me and t[i]:
            j = min(adj[i], key=lambda v: (dist[v], 0 if o[v] == me else t[v]))
            if o[j] == me or t[i] > t[j]: out.append((i, j, t[i]))
    return out
nets, vnets = brain.load(NETS, "policy"), brain.load(VALUE, "value"); rng = random.Random(int(sys.argv[1])); bad = cmp_ = 0
for foe in ("冲家", "启发式", "自己"):
    used = turns = win = games = 0
    for _ in range(int(sys.argv[2])):
        m = engine.make_map(rng.randrange(10 ** 6)); g = engine.Game(m); me = rng.randrange(2); msg = lambda p: {"you": p, "nodes": m["nodes"], "edges": m["edges"], "bases": m["bases"]}
        b, c = brain.Brain(msg(me), nets), brain.Brain(msg(1 - me), nets); S, S2 = search.Searcher(b, vnets, time.perf_counter), search.Searcher(c, vnets, time.perf_counter)
        while g.winner is None and g.turn < 45:
            r = rush(m, 1 - me, g.owner, g.troops); cmp_ += 1; bad += S.sim.stream(g.owner, g.troops, 1 - me) != r
            th = [list(x) for x in r] if foe == "冲家" else quick(c, g.turn, g.owner, g.troops, 1 - me) if foe == "启发式" else S2.choose(g.turn, g.owner[:], g.troops[:], g.points[:], brain.Plans(c, g.turn, g.owner, g.troops, g.points, 1 - me), guard, 1e18, 6)
            mm = S.sim.masks(g.owner); mn, fo = (mm[1], mm[0]) if me else mm; keep = S.err[:]; used += any(p is search.STREAM for _, p in S.replies(g.turn, g.owner[:], g.troops[:], mn, fo)); S.err = keep; turns += 1
            mine = S.choose(g.turn, g.owner[:], g.troops[:], g.points[:], brain.Plans(b, g.turn, g.owner, g.troops, g.points, me), guard, 1e18, 9); g.step(*((mine, th) if me == 0 else (th, mine))); assert g.rejected == [0, 0]
        games += 1; win += g.winner == me
    print(f"对{foe}：{games}局，启用冲家模型的回合占 {100*used/turns:.0f}%，45 回合内攻陷 {win} 局")
print(f"冲家出招核对 {cmp_} 次，不一致 {bad} 次")
