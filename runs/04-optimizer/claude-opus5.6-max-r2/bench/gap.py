"""离最优还有多远：对 judge.py 的结果逐例计算可证上界和高算力参考解。
用法: python bench/gap.py judge结果.csv 输出.csv [--jobs 3] [--part 0/2]
上界 = 拉格朗日对偶值（任何非负价格下都有效）；参考 = 固定工作量 6 次宽 2500 的搜索，与裁判结果取大者。"""
import argparse, csv, os, sys
from concurrent.futures import ProcessPoolExecutor
sys.dont_write_bytecode = True
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import fleet, solve


def one(row):
    raw = fleet.generate(int(row["seed"]), row["fleet"] == "reduced")
    case = solve.Case(raw)
    routes, log = solve.search(case, 0, [60] + [2500] * 6)
    value = fleet.evaluate(raw, routes)["profit"]
    ships = [solve.Ship(case, i) for i in range(case.M)]
    for sh in ships:
        sh.stop = float("inf")
    p, inf = solve.Prices(case), float("inf")
    p.improve([solve.Ship(case, i, solve.GRAIN) for i in range(case.M)], 8, .12, .017, inf)
    p.improve(ships, 40, .017, .0008, inf)
    bound = (sum(p.pi) + sum(sh.dp(p.pi) for sh in ships)) // solve.SC
    proved = any(a == "optimal" for a, _ in log)
    return dict(seed=row["seed"], fleet=row["fleet"], baseline=row["baseline"], profit=row["profit"], reference=max(value, int(row["profit"])),
                upper_bound=value if proved else bound, proved_optimal=int(proved), wall=row["wall"])


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("src"); ap.add_argument("dst"); ap.add_argument("--jobs", type=int, default=3); ap.add_argument("--part", default="0/1")
    a = ap.parse_args()
    k, n = map(int, a.part.split("/"))
    rows = [r for i, r in enumerate(csv.DictReader(open(a.src))) if i % n == k and r["ok"] == "1"]
    with ProcessPoolExecutor(a.jobs) as ex:
        out = list(ex.map(one, rows))
    with open(a.dst, "w", newline="") as f:
        w = csv.DictWriter(f, out[0].keys()); w.writeheader(); w.writerows(out)
    print("写入", a.dst, len(out))
