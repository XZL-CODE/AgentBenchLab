"""把调好的 theta/evalx 写成 bot 用的 weights.py。python make_weights.py theta evalx 输出文件"""
import sys
XT = [5, 8, 11, 15, 20, 27, 38, 60, 1000]; FI = [0, 1, 2, 3, 4, 5, 7, 14]
USE = ["HOLD_ATT", "HOLD_BASE", "N_A", "N_B", "N_C", "N_CONT", "E_A", "E_B", "E_F", "E_SUP", "FE", "FE_T", "GAMMA", "E_BASE"]
P = {l.split()[0]: float(l.split()[1]) for l in open(sys.argv[1]) if l.strip()}
W = [(XT[b], tuple(float(l.split()[i]) for i in FI)) for b, l in enumerate(open(sys.argv[2]))]
with open(sys.argv[3], "w") as f:
    f.write('"""离线自对弈调出的参数（由 research/lab/make_weights.py 生成）。"""\n\n# 启发式策略参数\nPOLICY = {\n')
    f.write("".join(f'    "{k}": {P[k]!r},\n' for k in USE) + "}\n\n")
    f.write("# 局面评估权重：(回合上界, (兵力差, 断粮兵力差, 产能差, 积分差, 兵力比, 产能比, 预计积分, 据点数差))\nEVAL = [\n")
    f.write("".join(f"    ({hi}, {w!r}),\n" for hi, w in W) + "]\n")
