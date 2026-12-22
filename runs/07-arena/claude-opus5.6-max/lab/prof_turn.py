"""测一回合完整决策的 CPU 时间构成：网络推理、每次推演、给定推演次数下的整回合耗时；并核对固定推演次数下指令合法。"""
import sys, os, time, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..")); sys.path.insert(1, os.path.join(HERE, "..", "bot")); sys.dont_write_bytecode = True
import engine, brain, search
from tactics import guard
from weights import NETS, VALUE
P = time.process_time; nets = brain.load(NETS, 'policy'); vn = brain.load(VALUE, 'value'); B = int(sys.argv[1]) if len(sys.argv) > 1 else 25; tn = ts = 0.0; k = c = 0
for sd in range(1, 5):
    m = engine.make_map(sd); g = engine.Game(m); bs = [brain.Brain({"you": p, "nodes": m["nodes"], "edges": m["edges"], "bases": m["bases"]}, nets) for p in (0, 1)]; S = [search.Searcher(b, vn, P) for b in bs]
    while g.winner is None and g.turn < 40:
        od = []
        for p in (0, 1):
            t = P(); net = brain.Plans(bs[p], g.turn, g.owner, g.troops, g.points, p); t1 = P(); n0 = S[p].count; o = S[p].choose(g.turn, g.owner, g.troops, g.points, net, guard, 1e18, B); t2 = P(); tn += t1 - t; ts += t2 - t1; c += S[p].count - n0; k += 1; od.append(o)
        g.step(*od)
    assert g.rejected == [0, 0], g.rejected
print(f"每回合：网络 {1000*tn/k:.2f} ms，搜索 {1000*ts/k:.2f} ms（{c/k:.1f} 次推演，折合每次 {1000*ts/c:.3f} ms），合计 {1000*(tn+ts)/k:.2f} ms；非法指令 0")
