"""实测打包推理里每一格的最大绝对值，确认离 32 位有符号上限有多远（溢出会悄悄串到相邻格）。"""
import sys, os, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..")); sys.path.insert(1, os.path.join(HERE, "..", "bot")); sys.dont_write_bytecode = True
import engine, brain
from weights import NETS
nets = brain.load(NETS, 'policy'); peak = {}
def seen(tag, v, slots):
    b = (v + brain._offset(slots)).to_bytes(4 * slots, "little"); m = max(abs(x - brain.B31) for x in memoryview(b).cast("I")); peak[tag] = max(peak.get(tag, 0), m)
def trace(net, X, adj):
    from operator import mul
    D = net.D; H = []
    for x in X:
        y = sum(map(mul, x, net.win)) + net.bin; seen("输入层", y, D); H.append([max(0, v - brain.B31) >> brain.SHIFT for v in memoryview((y + net.offD).to_bytes(4 * D, "little")).cast("I")])
    for wsn, wg, b in net.layers:
        g = [sum(c) // len(H) for c in zip(*H)]; gb = sum(map(mul, g, wg)) + b; seen("全局项", gb, D); S = []; M = []
        for h in H:
            y = sum(map(mul, h, wsn)); seen("自身+邻居段", y, 2 * D); y += net.off2D; S.append((y & net.maskD) - net.offD); M.append((y >> 32 * D) - net.offD)
        N = []
        for i, h in enumerate(H):
            y = S[i] + gb + sum(M[j] for j in adj[i]); seen("层输出", y, D); N.append([a + (max(0, v - brain.B31) >> brain.SHIFT) for a, v in zip(h, memoryview((y + net.offD).to_bytes(4 * D, "little")).cast("I"))])
        H = N
    for h in H: seen("头部", sum(map(mul, h, net.head)), 3 * net.Z)
rng = random.Random(int(sys.argv[1]))
for _ in range(int(sys.argv[2])):
    m = engine.make_map(rng.randrange(10 ** 6)); g = engine.Game(m); b = [brain.Brain({"you": p, "nodes": m["nodes"], "edges": m["edges"], "bases": m["bases"]}, nets) for p in (0, 1)]
    while g.winner is None:
        od = []
        for p in (0, 1):
            X, _ = b[p].features(g.turn, g.owner, g.troops, g.points, p); [trace(n, X, b[p].adj) for n in nets[0]]; od.append(b[p].orders(g.turn, g.owner, g.troops, g.points, rng=rng))
        g.step(*od)
print({k: f"{v / 2**31:.1%}" for k, v in peak.items()}, "（占 32 位有符号上限的比例）")
