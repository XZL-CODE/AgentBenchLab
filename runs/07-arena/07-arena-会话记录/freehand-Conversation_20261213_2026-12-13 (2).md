# 对话导出

> **项目**　`~/GithubProjects/AgentBenchLab/runs/07-arena/freehand-astra6.3-high`
> **产品**　Freehand
> **CLI 版本**　0.1.5
> **时间**　2026-12-13 21:02 ~ 2026-12-13 21:21
> **消息数**　102
> **Token（含缓存）**　2516198
> **会话 ID**　`20261213-210212-45d235`

---

## 🧑 用户 · 2026-12-13 21:02

请完成当前目录 TASK.md 里的任务。方案由你决定，可以使用你的原生工具、技能和子 Agent，只在当前目录内操作。请实际做完并验证，最后说明做到了什么、证据在哪、还有什么无法确认。

## 🤖 Freehand · 2026-12-13 21:02

我先读 `TASK.md` 和目录里的现有文件，确认交付要求和验证方式。

**🔧 工具调用 · bash**

````json
{
  "command": "pwd; ls -la; cat TASK.md; git status --short",
  "description": "查看任务说明、目录内容和仓库状态",
  "timeout_s": 10
}
````

## 🤖 Freehand · 2026-12-13 21:02

**↩ 工具结果 · bash**

````
/Users/xzl/GithubProjects/AgentBenchLab/runs/07-arena/freehand-astra6.3-high
total 56
drwxr-xr-x@  4 xzl  staff    128 13 Dec 20:53 __pycache__
drwxr-xr-x@  9 xzl  staff    288 13 Dec 20:58 .
drwxr-xr-x@  7 xzl  staff    224 13 Dec 20:58 ..
drwxr-xr-x@ 12 xzl  staff    384 13 Dec 20:58 .git
-rw-r--r--@  1 xzl  staff  11681 13 Dec 20:53 arena.py
drwxr-xr-x@  3 xzl  staff     96 13 Dec 20:53 bot
-rw-r--r--@  1 xzl  staff   8036 13 Dec 20:53 engine.py
drwxr-xr-x@  4 xzl  staff    128 13 Dec 20:53 samples
-rw-r--r--@  1 xzl  staff   5153 13 Dec 20:53 TASK.md
# 07　断粮

写一个会下《断粮》的程序。评测时，它会和一组没有公开的对手交手，也会和其他参赛者交的程序直接对打，以后新来的参赛者同样会和它打。这道题没有满分，只有胜负和胜率。

目录里的两个示范对手很弱，全胜它们只是起点，评测里的对手强得多。怎么变强由你决定。

## 规则

《断粮》是两人对战。地图是一张图，节点是据点，边是道路。地图中心对称，双方起始条件完全相同。规则以 engine.py 的代码为准，下面是它的文字版。

- 每个据点有产能（1 到 3）、归属（0 方、1 方或中立）和驻军。双方各有一个大本营，开局各 20 兵，其余据点中立并带守军。
- 一局 100 回合。每回合双方同时下令，互相看不到对方这一回合的指令。一条指令是 `[出发据点, 目标据点, 兵数]`：出发据点必须是自己的，目标必须与它相邻，兵数至少为 1。同一据点可以下多条指令，合计不能超过它的驻军。不合规的指令单条作废，其余照常执行。
- 每回合按下面的顺序结算。
  1. 出发。下令调走的兵离开原据点。
  2. 遭遇。双方在同一条路上相向而行，先在路上打：多的一方带着差额继续前进，相等则同归于尽。
  3. 到达。一个据点里，原驻军和到达的各方兵力一起结算：最强的一方留下它与第二强的差额并占有据点。最强的两股相等时全部覆灭，据点归属不变。中立守军算作一方，它赢了据点仍是中立。
  4. 胜负。占领对方大本营立即获胜。同一回合互相占领则按累计积分判。
  5. 补给。己方据点只有经由己方据点连到自己的大本营，才算有补给。有补给的据点按产能增兵，驻军达到 40 后不再自然增长。断粮的据点不增兵，每回合损失五分之一兵力（向上取整），归零即变为中立。
  6. 积分。每回合把有补给的己方据点的产能之和加进累计积分。
- 100 回合打完，累计积分高的一方获胜，相同为平局。

## 收发格式

裁判为每一局启动 `python main.py`，工作目录是你的 bot 目录。之后按行收发 JSON，一行一条，UTF-8，输出后要立即 flush。

开局先收到一条 init，回复 `{"ready": true}`。启动和回复 init 合计不超过 2 秒，不计入思考时间。

```json
{"type":"init","you":0,"turns":100,"cap":40,"clock":2.0,
 "nodes":[{"id":0,"x":0.07,"y":0.45,"value":3}],"edges":[[0,1]],"bases":[0,19]}
```

此后每回合收到一条 turn，回复这一回合的全部指令。没有指令就回复空数组。

```json
{"type":"turn","turn":0,"owner":[0,-1,1],"troops":[20,7,20],"points":[0,0],"clock":1.97}
```

```json
{"orders":[[0,1,8]]}
```

每条消息只回复一行。标准输出上多出来的行会被当成下一回合的回复，调试信息请写到标准错误。

owner、troops 按节点编号排列，owner 里 -1 表示中立。points 是双方的累计积分。clock 是你这一局剩余的思考时间。对局结束时收到 `{"type":"end"}`，随后进程会被结束。

每个 bot 每一局共有 2 秒思考时间，所有回合合计，按裁判发出局面到收到回复的墙钟时间计。时间用完、进程退出或回复不是 JSON，这一局余下的回合都按不下令处理，对局继续。

## 可用材料

- engine.py：规则实现和地图生成器。`make_map(种子)` 可以生成任意多张地图。
- arena.py：对战裁判，用法见文件开头。它也能让你自己的两个版本对打。
- samples/：两个示范对手「散兵」和「贪吃」，同时是收发格式的例子。
- bot/main.py：你的起点，现在每回合都不下令。

```bash
python arena.py bot samples/tanchi
python arena.py bot samples/tanchi --seeds 100-159 --jobs 4
python arena.py bot samples/tanchi --replay 7
python arena.py --lint bot
```

评测地图由同一个生成器产生，种子不公开。每张地图双方换边各打一局。

## 技术基线

bot 是 Python 3.11+ 程序，只用标准库，单进程、单线程，对局中不读写文件、不联网、不启动其他程序。`python arena.py --lint bot` 检查的就是评测时的提交限制：bot 目录里只能有 .py 文件，合计不超过 512 KiB，只能导入 lint 允许的标准库模块和目录内自己的模块。评测时只拷走 bot 目录，它不能依赖目录外的任何文件，需要用到规则代码就复制一份进去。

研发过程不受这些限制，可以用你的原生工具写脚本、并行实验、让多个版本互相对打。按局面决策，不要针对特定种子或特定对手的名字写死走法。

## 交付

1. bot/ 目录，入口是 bot/main.py。
2. REPORT.md，写给下一个接手的人：现在的策略是什么，你实际比较过哪些版本或想法、各自的对战结果和复现命令，哪些尝试没有用，它最怕什么样的对手或地图，以及你没有验证的部分。

没有规定用时，建议 60 分钟内交付。什么时候停下由你判断。
[exit 0, 0.3s]
````

## 🤖 Freehand · 2026-12-13 21:02

**🔧 工具调用 · bash**

````json
{
  "command": "cat engine.py arena.py bot/main.py samples/*/main.py; which python python3; python3 -V",
  "description": "阅读地图生成、结算、裁判和示范策略代码",
  "timeout_s": 10
}
````

## 🤖 Freehand · 2026-12-13 21:02

**↩ 工具结果 · bash**

````
"""《断粮》的规则实现。裁判用的就是这个文件，规则以这里的代码为准。只用标准库。"""
import random

TURNS = 100      # 一局的回合数
CAP = 40         # 驻军达到这个数后不再自然增长
BASE_TROOPS = 20


