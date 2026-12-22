"""《断粮》bot 入口：收发 JSON、管理思考时间。

一回合的流程：策略网络给出首选方案 -> 与几种启发式方案一起做浅层推演 -> 价值网络挑最好的 -> 安全层兜底。
思考时间不够时依次降级：少推演、只用网络、只用启发式。僵持局里局面会原样重复，这时沿用当时的方案，省下时间。
"""
import json
import sys
import time

from brain import Brain, Plans, load
from search import Searcher
from tactics import guard, quick
from weights import NETS, VALUE

SPEND = 1.45        # 整局计划用掉的思考时间（秒），上限 2 秒
WEIGHT = [2.5 if t < 20 else 1.5 if t < 40 else 1.0 for t in range(100)]   # 胜负多半在前几十回合定下，时间向前倾斜
AHEAD = [sum(WEIGHT[t:]) for t in range(100)]
MOST = 0.045        # 单回合上限（秒）
FLOOR = 0.25        # 剩余时间低于这个数就只走启发式，留给偶发的系统卡顿
LAST = 4            # 最后几回合直接推演到终局，不沿用旧方案


class Bot:
    def __init__(self, init, nets, vnets, clock=time.perf_counter):
        self.now = clock
        self.total = init.get("clock", 2.0)
        self.brain = Brain(init, nets)
        self.search = Searcher(self.brain, vnets, clock)
        self.net_cost = 0.006        # 一次策略网络推理的估计耗时
        self.memo = {}               # 局面 -> [出现次数, 方案]

    def play(self, msg, start):
        turn, owner, troops, points = msg["turn"], msg["owner"], msg["troops"], msg["points"]
        brain, left = self.brain, msg["clock"]
        me = brain.me
        spare = left - (self.total - SPEND)          # 计划内还剩多少
        short = left < FLOOR + 2 * self.net_cost
        key = (tuple(owner), tuple(troops))
        old = self.memo.get(key)
        if old:
            old[0] += 1
            # 同一局面已经想过两次：积分领先就维持现状；否则继续找突破口，除非时间不够
            if turn < 100 - LAST and (short or old[0] > 2 and points[me] > points[1 - me]):
                return old[1]
        if short:
            return self.search.cheap(turn, owner, troops, guard)
        # 先给剩余回合的网络推理留足时间，再把其余的按权重分给搜索；前面没用完的自动滚给后面的回合
        extra = max(0.0, spare - self.net_cost * (100 - turn))
        limit = min(MOST, self.net_cost + extra * WEIGHT[turn] / AHEAD[turn])
        t = self.now()
        net = Plans(brain, turn, owner, troops, points, me)
        self.net_cost += 0.2 * (self.now() - t - self.net_cost)
        orders = self.search.choose(turn, owner, troops, points, net, guard, start + limit)
        self.memo[key] = [old[0] if old else 1, orders]
        return orders


def main():
    nets, vnets = load(NETS, "policy"), load(VALUE, "value")
    bot = None
    for line in sys.stdin:
        start = time.perf_counter()
        msg = json.loads(line)
        if msg["type"] == "init":
            bot = Bot(msg, nets, vnets)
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
