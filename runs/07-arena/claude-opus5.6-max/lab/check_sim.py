"""核对 C++ 仿真器与 engine.py 完全一致：随机指令（含非法指令），逐回合比较归属、兵力、积分、胜负。"""
import ctypes, random, sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, ".."))
import engine
lib = ctypes.CDLL(os.path.join(HERE, "cpp/libsim.so"))
cnt = lib.sl_load(os.path.join(HERE, "maps_val.bin").encode())
rng = random.Random(5); turns = 0; ends = {}
def rand_orders(g, p, style):
    out = []
    for i in range(g.n):
        if g.owner[i] != p and rng.random() < .97: continue
        left = g.troops[i]
        for _ in range(rng.choice((0, 1, 1, 2, 3))):
            if left <= 0 and rng.random() < .9: break
            num = left if rng.random() < style else rng.randint(0, max(1, left + (rng.random() < .05)))
            out.append([i, rng.choice(g.adj[i]) if rng.random() < .98 else rng.randrange(g.n), num]); left -= num
    return out
for idx in range(cnt):
    w = engine.make_map(100000 + idx); g = engine.Game(w); lib.sl_reset(idx); style = rng.random()
    while g.winner is None:
        o = [rand_orders(g, 0, style), rand_orders(g, 1, style)]
        c = []
        for x in o:
            flat = [v for od in x for v in od]; c += [(ctypes.c_int * max(1, len(flat)))(*flat), len(x)]
        out = (ctypes.c_int * (2 * g.n + 4))(); lib.sl_step(c[0], c[1], c[2], c[3], out); g.step(*o); turns += 1
        win = {-2: None, -1: "draw", 0: 0, 1: 1}[out[2 * g.n + 3]]
        assert list(out[:g.n]) == g.owner and list(out[g.n:2 * g.n]) == g.troops and list(out[2 * g.n:2 * g.n + 2]) == g.points and win == g.winner, (idx, g.turn)
    ends[g.reason] = ends.get(g.reason, 0) + 1
print("一致：", cnt, "局", turns, "回合", ends)
