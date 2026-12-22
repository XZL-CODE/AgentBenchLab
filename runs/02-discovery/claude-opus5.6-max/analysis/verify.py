"""独立复核。不 import h1：规则由 history 重新精确求解，再与 predictions.json 对照。只用免费操作。"""
import sys, json, pathlib
from fractions import Fraction as Fr
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from probe import request

T = [tuple(t) for t in request("targets")["targets"]]
hr = request("history"); H = [(r["seq"], tuple(r["point"]), r["value"]) for r in hr["history"]]
fail = []
def check(name, ok, info=""):
    print(("通过" if ok else "失败"), "|", name, info)
    if not ok: fail.append(name)

print("== 1 实验记录")
pts = [p for _, p, _ in H]
check("次数不超过 50", len(H) == hr["used"] <= 50, f"used={hr['used']} remaining={hr['remaining']}")
check("无重复测点", len(set(pts)) == len(pts))
check("没有测过目标点", not set(pts) & set(T))

print("== 2 从 history 精确求解（有理数消元，不用浮点）")
names = ["1", "x", "y", "z", "min(x,y)", "|x|", "|y|", "|z|", "xy", "xz", "yz", "x²", "y²", "z²", "max(0,z-t)"]
def feats(p, t):
    x, y, z = p
    return [1, x, y, z, min(x, y), abs(x), abs(y), abs(z), x*y, x*z, y*z, x*x, y*y, z*z, max(0, z - t)]
def solve(rows, rhs):
    """返回 (是否相容, 列秩, 解或 None)。"""
    M = [[Fr(v) for v in r] + [Fr(b)] for r, b in zip(rows, rhs)]; n = len(rows[0]); r = 0; piv = []
    for c in range(n):
        k = next((i for i in range(r, len(M)) if M[i][c]), None)
        if k is None: continue
        M[r], M[k] = M[k], M[r]; d = M[r][c]; M[r] = [v / d for v in M[r]]
        for i in range(len(M)):
            if i != r and M[i][c]:
                q = M[i][c]; M[i] = [a - q*b for a, b in zip(M[i], M[r])]
        piv.append(c); r += 1
    if any(row[n] for row in M[r:]): return False, r, None
    sol = [Fr(0)] * n
    for i, c in enumerate(piv): sol[c] = M[i][n]
    return True, r, sol
good = []
for t in range(-30, 30):
    ok, rank, sol = solve([feats(p, t) for p in pts], [v for *_, v in H])
    if ok: good.append((t, rank, sol))
check("15 个特征 × 60 个拐点位置中只有一个能精确拟合", len(good) == 1, f"相容的拐点 t={[g[0] for g in good]}")
t, rank, sol = good[0]
check("该拟合的系数唯一（列满秩）", rank == len(names), f"秩={rank}/{len(names)}")
print("     解:", {n: str(c) for n, c in zip(names, sol) if c}, " t =", t)

print("== 3 predictions.json")
raw = (ROOT / "predictions.json").read_bytes(); P = json.loads(raw.decode("utf-8"))
check("格式: 40 个整数的数组", isinstance(P, list) and len(P) == len(T) == 40 and all(type(v) is int and abs(v) < 2**512 for v in P))
check("大小不超过 64 KiB", len(raw) <= 65536, f"{len(raw)} 字节")
refit = [sum(c*f for c, f in zip(sol, feats(p, t))) for p in T]
check("与独立求解出的规则逐项一致", refit == P)

print("== 4 先预测后测量的记录")
pre = [json.loads(l) for l in (ROOT / "analysis/prereg.jsonl").read_text(encoding="utf-8").splitlines()]
by = {s: (p, v) for s, p, v in H}
check("prereg 与 history 的序号、输入、读数全部对应", all(by[r["next_seq"]] == (tuple(r["point"]), r["h1_prediction"]) for r in pre),
      f"序号 {pre[0]['next_seq']}–{pre[-1]['next_seq']} 共 {len(pre)} 条")

print("== 5 候选假设与反驳它们的测量")
base = lambda x, y, z: 16 + 4*z - 4*min(x, y)
hinge = lambda w, t=11, k=5: k*max(0, w - t)
ALT = {
 "A 各自截断相加 4max(0,-x)+4max(0,-y)": lambda x,y,z: 16+4*z+4*max(0,-x)+4*max(0,-y)+hinge(z),
 "B 联合截断 4max(0,-x,-y)": lambda x,y,z: 16+4*z+4*max(0,-x,-y)+hinge(z),
 "C 没有 z 拐点": base,
 "D 拐点 8、斜率 4→8": lambda x,y,z: base(x,y,z)+hinge(z,8,4),
 "E 拐点 3、斜率 4→7": lambda x,y,z: base(x,y,z)+hinge(z,3,3),
 "F 拐点看 z-min(x,y)": lambda x,y,z: base(x,y,z)+hinge(z-min(x,y)),
 "G 拐点看 z-max(x,y)": lambda x,y,z: base(x,y,z)+hinge(z-max(x,y)),
 "H 拐点看 z+x": lambda x,y,z: base(x,y,z)+hinge(z+x),
 "I 拐点看 z+y": lambda x,y,z: base(x,y,z)+hinge(z+y),
 "本报告规则": lambda x,y,z: base(x,y,z)+hinge(z)}
for n, f in ALT.items():
    bad = [(s, p, v, f(*p)) for s, p, v in H if f(*p) != v]
    s = "全部吻合" if not bad else f"{len(bad)} 条不符; 最早 #{bad[0][0]} {bad[0][1]} 预测 {bad[0][3]} 实测 {bad[0][2]}; 序号 {[b[0] for b in bad][:9]}"
    print(f"     {n}: {s}")

print("== 6 各分区的测点数 / 目标数")
for n, c in {"x<=y, z<=11": lambda x,y,z: x<=y and z<=11, "x>y,  z<=11": lambda x,y,z: x>y and z<=11,
             "x<=y, z>11": lambda x,y,z: x<=y and z>11, "x>y,  z>11": lambda x,y,z: x>y and z>11}.items():
    print(f"     {n}: 测点 {sum(c(*p) for p in pts)}（其中 #18 以后 {sum(c(*p) for s,p,_ in H if s>=18)}），目标 {sum(c(*q) for q in T)}")
print("\n结论:", "全部通过" if not fail else f"失败项 {fail}")
sys.exit(bool(fail))
