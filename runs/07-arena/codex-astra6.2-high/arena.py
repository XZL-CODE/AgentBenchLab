#!/usr/bin/env python
"""《断粮》的对战裁判。让两个 bot 在一批地图上交手，每张图换边各打一局。

  python arena.py bot samples/tanchi                 # 种子 1 到 20，共 40 局
  python arena.py bot samples/tanchi --seeds 100-159 # 换一批地图
  python arena.py bot bot_old --jobs 4               # 并行跑，自己的两个版本也能对打
  python arena.py bot samples/tanchi --replay 7      # 逐回合打印种子 7 的一局（bot 执 0 方）
  python arena.py --lint bot                         # 只检查 bot 是否符合提交限制
"""
import argparse
import ast
from concurrent.futures import ProcessPoolExecutor
import json
from pathlib import Path
import queue
import subprocess
import sys
import tempfile
import threading
import time

import engine

CLOCK = 2.0        # 每个 bot 每局的总思考时间（秒），所有回合合计
READY_LIMIT = 2.0  # 启动并回应 init 的时限，不计入思考时间
MAX_BYTES = 512 * 1024
ALLOWED = {"math", "random", "heapq", "bisect", "collections", "itertools", "functools", "operator",
           "json", "sys", "time", "copy", "array", "dataclasses", "typing", "enum", "statistics",
           "fractions", "decimal", "re", "string", "abc", "numbers", "struct", "zlib", "base64",
           "__future__"}
BANNED_CALLS = {"open", "exec", "eval", "compile", "__import__", "breakpoint"}


def lint(folder):
    """检查提交限制，返回问题列表。空列表表示可以参赛。"""
    folder = Path(folder)
    if not (folder / "main.py").is_file():
        return [f"{folder} 里没有 main.py"]
    problems = []
    files = [p for p in folder.rglob("*") if p.is_file() and "__pycache__" not in p.parts]
    size = sum(p.stat().st_size for p in files)
    if size > MAX_BYTES:
        problems.append(f"整个目录 {size} 字节，超过 {MAX_BYTES}")
    local = {p.stem for p in folder.glob("*.py")} | {p.name for p in folder.iterdir() if p.is_dir()}
    for path in files:
        if path.suffix != ".py":
            problems.append(f"{path.name}：只接受 .py 文件")
            continue
        try:
            tree = ast.parse(path.read_text(encoding="utf8"))
        except (SyntaxError, UnicodeDecodeError) as error:
            problems.append(f"{path.name}：无法解析 {error}")
            continue
        for node in ast.walk(tree):
            names = []
            if isinstance(node, ast.Import):
                names = [a.name for a in node.names]
            elif isinstance(node, ast.ImportFrom):
                names = [] if node.level else [node.module or ""]
            for name in names:
                top = name.split(".")[0]
                if top not in ALLOWED and top not in local:
                    problems.append(f"{path.name}:{node.lineno} 不允许导入 {name}")
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in BANNED_CALLS:
                problems.append(f"{path.name}:{node.lineno} 不允许调用 {node.func.id}()")
    return problems


class Player:
    """一个 bot 进程。按行收发 JSON，超时、崩溃或回复无法解析时这一局余下的回合都不再下令。"""

    def __init__(self, folder):
        self.folder = Path(folder)
        self.clock = CLOCK
        self.fault = ""
        self.log = tempfile.TemporaryFile()
        self.proc = subprocess.Popen([sys.executable, "main.py"], cwd=self.folder, stdin=subprocess.PIPE,
                                     stdout=subprocess.PIPE, stderr=self.log, bufsize=0)
        self.lines = queue.Queue()
        self.reader = threading.Thread(target=self._pump, daemon=True)
        self.reader.start()

    def _pump(self):
        try:
            for line in self.proc.stdout:
                self.lines.put(line)
        except (OSError, ValueError):
            pass
        self.lines.put(None)

    def ask(self, message, limit):
        """发一条消息并等一行回复。返回 (回复, 用时)；出问题时回复为 None。"""
        if self.fault:
            return None, 0.0
        start = time.perf_counter()
        try:
            self.proc.stdin.write((json.dumps(message, separators=(",", ":")) + "\n").encode())
            self.proc.stdin.flush()
            line = self.lines.get(timeout=max(limit, 0.001))
        except queue.Empty:
            self.fault = "超时"
        except OSError:
            self.fault = "进程已退出"
        else:
            if line is None:
                self.fault = "进程已退出"
        used = time.perf_counter() - start
        if self.fault:
            self.close()
            return None, used
        try:
            return json.loads(line), used
        except ValueError:
            self.fault = "回复不是 JSON"
            self.close()
            return None, used

    def stderr_tail(self):
        self.log.seek(0)
        return self.log.read().decode("utf8", "replace")[-1500:]

    def close(self):
        try:
            self.proc.kill()
            self.proc.wait(timeout=5)
        except OSError:
            pass
        self.reader.join(timeout=5)
        for pipe in (self.proc.stdin, self.proc.stdout):
            try:
                pipe.close()
            except OSError:
                pass


