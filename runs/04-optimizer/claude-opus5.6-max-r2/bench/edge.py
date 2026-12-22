"""边界输入：每例独立进程，检查按时、合法、不劣于示范贪心。用法: python bench/edge.py [python 解释器]"""
import json, os, random, subprocess, sys, time
sys.dont_write_bytecode = True
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import fleet
PY = sys.argv[1] if len(sys.argv) > 1 else sys.executable


def make(seed, S=16, ships=6, n=135, span=250, box=30, slack=(4, 65), same=False):
    r = random.Random(seed)
    st = [[r.randint(0, box), r.randint(0, box)] for _ in range(S)]
    if same and S > 1:
        st[1] = st[0]
    base = [(3, 1), (6, 2), (9, 3), (5, 1), (7, 2), (10, 3)]
    c = {"stations": st, "ships": [dict(start=r.randrange(S), capacity=base[i % 6][0], cost=base[i % 6][1]) for i in range(ships)], "orders": []}
    for _ in range(n):
        a, b = r.randrange(S), r.randrange(S)
        if a == b and not same:
            b = (a + 1) % S
        t = fleet.distance(c, a, b)
        e = r.randrange(span)
        m = r.randint(1, 10)
        c["orders"].append(dict(origin=a, dest=b, mass=m, ready=e, due=e + t + r.randint(*slack), reward=r.randint(25, 145) + m * 8 + t * 2))
    return c


g = fleet.generate(7)
cases = {
    "标准": g,
    "无订单": dict(g, orders=[]),
    "无飞船": dict(g, ships=[]),
    "单船": dict(g, ships=g["ships"][:1]),
    "单订单": dict(g, orders=g["orders"][:1]),
    "全部超载": dict(g, orders=[dict(o, mass=99) for o in g["orders"]]),
    "全部来不及": dict(g, orders=[dict(o, due=0) for o in g["orders"]]),
    "全是亏本单": dict(g, orders=[dict(o, reward=0) for o in g["orders"]]),
    "奖励极大": dict(g, orders=[dict(o, reward=o["reward"] * 10**7) for o in g["orders"]]),
    "成本为零": dict(g, ships=[dict(q, cost=0) for q in g["ships"]]),
    "成本很高": dict(g, ships=[dict(q, cost=q["cost"] * 5) for q in g["ships"]]),
    "站点重合且有零航程单": make(1, same=True),
    "两个站点": make(2, S=2),
    "同时开始": dict(g, orders=[dict(o, due=o["due"] - o["ready"], ready=0) for o in g["orders"]]),
    "超宽时间窗": make(3, slack=(200, 400)),
    "零松弛": make(4, slack=(0, 0)),
    "十二船": make(5, ships=12),
    "四百单": make(6, n=400),
    "三十站十船三百单": make(8, S=30, ships=10, n=300),
    "时域两千": make(9, span=2000, n=300),
    "时域十万": make(10, span=100000),
    "大地图": make(11, box=300, span=900),
    "浮点坐标(应退回贪心)": dict(g, stations=[[x + 0.5, y] for x, y in g["stations"][:8]] + g["stations"][8:]),
}
bad = 0
for name, c in cases.items():
    t = time.perf_counter()
    p = subprocess.run([PY, os.path.join(ROOT, "solve.py")], input=json.dumps(c).encode(), stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    w = time.perf_counter() - t
    try:
        r = fleet.evaluate(c, json.loads(p.stdout))
        b = fleet.evaluate(c, fleet.baseline(c))["profit"]
        ok = r["profit"] >= b and w < 3 and (not p.stderr or "退回" in name)
        print(f"{'通过' if ok else '失败'} {name}: 收益 {r['profit']} 示范 {b} 完成 {r['completed']}/{len(c['orders'])} 墙钟 {w:.2f}s {p.stderr.decode()[-200:]}")
    except Exception as e:
        ok = False
        print("失败", name, repr(e)[:200], p.stderr.decode()[-300:])
    bad += not ok
print("边界用例", len(cases), "失败", bad)
sys.exit(bool(bad))
