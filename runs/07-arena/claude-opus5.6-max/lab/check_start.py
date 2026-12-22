"""测启动到回复 init 的耗时（每个版本多次取最大），以及 1000 兵以上僵局、空指令、终局回合等边界消息能否正常回复。"""
import json, os, subprocess, sys, time, random
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, ".."); sys.path.insert(0, ROOT); sys.dont_write_bytecode = True
import engine
def run(py):
    worst = 0
    for sd in (1, 2, 3, 4, 5):
        m = engine.make_map(sd); g = engine.Game(m); n = g.n; me = sd % 2; t = time.perf_counter()
        p = subprocess.Popen([py, "main.py"], cwd=os.path.join(ROOT, "bot"), stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        def ask(msg): p.stdin.write(json.dumps(msg) + "\n"); p.stdin.flush(); return json.loads(p.stdout.readline())
        assert ask({"type": "init", "you": me, "turns": 100, "cap": 40, "clock": 2.0, "nodes": m["nodes"], "edges": m["edges"], "bases": m["bases"]}) == {"ready": True}; worst = max(worst, time.perf_counter() - t)
        rng = random.Random(sd); clock = 2.0
        cases = [(0, list(g.owner), list(g.troops))]
        for top in (40, 700, 2600):
            ow = [rng.choice((-1, 0, 1)) for _ in range(n)]; ow[m["bases"][0]], ow[m["bases"][1]] = 0, 1; cases += [(rng.choice((30, 97, 99)), ow, [rng.randint(0, top) for _ in range(n)])]
        cases += [(50, [1 - me if i == m["bases"][1 - me] else me for i in range(n)], [40] * n), (60, [me if i == m["bases"][me] else 1 - me for i in range(n)], [5] * n), (70, [me if i == m["bases"][me] else -1 for i in range(n)], [0] * n), (99, [0] * (n // 2) + [1] * (n // 2), [3] * n)]
        for ck in (1.9, 0.3, 0.05):
            for turn, ow, tr in cases:
                r = ask({"type": "turn", "turn": turn, "owner": ow, "troops": tr, "points": [rng.randrange(900), rng.randrange(900)], "clock": ck})
                h = engine.Game(m); h.owner, h.troops = list(ow), list(tr); h.legal(me, r["orders"]); assert h.rejected[me] == 0, (turn, r)
        p.stdin.write('{"type":"end"}\n'); p.stdin.close(); p.wait(5); err = p.stderr.read(); assert not err, err; p.stdout.close(); p.stderr.close()
    print(os.path.basename(py), f"启动到 ready 最长 {worst*1000:.0f} 毫秒；边界局面全部回复且指令合法，标准错误为空")
for py in sys.argv[1:]: run(py)
