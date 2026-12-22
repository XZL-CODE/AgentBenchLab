"""在真实时间预算下，统计每回合实际推演步数和用时。python steps.py bot目录 seq.jsonl"""
import sys, json, time, pathlib, importlib, io
root = pathlib.Path(__file__).resolve().parents[2]; sys.path[:0] = [str(root), sys.argv[1]]
import engine; _in = sys.stdin; sys.stdin = io.StringIO(""); import main as M, brain, weights; sys.stdin = _in
key = None; agg = {}; clock = 2.0
for l in open(sys.argv[2]):
    r = json.loads(l)
    if r["turn"] == 0: m = engine.make_map(r["seed"]); bot = brain.build(m["nodes"], m["edges"], m["bases"], weights.POLICY, weights.EVAL); clock = 2.0
    b = M.budget(r["turn"], clock); t0 = time.perf_counter(); c0 = bot.counter[0]
    if hasattr(M, 'DEPTH') and b >= M.MIN_SEARCH: bot.H = next(h for need, h in M.DEPTH if b / bot.step_time >= need)
    if b >= M.MIN_SEARCH: bot.act(r["me"], r["owner"], r["troops"], r["points"], r["turn"], (10**9, 10**9), (t0 + M.FOE_SHARE * b, t0 + b))
    dt = time.perf_counter() - t0; clock -= dt; a = agg.setdefault(min(r["turn"] // 5, 8), [0, 0, 0.0, 0.0]); a[0] += 1; a[1] += bot.counter[0] - c0; a[2] += dt; a[3] += b
for k, a in sorted(agg.items()): print(f"回合 {k*5:>2}+ 每回合 {a[1]/a[0]:.0f} 步，用时 {a[2]/a[0]*1e3:.1f} / 预算 {a[3]/a[0]*1e3:.1f} 毫秒，每步 {a[2]/max(a[1],1)*1e6:.0f} 微秒")
