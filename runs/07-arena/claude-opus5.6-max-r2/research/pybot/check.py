"""按完整对局核对 bot/brain.py 与 C++ 实验台（含跨回合的计划延续），并测推演速度。
python check.py seq.jsonl b1 b2 推演回合数   （参数取自 bot/weights.py，须与生成 seq 的 theta/evaly 一致）"""
import sys, json, time, pathlib
here = pathlib.Path(__file__).resolve().parent; root = here.parents[1]; sys.path[:0] = [str(root), str(root / "bot")]
import engine, brain, weights
b1, b2, depth = map(int, sys.argv[2:5]); bot = None; key = None; bad = tot = ns = 0; tt = 0.0; first = None
def norm(o):
    d = {}
    for a, b, c in o: d[a, b] = d.get((a, b), 0) + c
    return d
for l in open(sys.argv[1]):
    r = json.loads(l)
    if (r["seed"], r["me"]) != key or r["turn"] == 0:
        key = (r["seed"], r["me"]); m = engine.make_map(r["seed"]); bot = brain.build(m["nodes"], m["edges"], m["bases"], weights.POLICY, weights.EVAL); bot.H = depth
    c0 = bot.counter[0]; t0 = time.perf_counter(); o = bot.act(r["me"], r["owner"], r["troops"], r["points"], r["turn"], (b1, b2)); tt += time.perf_counter() - t0; ns += bot.counter[0] - c0; tot += 1
    if norm(o) != norm(r["orders"]): bad += 1; first = first or (r["seed"], r["turn"], sorted(norm(o).items()), sorted(norm(r["orders"]).items()))
print(f"回合 {tot}，与 C++ 不一致 {bad}；每推演步 {tt / ns * 1e6:.0f} 微秒，每回合 {ns / tot:.0f} 步 {tt / tot * 1e3:.1f} 毫秒"); print(first or "")
