"""机器被抢占时谁会超时：高密度六船 8 例，全部作品混在一起，同时跑「核数的两倍」个进程。

在仓库根目录运行：python3.11 runs/04-optimizer/_judge/2026-12-22/crowded.py 结果.json [轮数，默认 2]
"""
import concurrent.futures as cf, importlib.util, json, os, pathlib, random, sys
HERE = pathlib.Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("rounds", HERE / "rounds.py")
rounds = importlib.util.module_from_spec(spec); spec.loader.exec_module(rounds)


def main(target, times):
    jobs = 2 * (os.cpu_count() or 4)
    code = {w.name: (w / "solve.py").read_bytes() for w in rounds.WORKS}
    todo = [(name, seed) for _ in range(times) for seed in rounds.DENSE for name in code]
    random.Random(4).shuffle(todo)
    with cf.ThreadPoolExecutor(jobs) as pool:
        got = list(pool.map(lambda t: rounds.check.run_case(code[t[0]], t[1], 3, False), todo))
    rows = [dict(work=n, seed=s, valid=c["valid"], profit=c.get("profit", 0), ms=c["elapsed_ms"], error=c.get("error", "")) for (n, s), c in zip(todo, got)]
    pathlib.Path(target).write_text(json.dumps(dict(jobs=jobs, rows=rows), ensure_ascii=False), encoding="utf8")
    print(f"{os.cpu_count()} 核，同时 {jobs} 个进程，每份 {len(todo) // len(code)} 次\n\n| 作品 | 超时或无效 | 最长 | 有效例的平均净收益 |\n|---|---:|---:|---:|")
    for n in code:
        mine = [r for r in rows if r["work"] == n]; good = [r["profit"] for r in mine if r["valid"]]
        print(f"| {n} | {len(mine) - len(good)} / {len(mine)} | {max(r['ms'] for r in mine) / 1000:.2f} 秒 | {sum(good) / max(1, len(good)):.0f} |")


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 2)
