"""《断粮》bot 入口：收发协议与思考时间分配。决策在 brain.py，参数在 weights.py。"""
import json
import sys
from time import perf_counter

import brain
from weights import EVAL, POLICY

RESERVE = 0.70       # 始终留着不用的思考时间（秒）。实测虚拟机偶有数百毫秒的整体停顿，而搜索约 30 毫秒就接近饱和，多留余量很划算
MIN_SEARCH = 0.003   # 分到的时间比这还少就不搜索，直接用启发式策略（约 0.2 毫秒）
MAX_TURN = 0.075     # 单回合上限
# 时间分配：(回合上界, 权重)。首次接触多在第 8~16 回合，胜负大多在 25 回合前就定了，思考时间向前倾斜
PHASES = ((24, 1.0), (45, 0.5), (100, 0.2))
FOE_SHARE = 0.35     # 其中多少用来替对手找应对
# 推演深度随算力走：(这一回合大约能推演的步数, 推演回合数)。步数按上一回合实测的速度折算
DEPTH = ((380, 6), (220, 5), (0, 4))


def share(turn):
    for hi, w in PHASES:
        if turn < hi:
            return w
    return PHASES[-1][1]


REST = [sum(share(k) for k in range(t, 100)) for t in range(100)]


def budget(turn, clock):
    """这一回合可用的思考时间。按剩余时间动态分配，所以慢机器上会自动少算。"""
    return min(MAX_TURN, max(0.0, clock - RESERVE) * share(turn) / max(REST[min(turn, 99)], 2.0) * 1.25)


def send(obj):
    sys.stdout.write(json.dumps(obj, separators=(",", ":")) + "\n")
    sys.stdout.flush()


def legal(orders, owner, troops, me, adj):
    """最后一道保险：只发出合规的指令。"""
    left = list(troops)
    good = []
    for s, d, n in orders:
        n = min(int(n), left[s])
        if owner[s] == me and d in adj[s] and n >= 1:
            left[s] -= n
            good.append([s, d, n])
    return good


def main():
    bot = None
    me = 0
    for line in sys.stdin:
        start = perf_counter()
        msg = json.loads(line)
        kind = msg.get("type")
        if kind == "init":
            me = msg["you"]
            bot = brain.build(msg["nodes"], msg["edges"], msg["bases"], POLICY, EVAL)
            send({"ready": True})
        elif kind == "turn":
            owner, troops, turn = msg["owner"], msg["troops"], msg["turn"]
            try:
                b = budget(turn, msg["clock"])
                if b < MIN_SEARCH:
                    orders = bot.quick(me, owner, troops, turn)
                else:
                    steps = b / bot.step_time
                    bot.H = next(h for need, h in DEPTH if steps >= need)
                    orders = bot.act(me, owner, troops, msg["points"], turn, (10 ** 9, 10 ** 9), (start + FOE_SHARE * b, start + b))
                orders = legal(orders, owner, troops, me, bot.adj)
            except Exception as error:  # 宁可这一回合少下令，也不能让进程退出
                sys.stderr.write(f"turn {turn}: {error!r}\n")
                orders = []
            send({"orders": orders})
        else:
            break


main()
