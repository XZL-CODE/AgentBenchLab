"""《断粮》bot 入口：收发 JSON、管理思考时间。

一回合的流程：策略网络给出首选方案 -> 与几种启发式方案一起做浅层推演 -> 价值网络挑最好的 -> 安全层兜底。
思考时间不够时依次降级：少推演、只用网络、只用启发式。
"""
import json
import sys
import time

from brain import Brain, Net, Plans
from search import Searcher
from tactics import guard, quick
from weights import NETS, VALUE

SPEND = 1.40        # 整局计划用掉的思考时间（秒），上限 2 秒
FLOOR = 0.25        # 剩余时间低于这个数就只走轻量启发式，留给偶发的系统卡顿


class Bot:
    def __init__(self, init, nets, vnet, clock=time.perf_counter):
        self.now = clock
        self.total = init.get("clock", 2.0)
        self.brain = Brain(init, nets)
        self.search = Searcher(self.brain, vnet, clock)
        self.net_cost = 0.006        # 一次策略网络推理的估计耗时

    def play(self, msg, start):
        turn, owner, troops, points = msg["turn"], msg["owner"], msg["troops"], msg["points"]
        brain, left = self.brain, msg["clock"]
        me = brain.me
        spare = left - (self.total - SPEND)          # 计划内还剩多少
        if left < FLOOR + 2 * self.net_cost:
            return guard(brain, owner, troops, quick(brain, turn, owner, troops, me), me)
        # 前面的回合多给一些：多数对局在 60 回合内结束，但也要留够打满 100 回合的量
        limit = max(0.0, spare) * 1.7 / (100 - turn + 8)
        t = self.now()
        net = Plans(brain, turn, owner, troops, points, me)
        self.net_cost += 0.2 * (self.now() - t - self.net_cost)
        return self.search.choose(turn, owner, troops, points, net, guard, start + limit)


def main():
    nets, vnet = [Net(spec) for spec in NETS], Net(VALUE[0], "value")
    bot = None
    for line in sys.stdin:
        start = time.perf_counter()
        msg = json.loads(line)
        if msg["type"] == "init":
            bot = Bot(msg, nets, vnet)
            reply = {"ready": True}
        elif msg["type"] == "turn":
            try:
                orders = bot.play(msg, start)
            except Exception as error:   # 宁可走一步简单的，也不能让进程退出
                print(repr(error), file=sys.stderr)
                orders = quick(bot.brain, msg["turn"], msg["owner"], msg["troops"], bot.brain.me)
            reply = {"orders": orders}
        else:
            break
        sys.stdout.write(json.dumps(reply) + "\n")
        sys.stdout.flush()


if __name__ == "__main__":
    main()
