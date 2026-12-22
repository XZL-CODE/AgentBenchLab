"""复现性：固定工作量模式下，路线的指纹不应随进程、哈希种子、Python 版本变化。
用法: PYTHONHASHSEED=任意 python bench/repeat.py 种子,种子,..."""
import hashlib, json, os, sys
sys.dont_write_bytecode = True
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import fleet, solve

out = []
for seed in map(int, sys.argv[1].split(",")):
    for red in (False, True):
        raw = fleet.generate(seed, red)
        routes, _ = solve.search(solve.Case(raw), 0, [60, 600])
        out.append([seed, red, fleet.evaluate(raw, routes)["profit"], routes])
print(sys.version.split()[0], [x[2] for x in out], hashlib.sha256(json.dumps(out).encode()).hexdigest()[:16])
