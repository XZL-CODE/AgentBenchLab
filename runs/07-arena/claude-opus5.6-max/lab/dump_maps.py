"""把 engine.make_map 生成的地图导出成二进制，供 C++ 仿真器读取。用法：dump_maps.py 起始种子 数量 输出文件 [进程数]
格式（int32）：数量；每张图：seed,n,m,base0,base1, value[n], troops[n], edges[2m]"""
import sys, array, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import engine
from concurrent.futures import ProcessPoolExecutor
def one(rng):
    out = array.array("i")
    for s in range(*rng):
        w = engine.make_map(s)
        n = len(w["nodes"])
        out.extend([s, n, len(w["edges"]), w["bases"][0], w["bases"][1]])
        out.extend(nd["value"] for nd in w["nodes"])
        out.extend(w["troops"])
        for a, b in w["edges"]:
            out.extend((a, b))
    return out.tobytes()
if __name__ == "__main__":
    lo, cnt, path = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
    jobs = int(sys.argv[4]) if len(sys.argv) > 4 else 1
    step = max(1, min(500, cnt // jobs))
    parts = [(a, min(a + step, lo + cnt)) for a in range(lo, lo + cnt, step)]
    with ProcessPoolExecutor(jobs) as pool, open(path, "wb") as f:
        f.write(array.array("i", [cnt]).tobytes())
        for blob in pool.map(one, parts):
            f.write(blob)
