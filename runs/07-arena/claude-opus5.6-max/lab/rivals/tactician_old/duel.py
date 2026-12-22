"""进程内对打小工具：python3 duel.py A目录 B目录 种子范围 [-v 种子 边]"""
import importlib.util, sys, time
from pathlib import Path
sys.path.insert(0, "/home/user/07-arena")
sys.dont_write_bytecode = True
import engine

def load(folder, name):
    spec = importlib.util.spec_from_file_location(name, str(Path(folder) / "main.py"))
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m

def cls(m):
    return getattr(m, "Tactician")

def play(ca, cb, seed, watch=False):
    w = engine.make_map(seed); g = engine.Game(w); bots = []; clk = [2.0, 2.0]
    for p, c in enumerate((ca, cb)):
        bots.append(c({"you": p, "turns": 100, "cap": 40, "nodes": w["nodes"], "edges": w["edges"], "bases": w["bases"]}))
    while g.winner is None:
        od = []
        for p in (0, 1):
            v = g.view(); v["clock"] = clk[p]
            t = time.perf_counter(); o = bots[p].act(v); clk[p] -= time.perf_counter() - t
            od.append([[s, d, int(k)] for (s, d), k in o.items() if k > 0])
        if watch:
            print(g.turn, "".join("AB."[x] for x in g.owner), g.troops, g.points)
            print("    A", od[0]); print("    B", od[1])
        g.step(*od)
    return g, [2.0 - c for c in clk]

if __name__ == "__main__":
    a, b, rng = sys.argv[1:4]
    lo, _, hi = rng.partition("-")
    A, B = cls(load(a, "bot_a")), cls(load(b, "bot_b"))
    W = [0, 0, 0]; kb = kl = 0; mx = 0; lost = []; rej = 0
    for s in range(int(lo), int(hi or lo) + 1):
        for sw in (0, 1):
            g, ck = play(B, A, s) if sw else play(A, B, s)
            mx = max(mx, ck[sw]); rej += g.rejected[sw]
            if g.winner == "draw": W[1] += 1
            elif g.winner == sw: W[0] += 1; kb += "大本营" in g.reason
            else: W[2] += 1; kl += "大本营" in g.reason; lost.append((s, sw, g.turn, g.points))
    print(f"胜{W[0]} 平{W[1]} 负{W[2]}  攻下大本营{kb} 失守{kl} 最长{mx:.2f}s 非法{rej}")
    print("负局", lost[:14])
