"""核对 C++ 移植的进攻型陪练策略函数与 Python 原版逐条一致（沿双方策略对弈的真实局面，加随机参数与偏置）。"""
import ctypes, importlib.util, os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..")); sys.dont_write_bytecode = True
import engine
sp = importlib.util.spec_from_file_location("raider", os.path.join(HERE, "rivals/raider/main.py")); rd = importlib.util.module_from_spec(sp); sp.loader.exec_module(rd)
lib = ctypes.CDLL(os.path.join(HERE, "cpp/libraider.so")); lib.rl_maps(os.path.join(HERE, "maps_val.bin").encode()); lib.rl_policy.argtypes = [ctypes.c_int] + [ctypes.c_void_p] * 2 + [ctypes.c_int] * 2 + [ctypes.c_double] * 3 + [ctypes.c_void_p] * 2
rng = random.Random(int(sys.argv[1])); tot = bad = 0
for _ in range(int(sys.argv[2])):
    idx = rng.randrange(1000); m = engine.make_map(100000 + idx); g = engine.Game(m); n = g.n; ch = rd.build({"you": 0, "nodes": m["nodes"], "edges": m["edges"], "bases": m["bases"]})
    while g.winner is None:
        od = []
        for p in (0, 1):
            par = rng.choice([(0.5, 0.7, 1.0), (0.0, 0.4, 2.0), (1.0, 1.0, 0.0), (rng.random(), rng.random(), 3 * rng.random())]); bias = [rng.choice((0.0, .3, 1., 1., 1., 2.5)) for _ in range(n)] if rng.random() < .5 else None
            a = [tuple(o) for o in ch.policy(list(g.owner), list(g.troops), p, g.turn, par, bias)]; out = (ctypes.c_int * 900)()
            k = lib.rl_policy(idx, (ctypes.c_int * n)(*g.owner), (ctypes.c_int * n)(*g.troops), g.turn, p, *par, (ctypes.c_double * n)(*bias) if bias else None, out)
            b = [tuple(out[3 * i: 3 * i + 3]) for i in range(k)]; tot += 1; bad += [x for x in a if x[2] > 0] != b; od.append([list(x) for x in a])
        g.step(*od)
print(f"核对 {tot} 次决策，不一致 {bad} 次")
