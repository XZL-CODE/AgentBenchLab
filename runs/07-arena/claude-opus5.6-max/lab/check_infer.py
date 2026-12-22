"""核对 bot 的纯 Python 推理与 C++ 参考实现：特征、第一轮分数、最终指令。用法：check_infer.py 权重.bin 状态数 随机种子"""
import ctypes, random, sys, os, time, tempfile, subprocess, importlib.util
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, "..")
sys.path.insert(0, ROOT); sys.path.insert(1, os.path.join(ROOT, "bot")); sys.dont_write_bytecode = True
import engine, brain
ck, cnt, seed = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
lib = ctypes.CDLL(os.path.join(HERE, "cpp/libnn.so")); lib.nl_maps(os.path.join(HERE, "maps_val.bin").encode()); assert lib.nl_load(ck.encode())
tmp = tempfile.mkdtemp(dir=HERE); subprocess.run([sys.executable, os.path.join(HERE, "export.py"), ck, tmp], check=True)
sp = importlib.util.spec_from_file_location("w", tmp + "/weights.py"); w = importlib.util.module_from_spec(sp); sp.loader.exec_module(w); os.remove(tmp + "/weights.py"); os.rmdir(tmp)
nets = brain.load(w.NETS, 'policy'); rng = random.Random(seed); F, W = 32, 12 * 5 + 1
same = tot = 0; ferr = lerr = 0.0; tf = 0.0; mxs = [0, 0]; states = 0
while states < cnt:
    idx = rng.randrange(1000); m = engine.make_map(100000 + idx); g = engine.Game(m); n = g.n
    brs = [brain.Brain({"you": p, "nodes": m["nodes"], "edges": m["edges"], "bases": m["bases"]}, nets) for p in (0, 1)]
    while g.winner is None and states < cnt:
        od = []
        for p in (0, 1):
            t0 = time.perf_counter(); o = brs[p].orders(g.turn, g.owner, g.troops, g.points); tf += time.perf_counter() - t0; states += 1
            X = (ctypes.c_float * (n * F))(); v = ctypes.c_float(); co = (ctypes.c_int * 400)(); lg = (ctypes.c_float * (n * W))(); mx = (ctypes.c_float * 2)()
            k = lib.nl_eval(idx, (ctypes.c_int * n)(*g.owner), (ctypes.c_int * n)(*g.troops), g.points[0], g.points[1], g.turn, p, X, ctypes.byref(v), co, lg, mx)
            mxs = [max(a, b) for a, b in zip(mxs, mx)]
            PX, EA = brs[p].features(g.turn, g.owner, g.troops, g.points, p); ferr = max(ferr, max(abs(PX[i][f] / brain.SX - X[i * F + f]) for i in range(n) for f in range(F)))
            projs = [net.forward(PX, brs[p].adj) for net in nets[0]]
            for i in range(n):
                if g.owner[i] == p and g.troops[i] > 0:
                    a = [s for s, _, _ in brs[p].scores(nets[0], projs, g.owner, g.troops, EA, p, i, g.troops[i], 0, -1, 0)]; b = [x for x in lg[i * W:(i + 1) * W] if x > -1e8]; assert len(a) == len(b); lerr = max(lerr, max(abs(x - y) for x, y in zip(a, b)))
            c = sorted(tuple(co[3 * q: 3 * q + 3]) for q in range(k)); q = sorted(map(tuple, o)); same += c == q; tot += 1
            od.append(o if rng.random() < .6 else [[i, rng.choice(g.adj[i]), rng.randint(1, g.troops[i])] for i in range(n) if g.owner[i] == p and g.troops[i] > 0 and rng.random() < .5])
        g.step(*od)
print(f"状态 {tot}，整套指令完全相同 {same} ({100*same/tot:.1f}%)，特征最大误差 {ferr:.4f}，分数最大误差 {lerr:.4f}，每次决策 {1000*tf/tot:.2f} 毫秒，C++ 端最大激活 {mxs[0]:.1f} / {mxs[1]:.1f}")
