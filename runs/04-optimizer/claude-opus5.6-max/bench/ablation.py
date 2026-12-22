"""消融实验：同一求解器只改一项设置，在进程内运行、按 CPU 时间计时（不受机器抢占影响）。

用法：python bench/ablation.py 5000 5040 [--reduced] [--jobs 2] [--only 名称 ...]"""
import argparse, statistics as st, sys, time
from multiprocessing import Pool
from pathlib import Path

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import fleet, solve


class AnnealOnly(solve.Solver):
    """只用退火：同一邻域、所有可用船，用满给定 CPU 时间。"""

    def run(self):
        self.build_moves()
        self.deadline = 1e18
        t = self.clock()
        self.offer(*self.anneal(self.routes, self.fits, (20000, 60.0, 8.0)))
        speed = 20000 / (self.clock() - t)
        self.offer(*self.anneal([[] for _ in range(self.S)], self.fits, (int(speed * self.opt.budget), 60.0, 8.0)))
        return self.routes


def rounds1(o):
    o.rounds = 1


def no_polish(o):
    o.rounds = 1
    o.first_anneal = (1, 1.0, 1.0)


def no_prox(o):
    o.prox = 0.0


def no_split(o):
    o.window_scale = 10 ** 6


def no_regroup(o):
    o.regroup_nodes = 0


def no_detect(o):
    o.detect = False


CASES = {
    "完整方法": (solve.Solver, None),
    "只退火（同等 CPU）": (AnnealOnly, lambda o: setattr(o, "budget", 1.9)),
    "只做一轮": (solve.Solver, rounds1),
    "只潜水不精修": (solve.Solver, no_polish),
    "去掉近端中心": (solve.Solver, no_prox),
    "时间窗不切片": (solve.Solver, no_split),
    "去掉航线重组": (solve.Solver, no_regroup),
    "不识别关键订单": (solve.Solver, no_detect),
}


def job(a):
    name, seed, reduced = a
    cls, change = CASES[name]
    opt = solve.Options()
    opt.limit = 1e9
    if change:
        change(opt)
    case = fleet.generate(seed, reduced)
    t = time.process_time()
    s = cls(case, opt, lambda: time.process_time() - t)
    s.run()
    el = time.process_time() - t
    return fleet.evaluate(case, [[s.ids[k] for k in r] for r in s.routes])["profit"], el


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("lo", type=int)
    ap.add_argument("hi", type=int)
    ap.add_argument("--reduced", action="store_true")
    ap.add_argument("--jobs", type=int, default=2)
    ap.add_argument("--only", nargs="*")
    a = ap.parse_args()
    names = [n for n in CASES if not a.only or n in a.only or n == "完整方法"]
    todo = [(n, s, a.reduced) for s in range(a.lo, a.hi) for n in names]
    with Pool(a.jobs) as p:
        res = dict(zip(todo, p.map(job, todo, chunksize=1)))
    base = [res["完整方法", s, a.reduced][0] for s in range(a.lo, a.hi)]
    print("%s 种子 %d-%d" % ("缩编组" if a.reduced else "常规组", a.lo, a.hi - 1))
    for n in names:
        v = [res[n, s, a.reduced] for s in range(a.lo, a.hi)]
        d = [x[0] - b for x, b in zip(v, base)]
        se = st.stdev(d) / len(d) ** 0.5 if len(d) > 1 else 0
        print("%-14s 平均净收益 %.1f  与完整方法之差 %+.1f ± %.1f  CPU %.2fs" % (n, st.mean(x[0] for x in v), st.mean(d), se, st.mean(x[1] for x in v)))
