"""大兵力下的定点推理核对：单点兵力上限分档，比较 Python 与 C++（浮点）的首选一致率、价值误差；溢出会表现为巨大误差或异常。用法：check_big.py 种子"""
import ctypes, os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..")); sys.path.insert(1, os.path.join(HERE, "..", "bot")); sys.dont_write_bytecode = True
os.environ["SMALLV"] = os.path.join(HERE, "final_value.bin")
import engine, brain, search
from weights import NETS, VALUE
A = ctypes.CDLL(os.path.join(HERE, "cpp/libnn.so")); A.nl_maps(os.path.join(HERE, "maps_val.bin").encode()); assert A.nl_load(os.path.join(HERE, "final_policy.bin").encode())
B = ctypes.CDLL(os.path.join(HERE, "cpp/libhy.so")); assert B.hl_init(os.path.join(HERE, "maps_val.bin").encode(), os.path.join(HERE, "final_policy.bin").encode()); B.hl_value.restype = ctypes.c_float
nets, vnets = brain.load(NETS, "policy"), brain.load(VALUE, "value"); rng = random.Random(int(sys.argv[1])); W = 61
for top in (60, 240, 260, 1150, 1250, 2700, 3900):
    same = tot = 0; le = ve = 0.0; bad = 0
    for _ in range(40):
        idx = rng.randrange(1000); m = engine.make_map(100000 + idx); n = len(m["nodes"]); me = rng.randrange(2); b = brain.Brain({"you": me, "nodes": m["nodes"], "edges": m["edges"], "bases": m["bases"]}, nets); S = search.Searcher(b, vnets, lambda: 0.0)
        ow = [rng.choice((-1, 0, 0, 1, 1)) for _ in range(n)]; ow[m["bases"][0]], ow[m["bases"][1]] = 0, 1; tr = [rng.randint(0, 40) if rng.random() < .8 else rng.randint(0, top) for _ in range(n)]; tr[rng.randrange(n)] = top; turn = rng.randrange(20, 99); pts = [rng.randrange(1500), rng.randrange(1500)]
        X = (ctypes.c_float * (n * 32))(); v = ctypes.c_float(); co = (ctypes.c_int * 400)(); lg = (ctypes.c_float * (n * W))(); mx = (ctypes.c_float * 2)(); O, T = (ctypes.c_int * n)(*ow), (ctypes.c_int * n)(*tr)
        A.nl_eval(idx, O, T, pts[0], pts[1], turn, me, X, ctypes.byref(v), co, lg, mx)
        try:
            P = brain.Plans(b, turn, ow, tr, pts, me)
            for i in P.mine:
                a = [s for s, _, _ in P.options(i, tr[i], 0, -1, 0)[0]]; c = [x for x in lg[i * W:(i + 1) * W] if x > -1e8]; tot += 1; same += a.index(max(a)) == c.index(max(c)) or abs(max(c) - c[a.index(max(a))]) < 0.02 * (1 + abs(max(c))); le = max(le, max(abs(x - y) / (1 + abs(y)) for x, y in zip(a, c)))
            m0, m1 = S.sim.masks(ow); f = S.v[brain.level(max(tr))](ow, tr, m0, m1, pts, turn); c = B.hl_value(idx, O, T, pts[0], pts[1], turn, me); ve = max(ve, abs(f - c) / (1 + abs(c)))
        except (OverflowError, IndexError) as e: bad += 1
    print(f"单点最多 {top:>4} 兵：首选一致 {same}/{tot}，分数最大相对误差 {le:.3f}，价值最大相对误差 {ve:.3f}，异常 {bad}")
