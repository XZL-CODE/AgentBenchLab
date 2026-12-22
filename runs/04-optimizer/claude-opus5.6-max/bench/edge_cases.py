"""边界与鲁棒性测试：只把 solve.py 复制到空目录，按裁判方式以独立进程运行。
用法：python bench/edge_cases.py [python 解释器]"""
import json, os, random, shutil, subprocess, sys, tempfile, time
from pathlib import Path

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import fleet

PY = sys.argv[1] if len(sys.argv) > 1 else sys.executable


def order(a, b, m, r, d, w):
    return dict(origin=a, dest=b, mass=m, ready=r, due=d, reward=w)


def variant(seed, stations=16, ships=6, orders=135, horizon=250, slack=65, grid=30):
    r = random.Random(seed)
    pts = [[r.randint(0, grid), r.randint(0, grid)] for _ in range(stations)]
    fleet_ = [dict(start=r.randrange(stations), capacity=r.randint(3, 10), cost=r.randint(1, 3)) for _ in range(ships)]
    c = dict(stations=pts, ships=fleet_, orders=[])
    for _ in range(orders):
        a, b = r.sample(range(stations), 2)
        t = fleet.distance(c, a, b)
        s = r.randrange(horizon)
        m = r.randint(1, 10)
        c["orders"].append(order(a, b, m, s, s + t + r.randint(0, slack), r.randint(25, 145) + 8 * m + 2 * t))
    return c


base = fleet.generate(42)
CASES = {
    "没有订单": dict(base, orders=[]),
    "只有一单": dict(base, orders=base["orders"][:1]),
    "两单": dict(base, orders=base["orders"][:2]),
    "一艘船": dict(base, ships=base["ships"][:1]),
    "没有船": dict(base, ships=[]),
    "全部超载": dict(base, orders=[dict(o, mass=99) for o in base["orders"]]),
    "全部来不及": dict(base, orders=[dict(o, due=o["ready"]) for o in base["orders"]]),
    "全部亏本": dict(base, orders=[dict(o, reward=1) for o in base["orders"]]),
    "零松弛窗口": dict(base, orders=[dict(o, due=o["ready"] + fleet.distance(base, o["origin"], o["dest"])) for o in base["orders"]]),
    "超宽窗口": dict(base, orders=[dict(o, ready=0, due=400) for o in base["orders"]]),
    "同站往返": dict(base, orders=[dict(o, dest=o["origin"], due=o["ready"] + 5) for o in base["orders"][:30]] + base["orders"][30:]),
    "星站重合": dict(base, stations=[[5, 5]] * 16),
    "十二艘船": variant(1, ships=12),
    "三百单": variant(2, orders=300),
    "八百单": variant(3, orders=800, ships=10),
    "三千单": variant(4, orders=3000, ships=20, stations=40),
    "长时域": variant(5, horizon=5000, slack=900),
    "大坐标": variant(6, grid=3000, horizon=20000, slack=6000),
    "缩编": fleet.generate(42, True),
}

bad = 0
with tempfile.TemporaryDirectory(dir=ROOT) as tmp:
    shutil.copy(ROOT / "solve.py", tmp)
    for name, case in CASES.items():
        t = time.perf_counter()
        p = subprocess.run([PY, "solve.py"], input=json.dumps(case).encode(), capture_output=True, cwd=tmp)
        el = time.perf_counter() - t
        try:
            res = fleet.evaluate(case, json.loads(p.stdout))
            ref = fleet.evaluate(case, fleet.baseline(case))
            ok = p.returncode == 0 and not p.stderr and el <= 3.0 and len(p.stdout) <= 65536 and res["profit"] >= ref["profit"]
        except Exception as e:
            res, ref, ok = repr(e), "", False
        bad += not ok
        print("%s %-8s %.2fs 得到 %s 示范 %s %s" % ("通过" if ok else "失败", name, el, res, ref, p.stderr.decode()[-300:]))
    left = sorted(os.listdir(tmp))
    print("目录内文件：", left)
    bad += left != ["solve.py"]
print("失败数：", bad)
sys.exit(bad > 0)
