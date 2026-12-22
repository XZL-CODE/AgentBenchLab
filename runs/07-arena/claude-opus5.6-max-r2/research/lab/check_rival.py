"""核对外部 bot 的 C++ 移植：同一局面序列上比较指令。python check_rival.py 名称 序列文件"""
import sys, json, pathlib, importlib.util
root = pathlib.Path(__file__).resolve().parents[2]; sys.path.insert(0, str(root)); import engine
spec = importlib.util.spec_from_file_location("rival", root / "research/rivals" / sys.argv[1] / "main.py"); R = importlib.util.module_from_spec(spec); spec.loader.exec_module(R)
bot = None; key = None; bad = tot = 0; first = None
def norm(o):
    d = {}
    for a, b, c in o: d[a, b] = d.get((a, b), 0) + c
    return {k: v for k, v in d.items() if v > 0}
for l in open(sys.argv[2]):
    r = json.loads(l)
    if (r["seed"], r["me"]) != key or r["turn"] == 0:
        key = (r["seed"], r["me"]); w = engine.make_map(r["seed"]); bot = R.Bot({"type": "init", "you": r["me"], "turns": 100, "cap": 40, "clock": 2.0, "nodes": w["nodes"], "edges": w["edges"], "bases": w["bases"]})
    o = bot.act({"type": "turn", "turn": r["turn"], "owner": r["owner"], "troops": r["troops"], "points": r["points"], "clock": 1e6}); tot += 1
    if norm(o) != norm(r["orders"]):
        bad += 1; first = first or (r, sorted(norm(o).items()), sorted(norm(r["orders"]).items()))
print(sys.argv[1], "turns", tot, "mismatch", bad); print(first or "")
