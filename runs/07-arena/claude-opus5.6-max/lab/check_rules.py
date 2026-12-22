"""用官方引擎跑完整对局，核对 bot 每一回合：指令全部合法；推演器对"己方指令+对方指令"的下一局面预测与引擎一致（含终局积分）。"""
import sys, os, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..")); sys.path.insert(1, os.path.join(HERE, "..", "bot")); sys.dont_write_bytecode = True
import engine, brain, search, time
from tactics import guard, quick
from weights import NETS, VALUE
nets = brain.load(NETS, 'policy'); vn = brain.load(VALUE, 'value'); rng = random.Random(int(sys.argv[1])); turns = 0; ends = {}
for _ in range(int(sys.argv[2])):
    m = engine.make_map(rng.randrange(10 ** 6)); g = engine.Game(m); bs = [brain.Brain({"you": p, "nodes": m["nodes"], "edges": m["edges"], "bases": m["bases"]}, nets) for p in (0, 1)]; S = [search.Searcher(b, vn, time.perf_counter) for b in bs]; weak = rng.random() < .6
    g.turn = rng.choice((0, 0, 85, 92))
    while g.winner is None:
        od = [S[p].choose(g.turn, g.owner[:], g.troops[:], g.points[:], brain.Plans(bs[p], g.turn, g.owner, g.troops, g.points, p), guard, 1e18, 4) if not (weak and p) else quick(bs[p], g.turn, g.owner, g.troops, p) for p in (0, 1)]
        assert all(type(v) is int for o in od for x in o for v in x); pts = g.points[:]; own, tr, a, b, w = S[0].sim.step(g.owner, g.troops, od[0], od[1], pts); g.step(*od); turns += 1
        assert g.rejected == [0, 0]
        if g.reason in ("", "回合用完"): assert own == g.owner and tr == g.troops and pts == g.points and w is None
        else: assert w == 2 or w == g.winner
    ends[g.reason] = ends.get(g.reason, 0) + 1
print("回合", turns, "全部合法且预测一致", ends)
