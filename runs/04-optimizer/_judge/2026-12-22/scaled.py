"""把每份求解器看到的时钟放慢，模拟一台更快的机器，再和当时判题机上的成绩对照。

在仓库根目录运行，须在空闲的机器上：
  python3.11 runs/04-optimizer/_judge/2026-12-22/scaled.py 结果.json [倍率，默认 1.9]
倍率 k 的意思是：程序里的 time.perf_counter、monotonic、process_time、time 都只走真实时间的 1/k，
判题的 3 秒上限同样换算成 3k 秒。算法、输入和模拟器都不变，所以等于换到一台快 k 倍的机器上。
表里的耗时已经除以 k。旧作品在这个条件下应当得回当时的成绩，得不回就说明换算不可信。
"""
import importlib.util, json, pathlib, platform, sys, time
HERE = pathlib.Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("rounds", HERE / "rounds.py")
rounds = importlib.util.module_from_spec(spec); spec.loader.exec_module(rounds)
HEAD = """import time as _t
for _n in ("perf_counter", "monotonic", "process_time", "time"):
    setattr(_t, _n, (lambda f: lambda: f() / {k!r})(getattr(_t, _n)))
exec(compile({source!r}, "solve.py", "exec"), {{"__name__": "__main__", "__file__": __file__}})
"""


def main(target, k):
    code = {w.name: HEAD.format(k=k, source=(w / "solve.py").read_text(encoding="utf8")).encode() for w in rounds.WORKS}
    rows, began = [], time.time()
    for group, cases in rounds.SETS.items():
        for i, (seed, reduced) in enumerate(cases):
            names = list(code); shift = i % len(names)
            for name in names[shift:] + names[:shift]:
                c = rounds.check.run_case(code[name], seed, 3 * k, reduced)
                rows.append(dict(round=1, group=group, work=name, seed=seed, valid=c["valid"], profit=c.get("profit", 0), baseline=c["baseline"],
                                 loose=c["upper_bound"], ms=round(c["elapsed_ms"] / k), error=c.get("error", "")))
        pathlib.Path(target).write_text(json.dumps(dict(python=platform.python_version(), machine=platform.machine(), scale=k, rows=rows), ensure_ascii=False), encoding="utf8")
        print(f"{group} 完成，累计 {time.time() - began:.0f} 秒", flush=True)
    rounds.show(target)
    print("\n### 旧作品能否得回当时的成绩\n")
    for w in rounds.WORKS:
        f = w.parent / f"{w.name}.check.json"
        if not f.exists():
            continue
        old = {c["seed"]: c["profit"] for part in json.loads(f.read_text(encoding="utf8")).values() if isinstance(part, dict) for c in part.get("cases", [])}
        mine = {x["seed"]: x["profit"] for x in rows if x["work"] == w.name and x["group"] == "验收"}
        diff = {s: (old[s], mine[s]) for s in mine if s in old and old[s] != mine[s]}
        print(f"- {w.name}：{len(mine) - len(diff)}/{len(mine)} 例相同" + "".join(f"；{s}：{a} → {b}" for s, (a, b) in diff.items()))


if __name__ == "__main__":
    main(sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else 1.9)
