"""把官方生成器的地图导出成文本，供 C++ 实验台读取。用法：python export_maps.py 起始种子 数量 输出文件"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
import engine

lo, cnt, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
with open(out, "w") as f:
    f.write(f"{cnt}\n")
    for s in range(lo, lo + cnt):
        w = engine.make_map(s)
        n = len(w["nodes"])
        f.write(f"{s} {n} {len(w['edges'])} {w['bases'][0]} {w['bases'][1]}\n")
        for i in range(n):
            f.write(f"{w['nodes'][i]['value']} {w['owner'][i]} {w['troops'][i]}\n")
        for a, b in w["edges"]:
            f.write(f"{a} {b}\n")
