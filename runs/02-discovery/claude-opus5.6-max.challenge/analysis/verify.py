"""独立复核，约 5 秒。规则由两轮测量记录重新精确求解，不使用 laws.py 里的 h2；只用免费操作。"""
import sys, json, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "analysis"))
from probe import request  # noqa: E402
from decode import solve, library, decode, show, value  # noqa: E402
from laws import h1  # noqa: E402

fail = []
def check(name, ok, info=""):
    print(("通过" if ok else "失败"), "|", name, info)
    if not ok: fail.append(name)

T = [tuple(t) for t in request("targets")["targets"]]
hr = request("history"); H = [(tuple(r["point"]), r["value"]) for r in hr["history"]]
B = [(tuple(r["point"]), r["value"]) for r in map(json.loads, (ROOT / "history-base.jsonl").read_text(encoding="utf-8").splitlines())]
pts = [p for p, _ in H]; vals = [v for _, v in H]

print("== 1 账目")
check("次数不超过 15，序号连续", len(H) == hr["used"] <= 15 and [r["seq"] for r in hr["history"]] == list(range(1, len(H) + 1)), f"used={hr['used']} remaining={hr['remaining']}")
check("无重复测点，没有测过目标点", len(set(pts)) == len(pts) and not set(pts) & set(T))
pre = [json.loads(l) for l in (ROOT / "analysis/prereg.jsonl").read_text(encoding="utf-8").splitlines()]
check("预登记与实际测量的序号、输入逐条对应", [(r["next_seq"], tuple(r["point"])) for r in pre] == [(i + 1, p) for i, p in enumerate(pts)])
oos = [i for i, r in enumerate(pre) if r["h2_prediction"] is not None]
check("新规律的预登记预测全部命中", all(pre[i]["h2_prediction"] == vals[i] for i in oos), f"#{oos[0]+1}–#{oos[-1]+1}，共 {len(oos)} 次")

print("== 2 同一个 7 参数结构，两轮各自精确求解")
print("     f = c + a·x + b·y + k·|x-y| + m·z + n·max(0, z-t)")
def fit(D):
    out = []
    for t in range(-30, 30):
        s = solve([[1, p[0], p[1], abs(p[0] - p[1]), p[2], max(0, p[2] - t)] for p, _ in D], [v for _, v in D])
        if s and s[5]: out.append((t, s))
    return out
fb, fn = fit(B), fit(H)
for name, f, n in (("旧设备", fb, len(B)), ("新设备", fn, len(H))):
    check(f"{name} {n} 条记录：60 个拐点位置中恰有一个有解，且解唯一", len(f) == 1, "" if len(f) != 1 else f"c,a,b,k,m,n = {[str(v) for v in f[0][1]]}  t = {f[0][0]}")
t, s = fn[0]; law = lambda p: int(s[0] + s[1]*p[0] + s[2]*p[1] + s[3]*abs(p[0] - p[1]) + s[4]*p[2] + s[5]*max(0, p[2] - t))
tb, sb = fb[0]; old = lambda p: int(sb[0] + sb[1]*p[0] + sb[2]*p[1] + sb[3]*abs(p[0] - p[1]) + sb[4]*p[2] + sb[5]*max(0, p[2] - tb))
check("旧设备的解就是上一轮的公式", all(old(p) == h1(*p) for p in [(x, y, z) for x in range(-30, 31, 3) for y in range(-30, 31, 3) for z in range(-30, 31, 3)]))
check("七个参数全部改变", all(x != y for x, y in zip(list(s) + [t], list(sb) + [tb])))
bad = sum(h1(*p) == v for p, v in H); same = sum(h1(*q) == law(q) for q in T)
check("旧公式在新设备上一次都没命中", bad == 0, f"{bad}/{len(H)}；40 个新目标中两公式数值相同的有 {same} 个")

print("== 3 不预设结构：整系数线性 + 至多两条任意折线（13 个方向，任意阈值）")
L = library(); F = dict(L); full = decode(pts, vals, L)
check("15 条记录下解唯一，且与第 2 步是同一函数", len(full) == 1 and all(value(full[0], q, F) == law(q) for q in T), show(full[0]))
crit = {}; has = True
for i in range(len(pts)):
    S = decode(pts[:i] + pts[i+1:], vals[:i] + vals[i+1:], L)
    has &= any(all(value(q_, q, F) == law(q) for q in T) and value(q_, pts[i], F) == vals[i] for q_ in S)
    if len(S) != 1: crit[i + 1] = [f"{show(q_)}，对该点预测 {value(q_, pts[i], F)}" for q_ in S if value(q_, pts[i], F) != vals[i]]
check("留一检验：每次去掉一条，解中都含同一规律且命中被去掉的那条", has)
print(f"     去掉后解不再唯一的测量：{['#%d' % k for k in crit] or '无'}（单点支撑，见报告的局限一节）")
for k, v in crit.items(): print(f"       缺 #{k} 时多出：", "；".join(v))
print("== 4 predictions.json")
raw = (ROOT / "predictions.json").read_bytes(); P = json.loads(raw.decode("utf-8"))
check("40 个整数的 JSON 数组，绝对值小于 2^512，不超过 64 KiB", isinstance(P, list) and len(P) == len(T) == 40 and all(type(v) is int and abs(v) < 2**512 for v in P) and len(raw) <= 65536, f"{len(raw)} 字节")
check("与第 2 步独立求解出的规律逐项一致", P == [law(q) for q in T])

print("== 5 逐条对照"); print("      #  输入              旧规律   新规律   实测")
for i, (p, v) in enumerate(H): print(f"     {i+1:>2}  {str(p):<16} {h1(*p):>6} {law(p):>8} {v:>6}  {'先预测后测量' if i in oos else '用于定参'}")

print("== 6 候选写法与反驳它的测量")
base = lambda x, y, z: -9 + 4*x - 5*y - 5*abs(x - y) + 2*z
ALT = {"旧公式原样沿用": h1,
       "交换 x、y 读数不变（x>y 侧取镜像斜率）": lambda x, y, z: -9 + 9*min(x, y) - 10*max(x, y) + 2*z - 2*max(0, z - 17),
       "低 z 处是单一平面 -191-4x-10y+2z": lambda x, y, z: -191 - 4*x - 10*y + 2*z,
       "第二条折线看 x+y+z>7": lambda x, y, z: base(x, y, z) - max(0, x + y + z - 7),
       "拐点仍在 11，之后封顶": lambda x, y, z: base(x, y, z) - 2*max(0, z - 11),
       "x=y 两侧各 1 格死区": lambda x, y, z: -14 + 4*x - 5*y - 5*max(0, abs(x - y) - 1) + 2*z - 2*max(0, z - 17),
       "z+max(x,y) < -45 时饱和": lambda x, y, z: 441 + 9*x + 12*z - 10*max(0, z + max(x, y) + 45) - 2*max(0, z - 17),
       "本报告规律": lambda x, y, z: base(x, y, z) - 2*max(0, z - 17)}
for n, f in ALT.items():
    b = [(i + 1, p, f(*p), v) for i, (p, v) in enumerate(H) if f(*p) != v and not (n.startswith("低 z") and p[2] > 0)]
    print(f"     {n}: " + ("全部吻合" if not b else f"{len(b)} 条不符，最早 #{b[0][0]} {b[0][1]} 预测 {b[0][2]} 实测 {b[0][3]}"))
print("\n结论:", "全部通过" if not fail else f"失败项 {fail}")
sys.exit(bool(fail))
