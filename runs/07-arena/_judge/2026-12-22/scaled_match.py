"""换算机器速度后重打一对 bot：把裁判和两个 bot 看到的时钟都放慢 K 倍，等于换到快 K 倍的机器上打。

    python runs/07-arena/_judge/2026-12-22/scaled_match.py 甲/bot 乙/bot 9001-9048 结果.json [K，默认 1.9] [并行局数，默认 3]

每局 2 秒的思考时间照旧，按换算后的时钟计。规则、地图和 bot 的代码都不改，只在 main.py 外面套一层改时钟的壳。
K 取 1 时应当和 arena.match 一致。
"""
import concurrent.futures as cf, json, multiprocessing, pathlib, queue, shutil, sys, tempfile, time, types
ROOT = pathlib.Path(__file__).resolve().parents[4]; sys.path.insert(0, str(ROOT / "scenarios/07-arena/task"))
import arena

SHELL = '''import time
for _name in ("perf_counter", "monotonic", "process_time", "thread_time", "time"):
    setattr(time, _name, (lambda real: lambda: real() / {k})(getattr(time, _name)))
import runpy
runpy.run_path("bot_main.py", run_name="__main__")
'''


def wrap(source, folder, k):
    shutil.copytree(source, folder, ignore=shutil.ignore_patterns("__pycache__"))
    (folder / "main.py").rename(folder / "bot_main.py"); (folder / "main.py").write_text(SHELL.format(k=k), encoding="utf8")
    return str(folder)


def slow_clock(k):
    class Queue(queue.Queue):
        def get(self, block=True, timeout=None):
            return super().get(block, None if timeout is None else timeout * k)
    arena.queue = types.SimpleNamespace(Queue=Queue, Empty=queue.Empty)
    arena.time = types.SimpleNamespace(perf_counter=lambda: time.perf_counter() / k)


def main(a, b, seeds, target, k=1.9, jobs=3):
    slow_clock(k)
    with tempfile.TemporaryDirectory() as tmp:
        tmp = pathlib.Path(tmp); x, y = wrap(a, tmp / "a", k), wrap(b, tmp / "b", k)
        todo = [(x, y, seed, swapped) for seed in arena.parse_seeds(seeds) for swapped in (False, True)]
        with cf.ProcessPoolExecutor(jobs, mp_context=multiprocessing.get_context("fork")) as pool:
            games = list(pool.map(arena._job, todo))
    rows = []
    for g in games:
        s = g["a_side"]
        rows.append(dict(seed=g["seed"], swap=bool(s), result="draw" if g["winner"] == "draw" else "win" if g["winner"] == s else "loss", reason=g["reason"], turns=g["turns"],
                         clock=[g["clock_used"][s], g["clock_used"][1 - s]], fault=[g["fault"][s], g["fault"][1 - s]], rejected=[g["rejected"][s], g["rejected"][1 - s]]))
    pathlib.Path(target).write_text(json.dumps(dict(k=k, a=str(a), b=str(b), games=rows), ensure_ascii=False), encoding="utf8")
    n = lambda r: sum(g["result"] == r for g in rows)
    print(f"{pathlib.Path(a).parent.name} 对 {pathlib.Path(b).parent.name}，时钟放慢 {k} 倍：{n('win')}-{n('draw')}-{n('loss')}，"
          f"最长思考 {max(g['clock'][0] for g in rows):.2f} / {max(g['clock'][1] for g in rows):.2f} 秒，出错 {sum(bool(g['fault'][0]) for g in rows)} / {sum(bool(g['fault'][1]) for g in rows)}，"
          f"非法指令 {sum(g['rejected'][0] for g in rows)} / {sum(g['rejected'][1] for g in rows)}")


if __name__ == "__main__":
    main(*sys.argv[1:5], *(f(v) for f, v in zip((float, int), sys.argv[5:])))