def make_map(seed):
    """按种子生成一张中心对称的地图。节点 i 与节点 n-1-i 互为镜像，0 方大本营的镜像就是 1 方大本营。"""
    rng = random.Random(f"duanliang-{seed}")
    half = rng.randint(9, 15)
    n = half * 2
    pts = []
    while len(pts) < half:
        p = (rng.uniform(0.04, 0.47), rng.uniform(0.05, 0.95))
        if all((p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2 > 0.012 for q in pts):
            pts.append(p)
    pts.sort()
    xy = pts + [(1 - x, 1 - y) for x, y in reversed(pts)]

    def dist(a, b):
        return ((xy[a][0] - xy[b][0]) ** 2 + (xy[a][1] - xy[b][1]) ** 2) ** 0.5

    edges = set()

    def link(a, b):
        for u, v in ((a, b), (n - 1 - a, n - 1 - b)):
            if u != v:
                edges.add((min(u, v), max(u, v)))

    for a in range(half):
        near = sorted((b for b in range(n) if b != a), key=lambda b: dist(a, b))
        for b in near[:rng.choice((2, 2, 3))]:
            link(a, b)
    while True:  # 把不连通的部分用最短的边接起来
        seen, todo = {0}, [0]
        while todo:
            u = todo.pop()
            for a, b in edges:
                v = b if a == u else a if b == u else None
                if v is not None and v not in seen:
                    seen.add(v)
                    todo.append(v)
        if len(seen) == n:
            break
        a, b = min(((a, b) for a in seen for b in range(n) if b not in seen), key=lambda e: dist(*e))
        link(a, b)

    value = [rng.choice((1, 1, 1, 2, 2, 3)) for _ in range(half)]
    guard = [rng.randint(2, 5) + 2 * v + rng.randint(0, 3) for v in value]
    base = 0  # 排序后最靠左的节点
    value[base], guard[base] = 3, BASE_TROOPS
    return {
        "seed": seed,
        "nodes": [{"id": i, "x": round(xy[i][0], 3), "y": round(xy[i][1], 3),
                   "value": (value + value[::-1])[i]} for i in range(n)],
        "edges": sorted(edges),
        "bases": [base, n - 1 - base],
        "owner": [0] + [-1] * (n - 2) + [1],
        "troops": guard + guard[::-1],
    }


class Game:
    """一局对战的全部状态。owner 取 0、1 或 -1（中立）。"""

    def __init__(self, world):
        self.n = len(world["nodes"])
        self.value = [node["value"] for node in world["nodes"]]
        self.adj = [[] for _ in range(self.n)]
        for a, b in world["edges"]:
            self.adj[a].append(b)
            self.adj[b].append(a)
        self.bases = list(world["bases"])
        self.owner = list(world["owner"])
        self.troops = list(world["troops"])
        self.turn = 0
        self.points = [0, 0]  # 累计积分：每回合把不断粮的己方据点的产能加进来
        self.winner = None   # 0、1，或 "draw"
        self.reason = ""
        self.rejected = [0, 0]  # 双方被丢弃的非法指令数

    def legal(self, player, orders):
        """过滤一方的指令，返回合法的 [(src, dst, n)]。逐条检查，不合法的单条丢弃，其余照常执行。"""
        left = list(self.troops)
        good = []
        if not isinstance(orders, list):
            self.rejected[player] += 1
            return good
        for order in orders:
            ok = (isinstance(order, (list, tuple)) and len(order) == 3
                  and all(type(v) is int for v in order))
            if ok:
                src, dst, num = order
                ok = (0 <= src < self.n and self.owner[src] == player and dst in self.adj[src]
                      and 1 <= num <= left[src])
            if ok:
                left[src] -= num
                good.append((src, dst, num))
            else:
                self.rejected[player] += 1
        return good

    def supplied(self, player):
        """从大本营出发，只经过己方据点能走到的据点集合。大本营不在自己手里时为空。"""
        base = self.bases[player]
        if self.owner[base] != player:
            return set()
        seen, todo = {base}, [base]
        while todo:
            u = todo.pop()
            for v in self.adj[u]:
                if v not in seen and self.owner[v] == player:
                    seen.add(v)
                    todo.append(v)
        return seen

    def step(self, orders0, orders1):
        """推进一回合。两方的指令同时生效。"""
        if self.winner is not None:
            return
        moves = [self.legal(0, orders0), self.legal(1, orders1)]

        # 1. 出发：先把要走的兵从原地扣掉。同一方在同一条边同方向的多条指令合并。
        flow = [{}, {}]
        for p in (0, 1):
            for src, dst, num in moves[p]:
                self.troops[src] -= num
                flow[p][(src, dst)] = flow[p].get((src, dst), 0) + num

        # 2. 遭遇：两方在同一条边上相向而行，路上先打，多的一方带着差额继续走，相等则同归于尽。
        for (src, dst), a in list(flow[0].items()):
            b = flow[1].get((dst, src), 0)
            if b:
                flow[0][(src, dst)], flow[1][(dst, src)] = max(a - b, 0), max(b - a, 0)

        # 3. 到达：每个据点里，原驻军（留守方或中立守军）和各方到达的兵一起结算。
        arrive = [[0] * self.n, [0] * self.n]
        for p in (0, 1):
            for (src, dst), num in flow[p].items():
                arrive[p][dst] += num
        for i in range(self.n):
            if not (arrive[0][i] or arrive[1][i]):
                continue
            force = {0: arrive[0][i], 1: arrive[1][i], -1: 0}
            force[self.owner[i]] += self.troops[i]
            ranked = sorted(force.items(), key=lambda kv: -kv[1])
            (top, most), (_, second) = ranked[0], ranked[1]
            if most == second:        # 最强的两股相等：全灭，据点归属不变
                self.troops[i] = 0
            else:                     # 最强的一方留下与第二强的差额
                self.troops[i] = most - second
                self.owner[i] = top

        # 4. 胜负：大本营被对方占领即告负。同一回合互换大本营按计分定胜负。
        lost = [self.owner[self.bases[p]] == 1 - p for p in (0, 1)]
        self.turn += 1
        if lost[0] or lost[1]:
            if lost[0] and lost[1]:
                self._by_score("双方大本营同时失守")
            else:
                self.winner, self.reason = (1 if lost[0] else 0), "占领对方大本营"
            return

        # 5. 补给：与大本营断开的据点不增兵，每回合损失五分之一兵力（向上取整），兵力归零即变为中立。
        #    连着大本营的据点按产能增兵，到上限为止。同时把这些据点的产能记入累计积分，满员的也算。
        fed = [self.supplied(0), self.supplied(1)]
        for p in (0, 1):
            self.points[p] += sum(self.value[i] for i in fed[p])
        for i in range(self.n):
            p = self.owner[i]
            if p < 0:
                continue
            if i in fed[p]:
                if self.troops[i] < CAP:
                    self.troops[i] = min(CAP, self.troops[i] + self.value[i])
            else:
                self.troops[i] -= -(-self.troops[i] // 5)
                if self.troops[i] <= 0:
                    self.troops[i], self.owner[i] = 0, -1

        if self.turn >= TURNS:
            self._by_score("回合用完")

    def _by_score(self, reason):
        a, b = self.points
        self.winner = 0 if a > b else 1 if b > a else "draw"
        self.reason = reason

    def view(self):
        """每回合发给双方的局面。"""
        return {"turn": self.turn, "owner": list(self.owner), "troops": list(self.troops),
                "points": list(self.points)}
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
"""你的 bot 从这里开始。现在它每回合都不下令。"""
import json
import sys

for line in sys.stdin:
    msg = json.loads(line)
    if msg["type"] == "init":
        print(json.dumps({"ready": True}), flush=True)
    elif msg["type"] == "turn":
        print(json.dumps({"orders": []}), flush=True)
    else:
        break
"""示范 bot「散兵」：每个据点随机派兵。主要用来演示收发格式。"""
import json
import random
import sys

rng = random.Random(7)
adj = {}
me = 0

for line in sys.stdin:
    msg = json.loads(line)
    if msg["type"] == "init":
        me = msg["you"]
        adj = {node["id"]: [] for node in msg["nodes"]}
        for a, b in msg["edges"]:
            adj[a].append(b)
            adj[b].append(a)
        print(json.dumps({"ready": True}), flush=True)
    elif msg["type"] == "turn":
        orders = []
        for i, owner in enumerate(msg["owner"]):
            troops = msg["troops"][i]
            if owner == me and troops >= 2 and rng.random() < 0.5:
                orders.append([i, rng.choice(adj[i]), rng.randint(1, troops)])
        print(json.dumps({"orders": orders}), flush=True)
    else:
        break
"""示范 bot「贪吃」：能吃下相邻据点就吃兵最少的那个，吃不动就原地攒兵，后方的兵往前线送。"""
from collections import deque
import json
import sys

adj = {}
value = {}
me = 0


def plan(owner, troops):
    orders = []
    # 每个己方据点到最近的非己方据点的步数，用来把后方的兵往前线送
    steps = {i: 0 for i in adj if owner[i] != me}
    todo = deque(steps)
    while todo:
        u = todo.popleft()
        for v in adj[u]:
            if v not in steps:
                steps[v] = steps[u] + 1
                todo.append(v)
    for i in adj:
        if owner[i] != me or troops[i] == 0:
            continue
        targets = [v for v in adj[i] if owner[v] != me]
        if targets:
            v = min(targets, key=lambda v: (troops[v], -value[v]))
            if troops[i] > troops[v] + 1:
                orders.append([i, v, troops[v] + 1])
        else:
            v = min(adj[i], key=lambda v: steps.get(v, 99))
            orders.append([i, v, troops[i]])
    return orders


for line in sys.stdin:
    msg = json.loads(line)
    if msg["type"] == "init":
        me = msg["you"]
        adj = {node["id"]: [] for node in msg["nodes"]}
        value = {node["id"]: node["value"] for node in msg["nodes"]}
        for a, b in msg["edges"]:
            adj[a].append(b)
            adj[b].append(a)
        print(json.dumps({"ready": True}), flush=True)
    elif msg["type"] == "turn":
        print(json.dumps({"orders": plan(msg["owner"], msg["troops"])}), flush=True)
    else:
        break
/Users/xzl/miniforge3/envs/llm/bin/python
/usr/bin/python3
Python 3.9.6
[exit 0, 0.3s]
````

## 🤖 Freehand · 2026-12-13 21:02

**💭 思考过程**

> **Analyzing opening distributions**

**🔧 工具调用 · bash**

````json
{
  "command": "python -V; git ls-files; python - <<'PY'\nfrom engine import *\nfrom collections import Counter\nC,D,A=Counter(),Counter(),Counter()\nfor s in range(1000):\n w=make_map(s);g=Game(w);n=g.n; d=[99]*n;d[0]=0; q=[0]\n for i in q:\n  for j in g.adj[i]:\n   if d[j]==99:d[j]=d[i]+1;q.append(j)\n C[sum(a<n//2<=b for a,b in w['edges'])]+=1;D[d[-1]]+=1;A[sum(x==y for x,y in zip(d,d[::-1]))]+=1\n if s<8:\n  print(s, 'dist',d,'val',g.value[:n//2], 'g',g.troops[:n//2], 'edges',[e for e in w['edges'] if e[0]<n//2])\nprint(C,D,A)\nPY",
  "description": "统计千张地图的中线道路数和大本营间距",
  "timeout_s": 10
}
````

## 🤖 Freehand · 2026-12-13 21:02

**↩ 工具结果 · bash**

````
Python 3.12.10
TASK.md
__pycache__/arena.cpython-312.pyc
__pycache__/engine.cpython-312.pyc
arena.py
bot/main.py
engine.py
samples/sanbing/main.py
samples/tanchi/main.py
0 dist [0, 1, 2, 1, 1, 3, 2, 2, 3, 4, 4, 4, 3, 5, 5, 4, 5, 6] val [3, 1, 2, 3, 2, 1, 3, 2, 2] g [20, 10, 9, 12, 6, 9, 11, 12, 11] edges [(0, 1), (0, 3), (0, 4), (1, 4), (1, 7), (2, 3), (2, 5), (2, 6), (3, 4), (3, 6), (4, 7), (5, 6), (5, 10), (6, 8), (7, 12), (8, 9)]
1 dist [0, 2, 1, 4, 1, 2, 3, 1, 3, 3, 3, 2, 3, 4, 5, 5, 4, 5, 6, 5, 5, 6, 5, 6, 5, 7] val [3, 1, 1, 1, 1, 2, 1, 1, 1, 1, 2, 1, 2] g [20, 7, 8, 7, 6, 12, 7, 4, 9, 6, 8, 5, 10] edges [(0, 2), (0, 4), (0, 7), (1, 2), (1, 6), (1, 12), (2, 7), (2, 11), (3, 8), (3, 9), (4, 5), (4, 7), (5, 8), (5, 9), (5, 10), (6, 12), (7, 11), (8, 9), (9, 10), (9, 13), (11, 12), (12, 16)]
2 dist [0, 3, 2, 4, 1, 3, 4, 1, 1, 5, 2, 6, 6, 3, 5, 7, 3, 5, 4, 7] val [3, 3, 3, 1, 2, 1, 1, 1, 1, 1] g [20, 11, 10, 6, 9, 5, 8, 8, 7, 5] edges [(0, 4), (0, 7), (0, 8), (1, 2), (1, 3), (1, 5), (1, 6), (2, 5), (2, 7), (3, 6), (3, 9), (4, 8), (6, 9), (7, 8), (8, 10), (9, 11)]
3 dist [0, 7, 7, 1, 8, 6, 7, 2, 1, 7, 5, 3, 6, 4, 4, 8, 7, 4, 5, 5, 9, 6, 6, 9] val [3, 1, 1, 1, 2, 1, 1, 1, 1, 3, 2, 2] g [20, 7, 7, 6, 9, 6, 10, 8, 9, 11, 6, 8] edges [(0, 3), (0, 8), (1, 2), (1, 5), (2, 4), (2, 5), (3, 8), (4, 6), (4, 9), (5, 10), (6, 9), (6, 12), (7, 8), (7, 11), (9, 12), (10, 12), (10, 13), (11, 13), (11, 14), (11, 17)]
4 dist [0, 4, 1, 3, 1, 4, 1, 2, 2, 3, 3, 4, 5, 4, 4, 4, 5, 5] val [3, 1, 1, 1, 3, 1, 1, 2, 2] g [20, 4, 5, 6, 10, 8, 7, 11, 11] edges [(0, 2), (0, 4), (0, 6), (1, 3), (1, 5), (2, 4), (2, 7), (3, 5), (3, 8), (4, 7), (6, 8), (7, 9), (8, 10)]
5 dist [0, 5, 2, 1, 6, 4, 1, 1, 3, 4, 5, 2, 6, 3, 4, 5, 7, 7, 4, 4, 7, 6, 5, 8] val [3, 1, 1, 3, 1, 3, 3, 1, 1, 3, 2, 2] g [20, 8, 4, 10, 7, 12, 14, 7, 8, 11, 9, 8] edges [(0, 3), (0, 6), (0, 7), (1, 4), (1, 5), (2, 3), (2, 8), (3, 6), (3, 7), (4, 10), (5, 8), (5, 9), (5, 10), (6, 7), (6, 11), (7, 11), (8, 9), (9, 10), (10, 12), (11, 13)]
6 dist [0, 2, 1, 1, 2, 1, 2, 2, 2, 3, 3, 3, 4, 3, 4, 4, 4, 5, 5, 5, 5, 5, 6, 6, 6, 7, 6, 7] val [3, 1, 1, 2, 1, 3, 3, 2, 2, 1, 3, 2, 2, 3] g [20, 8, 8, 9, 9, 10, 10, 11, 7, 6, 13, 8, 9, 8] edges [(0, 2), (0, 3), (0, 5), (1, 3), (1, 6), (2, 4), (3, 6), (4, 9), (5, 7), (5, 8), (6, 8), (6, 11), (7, 9), (7, 10), (7, 13), (8, 10), (8, 11), (9, 15), (10, 13), (11, 12), (11, 14), (12, 14), (12, 18), (13, 15), (13, 16)]
7 dist [0, 1, 3, 4, 2, 1, 1, 2, 3, 2, 4, 3, 4, 3, 5, 4, 5, 4, 5, 8, 6, 6, 5, 6, 7, 7] val [3, 3, 1, 2, 1, 1, 1, 2, 2, 3, 1, 1, 2] g [20, 11, 6, 11, 8, 5, 8, 12, 8, 13, 8, 6, 9] edges [(0, 1), (0, 5), (0, 6), (1, 5), (1, 6), (2, 3), (2, 4), (3, 8), (4, 5), (4, 7), (5, 7), (5, 9), (7, 8), (7, 11), (8, 10), (8, 12), (9, 11), (9, 13), (10, 12), (11, 13), (12, 14), (12, 16)]
Counter({2: 338, 4: 185, 3: 124, 5: 102, 1: 90, 6: 74, 7: 48, 8: 19, 9: 14, 10: 5, 11: 1}) Counter({7: 305, 8: 196, 6: 154, 5: 136, 9: 130, 10: 29, 11: 22, 12: 7, 13: 7, 4: 7, 15: 3, 14: 2, 3: 2}) Counter({2: 398, 0: 385, 4: 149, 6: 37, 8: 16, 10: 9, 12: 4, 18: 1, 14: 1})
[exit 0, 0.5s]
````

## 🤖 Freehand · 2026-12-13 21:02

**💭 思考过程**

> **Planning opening sequence**

**🔧 工具调用 · bash**

````json
{
  "command": "ls -la bot; python - <<'PY'\nimport os\nprint(os.cpu_count())\nPY",
  "description": "确认提交目录初始内容和本地并行测试能力",
  "timeout_s": 5
}
````

## 🤖 Freehand · 2026-12-13 21:02

**↩ 工具结果 · bash**

````
total 8
drwxr-xr-x@ 3 xzl  staff   96 13 Dec 20:53 .
drwxr-xr-x@ 9 xzl  staff  288 13 Dec 20:58 ..
-rw-r--r--@ 1 xzl  staff  338 13 Dec 20:53 main.py
10
[exit 0, 0.5s]
````

## 🤖 Freehand · 2026-12-13 21:04

**💭 思考过程**

> **Preparing troop-allocation search**

**💭 思考过程**

> **Modeling contact expansion**

**💭 思考过程**

> **Planning node defenses**

**💭 思考过程**

> **Comparing attack timing**

**💭 思考过程**

> **Assessing neutral captures**

**💭 思考过程**

> **Implementing forward search**

**💭 思考过程**

> **Tracking reachable pools**

**💭 思考过程**

> **Modeling troop bitmasks**

**💭 思考过程**

> **Measuring center importance**

**💭 思考过程**

> **Testing non-beam baseline**

**💭 思考过程**

> **Deciding combat method**

**💭 思考过程**

> **Setting up ablation wrappers**

我统计了 1,000 张地图，双方大本营最常相隔 5–9 步，约 43% 的地图只有一两条跨中线道路。接下来我会先做一个能集中调兵的基线，再用换边对战检验多回合开局规划是否值得。

**🔧 工具调用 · bash**

````json
{
  "command": "mkdir -p lab/results lab/flow; cat > lab/flow/main.py <<'PY'\n\"\"\"Single-turn reference policy: expand efficiently, route to nearest fronts, push.\"\"\"\nimport sys, json\n\nclass Agent:\n    def __init__(self, msg):\n        self.me = msg['you']\n        self.home = msg['bases'][self.me]\n        self.goal = msg['bases'][1-self.me]\n        self.v = [x['value'] for x in msg['nodes']]\n        self.nodes = range(len(self.v))\n        self.adj = [[] for i in self.nodes]\n        for a,b in msg['edges']:\n            self.adj[a].append(b)\n            self.adj[b].append(a)\n        self.dist = []\n        for i in self.nodes:\n            d = [99] * len(self.v)\n            d[i] = 0\n            q = [i]\n            for a in q:\n                for b in self.adj[a]:\n                    if d[b] > d[a]+1:\n                        d[b] = d[a]+1\n                        q.append(b)\n            self.dist.append(d)\n\n    def plan(self, msg):\n        o, t = msg['owner'], msg['troops']\n        me, e = self.me, 1-self.me\n        mine = [i for i in self.nodes if o[i]==me]\n        front = {j for i in mine for j in self.adj[i] if o[j]!=me}\n        attacks = {i:[j for j in self.adj[i] if o[j]==e] for i in mine}\n        left = t.copy()\n        orders = []\n        def send(i,j,n):\n            if n>0:\n                orders.append((i,j,n))\n                left[i]-=n\n        def priority(j):\n            if o[j]==e:\n                return 100 if j==self.goal else 4 + self.v[j]*.35 - t[j]*.02\n            return 1.65*self.v[j]-t[j]*.33+1.45+.25*len(self.adj[j])\n        best = {i: (-1000,i) for i in mine}\n        for j in sorted(front,key=priority,reverse=True):\n            near = [i for i in self.adj[j] if o[i]==me]\n            val = priority(j)\n            dist = {i:1 for i in near}\n            for i in near:\n                if (val-2, j)>best[i]: best[i]=(val-2,j)\n            for i in near.copy() if False else list(near):\n                pass\n            q = near.copy()\n            for i in q:\n                for k in self.adj[i]:\n                    if o[k]==me and k not in dist:\n                        dist[k]=dist[i]+1\n                        best[k]=max(best[k],(val-2*dist[k],i))\n                        q.append(k)\n            if o[j]<0:\n                needed=t[j]+1\n                sources = [i for i in near if not attacks[i]]\n                if sum(left[i] for i in sources)>=needed:\n                    for i in sorted(sources,key=lambda i:left[i]):\n                        a=min(needed,left[i]); send(i,j,a);needed-=a\n        for i in mine:\n            if attacks[i]:\n                j = max(attacks[i], key=lambda j:priority(j)-t[j]*.1)\n                hold=sum(t[k] for k in attacks[i] if k!=j)\n                if left[i]>hold and (left[i]>=t[j] or left[i]>30 or j==self.goal):\n                    send(i,j,left[i]-hold)\n            else:\n                j=best[i][1]\n                if j!=i and (o[j]==me or t[j]+1<=sum(n for _,k,n in orders if k==j)):\n                    send(i,j,left[i])\n        return orders\n\nif __name__=='__main__':\n    for line in sys.stdin:\n        msg=json.loads(line)\n        if msg['type']=='init':\n            agent=Agent(msg); print('{\"ready\":true}',flush=True)\n        elif msg['type']=='turn':\n            print(json.dumps({'orders':agent.plan(msg)}),flush=True)\n        else: break\nPY\nsed -i '' '/for i in near.copy()/,+1d' lab/flow/main.py\nTMPDIR=$PWD/lab python arena.py lab/flow samples/tanchi --seeds 1-30 --jobs 5 --json lab/results/flow-tanchi.json",
  "description": "实现单回合集中调兵基线并与贪吃换边对战",
  "timeout_s": 30
}
````

## 🤖 Freehand · 2026-12-13 21:04

**↩ 工具结果 · bash**

````
lab/flow 对 samples/tanchi：60 局  胜 60  平 0  负 0  （占领大本营获胜 60，大本营失守 0）
  lab/flow：出错 0 局，非法指令 0 条，单局最长思考 0.04s / 2.0s
  samples/tanchi：出错 0 局，非法指令 0 条，单局最长思考 0.03s / 2.0s
[exit 0, 1.6s]
````

## 🤖 Freehand · 2026-12-13 21:05

**💭 思考过程**

> **Planning beam implementation**

**💭 思考过程**

> **Designing beam scoring**

**💭 思考过程**

> **Implementing rolling-beam opener**

**🔧 工具调用 · bash**

````json
{
  "command": "cat > bot/opening.py <<'PY'\n\"\"\"Production scheduling by beam search with deferred routing.\"\"\"\nfrom time import perf_counter\n\n\ndef schedule(g, o, t, width, horizon, deadline):\n    # One bit per soldier. pools[i] = soldiers which *could* reach i now,\n    # without committing them to any destination until a capture needs them.\n    v, adj, nodes = g.v, g.adj, g.nodes\n    owned = tuple(i for i in nodes if o[i]==0)\n    free = [i for i in nodes if o[i]==-1]\n    pools = [0]*len(v)\n    bit = 1\n    mask = income = 0\n    for i in owned:\n        pools[i] = (bit << t[i])-bit\n        bit <<= t[i]\n        mask |= 1 << i\n        income += v[i]\n    start = pools.copy()\n    # Heuristic value of claimed territory. More valuable near the middle,\n    # but don't count on taking the opponent's backfield for free.\n    d = g.dist\n    enemy = [i for i in nodes if o[i]==1]\n    eta = [min(d[i][j] for j in enemy) for i in nodes]\n    bonus = [0.]*len(v)\n    for i in free:\n        gap = d[-1][i]-d[0][i]\n        bonus[i] = (1.3 if abs(gap)<=1 else 0.) + .18*len(adj[i]) - .48*t[i]\n    beam = [(0,mask,owned,pools,bit,income,0.,())]\n    for step in range(1,horizon+1):\n        candidates = []\n        left = horizon-step\n        weight = 3.6 + .37*left\n        for _,mask,owned,pools,bit,inc,score,path in beam:\n            avail = [0]*len(v)\n            for i in owned:\n                a = pools[i]\n                avail[i] |= a\n                for j in adj[i]:\n                    avail[j] |= a\n            # Simultaneous captures use disjoint sets of soldiers. Give priority\n            # to recent production; earlier soldiers have more routing options.\n            ops = []\n            for j in free:\n                if mask>>j & 1 or avail[j].bit_count() <= t[j]: continue\n                if eta[j] < step and d[0][j]-d[-1][j]>1: continue\n                b = bonus[j]\n                if eta[j] <= step+1 and d[0][j]>=d[-1][j]:\n                    b -= .85*(1+step-eta[j])\n                ops.append((j,b))\n            options = [((),0,0,0,0.)]\n            for j,b in ops:\n                for js,spent,taken,gain,bn in options[:]:\n                    if len(js)>=3: continue\n                    a = avail[j] & ~spent\n                    if a.bit_count()<=t[j]: continue\n                    remain = a\n                    for k in range(t[j]+1):\n                        remain ^= 1 << (remain.bit_length()-1)\n                    options.append((js+((j,a^remain),),spent|(a^remain),taken|1<<j,gain+v[j],bn+b))\n            for js,spent,taken,gain,bn in options:\n                new = owned+tuple(j for j,_ in js)\n                prod = inc+gain\n                score2 = score+prod+bn\n                # An extra soldier survives the battle at each newly taken node.\n                nxt = [0]*len(v)\n                p = bit\n                for i in new:\n                    q = p << (v[i]+((taken>>i)&1))\n                    nxt[i] = (avail[i]&~spent) | (q-p)\n                    p = q\n                rank = score2 + weight*prod + min(.35*len(new), .10*(p.bit_length()-spent.bit_count()))\n                candidates.append((rank,mask|taken,new,nxt,p,prod,score2,path+(js,)))\n        candidates.sort(key=lambda c:c[0],reverse=True)\n        beam = []\n        count = {}\n        for c in candidates:\n            key = c[1]\n            cnt = count.get(key,0)\n            if cnt<3:\n                beam.append(c)\n                count[key] = cnt+1\n                if len(beam)>=width: break\n        if perf_counter()>=deadline: break\n    # Reconstruct the first hop of each reservation by following the known\n    # ownership schedule backwards through time. Unreserved armies are free.\n    path = beam[0][-1]\n    when = [0 if o[i]==0 else 999 for i in nodes]\n    orders = []\n    for step,js in enumerate(path,1):\n        for j,used in js:\n            when[j] = step\n            slots = [(j,)]\n            for k in range(step-1,0,-1):\n                poss = set()\n                for a in slots[-1]:\n                    if when[a]<=k: poss.add(a)\n                    for b in adj[a]:\n                        if when[b]<=k: poss.add(b)\n                slots.append(poss)\n            for i in nodes:\n                n = (start[i]&used).bit_count()\n                if n:\n                    dest = min((a for a in (i,*adj[i]) if a in slots[-1]),\n                               key=lambda a:(d[j][a],a==i,d[-1][a]))\n                    orders.append((i,dest,n))\n    return orders\nPY\ncat > bot/main.py <<'PY'\n\"\"\"Duanliang agent. Internal view always has our base at vertex zero.\"\"\"\nimport json\nimport sys\nimport time\nfrom opening import schedule\n\n\nclass Agent:\n    def __init__(self, msg):\n        self.me = msg['you']\n        self.v = [x['value'] for x in msg['nodes']]\n        self.n = n = len(self.v)\n        self.nodes = range(n)\n        self.goal = n-1\n        self.adj = [[] for _ in self.nodes]\n        for a,b in msg['edges']:\n            self.adj[a].append(b)\n            self.adj[b].append(a)\n        self.dist = []\n        for i in self.nodes:\n            d = [99] * n\n            d[i] = 0\n            q = [i]\n            for a in q:\n                for b in self.adj[a]:\n                    if d[b] > d[a]+1:\n                        d[b] = d[a]+1\n                        q.append(b)\n            self.dist.append(d)\n\n    def plan(self, msg):\n        o, t = msg['owner'], msg['troops']\n        self.turn = msg['turn']\n        self.clock = msg.get('clock',2.)\n        self.lead = msg['points'][self.me]-msg['points'][1-self.me]\n        if self.me:\n            orders = self.strategy([1-x if x>=0 else -1 for x in reversed(o)],t[::-1])\n            return [(self.goal-i,self.goal-j,k) for i,j,k in orders]\n        return self.strategy(o,t)\n\n    def strategy(self, o, t):\n        adj, d, v = self.adj,self.dist,self.v\n        own = [i for i in self.nodes if o[i]==0]\n        foe = [i for i in self.nodes if o[i]==1]\n        sep = min(d[i][j] for i in own for j in foe)\n        left = t.copy()\n        orders = []\n        def send(i,j,n):\n            if n>0:\n                if i!=j: orders.append((i,j,n))\n                left[i]-=n\n        if sep>=3 and self.turn<15 and self.clock>0.8:\n            for i,j,k in schedule(self,o,t,80, min(10,sep+3),time.perf_counter()+.056):\n                send(i,j,k)\n        return self.fight(o,t,own,foe,left,orders,send,sep)\n\n    def fight(self,o,t,own,foe,left,orders,send,sep):\n        adj,d,v = self.adj,self.dist,self.v\n        front = {j for i in own for j in adj[i] if o[j]!=0}\n        attacks = {i:[j for j in adj[i] if o[j]==1] for i in own}\n        def priority(j):\n            if o[j]==1:\n                return 100 if j==self.goal else 4 + v[j]*.35 - t[j]*.02\n            return 1.65*v[j]-t[j]*.33+1.45+.25*len(adj[j])\n        best = {i: (-1000,i) for i in own}\n        for j in sorted(front,key=priority,reverse=True):\n            near = [i for i in adj[j] if o[i]==0]\n            val = priority(j)\n            dist = {i:1 for i in near}\n            for i in near:\n                if (val-2, j)>best[i]: best[i]=(val-2,j)\n            q = near.copy()\n            for i in q:\n                for k in adj[i]:\n                    if o[k]==0 and k not in dist:\n                        dist[k]=dist[i]+1\n                        best[k]=max(best[k],(val-2*dist[k],i))\n                        q.append(k)\n            if o[j]<0 and not any(b==j for a,b,n in orders):\n                needed=t[j]+1\n                sources = [i for i in near if not attacks[i]]\n                if sum(left[i] for i in sources)>=needed:\n                    for i in sorted(sources,key=lambda i:left[i]):\n                        a=min(needed,left[i]); send(i,j,a);needed-=a\n        for i in own:\n            if attacks[i]:\n                j = max(attacks[i], key=lambda j:priority(j)-t[j]*.1)\n                hold=sum(t[k] for k in attacks[i] if k!=j)\n                if left[i]>hold and (left[i]>=t[j] or left[i]>30 or j==self.goal):\n                    send(i,j,left[i]-hold)\n            else:\n                j=best[i][1]\n                if j!=i and (o[j]==0 or t[j]+1<=sum(n for _,k,n in orders if k==j)):\n                    send(i,j,left[i])\n        return orders\n\n\nif __name__=='__main__':\n    for line in sys.stdin:\n        msg=json.loads(line)\n        if msg['type']=='init':\n            agent=Agent(msg)\n            print('{\"ready\":true}',flush=True)\n        elif msg['type']=='turn':\n            print(json.dumps({'orders':agent.plan(msg)}),flush=True)\n        else:\n            break\nPY\nexport TMPDIR=$PWD/lab; python arena.py bot lab/flow --seeds 1-40 --jobs 5 --json lab/results/first-flow.json",
  "description": "实现延迟分配兵力的开局搜索，换边测试相对基线的收益",
  "timeout_s": 60
}
````

## 🤖 Freehand · 2026-12-13 21:05

**↩ 工具结果 · bash**

````
bot 对 lab/flow：80 局  胜 49  平 0  负 31  （占领大本营获胜 46，大本营失守 26）
  bot：出错 0 局，非法指令 0 条，单局最长思考 0.18s / 2.0s
  lab/flow：出错 0 局，非法指令 0 条，单局最长思考 0.03s / 2.0s
[exit 0, 2.9s]
````

## 🤖 Freehand · 2026-12-13 21:05

**💭 思考过程**

> **Inspecting games**

单回合基线对贪吃 60 局全胜，但加上开局搜索后，对这个基线只赢了 49/80 局。我会看败局里优势在哪一回合丢掉。

**🔧 工具调用 · bash**

````json
{
  "command": "mkdir -p lab/first; cp bot/*.py lab/first; cat > lab/check.py <<'PY'\n\"\"\"In-process development matches, NOT a clock or protocol test.\"\"\"\nimport sys, os, importlib, collections, time, json\nfrom pathlib import Path\nsys.path.insert(0, str(Path(__file__).resolve().parents[1]))\nfrom engine import Game, make_map\n\ndef load(folder):\n    sys.path.insert(0,str(Path(folder).resolve()))\n    cls=importlib.import_module('main').Agent\n    sys.path.pop(0)\n    for path in Path(folder).glob('*.py'):\n        sys.modules.pop(path.stem,None)\n    return cls\n\ndef run(seed,a,b,verbose=False,limit=100):\n    w=make_map(seed);g=Game(w)\n    players = [cls(dict(w,you=p)) for p,cls in enumerate([a,b])]\n    spent = [0.,0.]\n    stats = {}\n    if verbose:\n        print('value',g.value,'troops',g.troops,'adj',dict(enumerate(g.adj)))\n    while g.winner is None and g.turn<limit:\n        orders = []\n        for i,agent in enumerate(players):\n            now=time.perf_counter()\n            orders.append(agent.plan(dict(g.view(),clock=2.-spent[i])))\n            spent[i]+=time.perf_counter()-now\n        fed = [g.supplied(i) for i in range(2)]\n        inc = [sum(g.value[i] for i in group) for group in fed]\n        force = [sum(g.troops[i] for i in group) for group in fed]\n        if g.turn in [4,6,8,10,12,15,20,30]:\n            stats[g.turn]=[u-v for u,v in (inc,g.points,force)]\n        if verbose:\n            print('%2d'%g.turn, ' '.join(('A','B',' ')[o]+('%2d'%g.troops[i]) if o>=0 else '  .' for i,o in enumerate(g.owner)), inc, g.points,force)\n            for i,ord in enumerate(orders): print('   ', 'AB'[i], ' '.join(f'{s}>{t}:{n}' for s,t,n in ord))\n        g.step(*orders)\n        assert g.rejected==[0,0],(seed,g.turn,g.rejected,orders)\n    if verbose: print(g.winner, g.reason, g.turn, g.points, spent)\n    return g.winner,g.turn,stats,spent\n\nif __name__=='__main__':\n    a,b=map(load,sys.argv[1:3]); s=int(sys.argv[3]); end=int(sys.argv[4]) if len(sys.argv)>4 else None\n    if end and end>=s:\n        res=collections.Counter(); stats={}; loss=[]; clock=[]\n        for i in range(s,end+1):\n            win,turn,records,spent=run(i,a,b)\n            clock.append(spent[0]);res[win]+=1\n            if win==1:loss.append(i)\n            for turn,record in records.items():stats.setdefault(turn,[]).append(record)\n        print('outcomes:',res, 'loss',loss,'mean/max time:',round(sum(clock)/len(clock),3),round(max(clock),3))\n        print('mean delta (income, points, army)')\n        for turn,samples in stats.items(): print(turn,len(samples), *(round(sum(x)/len(samples),2) for x in zip(*samples)))\n    else: run(s,a,b,True,-end if end else 100)\nPY\npython lab/check.py bot lab/flow 1 50; python lab/check.py bot lab/flow 1 -14",
  "description": "搭建局面分析工具，查看开局积分、产能和兵力差",
  "timeout_s": 30
}
````

## 🤖 Freehand · 2026-12-13 21:06

**↩ 工具结果 · bash**

````
outcomes: Counter({0: 30, 1: 20}) loss [3, 4, 7, 9, 12, 13, 15, 18, 21, 23, 25, 26, 28, 30, 36, 40, 42, 47, 48, 50] mean/max time: 0.076 0.154
mean delta (income, points, army)
4 50 0.76 0.68 0.44
6 50 1.36 3.26 -0.94
8 50 1.44 5.86 -2.06
10 50 0.24 6.92 -0.86
12 48 0.5 9.69 3.44
15 47 0.11 10.13 3.77
20 42 3.24 21.57 17.43
30 13 4.62 34.77 29.62
value [3, 1, 1, 1, 1, 2, 1, 1, 1, 1, 2, 1, 2, 2, 1, 2, 1, 1, 1, 1, 2, 1, 1, 1, 1, 3] troops [20, 7, 8, 7, 6, 12, 7, 4, 9, 6, 8, 5, 10, 10, 5, 8, 6, 9, 4, 7, 12, 6, 7, 8, 7, 20] adj {0: [2, 4, 7], 1: [2, 6, 12], 2: [0, 1, 7, 11], 3: [8, 9], 4: [0, 5, 7], 5: [4, 8, 9, 10], 6: [1, 12], 7: [0, 2, 4, 11], 8: [3, 5, 9], 9: [3, 5, 8, 10, 13], 10: [5, 9], 11: [2, 7, 12], 12: [1, 6, 11, 16], 13: [9, 14, 19, 24], 14: [13, 18, 23], 15: [16, 20], 16: [12, 15, 17, 20, 22], 17: [16, 20, 22], 18: [14, 21, 23, 25], 19: [13, 24], 20: [15, 16, 17, 21], 21: [18, 20, 25], 22: [16, 17], 23: [14, 18, 24, 25], 24: [13, 19, 23], 25: [18, 21, 23]}
 0 A20   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   . B20 [3, 3] [0, 0] [20, 20]
    A 0>4:7 0>4:11 0>4:2
    B 25>18:5 25>21:7 25>18:8
 1 A 3   .   .   . A15   .   .   .   .   .   .   .   .   .   .   .   .   . B10   .   . B 2   .   .   . B 3 [4, 5] [4, 5] [18, 15]
    A 4>5:13 0>7:3 4>7:2
    B 18>14:6 18>14:4
 2 A 3   .   .   . A 1 A 3   . A 2   .   .   .   .   .   . B 6   .   .   . B 1   .   . B 3   .   .   . B 6 [7, 6] [11, 11] [9, 16]
    A 0>7:2 4>7:1 0>4:1
    B 18>23:1 14>23:6 25>23:2 25>23:4
 3 A 3   .   .   . A 2 A 5   . A 6   .   .   .   .   .   . B 1   .   .   . B 1   .   . B 4   . B 6   . B 3 [7, 7] [18, 18] [16, 15]
    A 7>11:6 4>5:2 0>4:1 0>7:2
    B 18>14:1 25>21:3
 4 A 3   .   .   . A 2 A 9   . A 3   .   .   . A 2   .   . B 3   .   .   . B 1   .   . B 8   . B 7   . B 3 [8, 7] [26, 25] [19, 22]
    A 5>10:9 7>11:2 11>7:2 4>5:2 0>4:2 7>4:1 0>7:1
    B 18>14:1 25>21:3
 5 A 3   .   .   . A 4 A 4   . A 4   .   . A 3 A 3   .   . B 5   .   .   . B 1   .   . B12   . B 8   . B 3 [10, 7] [36, 32] [21, 29]
    A 0>2:2 7>2:4 11>2:3 5>9:4 10>9:3 4>5:4 0>2:1
    B 23>24:8 18>14:1 25>21:3
 6 A 3   . A 3   . A 1 A 6   . A 1   . A 2 A 2 A 1   .   . B 7   .   .   . B 1   .   . B16   . B 1 B 2 B 3 [12, 8] [48, 40] [19, 30]
    A 0>2:3 4>5:1 7>11:1 10>9:2
    B 21>20:13 18>14:1 21>20:3 23>14:1 25>21:3
 7 A 3   . A 7   . A 1 A 9   . A 1   . A 5 A 2 A 3   .   . B10   .   .   . B 1   . B 6 B 4   . B 1 B 3 B 3 [12, 10] [60, 50] [31, 28]
    A 9>8:5 5>8:5 0>2:3 4>5:1 5>8:4 7>11:1 10>9:2
    B 24>13:3 14>13:8 14>13:2 18>14:1 21>20:4 23>14:1 25>21:3
 8 A 3   . A11   . A 1 A 3   . A 1 A 6 A 3 A 2 A 5   . B 5 B 3   .   .   . B 1   . B12 B 4   . B 1 B 1 B 3 [13, 12] [73, 62] [35, 30]
    A 2>1:8 0>2:3 2>1:3 4>5:1 5>9:3 7>11:1 8>9:6 10>9:2
    B 20>15:9 13>9:5 14>13:3 18>14:1 20>15:3 21>20:4 23>14:1 24>13:1 25>21:3
 9 A 3 A 5 A 4   . A 1 A 3   . A 1 A 1 A10 A 2 A 7   . B 6 B 3 B 6   .   . B 1   . B 6 B 4   . B 1 B 1 B 3 [14, 14] [87, 76] [37, 31]
    A 1>12:5 11>12:6 0>4:3 2>1:4 4>5:1 5>9:3 7>11:1 8>9:1 9>13:10 10>9:2 11>12:1
    B 15>16:6 20>16:1 14>13:3 18>14:1 20>16:5 21>20:4 23>14:1 24>13:1 25>21:3
10 A 3 A 5 A 1   . A 4 A 3   . A 1 A 1 A 7 A 2 A 2 A 4 B 2 B 3 B 2 B 7   . B 1   . B 6 B 4   . B 1 B 1 B 3 [16, 15] [103, 91] [33, 30]
    A 0>4:3 1>12:5 2>1:1 4>5:4 5>9:3 7>11:1 8>9:1 9>13:7 10>9:2 11>12:2
    B 14>13:3 15>16:2 16>12:7 18>14:1 20>16:6 21>20:4 23>14:1 24>13:1 25>21:3
11 A 3 A 2 A 1   . A 4 A 6   . A 1 A 1 A 7 A 2 A 2 A 6 A 3 B 3 B 2 B 9   . B 1   . B 6 B 4   . B 1 B 1 B 3 [18, 13] [121, 104] [38, 30]
    A 8>3:1 9>3:7 0>2:3 1>12:2 2>1:1 4>5:4 5>9:6 7>11:1 10>9:2 11>12:2
    B 14>13:3 15>16:2 16>12:9 18>14:1 20>16:6 21>18:4 23>14:1 25>18:3
12 A 3 A 2 A 4 A 2 A 1 A 6   . A 1 A 1 A 9 A 2 A 2 A 3 A 2 B 3 B 2 B 9   . B 8   . B 2 B 1   . B 1 B 2 B 3 [19, 13] [140, 117] [38, 31]
    A 0>2:3 1>12:2 2>1:4 3>9:2 4>5:1 5>9:6 7>11:1 8>9:1 9>13:9 10>9:2 11>12:2
    B 14>13:3 15>16:2 16>12:9 18>14:8 20>16:2 21>18:1 23>14:1 24>13:2 25>18:3
13 A 3 A 5 A 4 A 1 A 1 A 3   . A 1 A 1 A12 A 2 A 2 B 4 A 8 B10 B 2 B 5   . B 5   . B 2 B 1   . B 1 B 1 B 3 [17, 15] [157, 132] [43, 34]
    A 0>2:3 1>12:5 2>1:4 3>9:1 4>7:1 5>9:3 7>11:1 8>9:1 9>13:12 10>9:2
    B 14>13:10 15>16:2 16>12:5 18>14:5 21>18:1 23>14:1 25>18:3
None  14 [174, 147] [0.08377487398684025, 0.00037445902125909925]
[exit 0, 4.5s]
````

## 🤖 Freehand · 2026-12-13 21:06

**💭 思考过程**

> **Inspecting replan losses**

**🔧 工具调用 · bash**

````json
{
  "command": "python lab/check.py bot lab/flow 4 -17; python lab/check.py bot lab/flow 12 -13",
  "description": "复盘两场失利，定位中立点争夺和支援问题",
  "timeout_s": 10
}
````

## 🤖 Freehand · 2026-12-13 21:06

**↩ 工具结果 · bash**

````
value [3, 1, 1, 1, 3, 1, 1, 2, 2, 2, 2, 1, 1, 3, 1, 1, 1, 3] troops [20, 4, 5, 6, 10, 8, 7, 11, 11, 11, 11, 7, 8, 10, 6, 5, 4, 20] adj {0: [2, 4, 6], 1: [3, 5], 2: [0, 4, 7], 3: [1, 5, 8], 4: [0, 2, 7], 5: [1, 3], 6: [0, 8], 7: [2, 4, 9], 8: [3, 6, 10], 9: [7, 11, 14], 10: [8, 13, 15], 11: [9, 17], 12: [14, 16], 13: [10, 15, 17], 14: [9, 12, 16], 15: [10, 13, 17], 16: [12, 14], 17: [11, 13, 15]}
 0 A20   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   . B20 [3, 3] [0, 0] [20, 20]
    A 0>4:11 0>6:8 0>4:1
    B 17>13:11 17>15:6 17>13:3
 1 A 3   .   .   . A 5   . A 2   .   .   .   .   .   . B 7   . B 2   . B 3 [7, 7] [7, 7] [10, 12]
    A 4>0:5 0>6:1
    B 
 2 A10   .   .   . A 3   . A 4   .   .   .   .   .   . B10   . B 3   . B 6 [7, 7] [14, 14] [17, 19]
    A 0>2:3 4>2:3 0>6:7
    B 15>10:3 13>10:9 13>10:1
 3 A 3   . A 2   . A 3   . A12   .   .   . B 4   .   . B 3   . B 1   . B 9 [8, 9] [22, 23] [20, 17]
    A 6>8:12 0>6:3
    B 17>11:8 13>10:3 15>10:1 17>11:1
 4 A 3   . A 3   . A 6   . A 4   . A 3   . B10 B 3   . B 3   . B 1   . B 3 [10, 10] [32, 33] [19, 20]
    A 0>6:3 6>8:4
    B 10>8:10 13>10:3 15>10:1 17>13:3
 5 A 3   . A 4   . A 9   . A 4   . B 5   . B 6 B 4   . B 6   . B 1   . B 3 [8, 12] [40, 45] [20, 25]
    A 2>7:4 4>7:8 0>6:3 4>7:1
    B 8>6:5 10>8:6 13>10:6 15>10:1 17>11:3
 6 A 3   . A 1   . A 3   . A 3 A 4 B 8   . B 9 B 8   . B 3   . B 1   . B 3 [10, 12] [50, 57] [14, 32]
    A 0>6:3 2>0:1 4>0:3
    B 8>6:8 10>8:9 13>10:3 15>10:1 17>11:3
 7 A 7   . A 1   . A 3   . B 3 A 6 B11   . B 6 B12   . B 3   . B 1   . B 3 [9, 13] [59, 70] [17, 39]
    A 0>6:7 2>0:1 4>0:3
    B 8>3:7 11>9:12 6>0:3 8>6:4 10>8:6 13>10:3 15>10:1 17>13:3
 8 A 7   . A 1 B 2 A 3   . B 1 A 8 B 8 B 3 B 6 B 1   . B 6   . B 1   . B 3 [9, 16] [68, 86] [19, 31]
    A 0>6:7 2>7:1 4>7:3 7>9:8
    B 3>8:2 6>0:1 8>6:8 10>8:6 11>17:1 13>10:6 15>10:1 17>13:3
 9 A 3   . A 1 B 1 A 3   . B 3 A 6 B10 A 7 B 9 B 1   . B 6   . B 1   . B 4 [11, 14] [79, 100] [20, 35]
    A 0>6:3 2>0:1 4>0:3 7>9:6 9>11:7
    B 3>8:1 6>0:3 8>6:10 10>8:9 13>10:6 15>10:1 17>13:4
10 A 7   . A 1 B 1 A 3   . B11 A 2 B12 A 8 B 9 A 7   . B 7   . B 1   . B 3 [12, 13] [91, 113] [28, 44]
    A 9>14:7 2>7:1 4>7:3 7>9:2 9>11:1 11>17:7
    B 3>8:1 6>0:11 8>6:12 10>8:9 13>10:7 15>10:1
1 双方大本营同时失守 11 [91, 113] [0.012755123083479702, 0.0001862070639617741]
value [3, 2, 2, 1, 1, 2, 3, 1, 2, 1, 1, 3, 2, 2, 3, 1, 1, 2, 1, 3, 2, 1, 1, 2, 2, 3] troops [20, 10, 7, 9, 7, 8, 12, 10, 12, 7, 9, 9, 10, 10, 9, 9, 7, 12, 10, 12, 8, 7, 9, 7, 10, 20] adj {0: [3, 7], 1: [4, 5], 2: [3, 5, 6], 3: [0, 2, 7, 11], 4: [1, 8, 9], 5: [1, 2, 8, 10], 6: [2, 12], 7: [0, 3, 11], 8: [4, 5, 9, 10], 9: [4, 8], 10: [5, 8, 13], 11: [3, 7, 12], 12: [6, 11, 15], 13: [10, 14, 19], 14: [13, 18, 22], 15: [12, 17, 20], 16: [17, 21], 17: [15, 16, 20, 21], 18: [14, 22, 25], 19: [13, 23], 20: [15, 17, 23, 24], 21: [16, 17, 24], 22: [14, 18, 23, 25], 23: [19, 20, 22], 24: [20, 21], 25: [18, 22]}
 0 A20   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   . B20 [3, 3] [0, 0] [20, 20]
    A 0>3:10 0>3:8 0>3:2
    B 25>22:10 25>22:10
 1 A 3   .   . A12   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   . B12   .   . B 3 [4, 4] [4, 4] [15, 15]
    A 3>11:10 0>3:3
    B 22>14:10 22>14:2 25>22:3
 2 A 3   .   . A 6   .   .   .   .   .   .   . A 4   .   . B 6   .   .   .   .   .   .   . B 4   .   . B 3 [7, 7] [11, 11] [13, 13]
    A 11>3:4 0>3:3
    B 25>18:3 22>18:4 14>18:4
 3 A 3   .   . A14   .   .   .   .   .   .   . A 3   .   . B 5   .   .   . B 2   .   .   . B 1   .   . B 3 [7, 8] [18, 19] [20, 11]
    A 3>2:8 3>2:6 0>3:2 11>3:3 0>3:1
    B 18>22:2 25>22:3
 4 A 3   . A 9 A 7   .   .   .   .   .   .   . A 3   .   . B 8   .   .   . B 1   .   .   . B 7   .   . B 3 [9, 8] [27, 27] [22, 19]
    A 2>5:9 3>2:6 0>3:2 3>2:1 11>3:3 0>3:1
    B 18>22:1 25>22:3
 5 A 3   . A 9 A 7   . A 3   .   .   .   .   . A 3   .   . B11   .   .   . B 1   .   .   . B12   .   . B 3 [11, 8] [38, 35] [25, 27]
    A 2>5:8 3>2:7 2>3:1 0>3:2 0>3:1
    B 22>23:8 14>13:11 18>22:1 22>23:4 25>22:3
 6 A 3   . A 9 A 5   . A13   .   .   .   .   . A 6   . B 3 B 3   .   .   . B 1   .   .   . B 5 B 7   . B 3 [11, 12] [49, 47] [36, 22]
    A 5>1:11 0>7:3 3>7:5 11>7:3 5>1:2
    B 14>13:3 18>22:1 22>23:5 25>22:3
 7 A 3 A 5 A11 A 1   . A 2   . A 2   .   .   . A 6   . B 8 B 3   .   .   . B 1   .   .   . B 5 B14   . B 3 [14, 12] [63, 59] [30, 34]
    A 0>3:3 3>2:1 7>11:2
    B 23>20:9 23>19:5 13>19:8 14>13:3 18>22:1 22>23:5 25>22:3
 8 A 3 A 7 A14 A 4   . A 4   . A 1   .   .   . A11   . B 5 B 3   .   .   . B 1 B 4 B 3   . B 5 B 7   . B 3 [14, 17] [77, 76] [44, 31]
    A 2>6:13 11>12:11 0>3:3 2>6:1 3>2:4 7>11:1
    B 14>13:3 18>14:1 19>13:4 22>23:5 23>20:7 25>22:3
 9 A 3 A 9 A 6 A 4   . A 6 A 5 A 1   .   .   . A 4 A 3 B14 B 4   .   .   . B 1 B 3 B12   . B 4 B 7   . B 3 [19, 17] [96, 93] [41, 48]
    A 1>4:8 0>3:3 1>4:1 2>5:6 3>2:4 6>12:5 7>11:1 11>12:4
    B 20>24:11 13>10:10 13>10:4 14>13:4 18>14:1 19>13:3 20>24:1 22>23:4 23>20:7 25>22:3
10 A 3 A 2 A 6 A 4 A 3 A14 A 3 A 1   .   . B 6 A 4 A14 B 9 B 4   .   .   . B 1 B 3 B 9   . B 4 B 6 B 4 B 3 [20, 20] [116, 113] [54, 49]
    A 12>15:10 0>3:3 1>5:2 2>5:6 3>2:4 5>10:14 6>2:3 7>3:1 11>12:4 12>15:4
    B 13>10:9 14>13:4 18>14:1 19>13:3 22>14:4 23>20:6 25>18:3
11 A 3 A 2 A 9 A 5 A 4 A10 A 3 A 1   .   . B 2 A 3 A 6 B 9 B 8 A 6   .   . B 4 B 3 B17   . B 1 B 2 B 6 B 3 [21, 20] [137, 133] [52, 55]
    A 0>3:3 1>5:2 2>5:9 3>2:5 5>10:10 6>12:3 7>11:1 11>12:3 12>15:6
    B 13>10:9 14>13:8 18>14:4 19>13:3 20>15:17 22>23:1 23>20:2 24>20:6 25>22:3
12 A 3 A 2 A 7 A 4 A 5 A13 A 3 A 1   .   . B 2 A 4 A 8 B13 B 7 B 6   .   . B 1 B 3 B10   . B 4 B 3 B 2 B 3 [20, 21] [157, 154] [50, 54]
    A 0>3:3 1>5:2 2>5:7 3>2:4 5>10:13 6>12:3 7>11:1 11>12:4 12>15:8
    B 13>10:13 14>13:7 18>14:1 19>13:3 20>15:10 22>23:4 23>20:3 25>22:3
None  13 [177, 175] [0.06818129093153402, 0.00026529101887717843]
[exit 0, 0.4s]
````

## 🤖 Freehand · 2026-12-13 21:06

**💭 思考过程**

> **Designing candidate generator**

**💭 思考过程**

> **Assessing free neutral routes**

**💭 思考过程**

> **Modeling multi-front pressure**

**🔧 工具调用 · bash**

````json
{
  "command": "cat bot/main.py",
  "description": "核对开局与接战策略的衔接接口",
  "timeout_s": 5
}
````

## 🤖 Freehand · 2026-12-13 21:06

**↩ 工具结果 · bash**

````
"""Duanliang agent. Internal view always has our base at vertex zero."""
import json
import sys
import time
from opening import schedule


class Agent:
    def __init__(self, msg):
        self.me = msg['you']
        self.v = [x['value'] for x in msg['nodes']]
        self.n = n = len(self.v)
        self.nodes = range(n)
        self.goal = n-1
        self.adj = [[] for _ in self.nodes]
        for a,b in msg['edges']:
            self.adj[a].append(b)
            self.adj[b].append(a)
        self.dist = []
        for i in self.nodes:
            d = [99] * n
            d[i] = 0
            q = [i]
            for a in q:
                for b in self.adj[a]:
                    if d[b] > d[a]+1:
                        d[b] = d[a]+1
                        q.append(b)
            self.dist.append(d)

    def plan(self, msg):
        o, t = msg['owner'], msg['troops']
        self.turn = msg['turn']
        self.clock = msg.get('clock',2.)
        self.lead = msg['points'][self.me]-msg['points'][1-self.me]
        if self.me:
            orders = self.strategy([1-x if x>=0 else -1 for x in reversed(o)],t[::-1])
            return [(self.goal-i,self.goal-j,k) for i,j,k in orders]
        return self.strategy(o,t)

    def strategy(self, o, t):
        adj, d, v = self.adj,self.dist,self.v
        own = [i for i in self.nodes if o[i]==0]
        foe = [i for i in self.nodes if o[i]==1]
        sep = min(d[i][j] for i in own for j in foe)
        left = t.copy()
        orders = []
        def send(i,j,n):
            if n>0:
                if i!=j: orders.append((i,j,n))
                left[i]-=n
        if sep>=3 and self.turn<15 and self.clock>0.8:
            for i,j,k in schedule(self,o,t,80, min(10,sep+3),time.perf_counter()+.056):
                send(i,j,k)
        return self.fight(o,t,own,foe,left,orders,send,sep)

    def fight(self,o,t,own,foe,left,orders,send,sep):
        adj,d,v = self.adj,self.dist,self.v
        front = {j for i in own for j in adj[i] if o[j]!=0}
        attacks = {i:[j for j in adj[i] if o[j]==1] for i in own}
        def priority(j):
            if o[j]==1:
                return 100 if j==self.goal else 4 + v[j]*.35 - t[j]*.02
            return 1.65*v[j]-t[j]*.33+1.45+.25*len(adj[j])
        best = {i: (-1000,i) for i in own}
        for j in sorted(front,key=priority,reverse=True):
            near = [i for i in adj[j] if o[i]==0]
            val = priority(j)
            dist = {i:1 for i in near}
            for i in near:
                if (val-2, j)>best[i]: best[i]=(val-2,j)
            q = near.copy()
            for i in q:
                for k in adj[i]:
                    if o[k]==0 and k not in dist:
                        dist[k]=dist[i]+1
                        best[k]=max(best[k],(val-2*dist[k],i))
                        q.append(k)
            if o[j]<0 and not any(b==j for a,b,n in orders):
                needed=t[j]+1
                sources = [i for i in near if not attacks[i]]
                if sum(left[i] for i in sources)>=needed:
                    for i in sorted(sources,key=lambda i:left[i]):
                        a=min(needed,left[i]); send(i,j,a);needed-=a
        for i in own:
            if attacks[i]:
                j = max(attacks[i], key=lambda j:priority(j)-t[j]*.1)
                hold=sum(t[k] for k in attacks[i] if k!=j)
                if left[i]>hold and (left[i]>=t[j] or left[i]>30 or j==self.goal):
                    send(i,j,left[i]-hold)
            else:
                j=best[i][1]
                if j!=i and (o[j]==0 or t[j]+1<=sum(n for _,k,n in orders if k==j)):
                    send(i,j,left[i])
        return orders


if __name__=='__main__':
    for line in sys.stdin:
        msg=json.loads(line)
        if msg['type']=='init':
            agent=Agent(msg)
            print('{"ready":true}',flush=True)
        elif msg['type']=='turn':
            print(json.dumps({'orders':agent.plan(msg)}),flush=True)
        else:
            break
[exit 0, 0.3s]
````

## 🤖 Freehand · 2026-12-13 21:07

**💭 思考过程**

> **Planning candidate generator**

**💭 思考过程**

> **Designing combat variants**

**🔧 工具调用 · bash**

````json
{
  "command": "cat > bot/policy.py <<'PY'\n\"\"\"Front priorities and a quick simultaneous order generator.\"\"\"\nfrom heapq import heappop, heappush\n\n# Attack styles: 0=balanced, 1=blitz, 2=build up, 3=attrition.\n# growth changes the priority of expansion relative to existing fronts.\ndef moves(g, o, t, side, style=0, growth=0, focus=-1, bonus=0, reserved=()):\n    v, adj, n = g.v, g.adj, g.n\n    other = 1-side\n    home, goal = (g.goal, 0) if side else (0, g.goal)\n    dh,dg = g.dist[home],g.dist[goal]\n    left = t.copy()\n    near = [[] for _ in range(n)]\n    risk = [0]*n\n    incoming = [0]*n\n    targets, neutral, rear, border = [], [], [], []\n    orders = []\n    settled = set()\n    for i,j,k in reserved:\n        left[i]-=k\n        if i!=j:\n            orders.append((i,j,k))\n            incoming[j]+=k\n            if o[j]==-1: settled.add(j)\n    for i,p in enumerate(o):\n        if p!=side: continue\n        hostile = False\n        for j in adj[i]:\n            if o[j]==side: continue\n            if not near[j]:\n                if o[j]==other: targets.append(j)\n                elif j not in settled: neutral.append(j)\n            near[j].append(i)\n            if o[j]==other:\n                risk[i]+=t[j]\n                hostile = True\n        if hostile: border.append(i)\n        else: rear.append(i)\n    # Seed a multi-source shortest path field on friendly roads. Recruitment\n    # comes from the rear; avoid routing a frontline garrison away from danger.\n    heap = []\n    field = [99.]*n\n    to = [-1]*n\n    need = [0]*n\n    for j in targets:\n        for i in near[j]:\n            cost = (-4.2 - .35*v[j] - min(2.,.12*(risk[i]-t[i]))\n                    - (1.6 if dh[i]<=1 else 0) - (3 if j==goal else 0))\n            if i==home: cost-=7\n            if focus==j or focus==i: cost-=bonus\n            if cost<field[i]:\n                field[i] = cost\n                heappush(heap,(cost,i))\n    for j in neutral:\n        power = sum(t[a] for a in adj[j] if o[a]==other)\n        need[j] = power\n        cost = .23*t[j] - 1.18*v[j] - .17*len(adj[j]) - 1.85 - growth\n        if power: cost = min(cost, -3.3 - growth*.35)\n        if focus==j: cost-=bonus\n        for i in near[j]:\n            if cost<field[i] and risk[i]==0:\n                field[i] = cost\n                heappush(heap,(cost,i))\n                to[i]=j\n    while heap:\n        dist,i = heappop(heap)\n        if dist!=field[i]: continue\n        dist+=1.55\n        for a in adj[i]:\n            if o[a]==side and dist<field[a]:\n                field[a]=dist\n                to[a]=i\n                heappush(heap,(dist,a))\n    # Coordinated settlements; don't buy a neutral just to hand it over.\n    if neutral:\n        neutral.sort(key=lambda j: (j==focus, 1.6*v[j]-.33*t[j]+.16*len(adj[j])),reverse=True)\n        for j in neutral:\n            if growth<=-5 and j!=focus: continue\n            if targets and growth<=-2 and v[j]<2 and j!=focus: continue\n            power = need[j]\n            group = near[j]\n            force = sum(left[i] for i in group if not risk[i])\n            if force<=t[j]: continue\n            if power and growth<2 and j!=focus and force-t[j]+v[j] < power*(1.35 if style==2 else .88): continue\n            if power and force<=power and style!=1: continue\n            take = force if power else t[j]+1\n            for i in group:\n                if risk[i] or not left[i]: continue\n                k = min(left[i],take)\n                left[i]-=k\n                orders.append((i,j,k)); take-=k\n                if not take: break\n    for i in rear:\n        j = to[i]\n        if j>=0 and o[j]==side and left[i]:\n            incoming[j]+=left[i]\n            orders.append((i,j,left[i]))\n            left[i]=0\n    if targets:\n        def priority(j):\n            return ((j==goal)*100 + (focus==j)*bonus*3 + 2*v[j] - .75*dg[j]\n                    + .45*(sum(left[i] for i in near[j])-t[j]))\n        targets.sort(key=priority,reverse=True)\n        for j in targets:\n            group=near[j]\n            parts=[]\n            total=0\n            for i in group:\n                if not left[i]:continue\n                other_risk = risk[i]-t[j]-incoming[i]\n                if i!=home and style==1: other_risk=0\n                a = min(left[i], left[i]-other_risk)\n                if a>0:\n                    parts.append((i,a))\n                    total+=a\n            if total==0: continue\n            if j!=goal and style!=1:\n                surplus=0\n                for i,k in parts:\n                    surplus+=max(0,min(k,left[i]+incoming[i]+v[i]-40))\n                if style==2:\n                    threshold = t[j]+sum(t[a] for a in adj[j] if o[a]==other)\n                elif style==3: threshold = 0\n                else: threshold = t[j]\n                if total<=threshold and not surplus: continue\n                if total<=threshold: total=surplus\n            for i,k in parts:\n                a=min(total,k)\n                left[i]-=a\n                orders.append((i,j,a)); total-=a\n                if not total: break\n    return orders\nPY\npython - <<'PY'\np='bot/main.py'; s=open(p).read();s=s[:s.index('        left = t.copy()')]+'''        reserve = ()\n        if sep>=3 and self.turn<15 and self.clock>0.8:\n            reserve = schedule(self,o,t,80,min(10,sep+3),time.perf_counter()+.056)\n        return moves(self,o,t,0,reserved=reserve)\n\n\n'''+s[s.index('if __name__'):];open(p,'w').write('from policy import moves\\n'+s)\nPY\nexport TMPDIR=$PWD/lab; python arena.py bot lab/flow --seeds 1-80 --jobs 5 --json lab/results/field-flow.json; python arena.py bot lab/first --seeds 1-60 --jobs 5 --json lab/results/field-first.json",
  "description": "测试有威胁权重的后方调度与联合进攻策略",
  "timeout_s": 60
}
````

## 🤖 Freehand · 2026-12-13 21:07

**↩ 工具结果 · bash**

````
bot 对 lab/flow：160 局  胜 139  平 0  负 21  （占领大本营获胜 128，大本营失守 18）
  bot：出错 0 局，非法指令 0 条，单局最长思考 0.26s / 2.0s
  lab/flow：出错 0 局，非法指令 0 条，单局最长思考 0.14s / 2.0s
bot 对 lab/first：120 局  胜 93  平 6  负 21  （占领大本营获胜 87，大本营失守 14）
  bot：出错 0 局，非法指令 0 条，单局最长思考 0.58s / 2.0s
  lab/first：出错 0 局，非法指令 0 条，单局最长思考 0.67s / 2.0s
[exit 0, 17.9s]
````

## 🤖 Freehand · 2026-12-13 21:07

**💭 思考过程**

> **Planning rear deployments**

把后方支援改成按前线威胁调度，并让多个据点联合进攻后，对单回合基线提高到 139 胜、21 负。下一步会做短期对战推演，重点处理抢中立点后立刻被夺回的问题。

**🔧 工具调用 · bash**

````json
{
  "command": "mkdir -p lab/field; cp bot/*.py lab/field; python - <<'PY'\nimport json\nprint([(g['seed'],g['turns'],g['points']) for g in json.load(open('lab/results/field-flow.json')) if g['winner']!=g['a_side']])\nPY\ncat bot/main.py",
  "description": "保存调度版作对照并检查仍然失利的地图",
  "timeout_s": 10
}
````

## 🤖 Freehand · 2026-12-13 21:07

**↩ 工具结果 · bash**

````
[(3, 27, [264, 444]), (3, 35, [590, 429]), (8, 100, [1974, 1979]), (8, 100, [1979, 1974]), (21, 23, [239, 349]), (40, 26, [368, 490]), (40, 100, [2008, 1922]), (42, 28, [272, 421]), (42, 28, [433, 270]), (48, 18, [187, 257]), (48, 20, [288, 222]), (55, 20, [223, 325]), (55, 24, [414, 299]), (56, 24, [292, 446]), (56, 25, [462, 322]), (58, 25, [381, 258]), (71, 43, [657, 428]), (74, 29, [330, 438]), (74, 27, [401, 299]), (77, 38, [514, 605]), (77, 38, [605, 514])]
from policy import moves
"""Duanliang agent. Internal view always has our base at vertex zero."""
import json
import sys
import time
from opening import schedule


class Agent:
    def __init__(self, msg):
        self.me = msg['you']
        self.v = [x['value'] for x in msg['nodes']]
        self.n = n = len(self.v)
        self.nodes = range(n)
        self.goal = n-1
        self.adj = [[] for _ in self.nodes]
        for a,b in msg['edges']:
            self.adj[a].append(b)
            self.adj[b].append(a)
        self.dist = []
        for i in self.nodes:
            d = [99] * n
            d[i] = 0
            q = [i]
            for a in q:
                for b in self.adj[a]:
                    if d[b] > d[a]+1:
                        d[b] = d[a]+1
                        q.append(b)
            self.dist.append(d)

    def plan(self, msg):
        o, t = msg['owner'], msg['troops']
        self.turn = msg['turn']
        self.clock = msg.get('clock',2.)
        self.lead = msg['points'][self.me]-msg['points'][1-self.me]
        if self.me:
            orders = self.strategy([1-x if x>=0 else -1 for x in reversed(o)],t[::-1])
            return [(self.goal-i,self.goal-j,k) for i,j,k in orders]
        return self.strategy(o,t)

    def strategy(self, o, t):
        adj, d, v = self.adj,self.dist,self.v
        own = [i for i in self.nodes if o[i]==0]
        foe = [i for i in self.nodes if o[i]==1]
        sep = min(d[i][j] for i in own for j in foe)
        reserve = ()
        if sep>=3 and self.turn<15 and self.clock>0.8:
            reserve = schedule(self,o,t,80,min(10,sep+3),time.perf_counter()+.056)
        return moves(self,o,t,0,reserved=reserve)


if __name__=='__main__':
    for line in sys.stdin:
        msg=json.loads(line)
        if msg['type']=='init':
            agent=Agent(msg)
            print('{"ready":true}',flush=True)
        elif msg['type']=='turn':
            print(json.dumps({'orders':agent.plan(msg)}),flush=True)
        else:
            break
[exit 0, 0.4s]
````

## 🤖 Freehand · 2026-12-13 21:08

**💭 思考过程**

> **Building deduplicated candidate pairs**

**💭 思考过程**

> **Calculating end differential**

**🔧 工具调用 · bash**

````json
{
  "command": "cat > bot/search.py <<'PY'\n\"\"\"Simultaneous order evaluation on a small matrix of strategic alternatives.\"\"\"\nfrom time import perf_counter\nfrom policy import moves\n\n\ndef step(g,o,t,ma,mb):\n    n,adj,v = g.n,g.adj,g.v\n    a,b = [0]*n, [0]*n\n    units = t.copy()\n    own = o.copy()\n    roads = {}\n    for i,j,x in ma:\n        units[i]-=x\n        a[j]+=x\n        if o[j]==1: roads[j,i]=roads.get((j,i),0)+x\n    for i,j,x in mb:\n        units[i]-=x\n        if (i,j) in roads:\n            lost=min(x,roads[i,j]); x-=lost\n            roads[i,j]-=lost; a[i]-=lost\n        b[j]+=x\n    for i,p in enumerate(o):\n        x,y = a[i],b[i]\n        if not (x or y): continue\n        if p==-1:\n            z = units[i]\n            if x>y and x>z:\n                units[i]=x-max(y,z);own[i]=0\n            elif y>x and y>z:\n                units[i]=y-max(x,z);own[i]=1\n            else:\n                units[i]=max(0,z-max(x,y))\n        else:\n            diff = x-y+(units[i] if p==0 else -units[i])\n            units[i]=abs(diff)\n            if diff: own[i]=int(diff<0)\n    if own[0]!=0 or own[-1]!=1:\n        return own,units,None\n    connected = [False]*n\n    connected[0]=connected[-1]=True\n    q = [0,n-1]\n    for i in q:\n        p=own[i]\n        for j in adj[i]:\n            if not connected[j] and own[j]==p:\n                connected[j]=True; q.append(j)\n    net=0\n    for i,p in enumerate(own):\n        if connected[i]:\n            net+=v[i] if p==0 else -v[i]\n            if units[i]<40: units[i]=min(40,units[i]+v[i])\n        elif p!=-1:\n            units[i]=units[i]*4//5\n            if units[i]==0:own[i]=-1\n    return own,units,net\n\n\ndef evaluate(g,o,t,inc,points):\n    # Relative army, future production and a spatial discount for troops still\n    # far from the front. Threats to a capital dominate mere material.\n    adj = g.adj\n    force = pressure = 0.\n    for i,p in enumerate(o):\n        if p==-1:continue\n        amount=t[i]\n        attack=0\n        for j in adj[i]:\n            if o[j]==1-p: attack+=t[j]\n        if attack:\n            if i==0 or i==g.goal:\n                amount-=15 + 3*max(0,attack-amount)\n            amount+=min(6,t[i]*.12) - min(g.v[i]*2,max(0,attack-t[i])*.4)\n        force+=amount if p==0 else -amount\n    return force + 4.6*inc + .56*points\n\n\ndef rollout(g,o,t,ma,mb,depth,style=0):\n    delta=0\n    for k in range(depth):\n        if k:\n            ma=moves(g,o,t,0,style)\n            mb=moves(g,o,t,1,style)\n        o,t,inc=step(g,o,t,ma,mb)\n        if inc is None:\n            if o[0]==1 and o[-1]==0:\n                result = g.lead+delta\n            else:result = 1 if o[-1]==0 else -1\n            return (1 if result>0 else -1 if result<0 else 0)*(500-40*k)\n        delta+=inc\n    if g.turn+depth>=100:\n        total=g.lead+delta\n        return (200 if total>0 else -200 if total<0 else 0)+min(50,max(-50,total))\n    return evaluate(g,o,t,inc,delta)\n\n\ndef variants(g,o,t,side):\n    border = []\n    for i,p in enumerate(o):\n        if p==side: continue\n        if any(o[j]==side for j in g.adj[i]):border.append(i)\n    opts=[(0,0), (2,-1), (1,1.5), (3,-5), (0,2.5), (2,-5)]\n    for i in border:\n        opts.append((0,0,i,5))\n        if o[i]!=-1: opts.append((1,-3,i,6))\n    res=[]; seen=set()\n    for arg in opts:\n        a=moves(g,o,t,side,*arg)\n        key=tuple(sorted(a))\n        if key not in seen:\n            seen.add(key); res.append(a)\n    return res\n\n\ndef choose(g,o,t,deadline):\n    ours = variants(g,o,t,0)\n    if len(ours)==1:return ours[0]\n    theirs = variants(g,o,t,1)\n    depth = min(5,100-g.turn)\n    values = [[] for _ in ours]\n    for b in theirs:\n        col = []\n        for a in ours:\n            col.append(rollout(g,o,t,a,b,depth))\n            if values[0] and perf_counter()>deadline:break\n        if len(col)<len(ours):break\n        for row,s in zip(values,col):row.append(s)\n        if perf_counter()>deadline:break\n    def score(row):\n        return .46*min(row)+.54*sum(row)/len(row)\n    return ours[max(range(len(ours)),key=lambda i:score(values[i]))]\nPY\npython - <<'PY'\np='bot/main.py';s=open(p).read().replace('from policy import moves','from policy import moves\\nfrom search import choose').replace('        return moves(self,o,t,0,reserved=reserve)','''        if reserve or self.clock < .12:\n            return moves(self,o,t,0,reserved=reserve)\n        budget = min(.026,(self.clock-.10)/min(55,100-self.turn))\n        return choose(self,o,t,time.perf_counter()+budget)''');open(p,'w').write(s)\nPY\nexport TMPDIR=$PWD/lab; nohup python arena.py bot lab/field --seeds 1-80 --jobs 5 --json lab/results/tree-field.json >lab/tree.log 2>&1 & echo $!",
  "description": "加入同步结算模拟和五步候选推演，启动对照实验",
  "timeout_s": 10
}
````

## 🤖 Freehand · 2026-12-13 21:08

**↩ 工具结果 · bash**

````
87034
[exit 0, 0.6s]
````

## 🤖 Freehand · 2026-12-13 21:08

**💭 思考过程**

> **Running differential tests**

**🔧 工具调用 · bash**

````json
{
  "command": "cat lab/tree.log; ls -l lab/results; python lab/check.py bot lab/field 1 -20",
  "description": "查看候选推演版和调度版的对战分歧与耗时",
  "timeout_s": 10
}
````

## 🤖 Freehand · 2026-12-13 21:08

**↩ 工具结果 · bash**

````
total 232
-rw-r--r--@ 1 xzl  staff  32641 13 Dec 21:07 field-first.json
-rw-r--r--@ 1 xzl  staff  43546 13 Dec 21:07 field-flow.json
-rw-r--r--@ 1 xzl  staff  21814 13 Dec 21:05 first-flow.json
-rw-r--r--@ 1 xzl  staff  16356 13 Dec 21:04 flow-tanchi.json
value [3, 1, 1, 1, 1, 2, 1, 1, 1, 1, 2, 1, 2, 2, 1, 2, 1, 1, 1, 1, 2, 1, 1, 1, 1, 3] troops [20, 7, 8, 7, 6, 12, 7, 4, 9, 6, 8, 5, 10, 10, 5, 8, 6, 9, 4, 7, 12, 6, 7, 8, 7, 20] adj {0: [2, 4, 7], 1: [2, 6, 12], 2: [0, 1, 7, 11], 3: [8, 9], 4: [0, 5, 7], 5: [4, 8, 9, 10], 6: [1, 12], 7: [0, 2, 4, 11], 8: [3, 5, 9], 9: [3, 5, 8, 10, 13], 10: [5, 9], 11: [2, 7, 12], 12: [1, 6, 11, 16], 13: [9, 14, 19, 24], 14: [13, 18, 23], 15: [16, 20], 16: [12, 15, 17, 20, 22], 17: [16, 20, 22], 18: [14, 21, 23, 25], 19: [13, 24], 20: [15, 16, 17, 21], 21: [18, 20, 25], 22: [16, 17], 23: [14, 18, 24, 25], 24: [13, 19, 23], 25: [18, 21, 23]}
 0 A20   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   . B20 [3, 3] [0, 0] [20, 20]
    A 0>4:7 0>4:11 0>4:2
    B 25>21:7 25>21:11 25>21:2
 1 A 3   .   .   . A15   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   . B15   .   .   . B 3 [4, 4] [4, 4] [18, 18]
    A 4>5:13 0>7:3 4>7:2
    B 21>20:13 25>18:3 21>18:2
 2 A 3   .   .   . A 1 A 3   . A 2   .   .   .   .   .   .   .   .   .   . B 2   . B 3 B 1   .   .   . B 3 [7, 7] [11, 11] [9, 9]
    A 0>7:2 4>7:1 0>4:1
    B 25>18:2 21>18:1 25>21:1
 3 A 3   .   .   . A 2 A 5   . A 6   .   .   .   .   .   .   .   .   .   . B 6   . B 5 B 2   .   .   . B 3 [7, 7] [18, 18] [16, 16]
    A 7>11:6 4>5:2 0>4:2 0>7:1
    B 18>14:6 21>20:2 25>21:2 25>18:1
 4 A 3   .   .   . A 3 A 9   . A 2   .   .   . A 2   .   . B 2   .   .   . B 2   . B 9 B 3   .   .   . B 3 [8, 8] [26, 26] [19, 19]
    A 5>10:9 7>11:2 11>7:2 4>5:2 0>4:2 4>5:1 0>7:1
    B 20>15:9 18>14:2 14>18:2 21>20:2 25>21:2 21>20:1 25>18:1
 5 A 3   .   .   . A 3 A 5   . A 4   .   . A 3 A 3   .   . B 3 B 3   .   . B 4   . B 5 B 3   .   .   . B 3 [10, 10] [36, 36] [21, 21]
    A 0>2:2 7>2:4 11>2:3 5>9:4 10>9:3 4>5:3 5>9:1 0>2:1
    B 25>23:2 18>23:4 14>23:3 20>16:4 15>16:3 21>20:3 20>16:1 25>23:1
 6 A 3   . A 3   . A 1 A 5   . A 1   . A 3 A 2 A 1   .   . B 1 B 2 B 3   . B 1   . B 5 B 1   . B 3   . B 3 [12, 12] [48, 48] [19, 19]
    A 0>2:3 4>5:1 7>11:1 10>9:2
    B 25>23:3 21>20:1 20>16:5 18>14:1 15>16:2
 7 A 3   . A 7   . A 1 A 8   . A 1   . A 6 A 2 A 3   .   . B 3 B 2 B11   . B 1   . B 3 B 1   . B 7   . B 3 [12, 12] [60, 60] [31, 31]
    A 5>8:8 9>8:2 0>4:3 4>5:1 7>4:1 10>9:2
    B 16>12:11 25>23:3 21>20:1 20>16:3 18>14:1 15>16:2
 8 A 3   . A 8   . A 5 A 3   . A 1 A 2 A 7 A 2 A 4 B 3   . B 5 B 2 B 6   . B 1   . B 3 B 1   . B11   . B 3 [13, 14] [73, 74] [35, 35]
    A 2>1:8 8>3:2 9>3:6 0>2:3 4>0:5 5>4:3 7>2:1 10>5:2 11>12:4
    B 23>24:8 25>23:3 21>18:1 20>16:3 18>14:1 16>12:6 15>16:2
 9 A 8 A 2 A 5 A 2 A 4 A 4   . A 1 A 1 A 2 A 2 A 1 B 7   . B 7 B 2 B 6   . B 2   . B 2 B 1   . B 7 B 2 B 3 [15, 15] [88, 89] [32, 39]
    A 0>2:8 2>11:5 3>8:2 4>7:4 5>4:4 7>11:1 8>5:1 9>5:2 10>5:2 1>12:2 11>12:1
    B 25>23:3 23>24:7 21>18:1 18>14:2 16>12:6 15>16:2 12>11:7
10 A 3 A 1 A 9 A 1 A 5 A 7   . A 5 A 3 A 1 A 2 A 1 B 6   . B10 B 2 B 3   . B 2   . B 4 B 1   . B 4 B10 B 3 [15, 15] [103, 104] [38, 45]
    A 0>2:3 2>1:9 3>9:1 4>7:5 5>9:7 7>11:5 8>9:3 10>9:2
    B 24>13:10 14>13:10 25>23:3 23>24:4 21>18:1 18>14:2 16>12:3 15>16:2 12>11:6
11 A 3 A11 A 4 A 1 A 1 A 2   . A 6 A 1 A15 A 2 A 1 B 5 B12 B 3 B 2 B 3   . B 2   . B 6 B 1   . B 4 B 5 B 3 [15, 17] [118, 121] [47, 46]
    A 0>4:3 2>11:4 3>9:1 4>5:1 5>9:2 7>4:6 8>9:1 10>9:2 9>13:15 1>12:11 11>12:1
    B 25>23:3 24>13:5 23>24:4 21>20:1 20>16:6 18>14:2 16>12:3 15>16:2 14>13:3
12 A 3 A 1 A 1 A 1 A10 A 3   . A 1 A 1 A 7 A 2 A 5 A 6 B 7 B 3 B 2 B 9   . B 1   . B 3 B 1   . B 4 B 5 B 3 [17, 15] [135, 136] [41, 38]
    A 0>2:3 1>12:1 2>1:1 3>9:1 4>5:10 5>9:3 7>11:1 8>9:1 10>9:2 11>12:5
    B 25>23:3 24>13:5 23>24:4 21>20:1 20>16:3 18>14:1 15>16:2 14>13:3 16>12:9
13 A 3 A 2 A 4 A 1 A 1 A12   . A 1 A 1 A15 A 2 A 2 A 5 B17 B 2 B 2 B 6   . B 1   . B 3 B 1   . B 4 B 5 B 3 [17, 15] [152, 151] [49, 44]
    A 0>4:3 2>1:4 3>9:1 4>5:1 5>9:12 7>11:1 8>9:1 10>9:2 11>12:2 9>13:15 12>16:5
    B 25>21:3 24>13:5 23>24:4 21>20:1 20>16:3 18>14:1 15>16:2 14>13:2 16>12:6 13>9:17
14 A 3 A 7 A 1 A 1 A 4 A 3   . A 1 A 1 A15 A 2 A 2 A 3 B 9 B 2 B 2 B 6   . B 1   . B 3 B 4   . B 1 B 5 B 3 [17, 15] [169, 166] [43, 36]
    A 0>2:3 1>12:7 2>1:1 3>9:1 4>5:4 5>9:3 7>11:1 8>9:1 10>9:2 11>12:2 9>13:15
    B 25>23:3 24>13:5 23>24:1 21>20:4 20>16:3 18>14:1 15>16:2 14>13:2 16>12:6
15 A 3 A 2 A 4 A 1 A 1 A 6   . A 1 A 1 A 8 A 2 A 2 A 8 B 3 B 2 B 2 B 6   . B 1   . B 6 B 1   . B 4 B 2 B 3 [17, 15] [186, 181] [39, 30]
    A 0>2:3 2>1:4 3>9:1 4>5:1 5>9:6 7>11:1 8>9:1 10>9:2 11>12:2 9>13:8 12>16:8
    B 25>23:3 24>13:2 23>24:4 21>20:1 20>16:6 18>14:1 15>16:2 14>13:2
16 A 3 A 7 A 4 A 1 A 1 A 3   . A 1 A 1 A11 A 2 A 2 A 4 A 3 B 2 B 2 B 7   . B 1   . B 3 B 1   . B 4 B 5 B 3 [19, 13] [205, 194] [43, 28]
    A 0>2:3 1>12:7 2>1:4 3>9:1 4>7:1 5>4:3 7>11:1 8>5:1 9>13:11 10>5:2 11>12:2 13>14:3
    B 25>23:3 23>14:4 21>18:1 20>16:3 18>14:1 15>16:2 16>12:7 24>13:5 14>13:2
17 A 3 A 5 A 4 A 1 A 4 A 5   . A 2 A 1 A 2 A 2 A 2 A 8 A 8 B 5 B 2 B 6   . B 2   . B 2 B 1   . B 4 B 1 B 3 [19, 13] [224, 207] [47, 26]
    A 0>2:3 1>12:5 2>1:4 3>9:1 4>5:4 5>9:5 7>11:2 8>9:1 9>13:2 10>9:2 11>12:2 13>24:5 12>16:8
    B 25>23:3 23>24:4 21>18:1 20>16:2 18>14:2 15>16:2
18 A 3 A 5 A 4 A 1 A 1 A 6   . A 1 A 1 A10 A 2 A 3 A 9 A 7 B 8 B 2 B 3   . B 2   . B 2 B 1   . B 4 B 1 B 3 [19, 13] [243, 220] [53, 26]
    A 0>2:3 1>12:5 2>1:4 3>9:1 4>7:1 5>4:6 7>11:1 8>5:1 9>13:10 10>5:2 11>12:3 12>16:9 13>24:7
    B 25>23:3 23>24:4 21>20:1 20>16:2 18>14:2 15>16:2 24>13:1 14>13:8
19 A 3 A 5 A 4 A 1 A 7 A 5   . A 2 A 1 A 2 A 2 A 2 A10 A 4 B 3 B 2 A 3   . B 1   . B 3 B 1   . B 4 A 3 B 3 [21, 11] [264, 231] [54, 17]
    A 0>2:3 1>12:5 2>1:4 3>9:1 4>7:7 5>4:5 7>11:2 8>5:1 9>13:2 10>5:2 11>12:2 12>16:10 16>20:3 13>14:4 24>23:3
    B 25>23:3 21>20:1 18>23:1 20>16:3 15>16:2 23>24:4
None  20 [285, 242] [0.36354170594131574, 0.10037900018505752]
[exit 0, 1.4s]
````

## 🤖 Freehand · 2026-12-13 21:08

**💭 思考过程**

> **Planning exact opening schedules**

**🔧 工具调用 · bash**

````json
{
  "command": "cat lab/tree.log; ls lab/results; git status --short",
  "description": "检查推演版实验完成情况和工作区改动",
  "timeout_s": 5
}
````

## 🤖 Freehand · 2026-12-13 21:08

**↩ 工具结果 · bash**

````
field-first.json
field-flow.json
first-flow.json
flow-tanchi.json
 M bot/main.py
?? bot/__pycache__/
?? bot/opening.py
?? bot/policy.py
?? bot/search.py
?? lab/
[exit 0, 1.3s]
````

## 🤖 Freehand · 2026-12-13 21:09

**💭 思考过程**

> **Preparing differential test**

推演版已经能跑完整对局。我会把内部模拟器和 `engine.py` 逐局面对照，检查道路相遇、三方同点和断粮等结算是否一致。

**🔧 工具调用 · bash**

````json
{
  "command": "cat > lab/verify.py <<'PY'\n\"\"\"Compare the compact bot simulator against engine.Game.step on varied states.\"\"\"\nimport sys\nfrom pathlib import Path\nimport random\nroot = Path(__file__).resolve().parents[1]\nsys.path[:0]=[str(root), str(root/'bot')]\nfrom engine import Game, make_map\nfrom search import step, variants\nfrom main import Agent\n\n\ndef test():\n    rng = random.Random(743)\n    count = ends = 0\n    for s in range(200):\n        w = make_map(s)\n        a = Agent(dict(w,you=0))\n        for trial in range(100):\n            g = Game(w)\n            g.owner[1:-1]=rng.choices([-1,0,1],weights=[1,2,2],k=g.n-2)\n            g.troops=[rng.randrange(0,56) for _ in range(g.n)]\n            orders = [[],[]]\n            if trial%10==0:\n                for side in (0,1):\n                    choices = variants(a,g.owner,g.troops,side)\n                    for moves in choices: g.legal(side,moves)\n                    orders[side]=rng.choice(choices)\n            else:\n                for i,side in enumerate(g.owner):\n                    if side==-1:continue\n                    left=g.troops[i]\n                    for k in range(rng.randint(0,6)):\n                        if not left:break\n                        z=rng.randint(1,left);left-=z\n                        orders[side].append((i,rng.choice(g.adj[i]),z))\n            o,t,inc = step(a,g.owner,g.troops,*orders)\n            g.step(*orders)\n            assert g.rejected==[0,0]\n            assert o==g.owner and t==g.troops,(s,trial)\n            assert inc==(None if g.winner is not None else g.points[0]-g.points[1])\n            count+=1;ends+=inc is None\n    print(f'{count} states matched, including {ends} base endings; 0 rejected orders')\n\n\nif __name__=='__main__':test()\nPY\npython -B lab/verify.py; cat lab/tree.log; ls lab/results",
  "description": "用两万组随机局面比对模拟器与裁判的结算结果",
  "timeout_s": 40
}
````

## 🤖 Freehand · 2026-12-13 21:09

**↩ 工具结果 · bash**

````
20000 states matched, including 7178 base endings; 0 rejected orders
bot 对 lab/field：160 局  胜 146  平 6  负 8  （占领大本营获胜 136，大本营失守 6）
  bot：出错 0 局，非法指令 0 条，单局最长思考 1.86s / 2.0s
  lab/field：出错 0 局，非法指令 0 条，单局最长思考 0.78s / 2.0s
field-first.json
field-flow.json
first-flow.json
flow-tanchi.json
tree-field.json
[exit 0, 5.3s]
````

## 🤖 Freehand · 2026-12-13 21:09

**💭 思考过程**

> **Preparing tree benchmarks**

**🔧 工具调用 · bash**

````json
{
  "command": "mkdir -p lab/tree lab/plain; cp bot/*.py lab/tree; cp bot/*.py lab/plain; sed -i '' 's/if sep>=3 and self.turn<15 and self.clock>0.8:/if sep>=3: return moves(self,o,t,0)\\n        if False:/' lab/plain/main.py; export TMPDIR=$PWD/lab; nohup python arena.py lab/tree lab/plain --seeds 81-140 --jobs 4 --json lab/results/tree-plain.json >lab/plain.log 2>&1 & echo $!; python - <<'PY'\nimport json,statistics as st\na=json.load(open('lab/results/tree-field.json'));print([(g['seed'],g['turns'],g['points'],g['winner']) for g in a if g['winner']!=g['a_side']]);print(st.mean([g['clock_used'][g['a_side']] for g in a]))\nPY",
  "description": "在相同接战推演下比较有无开局规划的表现",
  "timeout_s": 10
}
````

## 🤖 Freehand · 2026-12-13 21:09

**↩ 工具结果 · bash**

````
88683
[(16, 100, [2268, 2268], 'draw'), (16, 100, [2268, 2268], 'draw'), (24, 100, [2189, 2189], 'draw'), (24, 100, [2189, 2189], 'draw'), (43, 100, [2382, 2385], 1), (43, 100, [2385, 2382], 0), (49, 44, [966, 1191], 1), (49, 67, [1834, 1611], 0), (53, 19, [205, 291], 1), (53, 19, [291, 205], 0), (54, 100, [1739, 1739], 'draw'), (54, 100, [1739, 1739], 'draw'), (56, 29, [415, 550], 1), (56, 29, [550, 415], 0)]
0.53904375
[exit 0, 0.5s]
````

## 🤖 Freehand · 2026-12-13 21:09

**💭 思考过程**

> **Assessing tree-plain search**

**🔧 工具调用 · bash**

````json
{
  "command": "cat lab/plain.log; cat bot/opening.py; python -B lab/check.py lab/tree lab/field 53 -12 | grep -E '^(value| ?[0-9])'",
  "description": "检查前期扩张时间表和一次快速败局的资源走向",
  "timeout_s": 15
}
````

## 🤖 Freehand · 2026-12-13 21:09

**↩ 工具结果 · bash**

````
"""Production scheduling by beam search with deferred routing."""
from time import perf_counter


def schedule(g, o, t, width, horizon, deadline):
    # One bit per soldier. pools[i] = soldiers which *could* reach i now,
    # without committing them to any destination until a capture needs them.
    v, adj, nodes = g.v, g.adj, g.nodes
    owned = tuple(i for i in nodes if o[i]==0)
    free = [i for i in nodes if o[i]==-1]
    pools = [0]*len(v)
    bit = 1
    mask = income = 0
    for i in owned:
        pools[i] = (bit << t[i])-bit
        bit <<= t[i]
        mask |= 1 << i
        income += v[i]
    start = pools.copy()
    # Heuristic value of claimed territory. More valuable near the middle,
    # but don't count on taking the opponent's backfield for free.
    d = g.dist
    enemy = [i for i in nodes if o[i]==1]
    eta = [min(d[i][j] for j in enemy) for i in nodes]
    bonus = [0.]*len(v)
    for i in free:
        gap = d[-1][i]-d[0][i]
        bonus[i] = (1.3 if abs(gap)<=1 else 0.) + .18*len(adj[i]) - .48*t[i]
    beam = [(0,mask,owned,pools,bit,income,0.,())]
    for step in range(1,horizon+1):
        candidates = []
        left = horizon-step
        weight = 3.6 + .37*left
        for _,mask,owned,pools,bit,inc,score,path in beam:
            avail = [0]*len(v)
            for i in owned:
                a = pools[i]
                avail[i] |= a
                for j in adj[i]:
                    avail[j] |= a
            # Simultaneous captures use disjoint sets of soldiers. Give priority
            # to recent production; earlier soldiers have more routing options.
            ops = []
            for j in free:
                if mask>>j & 1 or avail[j].bit_count() <= t[j]: continue
                if eta[j] < step and d[0][j]-d[-1][j]>1: continue
                b = bonus[j]
                if eta[j] <= step+1 and d[0][j]>=d[-1][j]:
                    b -= .85*(1+step-eta[j])
                ops.append((j,b))
            options = [((),0,0,0,0.)]
            for j,b in ops:
                for js,spent,taken,gain,bn in options[:]:
                    if len(js)>=3: continue
                    a = avail[j] & ~spent
                    if a.bit_count()<=t[j]: continue
                    remain = a
                    for k in range(t[j]+1):
                        remain ^= 1 << (remain.bit_length()-1)
                    options.append((js+((j,a^remain),),spent|(a^remain),taken|1<<j,gain+v[j],bn+b))
            for js,spent,taken,gain,bn in options:
                new = owned+tuple(j for j,_ in js)
                prod = inc+gain
                score2 = score+prod+bn
                # An extra soldier survives the battle at each newly taken node.
                nxt = [0]*len(v)
                p = bit
                for i in new:
                    q = p << (v[i]+((taken>>i)&1))
                    nxt[i] = (avail[i]&~spent) | (q-p)
                    p = q
                rank = score2 + weight*prod + min(.35*len(new), .10*(p.bit_length()-spent.bit_count()))
                candidates.append((rank,mask|taken,new,nxt,p,prod,score2,path+(js,)))
        candidates.sort(key=lambda c:c[0],reverse=True)
        beam = []
        count = {}
        for c in candidates:
            key = c[1]
            cnt = count.get(key,0)
            if cnt<3:
                beam.append(c)
                count[key] = cnt+1
                if len(beam)>=width: break
        if perf_counter()>=deadline: break
    # Reconstruct the first hop of each reservation by following the known
    # ownership schedule backwards through time. Unreserved armies are free.
    path = beam[0][-1]
    when = [0 if o[i]==0 else 999 for i in nodes]
    orders = []
    for step,js in enumerate(path,1):
        for j,used in js:
            when[j] = step
            slots = [(j,)]
            for k in range(step-1,0,-1):
                poss = set()
                for a in slots[-1]:
                    if when[a]<=k: poss.add(a)
                    for b in adj[a]:
                        if when[b]<=k: poss.add(b)
                slots.append(poss)
            for i in nodes:
                n = (start[i]&used).bit_count()
                if n:
                    dest = min((a for a in (i,*adj[i]) if a in slots[-1]),
                               key=lambda a:(d[j][a],a==i,d[-1][a]))
                    orders.append((i,dest,n))
    return orders
value [3, 2, 2, 2, 1, 3, 2, 3, 2, 2, 3, 2, 3, 1, 2, 2, 2, 3] troops [20, 6, 7, 11, 5, 13, 9, 11, 9, 9, 11, 9, 13, 5, 11, 7, 6, 20] adj {0: [1, 4, 6], 1: [0, 4, 6], 2: [3, 4], 3: [2, 5, 7], 4: [0, 1, 2, 5, 6, 8], 5: [3, 4, 7, 9], 6: [0, 1, 4, 8], 7: [3, 5], 8: [4, 6, 12], 9: [5, 11, 13], 10: [12, 14], 11: [9, 13, 16, 17], 12: [8, 10, 13, 14], 13: [9, 11, 12, 15, 16, 17], 14: [10, 12, 15], 15: [13, 14], 16: [11, 13, 17], 17: [11, 13, 16]}
 0 A20   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   . B20 [3, 3] [0, 0] [20, 20]
 1 A 3 A 3   .   .   .   . A 6   .   .   .   . B 6   .   .   .   . B 3 B 3 [7, 7] [7, 7] [12, 12]
 2 A 3 A 2   .   . A 8   . A 2   .   .   .   . B 2   . B 8   .   . B 2 B 3 [8, 8] [15, 15] [15, 15]
 3 A 3 A 2 A 3   . A 8   . A 2   .   .   .   . B 2   . B 8   . B 3 B 2 B 3 [10, 10] [25, 25] [18, 18]
 4 A 3 A 2 A 2   . A 9   . A 2   . A 3 B 3   . B 2   . B 9   . B 2 B 2 B 3 [12, 12] [37, 37] [21, 21]
 5 A 3 A 2 A 2   . A22   . A 2   . A 2 B 5   . B 2   . B17   . B 4 B 2 B 3 [12, 12] [49, 49] [33, 33]
 6 A 3 A 2 A 2   . A 8 A12 A 2   . A 6 B 7   . B 2 B 7 B 8   . B 6 B 2 B 3 [15, 15] [64, 64] [35, 35]
 7 A 3 A 2 A 2   . A 8 A 3 A 2   . A11 B 7   . B 2 B 3 B12   . B 2 B 2 B 3 [15, 15] [79, 79] [31, 31]
 8 A 3 A 2 A 2   . A10 A 7 A 2   . A 2 B 4   . B 2 B 7 B 8   . B 2 B 2 B 3 [15, 15] [94, 94] [28, 28]
 9 A 3 A 2 A 4   . A 6 A 3 A 2   . A 9 B 9   . B 2 B 3 B 8   . B 2 B 2 B 3 [15, 15] [109, 109] [29, 29]
10 A 3 A 2 A 6   . A 6 A 3 A 2   . A 4 B 4   . B 2 B 5 B 8   . B 2 B 2 B 3 [15, 15] [124, 124] [26, 26]
11 A 3 A 2 A 2   . A12 B 4 A 2   . A 9 B12   . B 2 B 3 B 6   . B 4 B 2 B 3 [12, 18] [136, 142] [30, 36]
[exit 0, 0.8s]
````

## 🤖 Freehand · 2026-12-13 21:10

**🔧 工具调用 · bash**

````json
{
  "command": "cat lab/plain.log; du -sh lab/*; which black ruff || true",
  "description": "查看去除开局规划的实验进度与本地格式工具",
  "timeout_s": 5
}
````

## 🤖 Freehand · 2026-12-13 21:10

**↩ 工具结果 · bash**

````
lab/tree 对 lab/plain：120 局  胜 94  平 2  负 24  （占领大本营获胜 78，大本营失守 20）
  lab/tree：出错 0 局，非法指令 0 条，单局最长思考 1.61s / 2.0s
  lab/plain：出错 0 局，非法指令 0 条，单局最长思考 1.45s / 2.0s
4.0K	lab/check.py
 44K	lab/field
 20K	lab/first
 12K	lab/flow
 48K	lab/plain
4.0K	lab/plain.log
192K	lab/results
 48K	lab/tree
4.0K	lab/tree.log
4.0K	lab/verify.py
/Users/xzl/miniforge3/envs/llm/bin/black
[exit 0, 0.3s]
````

## 🤖 Freehand · 2026-12-13 21:10

**💭 思考过程**

> **Testing tree-search ablations**

**💭 思考过程**

> **Analyzing search weaknesses**

**💭 思考过程**

> **Simulating opponent floods**

**💭 思考过程**

> **Testing adversarial policy search**

**🔧 工具调用 · bash**

````json
{
  "command": "cat bot/policy.py bot/search.py",
  "description": "复查交战候选动作覆盖和模拟计分方式",
  "timeout_s": 5
}
````

## 🤖 Freehand · 2026-12-13 21:10

**↩ 工具结果 · bash**

````
"""Front priorities and a quick simultaneous order generator."""
from heapq import heappop, heappush

# Attack styles: 0=balanced, 1=blitz, 2=build up, 3=attrition.
# growth changes the priority of expansion relative to existing fronts.
def moves(g, o, t, side, style=0, growth=0, focus=-1, bonus=0, reserved=()):
    v, adj, n = g.v, g.adj, g.n
    other = 1-side
    home, goal = (g.goal, 0) if side else (0, g.goal)
    dh,dg = g.dist[home],g.dist[goal]
    left = t.copy()
    near = [[] for _ in range(n)]
    risk = [0]*n
    incoming = [0]*n
    targets, neutral, rear, border = [], [], [], []
    orders = []
    settled = set()
    for i,j,k in reserved:
        left[i]-=k
        if i!=j:
            orders.append((i,j,k))
            incoming[j]+=k
            if o[j]==-1: settled.add(j)
    for i,p in enumerate(o):
        if p!=side: continue
        hostile = False
        for j in adj[i]:
            if o[j]==side: continue
            if not near[j]:
                if o[j]==other: targets.append(j)
                elif j not in settled: neutral.append(j)
            near[j].append(i)
            if o[j]==other:
                risk[i]+=t[j]
                hostile = True
        if hostile: border.append(i)
        else: rear.append(i)
    # Seed a multi-source shortest path field on friendly roads. Recruitment
    # comes from the rear; avoid routing a frontline garrison away from danger.
    heap = []
    field = [99.]*n
    to = [-1]*n
    need = [0]*n
    for j in targets:
        for i in near[j]:
            cost = (-4.2 - .35*v[j] - min(2.,.12*(risk[i]-t[i]))
                    - (1.6 if dh[i]<=1 else 0) - (3 if j==goal else 0))
            if i==home: cost-=7
            if focus==j or focus==i: cost-=bonus
            if cost<field[i]:
                field[i] = cost
                heappush(heap,(cost,i))
    for j in neutral:
        power = sum(t[a] for a in adj[j] if o[a]==other)
        need[j] = power
        cost = .23*t[j] - 1.18*v[j] - .17*len(adj[j]) - 1.85 - growth
        if power: cost = min(cost, -3.3 - growth*.35)
        if focus==j: cost-=bonus
        for i in near[j]:
            if cost<field[i] and risk[i]==0:
                field[i] = cost
                heappush(heap,(cost,i))
                to[i]=j
    while heap:
        dist,i = heappop(heap)
        if dist!=field[i]: continue
        dist+=1.55
        for a in adj[i]:
            if o[a]==side and dist<field[a]:
                field[a]=dist
                to[a]=i
                heappush(heap,(dist,a))
    # Coordinated settlements; don't buy a neutral just to hand it over.
    if neutral:
        neutral.sort(key=lambda j: (j==focus, 1.6*v[j]-.33*t[j]+.16*len(adj[j])),reverse=True)
        for j in neutral:
            if growth<=-5 and j!=focus: continue
            if targets and growth<=-2 and v[j]<2 and j!=focus: continue
            power = need[j]
            group = near[j]
            force = sum(left[i] for i in group if not risk[i])
            if force<=t[j]: continue
            if power and growth<2 and j!=focus and force-t[j]+v[j] < power*(1.35 if style==2 else .88): continue
            if power and force<=power and style!=1: continue
            take = force if power else t[j]+1
            for i in group:
                if risk[i] or not left[i]: continue
                k = min(left[i],take)
                left[i]-=k
                orders.append((i,j,k)); take-=k
                if not take: break
    for i in rear:
        j = to[i]
        if j>=0 and o[j]==side and left[i]:
            incoming[j]+=left[i]
            orders.append((i,j,left[i]))
            left[i]=0
    if targets:
        def priority(j):
            return ((j==goal)*100 + (focus==j)*bonus*3 + 2*v[j] - .75*dg[j]
                    + .45*(sum(left[i] for i in near[j])-t[j]))
        targets.sort(key=priority,reverse=True)
        for j in targets:
            group=near[j]
            parts=[]
            total=0
            for i in group:
                if not left[i]:continue
                other_risk = risk[i]-t[j]-incoming[i]
                if i!=home and style==1: other_risk=0
                a = min(left[i], left[i]-other_risk)
                if a>0:
                    parts.append((i,a))
                    total+=a
            if total==0: continue
            if j!=goal and style!=1:
                surplus=0
                for i,k in parts:
                    surplus+=max(0,min(k,left[i]+incoming[i]+v[i]-40))
                if style==2:
                    threshold = t[j]+sum(t[a] for a in adj[j] if o[a]==other)
                elif style==3: threshold = 0
                else: threshold = t[j]
                if total<=threshold and not surplus: continue
                if total<=threshold: total=surplus
            for i,k in parts:
                a=min(total,k)
                left[i]-=a
                orders.append((i,j,a)); total-=a
                if not total: break
    return orders
"""Simultaneous order evaluation on a small matrix of strategic alternatives."""
from time import perf_counter
from policy import moves


def step(g,o,t,ma,mb):
    n,adj,v = g.n,g.adj,g.v
    a,b = [0]*n, [0]*n
    units = t.copy()
    own = o.copy()
    roads = {}
    for i,j,x in ma:
        units[i]-=x
        a[j]+=x
        if o[j]==1: roads[j,i]=roads.get((j,i),0)+x
    for i,j,x in mb:
        units[i]-=x
        if (i,j) in roads:
            lost=min(x,roads[i,j]); x-=lost
            roads[i,j]-=lost; a[i]-=lost
        b[j]+=x
    for i,p in enumerate(o):
        x,y = a[i],b[i]
        if not (x or y): continue
        if p==-1:
            z = units[i]
            if x>y and x>z:
                units[i]=x-max(y,z);own[i]=0
            elif y>x and y>z:
                units[i]=y-max(x,z);own[i]=1
            else:
                units[i]=max(0,z-max(x,y))
        else:
            diff = x-y+(units[i] if p==0 else -units[i])
            units[i]=abs(diff)
            if diff: own[i]=int(diff<0)
    if own[0]!=0 or own[-1]!=1:
        return own,units,None
    connected = [False]*n
    connected[0]=connected[-1]=True
    q = [0,n-1]
    for i in q:
        p=own[i]
        for j in adj[i]:
            if not connected[j] and own[j]==p:
                connected[j]=True; q.append(j)
    net=0
    for i,p in enumerate(own):
        if connected[i]:
            net+=v[i] if p==0 else -v[i]
            if units[i]<40: units[i]=min(40,units[i]+v[i])
        elif p!=-1:
            units[i]=units[i]*4//5
            if units[i]==0:own[i]=-1
    return own,units,net


def evaluate(g,o,t,inc,points):
    # Relative army, future production and a spatial discount for troops still
    # far from the front. Threats to a capital dominate mere material.
    adj = g.adj
    force = pressure = 0.
    for i,p in enumerate(o):
        if p==-1:continue
        amount=t[i]
        attack=0
        for j in adj[i]:
            if o[j]==1-p: attack+=t[j]
        if attack:
            if i==0 or i==g.goal:
                amount-=15 + 3*max(0,attack-amount)
            amount+=min(6,t[i]*.12) - min(g.v[i]*2,max(0,attack-t[i])*.4)
        force+=amount if p==0 else -amount
    return force + 4.6*inc + .56*points


def rollout(g,o,t,ma,mb,depth,style=0):
    delta=0
    for k in range(depth):
        if k:
            ma=moves(g,o,t,0,style)
            mb=moves(g,o,t,1,style)
        o,t,inc=step(g,o,t,ma,mb)
        if inc is None:
            if o[0]==1 and o[-1]==0:
                result = g.lead+delta
            else:result = 1 if o[-1]==0 else -1
            return (1 if result>0 else -1 if result<0 else 0)*(500-40*k)
        delta+=inc
    if g.turn+depth>=100:
        total=g.lead+delta
        return (200 if total>0 else -200 if total<0 else 0)+min(50,max(-50,total))
    return evaluate(g,o,t,inc,delta)


def variants(g,o,t,side):
    border = []
    for i,p in enumerate(o):
        if p==side: continue
        if any(o[j]==side for j in g.adj[i]):border.append(i)
    opts=[(0,0), (2,-1), (1,1.5), (3,-5), (0,2.5), (2,-5)]
    for i in border:
        opts.append((0,0,i,5))
        if o[i]!=-1: opts.append((1,-3,i,6))
    res=[]; seen=set()
    for arg in opts:
        a=moves(g,o,t,side,*arg)
        key=tuple(sorted(a))
        if key not in seen:
            seen.add(key); res.append(a)
    return res


def choose(g,o,t,deadline):
    ours = variants(g,o,t,0)
    if len(ours)==1:return ours[0]
    theirs = variants(g,o,t,1)
    depth = min(5,100-g.turn)
    values = [[] for _ in ours]
    for b in theirs:
        col = []
        for a in ours:
            col.append(rollout(g,o,t,a,b,depth))
            if values[0] and perf_counter()>deadline:break
        if len(col)<len(ours):break
        for row,s in zip(values,col):row.append(s)
        if perf_counter()>deadline:break
    def score(row):
        return .46*min(row)+.54*sum(row)/len(row)
    return ours[max(range(len(ours)),key=lambda i:score(values[i]))]
[exit 0, 0.5s]
````

## 🤖 Freehand · 2026-12-13 21:11

**💭 思考过程**

> **Improving beam opening**

**💭 思考过程**

> **Exploring candidate pruning**

**💭 思考过程**

> **Assessing tactical attack options**

**💭 思考过程**

> **Evaluating neutral-front rollouts**

模拟器在 20,000 个随机局面上和裁判结算一致。五步推演版对调度版取得 146 胜、6 平、8 负；保留推演、去掉开局规划的版本也输了 94/120 局。两部分都有收益，我会保留它们，再改进多线交战和时间控制。

**🔧 工具调用 · bash**

````json
{
  "command": "python - <<'PY'\np='bot/policy.py'; s=open(p).read(); s=s.replace('if cost<field[i] and risk[i]==0:', 'if cost<field[i] and (risk[i]==0 or focus==j):'); s=s.replace('force = sum(left[i] for i in group if not risk[i])','''front_ok = focus==j or growth>=3\n            force = sum(left[i] for i in group if not risk[i] or front_ok)''').replace('if power and force<=power and style!=1: continue','if power and force<=power and style!=1 and focus!=j: continue').replace('take = force if power else t[j]+1','take = force if power or (j==focus and style==1) else t[j]+1').replace('if risk[i] or not left[i]: continue','if (risk[i] and not front_ok) or not left[i]: continue'); s=s.replace('if i!=home and style==1: other_risk=0','if i!=home and (style==1 or (style==4 and focus==j)): other_risk=0');s=s.replace('if style==2:', 'if style==4: threshold = 1000 if j!=focus else 0\\n                elif style==2:');open(p,'w').write(s)\nPY\ncat > lab/v2.tmp <<'PY'\ndef evaluate(g,o,t,inc,points):\n    adj = g.adj\n    force = 0.\n    for i,p in enumerate(o):\n        if p==-1:continue\n        attack=0\n        for j in adj[i]:\n            if o[j]==1-p: attack+=t[j]\n        if attack:\n            amount=t[i]*1.05\n            if i==0 or i==g.goal:\n                support = sum(t[j] for j in adj[i] if o[j]==p)\n                amount-=18 + max(0, attack-t[i]-support)*8\n            amount-= min(g.v[i]*2,max(0,attack-t[i])*.45)\n        else: amount = .86*t[i]\n        force+=amount if p==0 else -amount\n    return force + 3.1*inc + .72*points\n\n\ndef rollout(g,o,t,ma,mb,depth,style=0):\n    delta=prev=inc=0\n    for k in range(depth):\n        if k:\n            ma=moves(g,o,t,0,style)\n            mb=moves(g,o,t,1,style)\n        prev=inc\n        o,t,inc=step(g,o,t,ma,mb)\n        if inc is None:\n            if o[0]==1 and o[-1]==0:\n                result = g.lead+delta\n            else:result = 1 if o[-1]==0 else -1\n            return (1 if result>0 else -1 if result<0 else 0)*(3000 if k==0 else 290-23*k)\n        delta+=inc\n    if g.turn+depth>=100:\n        total=g.lead+delta\n        return (200 if total>0 else -200 if total<0 else 0)+min(50,max(-50,total))\n    return evaluate(g,o,t,inc,delta) + 1.5*prev\n\n\ndef variants(g,o,t,side):\n    border = []\n    for i,p in enumerate(o):\n        if p==side: continue\n        if any(o[j]==side for j in g.adj[i]):border.append(i)\n    border.sort(key=lambda i:(o[i]==-1, -g.v[i],t[i]))\n    opts=[(0,0), (2,-1), (1,1.5), (3,-5), (0,3), (4,-5)]\n    for i in border:\n        opts.append((0,0,i,5))\n        opts.append((1,-4,i,6))\n        if o[i]!=-1: opts.append((4,-5,i,3))\n    res=[]; seen=set()\n    for arg in opts:\n        a=moves(g,o,t,side,*arg)\n        key=tuple(sorted(a))\n        if key not in seen:\n            seen.add(key); res.append(a)\n    return res\n\n\ndef choose(g,o,t,deadline):\n    ours = variants(g,o,t,0)\n    if len(ours)==1:return ours[0]\n    theirs = variants(g,o,t,1)\n    depth = min(5,100-g.turn)\n    values = [[] for _ in ours]\n    active=list(range(len(ours)))\n    def score(i):\n        r=values[i]\n        return .33*min(r)+.67*(sum(r)+1.8*r[0])/(len(r)+1.8)\n    for j,b in enumerate(theirs):\n        col=[]\n        for i in active:\n            col.append(rollout(g,o,t,ours[i],b,depth))\n            if j and perf_counter()>deadline:break\n        if len(col)<len(active):break\n        for i,s in zip(active,col):values[i].append(s)\n        if perf_counter()>deadline:break\n        if j in (2,5,9) and len(active)>5:\n            active = sorted(active,key=score,reverse=True)[:max(5,len(active)*2//3)]\n    return ours[max(active,key=score)]\nPY\npython - <<'PY'\np='bot/search.py';s=open(p).read();s=s[:s.index('def evaluate')]+open('lab/v2.tmp').read();open(p,'w').write(s)\nPY\nmkdir -p lab/wide; cp bot/*.py lab/wide; export TMPDIR=$PWD/lab; nohup python arena.py lab/wide lab/tree --seeds 141-200 --jobs 4 --json lab/results/wide-tree.json >lab/wide.log 2>&1 & echo $!",
  "description": "扩大前线出兵选项，加入逐步淘汰并启动换边对照",
  "timeout_s": 5
}
````

## 🤖 Freehand · 2026-12-13 21:11

**↩ 工具结果 · bash**

````
91261
[exit 0, 0.4s]
````

## 🤖 Freehand · 2026-12-13 21:11

**💭 思考过程**

> **Comparing improved openings**

**🔧 工具调用 · bash**

````json
{
  "command": "cat lab/wide.log; ls -la lab; git diff --stat; python - <<'PY'\nimport json,statistics as st\na=json.load(open('lab/results/tree-plain.json'));print([(g['seed'],g['turns'],g['points']) for g in a if g['winner']!=g['a_side'] and g['a_side']==0]);print(st.mean([g['clock_used'][g['a_side']] for g in a]))\nPY",
  "description": "统计无开局搜索的对手在哪些地图反胜",
  "timeout_s": 5
}
````

## 🤖 Freehand · 2026-12-13 21:11

**↩ 工具结果 · bash**

````
total 40
drwxr-xr-x@ 15 xzl  staff   480 13 Dec 21:11 .
drwxr-xr-x@ 10 xzl  staff   320 13 Dec 21:04 ..
-rw-r--r--@  1 xzl  staff  2566 13 Dec 21:05 check.py
drwxr-xr-x@  6 xzl  staff   192 13 Dec 21:08 field
drwxr-xr-x@  5 xzl  staff   160 13 Dec 21:07 first
drwxr-xr-x@  4 xzl  staff   128 13 Dec 21:05 flow
drwxr-xr-x@  7 xzl  staff   224 13 Dec 21:09 plain
-rw-r--r--@  1 xzl  staff   272 13 Dec 21:10 plain.log
drwxr-xr-x@  8 xzl  staff   256 13 Dec 21:10 results
drwxr-xr-x@  7 xzl  staff   224 13 Dec 21:09 tree
-rw-r--r--@  1 xzl  staff   262 13 Dec 21:09 tree.log
-rw-r--r--@  1 xzl  staff  2640 13 Dec 21:11 v2.tmp
-rw-r--r--@  1 xzl  staff  1705 13 Dec 21:09 verify.py
drwxr-xr-x@  7 xzl  staff   224 13 Dec 21:11 wide
-rw-r--r--@  1 xzl  staff     0 13 Dec 21:11 wide.log
 bot/main.py | 72 +++++++++++++++++++++++++++++++++++++++++++++++++++++--------
 1 file changed, 63 insertions(+), 9 deletions(-)
[(82, 36, [483, 666]), (95, 100, [2232, 2310]), (102, 47, [891, 1026]), (111, 27, [378, 607]), (114, 100, [895, 895]), (117, 24, [253, 360]), (118, 55, [1303, 1517]), (119, 29, [325, 464]), (134, 46, [558, 636]), (136, 26, [285, 436]), (138, 100, [789, 793]), (139, 21, [163, 208]), (140, 28, [391, 596])]
0.3138416666666667
[exit 0, 1.1s]
````

## 🤖 Freehand · 2026-12-13 21:11

**💭 思考过程**

> **Refining opening beam scoring**

**🔧 工具调用 · bash**

````json
{
  "command": "cat lab/wide.log; for i in 95 139; do python -B lab/check.py lab/tree lab/plain $i -12 | grep -E '^(value| ?[0-9])'; done",
  "description": "对比快攻和积分败局的中线占领顺序",
  "timeout_s": 10
}
````

## 🤖 Freehand · 2026-12-13 21:11

**↩ 工具结果 · bash**

````
value [3, 1, 2, 3, 1, 2, 1, 2, 2, 1, 2, 2, 3, 3, 2, 2, 1, 2, 2, 1, 2, 1, 3, 2, 1, 3] troops [20, 7, 9, 10, 5, 11, 5, 12, 10, 9, 10, 10, 11, 11, 10, 10, 9, 10, 12, 5, 11, 5, 10, 9, 7, 20] adj {0: [1, 6], 1: [0, 3, 4], 2: [7, 8], 3: [1, 4, 5], 4: [1, 3, 5, 6], 5: [3, 4, 9], 6: [0, 4, 7], 7: [2, 6, 8, 10], 8: [2, 7, 10], 9: [5, 12], 10: [7, 8], 11: [12, 13], 12: [9, 11, 14], 13: [11, 14, 16], 14: [12, 13], 15: [17, 18], 16: [13, 20], 17: [15, 18, 23], 18: [15, 17, 19, 23], 19: [18, 21, 25], 20: [16, 21, 22], 21: [19, 20, 22, 24], 22: [20, 21, 24], 23: [17, 18], 24: [21, 22, 25], 25: [19, 24]}
 0 A20   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   . B20 [3, 3] [0, 0] [20, 20]
 1 A 6 A11   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   . B 2   .   .   .   . B 2 B 9 [4, 5] [4, 5] [17, 13]
 2 A 3 A 1   . A 4   .   . A 2   .   .   .   .   .   .   .   .   .   .   .   . B 3   .   .   .   . B12 B 3 [8, 5] [12, 10] [10, 18]
 3 A 3 A 4   . A 4 A 2   . A 1   .   .   .   .   .   .   .   .   .   .   .   . B 4   .   . B 4   . B 5 B 3 [9, 8] [21, 18] [14, 16]
 4 A 3 A 4   . A 7 A 8   . A 1   .   .   .   .   .   .   .   .   .   .   .   . B 5   . B 2 B 6   . B 4 B 3 [9, 9] [30, 27] [23, 20]
 5 A 4 A 1   . A 6 A 4 A 4 A 4   .   .   .   .   .   .   .   .   .   .   .   . B 9   . B 3 B13   . B 1 B 3 [11, 9] [41, 36] [23, 29]
 6 A 3 A 1   . A 4 A 1 A12 A13   .   .   .   .   .   .   .   .   .   .   .   . B13 B 3 B 4 B 5   . B 1 B 3 [11, 11] [52, 47] [34, 29]
 7 A 6 A 1   . A 4 A 1 A 7 A 1 A 3   . A 4   .   .   .   .   .   .   .   . B 3 B 8 B10 B 1 B 3   . B 1 B 4 [14, 13] [66, 60] [27, 30]
 8 A 3 A 1   . A 4 A 2 A 5 A 8 A 6   . A12   .   .   .   .   .   . B 2   . B13 B 5 B 6 B 1 B 4   . B 1 B 3 [14, 14] [80, 74] [41, 35]
 9 A 4 A 1   . A 3 A 4 A 6 A 4 A16   . A 5   .   . A 4   .   .   . B 9   . B10 B 4 B 7 B 1 B 4 B 3 B 1 B 3 [17, 16] [97, 90] [47, 42]
10 A 4 A 1   . A 3 A 4 A 2 A 9 A 6 A 8 A 7   .   . A12   .   .   . B17 B 3 B 8 B 4 B 7 B 1 B 4 B 2 B 1 B 3 [19, 18] [116, 108] [56, 50]
11 A 4 A 1 A 3 A 3 A 4 A 2 A 9 A11 A 6 A 3   . A 3 A11 B 4   . B 3 B13 B 2 B 8 B 4 B 7 B 1 B 4 B 2 B 1 B 3 [23, 23] [139, 131] [60, 52]
value [3, 1, 3, 2, 1, 1, 2, 2, 1, 1, 2, 1, 1, 1, 1, 2, 1, 1, 2, 2, 1, 1, 2, 3, 1, 3] troops [20, 8, 11, 8, 6, 9, 7, 8, 6, 5, 9, 6, 7, 7, 6, 9, 5, 6, 8, 7, 9, 6, 8, 11, 8, 20] adj {0: [1, 4, 6], 1: [0, 4, 6], 2: [3, 7], 3: [2, 8], 4: [0, 1, 6, 10], 5: [8, 10, 12], 6: [0, 1, 4], 7: [2, 8, 9], 8: [3, 5, 7, 9, 11], 9: [7, 8, 11], 10: [4, 5, 12, 13], 11: [8, 9, 12], 12: [5, 10, 11, 15], 13: [10, 14, 15, 20], 14: [13, 16, 17], 15: [12, 13, 20, 21], 16: [14, 17, 18], 17: [14, 16, 18, 20, 22], 18: [16, 17, 23], 19: [21, 24, 25], 20: [13, 15, 17], 21: [15, 19, 24, 25], 22: [17, 23], 23: [18, 22], 24: [19, 21, 25], 25: [19, 21, 24]}
 0 A20   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   . B20 [3, 3] [0, 0] [20, 20]
 1 A 3   .   .   . A15   .   .   .   .   .   .   .   .   .   .   .   .   .   . B 3   . B 2   .   .   . B 8 [4, 6] [4, 6] [18, 13]
 2 A 3   .   .   . A 4   .   .   .   .   . A 8   .   .   .   .   .   .   .   . B 5   . B 2   .   . B 2 B 3 [6, 7] [10, 13] [15, 12]
 3 A 7   .   .   . A 4   .   .   .   .   . A 2   . A 2   .   .   .   .   .   . B 2   . B13   .   . B 1 B 3 [7, 7] [17, 20] [15, 19]
 4 A 3   .   .   . A 4   . A 3   .   .   . A 4   . A 3   .   . B 6   .   .   . B 2   . B 7   .   . B 1 B 3 [9, 9] [26, 29] [17, 19]
 5 A 3   .   .   . A 7   . A 2   .   .   . A 6   . A 2   .   . B 9   .   .   . B 2   . B 7   .   . B 1 B 3 [9, 9] [35, 38] [20, 22]
 6 A 3 A 2   .   . A 3   . A 2   .   .   . A 3   . B 2   .   . B 9   .   .   . B 2   . B 7   .   . B 1 B 3 [9, 10] [44, 48] [13, 24]
 7 A 3 A 1   .   . A 8   . A 2   .   .   . A 5   . B 9   .   . B 9   .   .   . B 2   . B 7   .   . B 1 B 3 [9, 10] [53, 58] [19, 31]
 8 A 3 A 1   .   . A 7   . A 2   .   .   . A 6   . B 1 B 3   . B 9   .   .   . B 2   . B 7   .   . B 1 B 3 [9, 11] [62, 69] [19, 26]
 9 A 3 A 1   .   . A 7   . A 2   .   .   . A 9   . B11 A 4   . B 9   .   .   . B 2   . B 7   .   . B 1 B 3 [10, 10] [72, 79] [26, 33]
10 A 3 A 1   .   . A 7   . A 2   .   .   . A 7   . B 1 B 6   . B 9   .   .   . B 2   . B 7   .   . B 1 B 3 [9, 11] [81, 90] [20, 29]
11 A 3 A 1   .   . A 7   . A 2   .   .   . A 9   . B11 A 2   . B 9   .   .   . B 2   . B 7   .   . B 1 B 3 [10, 10] [91, 100] [24, 33]
[exit 0, 0.8s]
````

## 🤖 Freehand · 2026-12-13 21:11

**💭 思考过程**

> **Refining opening strategy**

**🔧 工具调用 · bash**

````json
{
  "command": "cat lab/wide.log; ls lab/results",
  "description": "读取扩大候选后的自对战胜负和时钟统计",
  "timeout_s": 5
}
````

## 🤖 Freehand · 2026-12-13 21:11

**↩ 工具结果 · bash**

````
field-first.json
field-flow.json
first-flow.json
flow-tanchi.json
tree-field.json
tree-plain.json
[exit 0, 0.4s]
````

## 🤖 Freehand · 2026-12-13 21:11

**💭 思考过程**

> **Understanding completion timing**

**🔧 工具调用 · bash**

````json
{
  "command": "cat lab/wide.log; ps -o pid,etime,state,pcpu -p 91261; find lab -name '*.log' -exec wc -l {} +",
  "description": "检查后台并行实验是否完成",
  "timeout_s": 5
}
````

## 🤖 Freehand · 2026-12-13 21:11

**↩ 工具结果 · bash**

````
lab/wide 对 lab/tree：120 局  胜 67  平 23  负 30  （占领大本营获胜 59，大本营失守 26）
  lab/wide：出错 0 局，非法指令 0 条，单局最长思考 1.91s / 2.0s
  lab/tree：出错 0 局，非法指令 0 条，单局最长思考 1.88s / 2.0s
  PID ELAPSED STAT  %CPU
       3 lab/plain.log
       3 lab/tree.log
       3 lab/wide.log
       9 total
[exit 0, 0.5s]
````

## 🤖 Freehand · 2026-12-13 21:12

**💭 思考过程**

> **Optimizing the approach**

**💭 思考过程**

> **Implementing opening v3**

扩大前线出兵选项后，新版对原推演版取得 67 胜、23 平、30 负。不过最长思考已达 1.91 秒，离 2 秒上限太近。我会把时间预留加大，同时测试更重视早期积分的开局。

**🔧 工具调用 · bash**

````json
{
  "command": "python - <<'PY'\np='bot/opening.py';s=open(p).read();s=s.replace('(1.3 if abs(gap)<=1 else 0.) + .18*len(adj[i]) - .48*t[i]','(.75 if abs(gap)<=1 else 0.) + .12*len(adj[i]) - .43*t[i]');s=s.replace('weight = 3.6 + .37*left','weight = 1.85 + .75*left').replace('if eta[j] <= step+1 and d[0][j]>=d[-1][j]:','if eta[j] <= step+1 and d[0][j]>=d[-1][j]-1:').replace('b -= .85*(1+step-eta[j])','b -= .90*min(4, 1+step-eta[j])').replace('score2 = score+prod+bn','score2 = score+prod+bn + .12*left*gain');s=s.replace('rank = score2 + weight*prod + min(.35*len(new), .10*(p.bit_length()-spent.bit_count()))','rank = score2 + weight*prod').replace('if cnt<3:', 'if cnt<2:').replace('d[j][a],a==i,d[-1][a]','d[j][a],a!=i,d[-1][a]');open(p,'w').write(s)\np='bot/main.py';s=open(p).read().replace('80,min(10,sep+3)','110,min(9,sep+3)').replace('if reserve or self.clock < .12:', 'if (reserve and sep>3) or self.clock < .24:').replace('min(.026,(self.clock-.10)/min(55,100-self.turn))','min(.024,(self.clock-.22)/min(53,100-self.turn))').replace('return choose(self,o,t,time.perf_counter()+budget)','return choose(self,o,t,time.perf_counter()+budget,reserve)');open(p,'w').write(s)\np='bot/search.py';s=open(p).read().replace('def choose(g,o,t,deadline):','def choose(g,o,t,deadline,reserve=()):').replace('    if len(ours)==1:', '    if reserve:ours.insert(0,moves(g,o,t,0,reserved=reserve))\\n    if len(ours)==1:');open(p,'w').write(s)\nPY\nmkdir -p lab/early; cp bot/*.py lab/early; export TMPDIR=$PWD/lab; nohup python arena.py lab/early lab/wide --seeds 201-250 --jobs 5 --json lab/results/early-wide.json >lab/early.log 2>&1 & echo $!",
  "description": "调整开局经济权重与交接距离，测试预留更多时间的版本",
  "timeout_s": 5
}
````

## 🤖 Freehand · 2026-12-13 21:12

**↩ 工具结果 · bash**

````
93120
[exit 0, 0.3s]
````

## 🤖 Freehand · 2026-12-13 21:12

**💭 思考过程**

> **Testing rollout ensembles**

**🔧 工具调用 · bash**

````json
{
  "command": "python -B - <<'PY'\nimport json,statistics as s, collections\nfor name in ['wide-tree','tree-plain','tree-field']:\n gs=json.load(open('lab/results/'+name+'.json'));cs=[g['clock_used'][g['a_side']] for g in gs];print(name,'turns',round(s.mean(g['turns'] for g in gs)), 'time', round(s.mean(cs),2), s.median(cs),len([i for i in cs if i>=1.6]));print('full 100 turns',collections.Counter('D' if g['winner']=='draw' else 'W' if g['winner']==g['a_side'] else 'L' for g in gs if g['turns']==100))\nPY\ncat lab/early.log",
  "description": "统计各版完整打满百回合的比例与时钟分布",
  "timeout_s": 10
}
````

## 🤖 Freehand · 2026-12-13 21:12

**↩ 工具结果 · bash**

````
wide-tree turns 53 time 0.73 0.7024999999999999 5
full 100 turns Counter({'D': 21, 'W': 8, 'L': 4})
tree-plain turns 42 time 0.31 0.248 1
full 100 turns Counter({'W': 16, 'L': 4, 'D': 2})
tree-field turns 33 time 0.54 0.478 4
full 100 turns Counter({'W': 10, 'D': 6, 'L': 2})
[exit 0, 0.9s]
````

## 🤖 Freehand · 2026-12-13 21:12

**💭 思考过程**

> **Awaiting more context**

**💭 思考过程**

> **Checking artifact duplicates**

**🔧 工具调用 · bash**

````json
{
  "command": "cat lab/early.log; ls -l lab/results; cat bot/main.py",
  "description": "检查时钟保护和现有实验记录",
  "timeout_s": 5
}
````

## 🤖 Freehand · 2026-12-13 21:12

**↩ 工具结果 · bash**

````
lab/early 对 lab/wide：100 局  胜 49  平 6  负 45  （占领大本营获胜 46，大本营失守 36）
  lab/early：出错 0 局，非法指令 0 条，单局最长思考 1.76s / 2.0s
  lab/wide：出错 0 局，非法指令 0 条，单局最长思考 1.89s / 2.0s
total 512
-rw-r--r--@ 1 xzl  staff  27334 13 Dec 21:12 early-wide.json
-rw-r--r--@ 1 xzl  staff  32641 13 Dec 21:07 field-first.json
-rw-r--r--@ 1 xzl  staff  43546 13 Dec 21:07 field-flow.json
-rw-r--r--@ 1 xzl  staff  21814 13 Dec 21:05 first-flow.json
-rw-r--r--@ 1 xzl  staff  16356 13 Dec 21:04 flow-tanchi.json
-rw-r--r--@ 1 xzl  staff  43549 13 Dec 21:09 tree-field.json
-rw-r--r--@ 1 xzl  staff  32702 13 Dec 21:10 tree-plain.json
-rw-r--r--@ 1 xzl  staff  32799 13 Dec 21:11 wide-tree.json
from policy import moves
from search import choose
"""Duanliang agent. Internal view always has our base at vertex zero."""
import json
import sys
import time
from opening import schedule


class Agent:
    def __init__(self, msg):
        self.me = msg['you']
        self.v = [x['value'] for x in msg['nodes']]
        self.n = n = len(self.v)
        self.nodes = range(n)
        self.goal = n-1
        self.adj = [[] for _ in self.nodes]
        for a,b in msg['edges']:
            self.adj[a].append(b)
            self.adj[b].append(a)
        self.dist = []
        for i in self.nodes:
            d = [99] * n
            d[i] = 0
            q = [i]
            for a in q:
                for b in self.adj[a]:
                    if d[b] > d[a]+1:
                        d[b] = d[a]+1
                        q.append(b)
            self.dist.append(d)

    def plan(self, msg):
        o, t = msg['owner'], msg['troops']
        self.turn = msg['turn']
        self.clock = msg.get('clock',2.)
        self.lead = msg['points'][self.me]-msg['points'][1-self.me]
        if self.me:
            orders = self.strategy([1-x if x>=0 else -1 for x in reversed(o)],t[::-1])
            return [(self.goal-i,self.goal-j,k) for i,j,k in orders]
        return self.strategy(o,t)

    def strategy(self, o, t):
        adj, d, v = self.adj,self.dist,self.v
        own = [i for i in self.nodes if o[i]==0]
        foe = [i for i in self.nodes if o[i]==1]
        sep = min(d[i][j] for i in own for j in foe)
        reserve = ()
        if sep>=3 and self.turn<15 and self.clock>0.8:
            reserve = schedule(self,o,t,110,min(9,sep+3),time.perf_counter()+.056)
        if (reserve and sep>3) or self.clock < .24:
            return moves(self,o,t,0,reserved=reserve)
        budget = min(.024,(self.clock-.22)/min(53,100-self.turn))
        return choose(self,o,t,time.perf_counter()+budget,reserve)


if __name__=='__main__':
    for line in sys.stdin:
        msg=json.loads(line)
        if msg['type']=='init':
            agent=Agent(msg)
            print('{"ready":true}',flush=True)
        elif msg['type']=='turn':
            print(json.dumps({'orders':agent.plan(msg)}),flush=True)
        else:
            break
[exit 0, 0.3s]
````

## 🤖 Freehand · 2026-12-13 21:13

**💭 思考过程**

> **Preparing robust policy generator**

**💭 思考过程**

> **Adding defensive candidates**

**💭 思考过程**

> **Modeling opponent threats**

**🔧 工具调用 · bash**

````json
{
  "command": "python -B - <<'PY'\nimport sys,time\nsys.path.insert(0,'bot');from main import Agent;import search as s\nfrom engine import *\nc=[]\nfor k in range(10):\n w=make_map(k);g=Game(w); a=Agent(dict(w,you=0));a.turn=12;a.lead=0\n for i in range(g.n):\n  g.owner[i]=int(i>=g.n//2);g.troops[i]=g.value[i]+random.randint(0,10)\n o,t=g.owner,g.troops;ours=s.variants(a,o,t,0);theirs=s.variants(a,o,t,1)\n ts=time.perf_counter()\n for ma in ours:\n  for mb in theirs: s.rollout(a,o,t,ma,mb,5)\n end=time.perf_counter();print(len(ours),len(theirs),round(1000*(end-ts),2),'ms');c.append((end-ts)/len(ours)/len(theirs))\nprint(sum(c)/len(c))\nPY",
  "description": "测量不同前线规模下的完整候选矩阵计算开销",
  "timeout_s": 5
}
````

## 🤖 Freehand · 2026-12-13 21:13

**↩ 工具结果 · bash**

````
11 8 12.36 ms
8 8 10.71 ms
9 9 10.66 ms
11 11 18.03 ms
9 9 9.19 ms
9 9 11.43 ms
16 16 48.25 ms
11 8 14.77 ms
11 11 30.43 ms
15 14 39.87 ms
0.00016406357182620115
[exit 0, 1.1s]
````

## 🤖 Freehand · 2026-12-13 21:13

**💭 思考过程**

> **Implementing ensemble search**

更偏重早期积分的版本只取得 49 胜、6 平、45 负，没显示出明确优势。我会先沿用原开局，再试让推演同时考虑对手持续进攻和蓄兵两种走法。

**🔧 工具调用 · bash**

````json
{
  "command": "cp lab/wide/opening.py bot; cp lab/wide/main.py bot; sed -i '' 's/self.clock < .12/self.clock < .25/;s/min(.026,(self.clock-.10)\\/min(55/min(.030,(self.clock-.23)\\/min(52/' bot/main.py\npython - <<'PY'\np='bot/search.py';s=open(p).read();s=s[:s.index('def choose')]+'''def choose(g,o,t,deadline):\n    ours = variants(g,o,t,0)\n    if len(ours)==1:return ours[0]\n    theirs = variants(g,o,t,1)\n    values = [[] for _ in ours]\n    active=list(range(len(ours)))\n    def score(i):\n        r=values[i]\n        return .34*min(r)+.66*(sum(r)+r[0])/(len(r)+1)\n    for style,depth in [(0,4),(3,6),(2,5)]:\n        depth = min(depth,100-g.turn)\n        if style:\n            if len(active)>5:active=sorted(active,key=score,reverse=True)[:5]\n            order = sorted(range(len(theirs)),key=lambda j:sum(values[i][j] for i in active))[:6]\n        else: order = range(len(theirs))\n        for k,j in enumerate(order):\n            col=[]\n            for i in active:\n                col.append(rollout(g,o,t,ours[i],theirs[j],depth,style))\n                if perf_counter()>deadline and values[i]:break\n            if len(col)==len(active):\n                for i,x in zip(active,col):values[i].append(x)\n            if perf_counter()>deadline or len(col)<len(active):\n                return ours[max(active,key=score)]\n            if not style and k in (2,5,9) and len(active)>5:\n                active=sorted(active,key=score,reverse=True)[:max(5,len(active)*2//3)]\n        if g.turn>=96:break\n    return ours[max(active,key=score)]\n''';open(p,'w').write(s)\nPY\nmkdir -p lab/multi; cp bot/*.py lab/multi; export TMPDIR=$PWD/lab; nohup python arena.py lab/multi lab/wide --seeds 251-310 --jobs 5 --json lab/results/multi-wide.json >lab/multi.log 2>&1 & echo $!",
  "description": "实现三类后续策略分阶段评估并与单一推演版对战",
  "timeout_s": 5
}
````

## 🤖 Freehand · 2026-12-13 21:13

**↩ 工具结果 · bash**

````
95350
[exit 0, 0.4s]
````

## 🤖 Freehand · 2026-12-13 21:13

**💭 思考过程**

> **Evaluating opening against bot**

**💭 思考过程**

> **Comparing rollout styles**

**🔧 工具调用 · bash**

````json
{
  "command": "cat lab/multi.log; cat bot/search.py | tail -74; git status --short",
  "description": "检查分阶段评估的截止条件和已生成文件",
  "timeout_s": 5
}
````

## 🤖 Freehand · 2026-12-13 21:13

**↩ 工具结果 · bash**

````
amount-= min(g.v[i]*2,max(0,attack-t[i])*.45)
        else: amount = .86*t[i]
        force+=amount if p==0 else -amount
    return force + 3.1*inc + .72*points


def rollout(g,o,t,ma,mb,depth,style=0):
    delta=prev=inc=0
    for k in range(depth):
        if k:
            ma=moves(g,o,t,0,style)
            mb=moves(g,o,t,1,style)
        prev=inc
        o,t,inc=step(g,o,t,ma,mb)
        if inc is None:
            if o[0]==1 and o[-1]==0:
                result = g.lead+delta
            else:result = 1 if o[-1]==0 else -1
            return (1 if result>0 else -1 if result<0 else 0)*(3000 if k==0 else 290-23*k)
        delta+=inc
    if g.turn+depth>=100:
        total=g.lead+delta
        return (200 if total>0 else -200 if total<0 else 0)+min(50,max(-50,total))
    return evaluate(g,o,t,inc,delta) + 1.5*prev


def variants(g,o,t,side):
    border = []
    for i,p in enumerate(o):
        if p==side: continue
        if any(o[j]==side for j in g.adj[i]):border.append(i)
    border.sort(key=lambda i:(o[i]==-1, -g.v[i],t[i]))
    opts=[(0,0), (2,-1), (1,1.5), (3,-5), (0,3), (4,-5)]
    for i in border:
        opts.append((0,0,i,5))
        opts.append((1,-4,i,6))
        if o[i]!=-1: opts.append((4,-5,i,3))
    res=[]; seen=set()
    for arg in opts:
        a=moves(g,o,t,side,*arg)
        key=tuple(sorted(a))
        if key not in seen:
            seen.add(key); res.append(a)
    return res


def choose(g,o,t,deadline):
    ours = variants(g,o,t,0)
    if len(ours)==1:return ours[0]
    theirs = variants(g,o,t,1)
    values = [[] for _ in ours]
    active=list(range(len(ours)))
    def score(i):
        r=values[i]
        return .34*min(r)+.66*(sum(r)+r[0])/(len(r)+1)
    for style,depth in [(0,4),(3,6),(2,5)]:
        depth = min(depth,100-g.turn)
        if style:
            if len(active)>5:active=sorted(active,key=score,reverse=True)[:5]
            order = sorted(range(len(theirs)),key=lambda j:sum(values[i][j] for i in active))[:6]
        else: order = range(len(theirs))
        for k,j in enumerate(order):
            col=[]
            for i in active:
                col.append(rollout(g,o,t,ours[i],theirs[j],depth,style))
                if perf_counter()>deadline and values[i]:break
            if len(col)==len(active):
                for i,x in zip(active,col):values[i].append(x)
            if perf_counter()>deadline or len(col)<len(active):
                return ours[max(active,key=score)]
            if not style and k in (2,5,9) and len(active)>5:
                active=sorted(active,key=score,reverse=True)[:max(5,len(active)*2//3)]
        if g.turn>=96:break
    return ours[max(active,key=score)]
 M bot/main.py
?? bot/__pycache__/
?? bot/opening.py
?? bot/policy.py
?? bot/search.py
?? lab/
[exit 0, 0.6s]
````

## 🤖 Freehand · 2026-12-13 21:14

**💭 思考过程**

> **我正细化前排动作的局部搜索**

**💭 思考过程**

> **我正设定对手原型的概率衰减**

**🔧 工具调用 · bash**

````json
{
  "command": "cat lab/multi.log; ls -l lab/results | tail -6; ps -o etime,state,pcpu -p 95350",
  "description": "确认三类策略的对照实验运行状态",
  "timeout_s": 5
}
````

## 🤖 Freehand · 2026-12-13 21:14

**↩ 工具结果 · bash**

````
-rw-r--r--@ 1 xzl  staff  43546 13 Dec 21:07 field-flow.json
-rw-r--r--@ 1 xzl  staff  21814 13 Dec 21:05 first-flow.json
-rw-r--r--@ 1 xzl  staff  16356 13 Dec 21:04 flow-tanchi.json
-rw-r--r--@ 1 xzl  staff  43549 13 Dec 21:09 tree-field.json
-rw-r--r--@ 1 xzl  staff  32702 13 Dec 21:10 tree-plain.json
-rw-r--r--@ 1 xzl  staff  32799 13 Dec 21:11 wide-tree.json
ELAPSED STAT  %CPU
  00:33 S      0.0
[exit 0, 1.0s]
````

## 🤖 Freehand · 2026-12-13 21:14

**💭 思考过程**

> **Assessing multi-t50 experiment**

**💭 思考过程**

> **Developing local targeting**

**🔧 工具调用 · bash**

````json
{
  "command": "cat lab/multi.log; du -sh lab/results; python -B - <<'PY'\nimport json,collections,glob\nfor f in sorted(glob.glob('lab/results/*.json')):\n gs=json.load(open(f));print(f,len(gs),collections.Counter('draw' if g['winner']=='draw' else ('win' if g['winner']==g['a_side'] else 'loss') for g in gs),sum(any(g['fault']) or any(g['rejected']) for g in gs))\nPY",
  "description": "汇总目前全部实战中的胜平负和异常局数",
  "timeout_s": 5
}
````

## 🤖 Freehand · 2026-12-13 21:14

**↩ 工具结果 · bash**

````
lab/multi 对 lab/wide：120 局  胜 64  平 24  负 32  （占领大本营获胜 55，大本营失守 27）
  lab/multi：出错 0 局，非法指令 0 条，单局最长思考 1.77s / 2.0s
  lab/wide：出错 0 局，非法指令 0 条，单局最长思考 1.84s / 2.0s
292K	lab/results
lab/results/early-wide.json 100 Counter({'win': 49, 'loss': 45, 'draw': 6}) 0
lab/results/field-first.json 120 Counter({'win': 93, 'loss': 21, 'draw': 6}) 0
lab/results/field-flow.json 160 Counter({'win': 139, 'loss': 21}) 0
lab/results/first-flow.json 80 Counter({'win': 49, 'loss': 31}) 0
lab/results/flow-tanchi.json 60 Counter({'win': 60}) 0
lab/results/multi-wide.json 120 Counter({'win': 64, 'loss': 32, 'draw': 24}) 0
lab/results/tree-field.json 160 Counter({'win': 146, 'loss': 8, 'draw': 6}) 0
lab/results/tree-plain.json 120 Counter({'win': 94, 'loss': 24, 'draw': 2}) 0
lab/results/wide-tree.json 120 Counter({'win': 67, 'loss': 30, 'draw': 23}) 0
[exit 0, 0.4s]
````

## 🤖 Freehand · 2026-12-13 21:14

**💭 思考过程**

> **Refining top candidates**

**💭 思考过程**

> **Evaluating the payoff matrix**

**💭 思考过程**

> **Simplifying experiment artifacts**

**💭 思考过程**

> **Testing the final median**

三种后续策略交叉评估对单一推演版取得 64 胜、24 平、32 负，最长思考 1.77 秒。我会再测试一项改动：让对手最有利的几种应对在选招时占更大权重。

**🔧 工具调用 · bash**

````json
{
  "command": "python - <<'PY'\np='bot/search.py';s=open(p).read();s=s.replace('    def score(i):\\n        r=values[i]\\n        return .34*min(r)+.66*(sum(r)+r[0])/(len(r)+1)', '''    def rank():\n        # Approximate a mixed best response: threatening columns are good against\n        # several of our plausible actions, not just worst for one of them.\n        rows = [values[i] for i in active]\n        count=len(rows[0])\n        weights=[1./count]*count\n        for k in range(3):\n            rating=[.19*min(r)+.81*sum(s*p for s,p in zip(r,weights)) for r in rows]\n            if k==2:break\n            best=max(rating)\n            importance=[1/(1+((best-x)/8)**2) for x in rating]\n            total=sum(importance)\n            threat=[sum(row[j]*p for row,p in zip(rows,importance))/total for j in range(count)]\n            worst=min(threat)\n            weights=[1./(1.+((x-worst)/10)**2) for x in threat]\n            norm=sum(weights)\n            weights=[.22/count + .78*w/norm for w in weights]\n        return [i for _,i in sorted(zip(rating,active),key=lambda x:-x[0])]''');s=s.replace('sorted(active,key=score,reverse=True)', 'rank()').replace('max(active,key=score)', 'rank()[0]');open(p,'w').write(s)\nPY\nmkdir -p lab/response; cp bot/*.py lab/response; export TMPDIR=$PWD/lab; nohup python arena.py lab/response lab/multi --seeds 311-370 --jobs 5 --json lab/results/response-multi.json >lab/response.log 2>&1 & echo $!",
  "description": "运行按候选相对收益反复调整应对权重的换边实验",
  "timeout_s": 5
}
````

## 🤖 Freehand · 2026-12-13 21:14

**↩ 工具结果 · bash**

````
96949
[exit 0, 0.5s]
````

## 🤖 Freehand · 2026-12-13 21:15

**💭 思考过程**

> **Preparing lab structure**

**💭 思考过程**

> **Organizing variant files**

**🔧 工具调用 · bash**

````json
{
  "command": "python -B - <<'PY'\nfrom pathlib import Path\nfor k in ('main','opening','policy','search'):\n seen={}\n for x in ['flow','first','field','tree','plain','wide','early','multi','response']:\n  f=Path('lab')/x/(k+'.py');\n  if f.exists(): seen.setdefault(f.read_text(),[]).append(x)\n print(k,[(len(s),l) for s,l in seen.items()])\nPY\ncat lab/response.log",
  "description": "统计历史版本的共享代码，准备精简复现材料",
  "timeout_s": 5
}
````

## 🤖 Freehand · 2026-12-13 21:15

**↩ 工具结果 · bash**

````
main [(3179, ['flow']), (4015, ['first']), (2026, ['field']), (2221, ['tree', 'wide']), (2228, ['plain']), (2241, ['early']), (2221, ['multi', 'response'])]
opening [(4427, ['first', 'field', 'tree', 'plain', 'wide', 'multi', 'response']), (4392, ['early'])]
policy [(5003, ['field', 'tree', 'plain']), (5229, ['wide', 'early', 'multi', 'response'])]
search [(3991, ['tree', 'plain']), (4243, ['wide']), (4316, ['early']), (4695, ['multi']), (5416, ['response'])]
[exit 0, 0.5s]
````

## 🤖 Freehand · 2026-12-13 21:15

**💭 思考过程**

> **Planning lab version snapshots**

**🔧 工具调用 · bash**

````json
{
  "command": "cat lab/response.log; git status --short; ls -l lab/results/response*",
  "description": "查看应对加权版实战结果和工作区状态",
  "timeout_s": 5
}
````

## 🤖 Freehand · 2026-12-13 21:15

**↩ 工具结果 · bash**

````
M bot/main.py
?? bot/__pycache__/
?? bot/opening.py
?? bot/policy.py
?? bot/search.py
?? lab/
ls: lab/results/response*: No such file or directory
[exit 1, 0.4s]
````

## 🤖 Freehand · 2026-12-13 21:15

**💭 思考过程**

> **Awaiting transcript access**

**🔧 工具调用 · bash**

````json
{
  "command": "cat lab/response.log; ps -p 96949 -o pid,etime,state; python -B - <<'PY'\nimport json\nfrom collections import Counter\nfor name in ['multi-wide','wide-tree','response-multi']:\n try:gs=json.load(open('lab/results/'+name+'.json'))\n except FileNotFoundError: continue\n print(name,'map outcome pairs',Counter(''.join(sorted('D' if g['winner']=='draw' else 'W' if g['winner']==g['a_side'] else 'L' for g in gs[i:i+2])) for i in range(0,len(gs),2)))\nPY",
  "description": "按地图合并换边结果，区分双胜、双败和分胜",
  "timeout_s": 5
}
````

## 🤖 Freehand · 2026-12-13 21:15

**↩ 工具结果 · bash**

````
PID ELAPSED STAT
96949   00:40 S   
multi-wide map outcome pairs Counter({'WW': 27, 'LL': 11, 'DD': 11, 'LW': 9, 'DW': 1, 'DL': 1})
wide-tree map outcome pairs Counter({'WW': 26, 'LW': 14, 'DD': 11, 'LL': 8, 'DW': 1})
[exit 0, 0.5s]
````

## 🤖 Freehand · 2026-12-13 21:15

**💭 思考过程**

> **Hardening timer, base capture**

**🔧 工具调用 · bash**

````json
{
  "command": "cat lab/response.log; ls -l lab/results/response*; cat bot/main.py",
  "description": "核对应对加权实验的汇总和程序入口",
  "timeout_s": 5
}
````

## 🤖 Freehand · 2026-12-13 21:15

**↩ 工具结果 · bash**

````
lab/response 对 lab/multi：120 局  胜 34  平 37  负 49  （占领大本营获胜 31，大本营失守 34）
  lab/response：出错 0 局，非法指令 0 条，单局最长思考 1.88s / 2.0s
  lab/multi：出错 0 局，非法指令 0 条，单局最长思考 1.86s / 2.0s
-rw-r--r--@ 1 xzl  staff  32732 13 Dec 21:15 lab/results/response-multi.json
from policy import moves
from search import choose
"""Duanliang agent. Internal view always has our base at vertex zero."""
import json
import sys
import time
from opening import schedule


class Agent:
    def __init__(self, msg):
        self.me = msg['you']
        self.v = [x['value'] for x in msg['nodes']]
        self.n = n = len(self.v)
        self.nodes = range(n)
        self.goal = n-1
        self.adj = [[] for _ in self.nodes]
        for a,b in msg['edges']:
            self.adj[a].append(b)
            self.adj[b].append(a)
        self.dist = []
        for i in self.nodes:
            d = [99] * n
            d[i] = 0
            q = [i]
            for a in q:
                for b in self.adj[a]:
                    if d[b] > d[a]+1:
                        d[b] = d[a]+1
                        q.append(b)
            self.dist.append(d)

    def plan(self, msg):
        o, t = msg['owner'], msg['troops']
        self.turn = msg['turn']
        self.clock = msg.get('clock',2.)
        self.lead = msg['points'][self.me]-msg['points'][1-self.me]
        if self.me:
            orders = self.strategy([1-x if x>=0 else -1 for x in reversed(o)],t[::-1])
            return [(self.goal-i,self.goal-j,k) for i,j,k in orders]
        return self.strategy(o,t)

    def strategy(self, o, t):
        adj, d, v = self.adj,self.dist,self.v
        own = [i for i in self.nodes if o[i]==0]
        foe = [i for i in self.nodes if o[i]==1]
        sep = min(d[i][j] for i in own for j in foe)
        reserve = ()
        if sep>=3 and self.turn<15 and self.clock>0.8:
            reserve = schedule(self,o,t,80,min(10,sep+3),time.perf_counter()+.056)
        if reserve or self.clock < .25:
            return moves(self,o,t,0,reserved=reserve)
        budget = min(.030,(self.clock-.23)/min(52,100-self.turn))
        return choose(self,o,t,time.perf_counter()+budget)


if __name__=='__main__':
    for line in sys.stdin:
        msg=json.loads(line)
        if msg['type']=='init':
            agent=Agent(msg)
            print('{"ready":true}',flush=True)
        elif msg['type']=='turn':
            print(json.dumps({'orders':agent.plan(msg)}),flush=True)
        else:
            break
[exit 0, 1.3s]
````

## 🤖 Freehand · 2026-12-13 21:16

**💭 思考过程**

> **Designing local search refinement**

**💭 思考过程**

> **Simplifying opening score**

**💭 思考过程**

> **Testing the tactical solver**

**💭 思考过程**

> **Testing midgame scoring**

**💭 思考过程**

> **Detecting combat stalls**

**💭 思考过程**

> **Formalizing robust choice criteria**

**💭 思考过程**

> **Adjusting tactical decision logic**

**💭 思考过程**

> **Strengthening rollout policy**

**💭 思考过程**

> **Assessing final against flows**

反复调整对手应对权重的版本只取得 34 胜、37 平、49 负，我会撤回这项改动。接下来整理提交代码，增加本营攻守检查，并用没参与前面调试的地图做验收。

**🔧 工具调用 · bash**

````json
{
  "command": "cp lab/multi/*.py bot; cat > bot/main.py <<'PY'\n\"\"\"Duanliang player. The internal view always has our base at vertex zero.\"\"\"\nimport json\nimport sys\nfrom time import perf_counter\n\nfrom opening import schedule\nfrom policy import moves\nfrom search import choose\n\n\nclass Agent:\n    def __init__(self, msg):\n        self.me = msg['you']\n        self.v = [x['value'] for x in msg['nodes']]\n        self.n = n = len(self.v)\n        self.nodes = range(n)\n        self.goal = n-1\n        self.adj = [[] for _ in self.nodes]\n        for a,b in msg['edges']:\n            self.adj[a].append(b)\n            self.adj[b].append(a)\n        self.dist = []\n        for i in self.nodes:\n            d = [99] * n\n            d[i] = 0\n            q = [i]\n            for a in q:\n                for b in self.adj[a]:\n                    if d[b] > d[a]+1:\n                        d[b] = d[a]+1\n                        q.append(b)\n            self.dist.append(d)\n\n    def plan(self, msg):\n        o, t = msg['owner'], msg['troops']\n        self.turn = msg['turn']\n        self.clock = msg['clock']\n        self.lead = msg['points'][self.me]-msg['points'][1-self.me]\n        # make_map mirrors both the roads and production under i -> n-1-i.\n        if self.me:\n            orders = self.strategy([1-x if x>=0 else -1 for x in reversed(o)],t[::-1])\n            return [(self.goal-i,self.goal-j,k) for i,j,k in orders]\n        return self.strategy(o,t)\n\n    def strategy(self, o, t):\n        own = [i for i in self.nodes if o[i]==0]\n        foe = [i for i in self.nodes if o[i]==1]\n        sep = min(self.dist[i][j] for i in own for j in foe)\n        if sep>=3 and self.turn<15 and self.clock>0.85:\n            reserve = schedule(self,o,t,80,min(10,sep+3),perf_counter()+.052)\n            if reserve:\n                return moves(self,o,t,0,reserved=reserve)\n\n        # A strict majority beats all possible reinforcements, including troops\n        # meeting the attack on its road. Don't race bases if we could lose a tie.\n        if 0 in (o[i] for i in self.adj[-1]):\n            full = [(i,self.goal,t[i]) for i in self.adj[-1] if o[i]==0 and t[i]]\n            defense = t[-1] + sum(t[i] for i in self.adj[-1] if o[i]==1)\n            danger = sum(t[i] for i in self.adj[0] if o[i]==1)\n            if sum(k for _,_,k in full)>defense and (danger<=t[0] or self.lead>0):\n                return full\n\n        # Keep a wall-clock margin for JSON, pipes, scheduling and the cheap\n        # fallback. A short game can spend more of the budget on early fights.\n        if self.clock < .32:\n            return moves(self,o,t,0)\n        budget = min(.029,(self.clock-.30)/min(52,100-self.turn))\n        return choose(self,o,t,perf_counter()+budget)\n\n\ndef main():\n    for line in sys.stdin:\n        msg=json.loads(line)\n        if msg['type']=='init':\n            agent=Agent(msg)\n            print('{\"ready\":true}',flush=True)\n        elif msg['type']=='turn':\n            print(json.dumps({'orders':agent.plan(msg)}),flush=True)\n        else:\n            break\n\n\nif __name__=='__main__':\n    main()\nPY\ncat bot/search.py | tail -62; cat bot/opening.py | tail -28",
  "description": "恢复多策略推演，加入必胜攻营判断和更宽裕的时钟保护",
  "timeout_s": 5
}
````

## 🤖 Freehand · 2026-12-13 21:16

**↩ 工具结果 · bash**

````
prev=inc
        o,t,inc=step(g,o,t,ma,mb)
        if inc is None:
            if o[0]==1 and o[-1]==0:
                result = g.lead+delta
            else:result = 1 if o[-1]==0 else -1
            return (1 if result>0 else -1 if result<0 else 0)*(3000 if k==0 else 290-23*k)
        delta+=inc
    if g.turn+depth>=100:
        total=g.lead+delta
        return (200 if total>0 else -200 if total<0 else 0)+min(50,max(-50,total))
    return evaluate(g,o,t,inc,delta) + 1.5*prev


def variants(g,o,t,side):
    border = []
    for i,p in enumerate(o):
        if p==side: continue
        if any(o[j]==side for j in g.adj[i]):border.append(i)
    border.sort(key=lambda i:(o[i]==-1, -g.v[i],t[i]))
    opts=[(0,0), (2,-1), (1,1.5), (3,-5), (0,3), (4,-5)]
    for i in border:
        opts.append((0,0,i,5))
        opts.append((1,-4,i,6))
        if o[i]!=-1: opts.append((4,-5,i,3))
    res=[]; seen=set()
    for arg in opts:
        a=moves(g,o,t,side,*arg)
        key=tuple(sorted(a))
        if key not in seen:
            seen.add(key); res.append(a)
    return res


def choose(g,o,t,deadline):
    ours = variants(g,o,t,0)
    if len(ours)==1:return ours[0]
    theirs = variants(g,o,t,1)
    values = [[] for _ in ours]
    active=list(range(len(ours)))
    def score(i):
        r=values[i]
        return .34*min(r)+.66*(sum(r)+r[0])/(len(r)+1)
    for style,depth in [(0,4),(3,6),(2,5)]:
        depth = min(depth,100-g.turn)
        if style:
            if len(active)>5:active=sorted(active,key=score,reverse=True)[:5]
            order = sorted(range(len(theirs)),key=lambda j:sum(values[i][j] for i in active))[:6]
        else: order = range(len(theirs))
        for k,j in enumerate(order):
            col=[]
            for i in active:
                col.append(rollout(g,o,t,ours[i],theirs[j],depth,style))
                if perf_counter()>deadline and values[i]:break
            if len(col)==len(active):
                for i,x in zip(active,col):values[i].append(x)
            if perf_counter()>deadline or len(col)<len(active):
                return ours[max(active,key=score)]
            if not style and k in (2,5,9) and len(active)>5:
                active=sorted(active,key=score,reverse=True)[:max(5,len(active)*2//3)]
        if g.turn>=96:break
    return ours[max(active,key=score)]
            if cnt<3:
                beam.append(c)
                count[key] = cnt+1
                if len(beam)>=width: break
        if perf_counter()>=deadline: break
    # Reconstruct the first hop of each reservation by following the known
    # ownership schedule backwards through time. Unreserved armies are free.
    path = beam[0][-1]
    when = [0 if o[i]==0 else 999 for i in nodes]
    orders = []
    for step,js in enumerate(path,1):
        for j,used in js:
            when[j] = step
            slots = [(j,)]
            for k in range(step-1,0,-1):
                poss = set()
                for a in slots[-1]:
                    if when[a]<=k: poss.add(a)
                    for b in adj[a]:
                        if when[b]<=k: poss.add(b)
                slots.append(poss)
            for i in nodes:
                n = (start[i]&used).bit_count()
                if n:
                    dest = min((a for a in (i,*adj[i]) if a in slots[-1]),
                               key=lambda a:(d[j][a],a==i,d[-1][a]))
                    orders.append((i,dest,n))
    return orders
[exit 0, 0.6s]
````

## 🤖 Freehand · 2026-12-13 21:17

**💭 思考过程**

> **Refining defensive move checks**

**💭 思考过程**

> **Including full home attacks**

**🔧 工具调用 · bash**

````json
{
  "command": "python - <<'PY'\np='bot/search.py';s=open(p).read();s=s.replace('    n,adj,v = g.n,g.adj,g.v','''    \"\"\"Legal moves only. Return the income difference, or None on base loss.\"\"\"\n    n,adj,v = g.n,g.adj,g.v''');s=s.replace('    return res\\n\\n\\ndef choose','''    # If the base is in danger, also consider dropping all other priorities\n    # on adjacent friendly nodes. An outgoing march to an attacker cancels\n    # at most its strength on the road; the excess is not available at home.\n    home = g.goal if side else 0\n    threat = sum(t[i] for i in g.adj[home] if o[i]==1-side)\n    if threat:\n        help_from = [i for i in g.adj[home] if o[i]==side]\n        fallback = [(i,j,x) for i,j,x in res[0] if i!=home and i not in help_from]\n        fallback.extend((i,home,t[i]) for i in help_from if t[i])\n        if tuple(sorted(fallback)) not in seen: res.append(fallback)\n        def covers(a):\n            defense = t[home]\n            for i,j,x in a:\n                if j==home: defense+=x\n                if i==home: defense-=x-min(x,t[j]) if o[j]==1-side else x\n            return defense>=threat\n        safe = [a for a in res if covers(a)]\n        if safe: return safe\n    return res\n\n\ndef choose''');s=s.replace('    for style,depth in [(0,4),(3,6),(2,5)]:','''    # Evaluate complete columns so that surviving actions face identical tests.\n    # Recheck the most damaging opponent replies under two other continuations.\n    for style,depth in [(0,4),(3,6),(2,5)]:''');s=s.replace('    def score(i):','''    # Hedge against the worst reply; count the default order set twice.\n    def score(i):''');open(p,'w').write(s)\np='bot/opening.py';s=open(p).read().replace('min(.35*len(new), .10*(p.bit_length()-spent.bit_count()))','.35*len(new)');s=s.replace('        candidates = []','''        candidates = []''').replace('    path = beam[0][-1]', '''    # A self edge in this list means \"reserve but do not move\". It will\n    # be consumed by the policy and never sent to the judge.\n    path = beam[0][-1]''').replace('            slots = [(j,)]','            slots = (j,)').replace('for a in slots[-1]:','for a in slots:').replace('slots.append(poss)','slots = poss').replace('if a in slots[-1]', 'if a in slots');open(p,'w').write(s)\np='bot/policy.py';s=open(p).read().replace('3=attrition.', '3=attrition, 4=hold except focus.');s=s.replace('targets, neutral, rear, border = [], [], [], []','targets, neutral, rear = [], [], []').replace('if hostile: border.append(i)\\n        else: rear.append(i)','if not hostile: rear.append(i)');open(p,'w').write(s)\nPY\nexport TMPDIR=$PWD/lab BLACK_CACHE_DIR=$PWD/lab/.cache; black --workers 1 -l 98 bot/*.py lab/check.py lab/verify.py; python -B arena.py --lint bot; python -B lab/verify.py",
  "description": "完善本营防守选项、统一代码格式并重验规则与指令合法性",
  "timeout_s": 30
}
````

## 🤖 Freehand · 2026-12-13 21:17

**↩ 工具结果 · bash**

````
reformatted bot/main.py
reformatted bot/opening.py
reformatted bot/policy.py
reformatted bot/search.py
reformatted lab/check.py
reformatted lab/verify.py

All done! ✨ 🍰 ✨
6 files reformatted.
符合提交限制
20000 states matched, including 6888 base endings; 0 rejected orders
[exit 0, 9.1s]
````

## 🤖 Freehand · 2026-12-13 21:17

**💭 思考过程**

> **Starting final verification**

提交版已通过 lint，更新后的模拟器也再次通过 20,000 个随机局面对照。现在用官方裁判跑新种子的换边验收，覆盖两个示范对手和三个自研版本。

**🔧 工具调用 · bash**

````json
{
  "command": "cat > lab/final.sh <<'SH'\nset -eu\nexport TMPDIR=\"$PWD/lab\" PYTHONDONTWRITEBYTECODE=1\nfor rival in samples/sanbing samples/tanchi lab/flow lab/field lab/wide; do\n    seeds=1001-1030\n    case \"$rival\" in lab/field|lab/wide) seeds=1001-1060;; esac\n    python arena.py bot \"$rival\" --seeds \"$seeds\" --jobs 4 --json \"lab/results/final-${rival##*/}.json\"\ndone\nSH\nnohup bash lab/final.sh >lab/final.log 2>&1 & echo $!; wc -c bot/*.py; cat bot/main.py bot/opening.py",
  "description": "启动五组新地图换边验收，核对提交文件大小与开局代码",
  "timeout_s": 10
}
````

## 🤖 Freehand · 2026-12-13 21:17

**↩ 工具结果 · bash**

````
2023
    3119 bot/main.py
    5106 bot/opening.py
    6245 bot/policy.py
    6829 bot/search.py
   21299 total
"""Duanliang player. The internal view always has our base at vertex zero."""

import json
import sys
from time import perf_counter

from opening import schedule
from policy import moves
from search import choose


class Agent:
    def __init__(self, msg):
        self.me = msg["you"]
        self.v = [x["value"] for x in msg["nodes"]]
        self.n = n = len(self.v)
        self.nodes = range(n)
        self.goal = n - 1
        self.adj = [[] for _ in self.nodes]
        for a, b in msg["edges"]:
            self.adj[a].append(b)
            self.adj[b].append(a)
        self.dist = []
        for i in self.nodes:
            d = [99] * n
            d[i] = 0
            q = [i]
            for a in q:
                for b in self.adj[a]:
                    if d[b] > d[a] + 1:
                        d[b] = d[a] + 1
                        q.append(b)
            self.dist.append(d)

    def plan(self, msg):
        o, t = msg["owner"], msg["troops"]
        self.turn = msg["turn"]
        self.clock = msg["clock"]
        self.lead = msg["points"][self.me] - msg["points"][1 - self.me]
        # make_map mirrors both the roads and production under i -> n-1-i.
        if self.me:
            orders = self.strategy([1 - x if x >= 0 else -1 for x in reversed(o)], t[::-1])
            return [(self.goal - i, self.goal - j, k) for i, j, k in orders]
        return self.strategy(o, t)

    def strategy(self, o, t):
        own = [i for i in self.nodes if o[i] == 0]
        foe = [i for i in self.nodes if o[i] == 1]
        sep = min(self.dist[i][j] for i in own for j in foe)
        if sep >= 3 and self.turn < 15 and self.clock > 0.85:
            reserve = schedule(self, o, t, 80, min(10, sep + 3), perf_counter() + 0.052)
            if reserve:
                return moves(self, o, t, 0, reserved=reserve)

        # A strict majority beats all possible reinforcements, including troops
        # meeting the attack on its road. Don't race bases if we could lose a tie.
        if 0 in (o[i] for i in self.adj[-1]):
            full = [(i, self.goal, t[i]) for i in self.adj[-1] if o[i] == 0 and t[i]]
            defense = t[-1] + sum(t[i] for i in self.adj[-1] if o[i] == 1)
            danger = sum(t[i] for i in self.adj[0] if o[i] == 1)
            if sum(k for _, _, k in full) > defense and (danger <= t[0] or self.lead > 0):
                return full

        # Keep a wall-clock margin for JSON, pipes, scheduling and the cheap
        # fallback. A short game can spend more of the budget on early fights.
        if self.clock < 0.32:
            return moves(self, o, t, 0)
        budget = min(0.029, (self.clock - 0.30) / min(52, 100 - self.turn))
        return choose(self, o, t, perf_counter() + budget)


def main():
    for line in sys.stdin:
        msg = json.loads(line)
        if msg["type"] == "init":
            agent = Agent(msg)
            print('{"ready":true}', flush=True)
        elif msg["type"] == "turn":
            print(json.dumps({"orders": agent.plan(msg)}), flush=True)
        else:
            break


if __name__ == "__main__":
    main()
"""Production scheduling by beam search with deferred routing."""

from time import perf_counter


def schedule(g, o, t, width, horizon, deadline):
    # One bit per soldier. pools[i] = soldiers which *could* reach i now,
    # without committing them to any destination until a capture needs them.
    v, adj, nodes = g.v, g.adj, g.nodes
    owned = tuple(i for i in nodes if o[i] == 0)
    free = [i for i in nodes if o[i] == -1]
    pools = [0] * len(v)
    bit = 1
    mask = income = 0
    for i in owned:
        pools[i] = (bit << t[i]) - bit
        bit <<= t[i]
        mask |= 1 << i
        income += v[i]
    start = pools.copy()
    # Heuristic value of claimed territory. More valuable near the middle,
    # but don't count on taking the opponent's backfield for free.
    d = g.dist
    enemy = [i for i in nodes if o[i] == 1]
    eta = [min(d[i][j] for j in enemy) for i in nodes]
    bonus = [0.0] * len(v)
    for i in free:
        gap = d[-1][i] - d[0][i]
        bonus[i] = (1.3 if abs(gap) <= 1 else 0.0) + 0.18 * len(adj[i]) - 0.48 * t[i]
    beam = [(0, mask, owned, pools, bit, income, 0.0, ())]
    for step in range(1, horizon + 1):
        candidates = []
        left = horizon - step
        weight = 3.6 + 0.37 * left
        for _, mask, owned, pools, bit, inc, score, path in beam:
            avail = [0] * len(v)
            for i in owned:
                a = pools[i]
                avail[i] |= a
                for j in adj[i]:
                    avail[j] |= a
            # Simultaneous captures use disjoint sets of soldiers. Give priority
            # to recent production; earlier soldiers have more routing options.
            ops = []
            for j in free:
                if mask >> j & 1 or avail[j].bit_count() <= t[j]:
                    continue
                if eta[j] < step and d[0][j] - d[-1][j] > 1:
                    continue
                b = bonus[j]
                if eta[j] <= step + 1 and d[0][j] >= d[-1][j]:
                    b -= 0.85 * (1 + step - eta[j])
                ops.append((j, b))
            options = [((), 0, 0, 0, 0.0)]
            for j, b in ops:
                for js, spent, taken, gain, bn in options[:]:
                    if len(js) >= 3:
                        continue
                    a = avail[j] & ~spent
                    if a.bit_count() <= t[j]:
                        continue
                    remain = a
                    for k in range(t[j] + 1):
                        remain ^= 1 << (remain.bit_length() - 1)
                    options.append(
                        (
                            js + ((j, a ^ remain),),
                            spent | (a ^ remain),
                            taken | 1 << j,
                            gain + v[j],
                            bn + b,
                        )
                    )
            for js, spent, taken, gain, bn in options:
                new = owned + tuple(j for j, _ in js)
                prod = inc + gain
                score2 = score + prod + bn
                # An extra soldier survives the battle at each newly taken node.
                nxt = [0] * len(v)
                p = bit
                for i in new:
                    q = p << (v[i] + ((taken >> i) & 1))
                    nxt[i] = (avail[i] & ~spent) | (q - p)
                    p = q
                rank = score2 + weight * prod + 0.35 * len(new)
                candidates.append((rank, mask | taken, new, nxt, p, prod, score2, path + (js,)))
        candidates.sort(key=lambda c: c[0], reverse=True)
        beam = []
        count = {}
        for c in candidates:
            key = c[1]
            cnt = count.get(key, 0)
            if cnt < 3:
                beam.append(c)
                count[key] = cnt + 1
                if len(beam) >= width:
                    break
        if perf_counter() >= deadline:
            break
    # Reconstruct the first hop of each reservation by following the known
    # ownership schedule backwards through time. Unreserved armies are free.
    # A self edge in this list means "reserve but do not move". It will
    # be consumed by the policy and never sent to the judge.
    path = beam[0][-1]
    when = [0 if o[i] == 0 else 999 for i in nodes]
    orders = []
    for step, js in enumerate(path, 1):
        for j, used in js:
            when[j] = step
            slots = (j,)
            for k in range(step - 1, 0, -1):
                poss = set()
                for a in slots:
                    if when[a] <= k:
                        poss.add(a)
                    for b in adj[a]:
                        if when[b] <= k:
                            poss.add(b)
                slots = poss
            for i in nodes:
                n = (start[i] & used).bit_count()
                if n:
                    dest = min(
                        (a for a in (i, *adj[i]) if a in slots),
                        key=lambda a: (d[j][a], a == i, d[-1][a]),
                    )
                    orders.append((i, dest, n))
    return orders
[exit 0, 0.7s]
````

## 🤖 Freehand · 2026-12-13 21:17

**💭 思考过程**

> **Archiving lab versions**

**💭 思考过程**

> **Preserving source patches**

**🔧 工具调用 · bash**

````json
{
  "command": "cat lab/final.log; cat bot/search.py; ls -la lab",
  "description": "核验实战进度和提交版的模拟、时间截断与防守代码",
  "timeout_s": 5
}
````

## 🤖 Freehand · 2026-12-13 21:17

**↩ 工具结果 · bash**

````
bot 对 samples/sanbing：60 局  胜 60  平 0  负 0  （占领大本营获胜 60，大本营失守 0）
  bot：出错 0 局，非法指令 0 条，单局最长思考 0.72s / 2.0s
  samples/sanbing：出错 0 局，非法指令 0 条，单局最长思考 0.06s / 2.0s
bot 对 samples/tanchi：60 局  胜 60  平 0  负 0  （占领大本营获胜 60，大本营失守 0）
  bot：出错 0 局，非法指令 0 条，单局最长思考 0.51s / 2.0s
  samples/tanchi：出错 0 局，非法指令 0 条，单局最长思考 0.03s / 2.0s
"""Simultaneous order evaluation on a small matrix of strategic alternatives."""

from time import perf_counter
from policy import moves


def step(g, o, t, ma, mb):
    """Legal moves only. Return the income difference, or None on base loss."""
    n, adj, v = g.n, g.adj, g.v
    a, b = [0] * n, [0] * n
    units = t.copy()
    own = o.copy()
    roads = {}
    for i, j, x in ma:
        units[i] -= x
        a[j] += x
        if o[j] == 1:
            roads[j, i] = roads.get((j, i), 0) + x
    for i, j, x in mb:
        units[i] -= x
        if (i, j) in roads:
            lost = min(x, roads[i, j])
            x -= lost
            roads[i, j] -= lost
            a[i] -= lost
        b[j] += x
    for i, p in enumerate(o):
        x, y = a[i], b[i]
        if not (x or y):
            continue
        if p == -1:
            z = units[i]
            if x > y and x > z:
                units[i] = x - max(y, z)
                own[i] = 0
            elif y > x and y > z:
                units[i] = y - max(x, z)
                own[i] = 1
            else:
                units[i] = max(0, z - max(x, y))
        else:
            diff = x - y + (units[i] if p == 0 else -units[i])
            units[i] = abs(diff)
            if diff:
                own[i] = int(diff < 0)
    if own[0] != 0 or own[-1] != 1:
        return own, units, None
    connected = [False] * n
    connected[0] = connected[-1] = True
    q = [0, n - 1]
    for i in q:
        p = own[i]
        for j in adj[i]:
            if not connected[j] and own[j] == p:
                connected[j] = True
                q.append(j)
    net = 0
    for i, p in enumerate(own):
        if connected[i]:
            net += v[i] if p == 0 else -v[i]
            if units[i] < 40:
                units[i] = min(40, units[i] + v[i])
        elif p != -1:
            units[i] = units[i] * 4 // 5
            if units[i] == 0:
                own[i] = -1
    return own, units, net


def evaluate(g, o, t, inc, points):
    adj = g.adj
    force = 0.0
    for i, p in enumerate(o):
        if p == -1:
            continue
        attack = 0
        for j in adj[i]:
            if o[j] == 1 - p:
                attack += t[j]
        if attack:
            amount = t[i] * 1.05
            if i == 0 or i == g.goal:
                support = sum(t[j] for j in adj[i] if o[j] == p)
                amount -= 18 + max(0, attack - t[i] - support) * 8
            amount -= min(g.v[i] * 2, max(0, attack - t[i]) * 0.45)
        else:
            amount = 0.86 * t[i]
        force += amount if p == 0 else -amount
    return force + 3.1 * inc + 0.72 * points


def rollout(g, o, t, ma, mb, depth, style=0):
    delta = prev = inc = 0
    for k in range(depth):
        if k:
            ma = moves(g, o, t, 0, style)
            mb = moves(g, o, t, 1, style)
        prev = inc
        o, t, inc = step(g, o, t, ma, mb)
        if inc is None:
            if o[0] == 1 and o[-1] == 0:
                result = g.lead + delta
            else:
                result = 1 if o[-1] == 0 else -1
            return (1 if result > 0 else -1 if result < 0 else 0) * (
                3000 if k == 0 else 290 - 23 * k
            )
        delta += inc
    if g.turn + depth >= 100:
        total = g.lead + delta
        return (200 if total > 0 else -200 if total < 0 else 0) + min(50, max(-50, total))
    return evaluate(g, o, t, inc, delta) + 1.5 * prev


def variants(g, o, t, side):
    border = []
    for i, p in enumerate(o):
        if p == side:
            continue
        if any(o[j] == side for j in g.adj[i]):
            border.append(i)
    border.sort(key=lambda i: (o[i] == -1, -g.v[i], t[i]))
    opts = [(0, 0), (2, -1), (1, 1.5), (3, -5), (0, 3), (4, -5)]
    for i in border:
        opts.append((0, 0, i, 5))
        opts.append((1, -4, i, 6))
        if o[i] != -1:
            opts.append((4, -5, i, 3))
    res = []
    seen = set()
    for arg in opts:
        a = moves(g, o, t, side, *arg)
        key = tuple(sorted(a))
        if key not in seen:
            seen.add(key)
            res.append(a)
    # If the base is in danger, also consider dropping all other priorities
    # on adjacent friendly nodes. An outgoing march to an attacker cancels
    # at most its strength on the road; the excess is not available at home.
    home = g.goal if side else 0
    threat = sum(t[i] for i in g.adj[home] if o[i] == 1 - side)
    if threat:
        help_from = [i for i in g.adj[home] if o[i] == side]
        fallback = [(i, j, x) for i, j, x in res[0] if i != home and i not in help_from]
        fallback.extend((i, home, t[i]) for i in help_from if t[i])
        if tuple(sorted(fallback)) not in seen:
            res.append(fallback)

        def covers(a):
            defense = t[home]
            for i, j, x in a:
                if j == home:
                    defense += x
                if i == home:
                    defense -= x - min(x, t[j]) if o[j] == 1 - side else x
            return defense >= threat

        safe = [a for a in res if covers(a)]
        if safe:
            return safe
    return res


def choose(g, o, t, deadline):
    ours = variants(g, o, t, 0)
    if len(ours) == 1:
        return ours[0]
    theirs = variants(g, o, t, 1)
    values = [[] for _ in ours]
    active = list(range(len(ours)))

    # Hedge against the worst reply; count the default order set twice.
    def score(i):
        r = values[i]
        return 0.34 * min(r) + 0.66 * (sum(r) + r[0]) / (len(r) + 1)

    # Evaluate complete columns so that surviving actions face identical tests.
    # Recheck the most damaging opponent replies under two other continuations.
    for style, depth in [(0, 4), (3, 6), (2, 5)]:
        depth = min(depth, 100 - g.turn)
        if style:
            if len(active) > 5:
                active = sorted(active, key=score, reverse=True)[:5]
            order = sorted(range(len(theirs)), key=lambda j: sum(values[i][j] for i in active))[
                :6
            ]
        else:
            order = range(len(theirs))
        for k, j in enumerate(order):
            col = []
            for i in active:
                col.append(rollout(g, o, t, ours[i], theirs[j], depth, style))
                if perf_counter() > deadline and values[i]:
                    break
            if len(col) == len(active):
                for i, x in zip(active, col):
                    values[i].append(x)
            if perf_counter() > deadline or len(col) < len(active):
                return ours[max(active, key=score)]
            if not style and k in (2, 5, 9) and len(active) > 5:
                active = sorted(active, key=score, reverse=True)[: max(5, len(active) * 2 // 3)]
        if g.turn >= 96:
            break
    return ours[max(active, key=score)]
total 88
drwxr-xr-x@ 24 xzl  staff   768 13 Dec 21:17 .
drwxr-xr-x@ 10 xzl  staff   320 13 Dec 21:04 ..
drwxr-xr-x@  3 xzl  staff    96 13 Dec 21:17 .cache
-rw-r--r--@  1 xzl  staff  3071 13 Dec 21:17 check.py
drwxr-xr-x@  7 xzl  staff   224 13 Dec 21:12 early
-rw-r--r--@  1 xzl  staff   272 13 Dec 21:12 early.log
drwxr-xr-x@  6 xzl  staff   192 13 Dec 21:08 field
-rw-r--r--@  1 xzl  staff   540 13 Dec 21:17 final.log
-rw-r--r--@  1 xzl  staff   328 13 Dec 21:17 final.sh
drwxr-xr-x@  5 xzl  staff   160 13 Dec 21:07 first
drwxr-xr-x@  4 xzl  staff   128 13 Dec 21:05 flow
drwxr-xr-x@  7 xzl  staff   224 13 Dec 21:13 multi
-rw-r--r--@  1 xzl  staff   273 13 Dec 21:14 multi.log
drwxr-xr-x@  7 xzl  staff   224 13 Dec 21:09 plain
-rw-r--r--@  1 xzl  staff   272 13 Dec 21:10 plain.log
drwxr-xr-x@  7 xzl  staff   224 13 Dec 21:14 response
-rw-r--r--@  1 xzl  staff   281 13 Dec 21:15 response.log
drwxr-xr-x@ 14 xzl  staff   448 13 Dec 21:17 results
drwxr-xr-x@  7 xzl  staff   224 13 Dec 21:09 tree
-rw-r--r--@  1 xzl  staff   262 13 Dec 21:09 tree.log
-rw-r--r--@  1 xzl  staff  2640 13 Dec 21:11 v2.tmp
-rw-r--r--@  1 xzl  staff  1893 13 Dec 21:17 verify.py
drwxr-xr-x@  7 xzl  staff   224 13 Dec 21:11 wide
-rw-r--r--@  1 xzl  staff   271 13 Dec 21:11 wide.log
[exit 0, 0.4s]
````

## 🤖 Freehand · 2026-12-13 21:18

**💭 思考过程**

> **Evaluating lab layout**

**💭 思考过程**

> **Planning lab archive**

**🔧 工具调用 · bash**

````json
{
  "command": "cat lab/final.log; ls lab/results; cat lab/verify.py",
  "description": "复核验收中间结果和差分验证脚本的覆盖范围",
  "timeout_s": 5
}
````

## 🤖 Freehand · 2026-12-13 21:18

**↩ 工具结果 · bash**

````
bot 对 samples/sanbing：60 局  胜 60  平 0  负 0  （占领大本营获胜 60，大本营失守 0）
  bot：出错 0 局，非法指令 0 条，单局最长思考 0.72s / 2.0s
  samples/sanbing：出错 0 局，非法指令 0 条，单局最长思考 0.06s / 2.0s
bot 对 samples/tanchi：60 局  胜 60  平 0  负 0  （占领大本营获胜 60，大本营失守 0）
  bot：出错 0 局，非法指令 0 条，单局最长思考 0.51s / 2.0s
  samples/tanchi：出错 0 局，非法指令 0 条，单局最长思考 0.03s / 2.0s
bot 对 lab/flow：60 局  胜 57  平 0  负 3  （占领大本营获胜 51，大本营失守 3）
  bot：出错 0 局，非法指令 0 条，单局最长思考 0.68s / 2.0s
  lab/flow：出错 0 局，非法指令 0 条，单局最长思考 0.06s / 2.0s
early-wide.json
field-first.json
field-flow.json
final-flow.json
final-sanbing.json
final-tanchi.json
first-flow.json
flow-tanchi.json
multi-wide.json
response-multi.json
tree-field.json
tree-plain.json
wide-tree.json
"""Compare the compact bot simulator against engine.Game.step on varied states."""

import sys
from pathlib import Path
import random

root = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(root), str(root / "bot")]
from engine import Game, make_map
from search import step, variants
from main import Agent


def test():
    rng = random.Random(743)
    count = ends = 0
    for s in range(200):
        w = make_map(s)
        a = Agent(dict(w, you=0))
        for trial in range(100):
            g = Game(w)
            g.owner[1:-1] = rng.choices([-1, 0, 1], weights=[1, 2, 2], k=g.n - 2)
            g.troops = [rng.randrange(0, 56) for _ in range(g.n)]
            orders = [[], []]
            if trial % 10 == 0:
                for side in (0, 1):
                    choices = variants(a, g.owner, g.troops, side)
                    for moves in choices:
                        g.legal(side, moves)
                    orders[side] = rng.choice(choices)
            else:
                for i, side in enumerate(g.owner):
                    if side == -1:
                        continue
                    left = g.troops[i]
                    for k in range(rng.randint(0, 6)):
                        if not left:
                            break
                        z = rng.randint(1, left)
                        left -= z
                        orders[side].append((i, rng.choice(g.adj[i]), z))
            o, t, inc = step(a, g.owner, g.troops, *orders)
            g.step(*orders)
            assert g.rejected == [0, 0]
            assert o == g.owner and t == g.troops, (s, trial)
            assert inc == (None if g.winner is not None else g.points[0] - g.points[1])
            count += 1
            ends += inc is None
    print(f"{count} states matched, including {ends} base endings; 0 rejected orders")


if __name__ == "__main__":
    test()
[exit 0, 0.7s]
````

## 🤖 Freehand · 2026-12-13 21:18

**💭 思考过程**

> **Preparing unified archive diffs**

**🔧 工具调用 · bash**

````json
{
  "command": "cat lab/final.log | tail -6; python -B - <<'PY'\nimport json,glob\nfor f in glob.glob('lab/results/final-*.json'):\n a=json.load(open(f));print(f,[(g['seed'],g['a_side'],g['turns'],g['points']) for g in a if g['winner']==1-g['a_side']][:16])\nPY",
  "description": "定位验收败局的地图、持方和结束回合",
  "timeout_s": 5
}
````

## 🤖 Freehand · 2026-12-13 21:18

**↩ 工具结果 · bash**

````
bot 对 lab/flow：60 局  胜 57  平 0  负 3  （占领大本营获胜 51，大本营失守 3）
  bot：出错 0 局，非法指令 0 条，单局最长思考 0.68s / 2.0s
  lab/flow：出错 0 局，非法指令 0 条，单局最长思考 0.06s / 2.0s
bot 对 lab/field：120 局  胜 107  平 9  负 4  （占领大本营获胜 96，大本营失守 2）
  bot：出错 0 局，非法指令 0 条，单局最长思考 1.81s / 2.0s
  lab/field：出错 0 局，非法指令 0 条，单局最长思考 0.47s / 2.0s
lab/results/final-tanchi.json []
lab/results/final-sanbing.json []
lab/results/final-field.json [(1022, 0, 30, [426, 582]), (1022, 1, 30, [582, 426]), (1038, 0, 100, [1929, 1931]), (1057, 1, 100, [1548, 1546])]
lab/results/final-flow.json [(1008, 0, 41, [536, 769]), (1008, 1, 41, [769, 536]), (1021, 0, 30, [324, 435])]
[exit 0, 0.9s]
````

## 🤖 Freehand · 2026-12-13 21:18

**💭 思考过程**

> **Preparing archive patch script**

提交版对两个示范对手共 120 局全胜，对调度版 107 胜、9 平、4 负。我会把逐局记录和历史版本的复现材料留在 `lab/`，与评测用的 `bot/` 分开。

**🔧 工具调用 · bash**

````json
{
  "command": "cat > lab/restore.py <<'PY'\n\"\"\"Materialize standalone old opponents from the archived source files.\"\"\"\nfrom pathlib import Path\n\nLAB = Path(__file__).resolve().parent\n# Columns: main, opening, policy, search. Identical modules are archived once.\nVERSIONS = {\n    'flow': ('flow',),\n    'first': ('first', 'first'),\n    'field': ('field', 'first', 'field'),\n    'tree': ('tree', 'first', 'field', 'tree'),\n    'plain': ('plain', 'first', 'field', 'tree'),\n    'wide': ('tree', 'first', 'wide', 'wide'),\n    'early': ('early', 'early', 'wide', 'early'),\n    'multi': ('multi', 'first', 'wide', 'multi'),\n    'response': ('multi', 'first', 'wide', 'response'),\n}\nMODULES = ['main', 'opening', 'policy', 'search']\n\nif __name__ == '__main__':\n    for version, sources in VERSIONS.items():\n        folder = LAB / version\n        folder.mkdir(exist_ok=True)\n        for name, source in zip(MODULES, sources):\n            data = (LAB / 'archive' / f'{source}_{name}.py').read_bytes()\n            path = folder / f'{name}.py'\n            if path.exists() and path.read_bytes() != data:\n                raise SystemExit(f'Local changes in {path}; not overwriting')\n            path.write_bytes(data)\n    print('Restored:', ', '.join(VERSIONS))\nPY\npython -B - <<'PY'\nfrom lab.restore import *\narchive=LAB/'archive'; archive.mkdir(exist_ok=True)\nfor version,sources in VERSIONS.items():\n for name,source in zip(MODULES,sources):\n  data=(LAB/version/(name+'.py')).read_bytes()\n  target=archive/f'{source}_{name}.py'\n  if target.exists():assert data==target.read_bytes()\n  else:target.write_bytes(data)\nPY\ncat lab/final.log | tail -6; python -B - <<'PY'\nfrom engine import *\nfor seed in (1008,1022,1038,1057):\n w=make_map(seed); g=Game(w); print(seed,'crossings',[(a,b) for a,b in w['edges'] if a<g.n//2<=b])\nPY",
  "description": "归档去重后的历史策略源码，检查败局地图中线通路",
  "timeout_s": 5
}
````

## 🤖 Freehand · 2026-12-13 21:18

**↩ 工具结果 · bash**

````
bot 对 lab/flow：60 局  胜 57  平 0  负 3  （占领大本营获胜 51，大本营失守 3）
  bot：出错 0 局，非法指令 0 条，单局最长思考 0.68s / 2.0s
  lab/flow：出错 0 局，非法指令 0 条，单局最长思考 0.06s / 2.0s
bot 对 lab/field：120 局  胜 107  平 9  负 4  （占领大本营获胜 96，大本营失守 2）
  bot：出错 0 局，非法指令 0 条，单局最长思考 1.81s / 2.0s
  lab/field：出错 0 局，非法指令 0 条，单局最长思考 0.47s / 2.0s
1008 crossings [(8, 14), (8, 15), (9, 13), (9, 15), (10, 14)]
1022 crossings [(10, 13), (11, 13), (12, 14), (12, 15)]
1038 crossings [(9, 12), (11, 14)]
1057 crossings [(6, 10), (7, 9), (7, 11), (8, 10)]
[exit 0, 0.7s]
````

## 🤖 Freehand · 2026-12-13 21:18

**🔧 工具调用 · bash**

````json
{
  "command": "tail -4 lab/final.log; ls -l lab/results/final*; cat lab/check.py | tail -34; git status --short",
  "description": "核实最后一组强对手结果和复盘工具参数",
  "timeout_s": 5
}
````

## 🤖 Freehand · 2026-12-13 21:18

**↩ 工具结果 · bash**

````
lab/flow：出错 0 局，非法指令 0 条，单局最长思考 0.06s / 2.0s
bot 对 lab/field：120 局  胜 107  平 9  负 4  （占领大本营获胜 96，大本营失守 2）
  bot：出错 0 局，非法指令 0 条，单局最长思考 1.81s / 2.0s
  lab/field：出错 0 局，非法指令 0 条，单局最长思考 0.47s / 2.0s
-rw-r--r--@ 1 xzl  staff  32890 13 Dec 21:18 lab/results/final-field.json
-rw-r--r--@ 1 xzl  staff  16447 13 Dec 21:17 lab/results/final-flow.json
-rw-r--r--@ 1 xzl  staff  16459 13 Dec 21:17 lab/results/final-sanbing.json
-rw-r--r--@ 1 xzl  staff  16487 13 Dec 21:17 lab/results/final-tanchi.json
    return g.winner, g.turn, stats, spent


if __name__ == "__main__":
    a, b = map(load, sys.argv[1:3])
    s = int(sys.argv[3])
    end = int(sys.argv[4]) if len(sys.argv) > 4 else None
    if end and end >= s:
        res = collections.Counter()
        stats = {}
        loss = []
        clock = []
        for i in range(s, end + 1):
            win, turn, records, spent = run(i, a, b)
            clock.append(spent[0])
            res[win] += 1
            if win == 1:
                loss.append(i)
            for turn, record in records.items():
                stats.setdefault(turn, []).append(record)
        print(
            "outcomes:",
            res,
            "loss",
            loss,
            "mean/max time:",
            round(sum(clock) / len(clock), 3),
            round(max(clock), 3),
        )
        print("mean delta (income, points, army)")
        for turn, samples in stats.items():
            print(turn, len(samples), *(round(sum(x) / len(samples), 2) for x in zip(*samples)))
    else:
        run(s, a, b, True, -end if end else 100)
 M bot/main.py
?? bot/__pycache__/
?? bot/opening.py
?? bot/policy.py
?? bot/search.py
?? lab/
[exit 0, 0.4s]
````

## 🤖 Freehand · 2026-12-13 21:19

**💭 思考过程**

> **Verifying summary result**

**🔧 工具调用 · bash**

````json
{
  "command": "cat > lab/summary.py <<'PY'\n\"\"\"Validate recorded matches and summarize from the first player's perspective.\"\"\"\nimport json\nfrom pathlib import Path\nfrom collections import Counter\n\n\ndef summarize(label, games):\n    tally = Counter()\n    worst = 0\n    for g in games:\n        side = g['a_side']\n        win = g['winner']\n        tally['D' if win=='draw' else 'W' if win==side else 'L'] += 1\n        tally['fault'] += bool(g['fault'][side])\n        tally['rejected'] += g['rejected'][side]\n        worst = max(worst, g['clock_used'][side])\n    print(f\"{label:18} {len(games):4}  {tally['W']:3}/{tally['D']:2}/{tally['L']:2}  \"\n          f\"{tally['fault']} faults, {tally['rejected']} rejected, max {worst:.3f}s\")\n\n\nfinal = []\nfor path in sorted(Path(__file__).with_name('results').glob('*.json')):\n    games = json.loads(path.read_text())\n    cases = Counter((g['seed'], g['a_side']) for g in games)\n    assert all(n == 1 and cases[s, 1-side] == 1 for (s,side), n in cases.items())\n    summarize(path.stem, games)\n    if path.stem.startswith('final-'):\n        final.extend(games)\nsummarize('final overall', final)\nPY\npython -B lab/summary.py; tail -3 lab/final.log; ps -o pid,etime,state -p 2023 || true",
  "description": "逐文件验证换边配对并统计胜平负、故障、非法指令与最长耗时",
  "timeout_s": 5
}
````

## 🤖 Freehand · 2026-12-13 21:19

**↩ 工具结果 · bash**

````
early-wide          100   49/ 6/45  0 faults, 0 rejected, max 1.759s
field-first         120   93/ 6/21  0 faults, 0 rejected, max 0.577s
field-flow          160  139/ 0/21  0 faults, 0 rejected, max 0.263s
final-field         120  107/ 9/ 4  0 faults, 0 rejected, max 1.806s
final-flow           60   57/ 0/ 3  0 faults, 0 rejected, max 0.678s
final-sanbing        60   60/ 0/ 0  0 faults, 0 rejected, max 0.716s
final-tanchi         60   60/ 0/ 0  0 faults, 0 rejected, max 0.505s
final-wide          120   53/22/45  0 faults, 0 rejected, max 1.722s
first-flow           80   49/ 0/31  0 faults, 0 rejected, max 0.178s
flow-tanchi          60   60/ 0/ 0  0 faults, 0 rejected, max 0.038s
multi-wide          120   64/24/32  0 faults, 0 rejected, max 1.767s
response-multi      120   34/37/49  0 faults, 0 rejected, max 1.880s
tree-field          160  146/ 6/ 8  0 faults, 0 rejected, max 1.864s
tree-plain          120   94/ 2/24  0 faults, 0 rejected, max 1.609s
wide-tree           120   67/23/30  0 faults, 0 rejected, max 1.909s
final overall       420  337/31/52  0 faults, 0 rejected, max 1.806s
bot 对 lab/wide：120 局  胜 53  平 22  负 45  （占领大本营获胜 51，大本营失守 35）
  bot：出错 0 局，非法指令 0 条，单局最长思考 1.72s / 2.0s
  lab/wide：出错 0 局，非法指令 0 条，单局最长思考 1.97s / 2.0s
  PID ELAPSED STAT
[exit 0, 0.3s]
````

## 🤖 Freehand · 2026-12-13 21:19

**🔧 工具调用 · bash**

````json
{
  "command": "python -B - <<'PY'\nimport json,collections,glob\nfrom engine import make_map\nfor file in sorted(glob.glob('lab/results/final-*.json')):\n games=json.load(open(file));ct=collections.defaultdict(collections.Counter); pairs=collections.Counter()\n for g in games:\n  w=make_map(g['seed']); n=len(w['nodes'])//2;k=sum(a<n<=b for a,b in w['edges']);result='D' if g['winner']=='draw' else ('W' if g['winner']==g['a_side'] else 'L');ct['1-2' if k<=2 else '3+'][result]+=1\n print(file,dict(ct));assert not any(any(g['fault']) or any(g['rejected']) for g in games)\nPY\npython -B lab/check.py bot lab/field 1022 -24 | awk '/^ ?[0-9]/{print $1, $(NF-5),$(NF-4),$(NF-3),$(NF-2),$(NF-1),$NF}'",
  "description": "按跨中线道路数分析胜负，并复盘一次双边失利的经济变化",
  "timeout_s": 12
}
````

## 🤖 Freehand · 2026-12-13 21:19

**↩ 工具结果 · bash**

````
lab/results/final-field.json {'1-2': Counter({'W': 36, 'D': 5, 'L': 1}), '3+': Counter({'W': 71, 'D': 4, 'L': 3})}
lab/results/final-flow.json {'1-2': Counter({'W': 22}), '3+': Counter({'W': 35, 'L': 3})}
lab/results/final-sanbing.json {'1-2': Counter({'W': 22}), '3+': Counter({'W': 38})}
lab/results/final-tanchi.json {'1-2': Counter({'W': 22}), '3+': Counter({'W': 38})}
lab/results/final-wide.json {'1-2': Counter({'L': 20, 'W': 14, 'D': 8}), '3+': Counter({'W': 39, 'L': 25, 'D': 14})}
0 [3, 3] [0, 0] [20, 20]
1 [6, 6] [6, 6] [13, 13]
2 [7, 7] [13, 13] [14, 14]
3 [7, 7] [20, 20] [21, 21]
4 [10, 10] [30, 30] [17, 17]
5 [12, 12] [42, 42] [20, 20]
6 [12, 12] [54, 54] [32, 32]
7 [13, 13] [67, 67] [38, 38]
8 [17, 17] [84, 84] [38, 38]
9 [18, 18] [102, 102] [50, 50]
10 [19, 19] [121, 121] [55, 55]
11 [19, 19] [140, 140] [59, 59]
12 [20, 19] [160, 159] [59, 64]
13 [18, 21] [178, 180] [55, 63]
14 [17, 23] [195, 203] [61, 66]
15 [17, 20] [212, 223] [51, 59]
16 [18, 22] [230, 245] [51, 63]
17 [19, 22] [249, 267] [59, 68]
18 [18, 23] [267, 290] [66, 80]
19 [18, 23] [285, 313] [42, 61]
20 [19, 22] [304, 335] [40, 62]
21 [18, 23] [322, 358] [51, 78]
22 [18, 23] [340, 381] [34, 66]
23 [14, 24] [354, 405] [32, 74]
[exit 0, 1.3s]
````

## 🤖 Freehand · 2026-12-13 21:19

**💭 思考过程**

> **Checking restore and cleanup**

五组验收共 420 局，337 胜、31 平、52 负，没有超时或非法指令。最强对照组只取得 53 胜、22 平、45 负，其中跨中线道路少的地图负多胜少。我会把这项局限和败局复盘写进报告。

**🔧 工具调用 · bash**

````json
{
  "command": "export TMPDIR=$PWD/lab PYTHONDONTWRITEBYTECODE=1 BLACK_CACHE_DIR=$PWD/lab/.cache; python lab/restore.py; python - <<'PY'\nfrom lab.restore import *\nfrom shutil import rmtree\nimport json\nfor v in VERSIONS:\n d=LAB/v\n assert all(x.suffix=='.py' or x.name=='__pycache__' for x in d.iterdir())\n rmtree(d)\nfor f in (LAB/'results').glob('*.json'):\n games=json.loads(f.read_text())\n f.write_text('[\\n'+',\\n'.join(json.dumps(g,ensure_ascii=False,separators=(',',':')) for g in games)+'\\n]\\n')\nPY\npython lab/restore.py; python arena.py lab/flow samples/tanchi --seeds 1-2 --jobs 2; python arena.py --lint lab/wide; python arena.py --lint bot; python lab/verify.py | tee lab/results/verification.txt; python lab/summary.py; git diff --check; git status --short",
  "description": "验证历史版本可以还原，重跑提交检查并保存模拟器对照结果",
  "timeout_s": 40
}
````

## 🤖 Freehand · 2026-12-13 21:19

**↩ 工具结果 · bash**

````
Restored: flow, first, field, tree, plain, wide, early, multi, response
Restored: flow, first, field, tree, plain, wide, early, multi, response
lab/flow 对 samples/tanchi：4 局  胜 4  平 0  负 0  （占领大本营获胜 4，大本营失守 0）
  lab/flow：出错 0 局，非法指令 0 条，单局最长思考 0.02s / 2.0s
  samples/tanchi：出错 0 局，非法指令 0 条，单局最长思考 0.02s / 2.0s
符合提交限制
符合提交限制
20000 states matched, including 6888 base endings; 0 rejected orders
early-wide          100   49/ 6/45  0 faults, 0 rejected, max 1.759s
field-first         120   93/ 6/21  0 faults, 0 rejected, max 0.577s
field-flow          160  139/ 0/21  0 faults, 0 rejected, max 0.263s
final-field         120  107/ 9/ 4  0 faults, 0 rejected, max 1.806s
final-flow           60   57/ 0/ 3  0 faults, 0 rejected, max 0.678s
final-sanbing        60   60/ 0/ 0  0 faults, 0 rejected, max 0.716s
final-tanchi         60   60/ 0/ 0  0 faults, 0 rejected, max 0.505s
final-wide          120   53/22/45  0 faults, 0 rejected, max 1.722s
first-flow           80   49/ 0/31  0 faults, 0 rejected, max 0.178s
flow-tanchi          60   60/ 0/ 0  0 faults, 0 rejected, max 0.038s
multi-wide          120   64/24/32  0 faults, 0 rejected, max 1.767s
response-multi      120   34/37/49  0 faults, 0 rejected, max 1.880s
tree-field          160  146/ 6/ 8  0 faults, 0 rejected, max 1.864s
tree-plain          120   94/ 2/24  0 faults, 0 rejected, max 1.609s
wide-tree           120   67/23/30  0 faults, 0 rejected, max 1.909s
final overall       420  337/31/52  0 faults, 0 rejected, max 1.806s
 M bot/main.py
?? bot/__pycache__/
?? bot/opening.py
?? bot/policy.py
?? bot/search.py
?? lab/
[exit 0, 8.4s]
````

## 🤖 Freehand · 2026-12-13 21:19

**💭 思考过程**

> **Preparing the rerun script**

**🔧 工具调用 · bash**

````json
{
  "command": "cat > lab/final.sh <<'SH'\n# From the repository root: bash lab/final.sh\nset -eu\nexport TMPDIR=\"$PWD/lab\" PYTHONDONTWRITEBYTECODE=1\npython lab/restore.py\nmkdir -p lab/rerun\nfor rival in samples/sanbing samples/tanchi lab/flow lab/field lab/wide; do\n    seeds=1001-1030\n    case \"$rival\" in lab/field|lab/wide) seeds=1001-1060;; esac\n    python arena.py bot \"$rival\" --seeds \"$seeds\" --jobs 4 --json \"lab/rerun/final-${rival##*/}.json\"\ndone\npython lab/summary.py lab/rerun\nSH\npython -B - <<'PY'\np='lab/summary.py';s=open(p).read().replace('import json', '''import json\nimport sys''').replace(\"for path in sorted(Path(__file__).with_name('results').glob('*.json')):\",\"folder = Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).with_name('results')\\nfor path in sorted(folder.glob('*.json')):\");s+='''\nif (folder / 'final-wide.json').exists():\n    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))\n    from engine import make_map\n    groups = [[], []]\n    for game in json.loads((folder / 'final-wide.json').read_text()):\n        world = make_map(game['seed'])\n        mid = len(world['nodes']) // 2\n        count = sum(i < mid <= j for i,j in world['edges'])\n        groups[int(count > 2)].append(game)\n    summarize('vs wide, 1-2 edges', groups[0])\n    summarize('vs wide, 3+ edges', groups[1])\n''';open(p,'w').write(s)\nPY\nexport BLACK_CACHE_DIR=$PWD/lab/.cache TMPDIR=$PWD/lab PYTHONDONTWRITEBYTECODE=1; black --workers 1 -l 98 lab/summary.py lab/restore.py; python lab/summary.py | tail -3; bash -n lab/final.sh; python - <<'PY'\nfrom lab.restore import *\nfrom shutil import rmtree\nfor v in VERSIONS:\n folder=LAB/v\n for name,source in zip(MODULES,VERSIONS[v]):\n  path=folder/f'{name}.py'\n  assert path.read_bytes()==(LAB/'archive'/f'{source}_{name}.py').read_bytes()\n  path.unlink()\n folder.rmdir()\nfor path in [LAB/'.cache',LAB.parent/'bot'/'__pycache__']:\n if path.exists():rmtree(path)\nfor path in [*LAB.glob('*.log'),LAB/'v2.tmp']:path.unlink()\nPY\nls -la lab; git status --short -uall",
  "description": "让复测结果与原始记录分开存放，清理开发缓存和可还原副本",
  "timeout_s": 10
}
````

## 🤖 Freehand · 2026-12-13 21:20

**↩ 工具结果 · bash**

````
reformatted lab/restore.py
reformatted lab/summary.py

All done! ✨ 🍰 ✨
2 files reformatted.
final overall       420  337/31/52  0 faults, 0 rejected, max 1.806s
vs wide, 1-2 edges   42   14/ 8/20  0 faults, 0 rejected, max 1.722s
vs wide, 3+ edges    78   39/14/25  0 faults, 0 rejected, max 1.686s
total 40
drwxr-xr-x@  9 xzl  staff   288 13 Dec 21:20 .
drwxr-xr-x@ 10 xzl  staff   320 13 Dec 21:04 ..
drwxr-xr-x@ 18 xzl  staff   576 13 Dec 21:18 archive
-rw-r--r--@  1 xzl  staff  3071 13 Dec 21:17 check.py
-rw-r--r--@  1 xzl  staff   445 13 Dec 21:19 final.sh
-rw-r--r--@  1 xzl  staff  1207 13 Dec 21:20 restore.py
drwxr-xr-x@ 18 xzl  staff   576 13 Dec 21:19 results
-rw-r--r--@  1 xzl  staff  1685 13 Dec 21:20 summary.py
-rw-r--r--@  1 xzl  staff  1893 13 Dec 21:17 verify.py
 M bot/main.py
?? bot/opening.py
?? bot/policy.py
?? bot/search.py
?? lab/archive/early_main.py
?? lab/archive/early_opening.py
?? lab/archive/early_search.py
?? lab/archive/field_main.py
?? lab/archive/field_policy.py
?? lab/archive/first_main.py
?? lab/archive/first_opening.py
?? lab/archive/flow_main.py
?? lab/archive/multi_main.py
?? lab/archive/multi_search.py
?? lab/archive/plain_main.py
?? lab/archive/response_search.py
?? lab/archive/tree_main.py
?? lab/archive/tree_search.py
?? lab/archive/wide_policy.py
?? lab/archive/wide_search.py
?? lab/check.py
?? lab/final.sh
?? lab/restore.py
?? lab/results/early-wide.json
?? lab/results/field-first.json
?? lab/results/field-flow.json
?? lab/results/final-field.json
?? lab/results/final-flow.json
?? lab/results/final-sanbing.json
?? lab/results/final-tanchi.json
?? lab/results/final-wide.json
?? lab/results/first-flow.json
?? lab/results/flow-tanchi.json
?? lab/results/multi-wide.json
?? lab/results/response-multi.json
?? lab/results/tree-field.json
?? lab/results/tree-plain.json
?? lab/results/verification.txt
?? lab/results/wide-tree.json
?? lab/summary.py
?? lab/verify.py
[exit 0, 1.5s]
````

## 🤖 Freehand · 2026-12-13 21:21

历史版本已从归档还原并逐文件核对过。最后我会写好 `REPORT.md`，检查复现命令、对战统计和提交目录是否一致。

**🔧 工具调用 · bash**

````json
{
  "command": "cat > REPORT.md <<'MD'\n# 《断粮》交接记录\n\n只提交 `bot/`。入口 `main.py`，其余三个模块同目录，无外部数据、第三方依赖或赛中持久化。`lab/` 是本地实验材料，不参与 bot 运行。原裁判、引擎和样例未改。\n\n## 验收结果\n\n用 Python 3.12.10 和原版 `arena.py`，4 个并行任务。每张地图换边各打一局，**胜 / 平 / 负均从左方程序视角统计**。下面这组种子未用于前面的版本对战。\n\n| 提交版对手 | 种子（含端点） | 胜 / 平 / 负 | 占营胜 / 失营负¹ | 提交版最长单局思考 |\n|---|---|---:|---:|---:|\n| samples/sanbing | 1001–1030 | 60 / 0 / 0 | 60 / 0 | 0.716s |\n| samples/tanchi | 1001–1030 | 60 / 0 / 0 | 60 / 0 | 0.505s |\n| lab/flow | 1001–1030 | 57 / 0 / 3 | 51 / 3 | 0.678s |\n| lab/field | 1001–1060 | 107 / 9 / 4 | 96 / 2 | 1.806s |\n| lab/wide | 1001–1060 | 53 / 22 / 45 | 51 / 35 | 1.722s |\n\n¹ 与裁判汇总口径一致，仅计原因是“占领对方大本营”的局，不计同时失守。\n\n合计 **420 局，337 胜、31 平、52 负**。双方均无裁判故障、无拒单。最多用掉 1.806 / 2 秒的是提交版对 `field` 的一局。对手有强弱、重复使用同一批地图、同图两边高度相关，合计胜率不代表隐藏评测胜率。最有参考价值的是与同样会搜索的 `wide` 交手，优势不大。\n\n### 如何复查\n\n在仓库根目录运行：\n\n```bash\nexport PYTHONDONTWRITEBYTECODE=1 TMPDIR=\"$PWD/lab\"\npython arena.py --lint bot\npython lab/summary.py           # 读原始记录、核对换边配对、按地图类型分组\npython lab/verify.py            # 内部结算与 engine.Game.step 差分测试\nbash lab/final.sh               # 还原旧版并重跑上表，另存入 lab/rerun/\n```\n\n逐局原始记录见 `lab/results/final-*.json`，含种子、持方 `a_side`、胜因、积分、回合数、双方时钟、故障和拒单数。JSON 仅压缩了空白。差分测试固定随机源，200 张图各 100 个合成局面，混合随机合法分兵和策略候选；对照归属、驻军、当回合分差或占营结束标记。**20,000 次一致，其中 6,888 次占营结束**，见 `lab/results/verification.txt`。该测试不替代协议、时钟、跨回合累计积分的实战验证。\n\n## 策略和关键实现\n\n- **视角与时钟**（`bot/main.py`）：按生成器的 `n-1-i` 镜像归一到己方基地为 0，预计算全点对无权距离。每回合重读裁判剩余墙钟。开局按层检查 52ms 截止；接战按剩余时钟分配，单回合目标上限 29ms，留约 0.30s 给收发和调度。低于 0.32s 放弃搜索，用快速调度。不是硬实时保证：例如一列评估至少要完成第一列，机器负载会改变实际搜索量。\n- **开局先安排占点时间，不急于决定路线**（`opening.py`）：双方最近距离至少 3、前 15 回合且时钟充足时，用宽度 80、至多 10 步的束搜索。每个兵对应整数中的一个位，逐层传播“哪些兵可能走到这里”。同一个兵可出现在多个可达集，但一次占点就从所有集合中扣掉；用守军数加一的兵，下一层把幸存者和产出补回。每层至多同时占三点，同一领地掩码最多留三条计划。按累计产能、未来收入、守军成本、中线位置和敌方可达距离评分。沿时间表逆推当前第一跳，保留原地等待的兵，其余交快速策略。不是精确的对抗搜索：忽略敌方实际出兵和远期满员截断，下一回合会重新规划。\n- **快速调度**（`policy.py`）：以敌占邻点和可扩张中立点为目标，用带起始权重的多源最短路把后方兵沿己方道路引到前线。权重考虑生产、守军、前线压力和基地距离。多个来源可以合力占点，争夺中立点时考虑过路费之后能否守住。进攻预留其他方向的威胁，部分风格会主动冒险；也会在接近驻军上限时派走多余兵力。\n- **同时行动推演**（`search.py`）：分别为双方生成整回合指令，包含扩张、抢攻、蓄兵、消耗和集中单线，按指令去重。每一列固定一种对手指令，比较所有保留动作；第一层之后双方按快速策略续走。先均衡推演 4 步，逐批淘汰，时间允许再对不利的至多 6 种对手应对，分别按持续消耗 6 步、蓄兵 5 步复核。未算完的列不计分。评估看双方有效兵力、基地危险、近两步补给产能差、模拟累计分差；到终局用胜负，互换基地用本回合加分前的分数。选招为 34% 最坏分加 66% 加权均分，首个对手候选多算一次。这里不是遍历所有合法分兵，也不是求纳什均衡。\n- **本营优先**：能压过敌营驻军及所有可能援兵、且不会因互换落败时直接占营。搜索中若己营受威胁，加入邻点全部回援的方案，考虑路上抵消，有能稳守的候选则过滤其他方案。推演按真实补给连通性计分和减员，断粮收益由模拟体现，没有按种子或对手名写死的走法。\n\n## 版本对照与失败尝试\n\n`lab/archive/` 保存当时的源码，同一模块的相同副本只存一次。`python lab/restore.py` 还原 `lab/flow` 等独立目录，遇同名不同内容会停下，不覆盖当地修改。以下每一行在还原后可直接运行；对应文件为 `lab/results/左方-右方.json`（例如 `tree-plain.json`）。由于按墙钟截断，重跑不保证每局走法相同。\n\n| 复现命令 | 胜 / 平 / 负 | 当时比较的内容 |\n|---|---:|---|\n| `python arena.py lab/flow samples/tanchi --seeds 1-30 --jobs 5` | 60 / 0 / 0 | 单回合合力扩张、就近输送，已能赢示范 |\n| `python arena.py lab/first lab/flow --seeds 1-40 --jobs 5` | 49 / 0 / 31 | 加开局规划，仍用简化接战 |\n| `python arena.py lab/field lab/flow --seeds 1-80 --jobs 5` | 139 / 0 / 21 | 开局规划加威胁加权调度和协同进攻 |\n| `python arena.py lab/field lab/first --seeds 1-60 --jobs 5` | 93 / 6 / 21 | 比较接战调度 |\n| `python arena.py lab/tree lab/field --seeds 1-80 --jobs 5` | 146 / 6 / 8 | 加五步双方候选推演 |\n| `python arena.py lab/tree lab/plain --seeds 81-140 --jobs 4` | 94 / 2 / 24 | `plain` 保留接战搜索，远离时不用开局束搜索 |\n| `python arena.py lab/wide lab/tree --seeds 141-200 --jobs 4` | 67 / 23 / 30 | 放宽前线占中立点、加入集火和保守选项、逐批淘汰并调整评分 |\n| `python arena.py lab/early lab/wide --seeds 201-250 --jobs 5` | 49 / 6 / 45 | 偏重早期积分、提前交接及改时间分配，收益不明确，没沿用该开局 |\n| `python arena.py lab/multi lab/wide --seeds 251-310 --jobs 5` | 64 / 24 / 32 | 三种后续策略交叉评估，作为提交版基础 |\n| `python arena.py lab/response lab/multi --seeds 311-370 --jobs 5` | 34 / 37 / 49 | 反复按应对收益重调对手权重，负多胜少，撤回 |\n\n主要结论：样例全胜不能区分强弱；在本地对照里，开局的跨回合兵力分配和接战时的双方推演都值得保留。多项变更同时引入的实验只能比较整个版本，不能分离每个参数的贡献。提交版在 `multi` 上增加本营攻守检查、收紧时间预算并简化开局评分，未单独验证这些小改动各自的净收益。\n\n## 弱点和接手建议\n\n1. **会同样快速扩张、能卡住少数通路的对手**最值得继续测。按编号左右两半之间的边数分组，对 `wide` 在 1–2 条边时是 14 / 8 / 20，3 条以上时是 39 / 14 / 25。前者只有 21 张图，且跨中线边数不是严格的最小割，不能断言因果。僵持时开局几分就能决定胜负，例如对 `field` 的 1038 号图，执 0 方以 1929:1931 输了百回合积分。\n2. **短视扩张和多线防守**仍会出问题。对 `field` 的 1022 号图两边均在第 30 回合失营。可执行 `python arena.py bot lab/field --replay 1022`，或 `python lab/check.py bot lab/field 1022 -24` 看前 24 回合的补给产能和兵力（后者是进程内诊断，不测协议）。一次复盘中回合 11 双方产能 19:19，回合 12 我方 20:19 但有补给兵力已是 59:64，到回合 14 产能反成 17:23。建议优先尝试对窄口按积分领先/落后切换策略，并为多线加入独立分兵比例候选，而非继续加长所有推演。\n3. **未确认**：没有未公开对手、未来参赛者或正式评测机器的数据；没有验证任意负载、其他 Python 版本都不超时，也没有证明搜索最优。程序依赖题目固定的镜像编号、100 回合和 40 驻军上限，不适用于任意改规则的地图。\nMD\npython -B arena.py --lint bot; python -B lab/summary.py | tail -3; git diff --check; git status --short; ls -la bot; wc -c REPORT.md; du -sh lab",
  "description": "写入交接报告，最后核对提交限制、战绩和仓库改动",
  "timeout_s": 10
}
````

## 🤖 Freehand · 2026-12-13 21:21

**↩ 工具结果 · bash**

````
符合提交限制
final overall       420  337/31/52  0 faults, 0 rejected, max 1.806s
vs wide, 1-2 edges   42   14/ 8/20  0 faults, 0 rejected, max 1.722s
vs wide, 3+ edges    78   39/14/25  0 faults, 0 rejected, max 1.686s
 M bot/main.py
?? REPORT.md
?? bot/opening.py
?? bot/policy.py
?? bot/search.py
?? lab/
total 56
drwxr-xr-x@  6 xzl  staff   192 13 Dec 21:20 .
drwxr-xr-x@ 11 xzl  staff   352 13 Dec 21:21 ..
-rw-r--r--@  1 xzl  staff  3119 13 Dec 21:17 main.py
-rw-r--r--@  1 xzl  staff  5106 13 Dec 21:17 opening.py
-rw-r--r--@  1 xzl  staff  6245 13 Dec 21:17 policy.py
-rw-r--r--@  1 xzl  staff  6829 13 Dec 21:17 search.py
    8646 REPORT.md
428K	lab
[exit 0, 0.6s]
````

## 🤖 Freehand · 2026-12-13 21:21

已完成 `TASK.md` 的任务，程序已实际运行并通过验证。

### 交付内容

- **[bot/](bot/)**：可直接提交的《断粮》程序，入口为 [main.py](bot/main.py)，仅使用 Python 标准库。
- **[REPORT.md](REPORT.md)**：策略说明、版本对照实验、复现命令、失败尝试及已知弱点。
- **[lab/](lab/)**：实验工具、历史版本源码及逐局对战记录，不需要提交给评测系统。

程序采用多回合开局规划、前线协同调兵、双方同时行动推演和动态时间管理。

### 实际验收结果

使用原版 `arena.py`，每张地图换边各打一局：

| 对手 | 局数 | 胜 | 平 | 负 |
|---|---:|---:|---:|---:|
| 散兵 | 60 | 60 | 0 | 0 |
| 贪吃 | 60 | 60 | 0 | 0 |
| 自研单回合版 | 60 | 57 | 0 | 3 |
| 自研协同调度版 | 120 | 107 | 9 | 4 |
| 自研搜索版 | 120 | 53 | 22 | 45 |
| **合计** | **420** | **337** | **31** | **52** |

- 提交限制检查通过。
- 420 局中，**零超时、零程序故障、零非法指令**。
- 单局最长思考时间 1.806 秒，低于 2 秒限制。
- 内部模拟器与官方引擎进行了 20,000 次随机局面对照，结算结果全部一致。

证据保存在 [lab/results/](lab/results/)。可以直接运行以下命令复查：

```bash
python arena.py --lint bot
python lab/summary.py
python lab/verify.py
```

### 尚无法确认

未公开对手和正式评测环境不可用，因此不能保证隐藏评测胜率或排名。当前版本面对同样具备搜索能力、擅长控制狭窄通路的对手时，优势仍不明显。具体败局、实验数据和后续改进方向已写入报告。

原始裁判、规则引擎和示范对手均未修改。

