"""用官方裁判让一个 bot 依次对一组对手，输出胜率表并追加到 lab/results.md。
用法：gauntlet.py bot目录 种子段 并行数 [备注] -- 对手目录...    （每图换边各一局）"""
import sys, os, math, time
from concurrent.futures import ProcessPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "..")); sys.path.insert(0, ROOT); sys.dont_write_bytecode = True
import arena
def main():
    a = sys.argv[1:]; i = a.index("--"); bot, seeds, jobs = a[0], arena.parse_seeds(a[1]), int(a[2]); note = a[3] if i > 3 else ""; foes = a[i + 1:]
    todo = [(bot, f, s, sw) for f in foes for s in seeds for sw in (False, True)]; t0 = time.time()
    with ProcessPoolExecutor(jobs) as pool: res = list(pool.map(arena._job, todo, chunksize=1))
    lines = []; tot = 0.0
    for f in foes:
        g = [r for t, r in zip(todo, res) if t[1] == f]; n = len(g); w = sum(r["winner"] == r["a_side"] for r in g); d = sum(r["winner"] == "draw" for r in g); p = (w + d / 2) / n; tot += p
        clk = max(r["clock_used"][r["a_side"]] for r in g); fc = max(r["clock_used"][1 - r["a_side"]] for r in g); flt = sum(bool(r["fault"][r["a_side"]]) for r in g); ff = sum(bool(r["fault"][1 - r["a_side"]]) for r in g); rej = sum(r["rejected"][r["a_side"]] for r in g)
        lostb = sum(r["reason"] == "占领对方大本营" and r["winner"] == 1 - r["a_side"] for r in g)
        lines.append(f"| {note or bot} | {os.path.relpath(os.path.abspath(f), ROOT)} | {a[1]} | {n} | {w}/{d}/{n-w-d} | {100*p:.1f}% ±{196*math.sqrt(max(p*(1-p),1e-9)/n):.1f} | {lostb} | {clk:.2f}s | 错{flt} 非法{rej} | 对手{fc:.2f}s 错{ff} |")
    print("\n".join(lines)); print(f"平均胜率 {100*tot/len(foes):.1f}%  用时 {time.time()-t0:.0f}s")
    path = os.path.join(HERE, "results.md"); new = not os.path.exists(path)
    with open(path, "a", encoding="utf8") as out:
        if new: out.write("| 版本 | 对手 | 种子 | 局数 | 胜/平/负 | 胜率 | 大本营失守 | 最长思考 | 自身异常 | 对手情况 |\n|---|---|---|---|---|---|---|---|---|---|\n")
        out.write("\n".join(lines) + "\n")
if __name__ == "__main__": main()