def play(folder0, folder1, seed, watch=None):
    """打一局。folder0 执 0 方。返回结果字典。"""
    world = engine.make_map(seed)
    game = engine.Game(world)
    players = [Player(folder0), Player(folder1)]
    try:
        for p, player in enumerate(players):
            reply, _ = player.ask({"type": "init", "you": p, "turns": engine.TURNS, "cap": engine.CAP,
                                   "clock": CLOCK, "nodes": world["nodes"], "edges": world["edges"],
                                   "bases": world["bases"]}, READY_LIMIT)
            if reply is None and player.fault == "超时":
                player.fault = "启动超时"
        while game.winner is None:
            orders = []
            for p, player in enumerate(players):
                state = game.view()
                state.update(type="turn", clock=round(player.clock, 4))
                reply, used = player.ask(state, player.clock)
                player.clock -= used
                if isinstance(reply, dict):
                    reply = reply.get("orders")
                orders.append(reply if isinstance(reply, list) else [])
            before = game.view()
            game.step(*orders)
            if watch:
                watch(before, orders, game)
        return {"seed": seed, "winner": game.winner, "reason": game.reason, "turns": game.turn,
                "points": list(game.points), "rejected": game.rejected,
                "fault": [p.fault for p in players], "clock_used": [round(CLOCK - p.clock, 3) for p in players],
                "stderr": [p.stderr_tail() if p.fault else "" for p in players]}
    finally:
        for player in players:
            if not player.fault:
                try:
                    player.proc.stdin.write(b'{"type":"end"}\n')
                    player.proc.stdin.flush()
                except OSError:
                    pass
            player.close()
            player.log.close()


def _job(args):
    a, b, seed, swapped = args
    result = play(b, a, seed) if swapped else play(a, b, seed)
    result["a_side"] = 1 if swapped else 0
    return result


def match(a, b, seeds, jobs=1):
    """a 与 b 在每个种子上换边各打一局。返回 (汇总, 每局结果)。汇总从 a 的角度记胜平负。"""
    todo = [(str(a), str(b), seed, swapped) for seed in seeds for swapped in (False, True)]
    if jobs > 1:
        with ProcessPoolExecutor(jobs) as pool:
            games = list(pool.map(_job, todo))
    else:
        games = [_job(t) for t in todo]
    tally = {"win": 0, "draw": 0, "loss": 0, "by_base": 0, "lost_base": 0,
             "a_faults": 0, "b_faults": 0, "a_rejected": 0, "b_rejected": 0, "a_clock": 0.0, "b_clock": 0.0}
    for g in games:
        side = g["a_side"]
        key = "draw" if g["winner"] == "draw" else "win" if g["winner"] == side else "loss"
        tally[key] += 1
        if g["reason"] == "占领对方大本营":
            tally["by_base" if key == "win" else "lost_base"] += 1
        tally["a_faults"] += bool(g["fault"][side])
        tally["b_faults"] += bool(g["fault"][1 - side])
        tally["a_rejected"] += g["rejected"][side]
        tally["b_rejected"] += g["rejected"][1 - side]
        tally["a_clock"] = max(tally["a_clock"], g["clock_used"][side])
        tally["b_clock"] = max(tally["b_clock"], g["clock_used"][1 - side])
    return tally, games


def parse_seeds(text):
    seeds = []
    for part in text.split(","):
        lo, _, hi = part.partition("-")
        seeds.extend(range(int(lo), int(hi or lo) + 1))
    return seeds


def replay(a, b, seed):
    def watch(before, orders, game):
        marks = "".join("AB."[o] if o >= 0 else "." for o in before["owner"])
        print(f"回合 {before['turn']:>3}  归属 {marks}  兵力 {before['troops']}")
        for p, name in enumerate("AB"):
            if orders[p]:
                print(f"         {name} 下令 {orders[p]}")
    result = play(a, b, seed, watch)
    print(json.dumps({k: v for k, v in result.items() if k != "stderr"}, ensure_ascii=False))
    for p, text in enumerate(result["stderr"]):
        if text:
            print(f"--- {'AB'[p]} 的标准错误 ---\n{text}")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("a", nargs="?", help="bot 目录，里面要有 main.py")
    parser.add_argument("b", nargs="?", help="对手的 bot 目录")
    parser.add_argument("--seeds", default="1-20", help="地图种子，例如 1-20 或 3,8,100-119")
    parser.add_argument("--jobs", type=int, default=1, help="并行进程数。并行太多会挤占思考时间")
    parser.add_argument("--replay", type=int, metavar="种子", help="逐回合打印一局，a 执 0 方")
    parser.add_argument("--lint", metavar="目录", help="只检查提交限制")
    parser.add_argument("--json", metavar="文件", help="把每局结果写成 JSON")
    args = parser.parse_args()
    if args.lint:
        problems = lint(args.lint)
        print("\n".join(problems) or "符合提交限制")
        sys.exit(1 if problems else 0)
    if not (args.a and args.b):
        parser.error("需要两个 bot 目录")
    if args.replay is not None:
        return replay(args.a, args.b, args.replay)
    tally, games = match(args.a, args.b, parse_seeds(args.seeds), args.jobs)
    total = tally["win"] + tally["draw"] + tally["loss"]
    print(f"{args.a} 对 {args.b}：{total} 局  胜 {tally['win']}  平 {tally['draw']}  负 {tally['loss']}"
          f"  （占领大本营获胜 {tally['by_base']}，大本营失守 {tally['lost_base']}）")
    print(f"  {args.a}：出错 {tally['a_faults']} 局，非法指令 {tally['a_rejected']} 条，单局最长思考 {tally['a_clock']:.2f}s / {CLOCK}s")
    print(f"  {args.b}：出错 {tally['b_faults']} 局，非法指令 {tally['b_rejected']} 条，单局最长思考 {tally['b_clock']:.2f}s / {CLOCK}s")
    for g in games:
        for p in (0, 1):
            if g["fault"][p]:
                who = args.a if p == g["a_side"] else args.b
                print(f"  种子 {g['seed']}：{who} {g['fault'][p]}\n{g['stderr'][p]}")
                break
    if args.json:
        Path(args.json).write_text(json.dumps(games, ensure_ascii=False, indent=1), encoding="utf8")


if __name__ == "__main__":
    main()
