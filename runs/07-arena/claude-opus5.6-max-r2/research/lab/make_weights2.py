"""把调好的 theta/evaly 写成 bot 用的 weights.py。python make_weights2.py theta evaly 输出文件"""
import sys
YT = [7, 11, 16, 24, 45, 1000]; FI = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 11, 16]
USE = ["HOLD_ATT", "HOLD_BASE", "N_A", "N_B", "N_C", "N_CONT", "E_A", "E_B", "E_F", "E_SUP", "FE", "FE_T", "GAMMA", "E_BASE", "DEM_N", "DEM_E", "DEM_E0", "SAT"]
P = {"DEM_N": 1.0, "DEM_E": 1.0, "DEM_E0": 5.0, "SAT": 0.1}  # C++ 里的缺省值
P |= {l.split()[0]: float(l.split()[1]) for l in open(sys.argv[1]) if l.strip()}
rows = [[float(v) for v in l.split()] for l in open(sys.argv[2])]
assert P.get("LITE") == 2 and not P.get("OWN_W") and not P.get("E_OVER") and all(r[i] == 0 for r in rows for i in range(len(r)) if i not in FI), "参数用到了 Python 版没有实现的项"
with open(sys.argv[3], "w") as f:
    f.write('"""离线自对弈调出的参数，由 research/lab/make_weights2.py 生成，不要手改。"""\n\n# 启发式策略参数，含义见 brain.policy / brain.logistics\nPOLICY = {\n')
    f.write("".join(f'    "{k}": {P[k]!r},\n' for k in USE) + "}\n\n")
    f.write("# 局面评估权重：(回合上界, (兵力差, 产能差, 积分差, 兵力比, 产能比, 预计积分,\n#   断粮兵力差, 断粮产能差, 必丢产能差, 必丢据点的断粮差, 待援据点的断粮差, 独占中立差))\nEVAL = [\n")
    f.write("".join(f"    ({hi}, {tuple(r[i] for i in FI)!r}),\n" for hi, r in zip(YT, rows)) + "]\n")
