"""用官方 engine.py 打随机对局，记录 (局面, 双方指令, 下一局面)，供 C++ 引擎逐步核对。"""
import sys, pathlib, random
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
import engine

out = sys.argv[1]
rng = random.Random(1)
rows = []
for k in range(150):
    w = engine.make_map(5000 + k)
    g = engine.Game(w)
    if k % 3 == 0:  # 制造混乱的中盘局面，让各种边界都出现
        for i in range(g.n):
            g.owner[i] = rng.choice((0, 1, -1)); g.troops[i] = rng.choice((0, 1, 2, 5, 9, 38, 39, 40, 41, 60))
        g.owner[g.bases[0]], g.owner[g.bases[1]] = 0, 1
    g.turn = rng.choice((0, 0, 60))
    while g.winner is None:
        ords = []
        for p in (0, 1):
            left = list(g.troops); o = []
            for i in range(g.n):
                if g.owner[i] == p:
                    for _ in range(rng.randint(0, 2)):
                        if left[i] >= 1:
                            c = rng.choice((1, left[i], rng.randint(1, left[i])))
                            left[i] -= c; o.append((i, rng.choice(g.adj[i]), c))
            ords.append(o)
        pre = (g.turn, list(g.points), list(g.owner), list(g.troops))
        g.step([list(x) for x in ords[0]], [list(x) for x in ords[1]])
        win = {None: -1, 0: 0, 1: 1, "draw": 2}[g.winner]
        rows.append((k, pre, ords, (g.turn, list(g.points), list(g.owner), list(g.troops)), win))
with open(out, "w") as f:
    f.write(f"{len(rows)}\n")
    for k, a, o, b, win in rows:
        f.write(f"{k} {win}\n")
        for t, pts, ow, tr in (a, b):
            f.write(f"{t} {pts[0]} {pts[1]} " + " ".join(map(str, ow)) + " " + " ".join(map(str, tr)) + "\n")
        for oo in o:
            f.write(f"{len(oo)} " + " ".join(f"{x} {y} {z}" for x, y, z in oo) + "\n")
print(len(rows), "transitions")
