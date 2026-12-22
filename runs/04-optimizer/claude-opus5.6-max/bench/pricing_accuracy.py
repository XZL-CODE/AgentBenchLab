"""定价精度：在根阶段价格下，比较 solve.py 的标签算法与独立实现的精确单船最优，统计每艘船漏掉的价值。

用法：python bench/pricing_accuracy.py 6000 6010 [--jobs 2]"""
import argparse, statistics as st, sys
from multiprocessing import Pool
from pathlib import Path

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import fleet, solve
from upper_bound import best_route


def job(a):
    seed, reduced = a
    case = fleet.generate(seed, reduced)
    out = {}
    exact = None
    for detect in (True, False):
        opt = solve.Options()
        opt.limit = 1e9
        opt.detect = True
        s = solve.Solver(case, opt)
        s.build_graph()
        s.root()                     # 两种设置使用同一组价格，只比较标签算法本身
        lam = s.saved[0]
        if exact is None:
            full = [0.0] * len(case["orders"])
            for k, v in zip(s.ids, lam):
                full[k] = v
            exact = [best_route(case, ship, full)[0] for ship in case["ships"]]
        loss = []
        for q in range(s.S):
            crit = 0
            top = max([x[1] for x in s.label(s.full[q], lam)[0].values()] + [0.0])
            for _ in range(5 if detect else 0):
                new = s.critical(s.full[q], lam, crit, top)
                if new == crit:
                    break
                crit = new
                top = max([x[1] for x in s.label(s.full[q], lam, crit)[0].values()] + [0.0])
            loss.append(exact[q] - top)
        out[detect] = loss
    return reduced, out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("lo", type=int)
    ap.add_argument("hi", type=int)
    ap.add_argument("--jobs", type=int, default=2)
    a = ap.parse_args()
    with Pool(a.jobs) as p:
        res = p.map(job, [(s, r) for s in range(a.lo, a.hi) for r in (False, True)], chunksize=1)
    for reduced in (False, True):
        for detect in (False, True):
            x = [v for r, o in res if r == reduced for v in o[detect]]
            print("%s %s：每船平均漏 %.2f，最多漏 %.1f，漏掉超过 1 的船 %d/%d" % (
                "缩编组" if reduced else "常规组", "识别关键订单" if detect else "不识别      ", st.mean(x), max(x), sum(v > 1 for v in x), len(x)))
