"""按裁判方式评测：solve.py 单独放进空目录，每例一个新进程，计墙钟，用 fleet.py 的独立函数验合法性。

用法：python bench/run_suite.py 5000 5100 [--reduced] [--python python3.11] [--jobs 1] [--csv 输出.csv] [--repeat 1]
"""
import argparse, csv, json, shutil, statistics as st, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import fleet

ap = argparse.ArgumentParser()
ap.add_argument("lo", type=int)
ap.add_argument("hi", type=int)
ap.add_argument("--reduced", action="store_true")
ap.add_argument("--python", default=sys.executable)
ap.add_argument("--jobs", type=int, default=1)
ap.add_argument("--repeat", type=int, default=1)
ap.add_argument("--csv", type=Path)
a = ap.parse_args()


def one(seed):
    case = fleet.generate(seed, a.reduced)
    data = json.dumps(case).encode()
    out = []
    worst = 0
    for _ in range(a.repeat):
        t = time.perf_counter()
        p = subprocess.run([a.python, "solve.py"], input=data, capture_output=True, cwd=tmp)
        worst = max(worst, time.perf_counter() - t)
        assert p.returncode == 0 and not p.stderr, p.stderr.decode()
        out.append(p.stdout)
    res = fleet.evaluate(case, json.loads(out[0].decode("utf-8")))  # 非法即抛异常
    ref = fleet.evaluate(case, fleet.baseline(case))
    return dict(seed=seed, profit=res["profit"], completed=res["completed"], baseline=ref["profit"],
                seconds=round(worst, 3), bytes=len(out[0]), runs=a.repeat, same_output=len(set(out)) == 1)


with tempfile.TemporaryDirectory(dir=ROOT) as tmp:
    shutil.copy(ROOT / "solve.py", tmp)
    with ThreadPoolExecutor(a.jobs) as pool:
        rows = list(pool.map(one, range(a.lo, a.hi)))
if a.csv:
    a.csv.parent.mkdir(parents=True, exist_ok=True)
    with a.csv.open("w", newline="") as f:
        w = csv.DictWriter(f, rows[0].keys())
        w.writeheader()
        w.writerows(rows)
p = [r["profit"] for r in rows]
b = [r["baseline"] for r in rows]
t = sorted(r["seconds"] for r in rows)
print("%s 种子 %d-%d：%d 例全部合法" % ("缩编组" if a.reduced else "常规组", a.lo, a.hi - 1, len(rows)))
print("净收益 平均 %.1f 最低 %d 最高 %d；示范平均 %.1f；平均提升 %.1f%%；最小单例提升 %.1f%%" % (
    st.mean(p), min(p), max(p), st.mean(b), 100 * (sum(p) / sum(b) - 1), 100 * min(x / y - 1 for x, y in zip(p, b))))
print("完成订单 平均 %.1f；墙钟 平均 %.2fs 中位 %.2fs 最长 %.2fs；最大输出 %d 字节" % (
    st.mean(r["completed"] for r in rows), st.mean(t), t[len(t) // 2], t[-1], max(r["bytes"] for r in rows)))
if a.repeat > 1:
    print("每例运行 %d 次，输出逐字节一致的有 %d/%d 例" % (a.repeat, sum(r["same_output"] for r in rows), len(rows)))
