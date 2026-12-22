"""核对 bot/search.py：step 对 engine.py，policy 对进攻型原版，Value 对 C++ 小网络；并测各部分 CPU 时间。用法：check_search.py 种子 局数 [小权重]"""
import ctypes, importlib.util, os, random, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..")); sys.path.insert(1, os.path.join(HERE, "..", "bot")); sys.dont_write_bytecode = True
os.environ["SMALLV"] = sys.argv[3] if len(sys.argv) > 3 else os.path.join(HERE, "final_value.bin")
import engine, brain, search
from weights import NETS, VALUE
sp = importlib.util.spec_from_file_location("raider", os.path.join(HERE, "rivals/raider/main.py")); rd = importlib.util.module_from_spec(sp); sp.loader.exec_module(rd)
lib = ctypes.CDLL(os.path.join(HERE, "cpp/libhy.so")); assert lib.hl_init(os.path.join(HERE, "maps_val.bin").encode(), os.path.join(HERE, "final_policy.bin").encode()); lib.hl_value.restype = ctypes.c_float
vnet = brain.load(VALUE, 'value'); rng = random.Random(int(sys.argv[1])); P = time.process_time; tm = {"step": 0, "policy": 0, "value": 0}; k = 0; ve = 0.0; bad = [0, 0]
for _ in range(int(sys.argv[2])):
    idx = rng.randrange(1000); m = engine.make_map(100000 + idx); g = engine.Game(m); n = g.n; ch = rd.build({"you": 0, "nodes": m["nodes"], "edges": m["edges"], "bases": m["bases"]})
    bs = [brain.Brain({"you": p, "nodes": m["nodes"], "edges": m["edges"], "bases": m["bases"]}, []) for p in (0, 1)]; sm = search.Sim(bs[0]); vs = [search.Value(vnet[0][0], bs[p], p) for p in (0, 1)]
    while g.winner is None:
        m0, m1 = sm.masks(g.owner); od = []
        for p in (0, 1):
            par = rng.choice(search.PARS + search.FOES); a = [tuple(o) for o in ch.policy(list(g.owner), list(g.troops), p, g.turn, par) if o[2] > 0]
            t = P(); b = sm.policy(g.owner, g.troops, *((m1, m0) if p else (m0, m1)), p, g.turn, par); tm["policy"] += P() - t; bad[0] += a != [tuple(o) for o in b if o[2] > 0]; od.append([list(o) for o in a])
            t = P(); v = vs[p](g.owner, g.troops, m0, m1, g.points, g.turn); tm["value"] += P() - t; c = lib.hl_value(idx, (ctypes.c_int * n)(*g.owner), (ctypes.c_int * n)(*g.troops), g.points[0], g.points[1], g.turn, p); ve = max(ve, abs(c - v))
        if rng.random() < .3: od[rng.randrange(2)] = [[i, rng.choice(g.adj[i]), rng.randint(1, g.troops[i])] for i in range(n) if g.owner[i] == rng.randrange(2) and g.troops[i]]; od = [[o for o in x if g.owner[o[0]] == p] for p, x in enumerate(od)]
        pts = g.points[:]; t = P(); own, tr, a0, a1, w = sm.step(g.owner, g.troops, od[0], od[1], pts); tm["step"] += P() - t; g.step(*od); k += 1
        if w is None: ok = own == g.owner and tr == g.troops and pts == g.points and (a0, a1) == sm.masks(own)
        else: ok = g.reason != "回合用完" and (w == 2 or g.winner == w)
        bad[1] += not ok
print(f"回合 {k}：policy 不一致 {bad[0]}，step 不一致 {bad[1]}，价值最大误差 {ve:.4f}；CPU 微秒：step {1e6*tm['step']/k:.0f} policy {5e5*tm['policy']/k:.0f} value {5e5*tm['value']/k:.0f}")
