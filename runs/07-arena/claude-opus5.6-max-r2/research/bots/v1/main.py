"""《断粮》bot 入口：收发协议与思考时间分配。决策在 brain.py，参数在 weights.py。"""
import json
import sys
from time import perf_counter

import brain
from weights import EVAL, POLICY

RESERVE = 0.25      # 始终留着不用的思考时间（秒），防止机器抖动导致超时
PANIC = 0.12        # 剩余时间低于这个值时只用启发式策略
KEY_TURNS = 40      # 胜负基本在前 40 回合决定，时间向这一段倾斜
LATE_WEIGHT = 0.35
MAX_TURN = 0.075    # 单回合上限


def budget(turn, clock):
    """这一回合可用的思考时间。"""
    weight = 1.0 if turn < KEY_TURNS else LATE_WEIGHT
    rest = max(KEY_TURNS - turn, 0) + LATE_WEIGHT * (100 - max(turn, KEY_TURNS))
    return min(MAX_TURN, max(0.0, clock - RESERVE) * weight / max(rest, 3.0) * 1.25)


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
            owner, troops, turn, clock = msg["owner"], msg["troops"], msg["turn"], msg["clock"]
            try:
                if clock < PANIC:
                    orders = bot.quick(me, owner, troops, turn)
                else:
                    b = budget(turn, clock)
                    orders = bot.act(me, owner, troops, msg["points"], turn, (10 ** 9, 10 ** 9), (start + 0.35 * b, start + b))
                orders = legal(orders, owner, troops, me, bot.adj)
            except Exception as error:  # 宁可这一回合少下令，也不能让进程退出
                sys.stderr.write(f"turn {turn}: {error!r}\n")
                orders = []
            send({"orders": orders})
        else:
            break


main()
