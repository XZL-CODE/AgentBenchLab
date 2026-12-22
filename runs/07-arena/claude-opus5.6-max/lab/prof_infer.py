"""分段测量 bot 推理的 CPU 时间（进程时间，不受别的进程影响）。"""
import sys, os, time, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..")); sys.path.insert(1, os.path.join(HERE, "..", "bot")); sys.dont_write_bytecode = True
import engine, brain
t = time.process_time(); from weights import NETS; nets = brain.load(NETS, 'policy'); print(f"加载 {1000*(time.process_time()-t):.0f} ms")
P = time.process_time; acc = {"特征": 0, "网络": 0, "出招": 0}; k = 0
for sd in range(1, 5):
    m = engine.make_map(sd); g = engine.Game(m); bs = [brain.Brain({"you": p, "nodes": m["nodes"], "edges": m["edges"], "bases": m["bases"]}, nets) for p in (0, 1)]; rng = random.Random(sd)
    while g.winner is None:
        od = []
        for p in (0, 1):
            a = P(); X, EA = bs[p].features(g.turn, g.owner, g.troops, g.points, p); b = P(); pr = [n.forward(X, bs[p].adj) for n in nets]; c = P(); bs[p].project = lambda *_: (pr, EA); o = bs[p].orders(g.turn, g.owner, g.troops, g.points, temp=.5, rng=rng); d = P(); del bs[p].project
            acc["特征"] += b - a; acc["网络"] += c - b; acc["出招"] += d - c; k += 1; od.append(o)
        g.step(*od)
print({a: f"{1000*b/k:.2f} ms" for a, b in acc.items()}, "回合数", k)
