"""断粮参赛程序。"""

import json
import sys
from time import perf_counter

import battle
import opening
import strategy


def distances(adj, starts):
    queue = list(starts)
    dist = [99] * len(adj)
    for i in queue:
        dist[i] = 0
    for u in queue:
        for v in adj[u]:
            if dist[v] == 99:
                dist[v] = dist[u] + 1
                queue.append(v)
    return dist


class Bot:
    def __init__(self, msg):
        self.side = msg["you"]
        self.turns = msg["turns"]
        self.cap = msg["cap"]
        self.bases = msg["bases"]
        self.home = msg["bases"][self.side]
        self.away = msg["bases"][1 - self.side]
        self.value = [node["value"] for node in msg["nodes"]]
        self.nodes = range(len(self.value))
        self.adj = [[] for _ in self.nodes]
        for a, b in msg["edges"]:
            self.adj[a].append(b)
            self.adj[b].append(a)
        self.neighbors = [set(row) for row in self.adj]
        self.dist = [distances(self.adj, [i]) for i in self.nodes]
        ours = self.dist[self.home]
        theirs = self.dist[self.away]
        self.zone = {i for i in self.nodes if ours[i] <= theirs[i]}
        self.bonus = [max(0, 3 + ours[i] - theirs[i]) * 1.8 for i in self.nodes]
        self.schedule = []
        self.cache = {}

    def play(self, msg):
        turn = msg["turn"]
        owner = msg["owner"]
        troops = msg["troops"]
        me = self.side
        if turn == 0:
            self.schedule = opening.plan(self, troops, perf_counter() + 0.25)
        if turn < len(self.schedule):
            orders = self.schedule[turn]
            if self.can_follow(orders, owner, troops):
                return orders
            self.schedule = []
        if self.turns - turn <= 12:
            return self.command(msg)
        # 无接触变化的僵持局面经常重复。
        gap = msg["points"][me] - msg["points"][1 - me]
        key = (tuple(owner), tuple(troops), gap > 0, gap < 0)
        if key not in self.cache:
            self.cache[key] = self.command(msg)
        return self.cache[key]

    def can_follow(self, orders, owner, troops):
        """敌军已能攻击己方或本轮目标时，转为双方同时出兵的推演。"""
        threatened = {
            v
            for u in self.nodes
            if owner[u] != -1 and owner[u] != self.side
            for v in self.adj[u]
        }
        if any(owner[v] == self.side for v in threatened):
            return False
        left = troops.copy()
        for u, v, n in orders:
            if owner[u] != self.side or v in threatened or left[u] < n:
                return False
            left[u] -= n
        return True

    def command(self, msg):
        owner = msg["owner"]
        troops = msg["troops"]
        self.empty = [i for i, p in enumerate(owner) if p < 0]
        gap = msg["points"][0] - msg["points"][1]
        remaining = self.turns - msg["turn"] - 1
        weights = strategy.importance(self, owner, 0) | strategy.importance(
            self, owner, 1
        )
        sides = [strategy.Front(self, owner, troops, p, weights) for p in (0, 1)]
        me = self.side
        ours = sides[me]
        if msg["clock"] < 0.25:
            return ours.actions()
        replies = [battle.prepare(troops, plan) for plan in sides[1 - me].candidates()]
        ranked = []
        deadline = perf_counter() + min(
            0.024, (msg["clock"] - 0.25) / (remaining + 1) * 0.87
        )
        seen = set()

        # 先比较全局方案，再围绕最好的一个做局部改动。
        for phase in range(2):
            if phase == 0:
                plans = ours.candidates()
            else:
                plans = ours.refine(ranked[0][1])
            for moves in plans:
                key = tuple(sorted(moves))
                if key in seen:
                    continue
                seen.add(key)
                plan = battle.prepare(troops, moves)
                scores = []
                outcomes = []
                for reply in replies:
                    first, second = (reply, plan) if me else (plan, reply)
                    outcome = battle.step(self, owner, troops, first, second)
                    outcomes.append(outcome)
                    value = battle.score(self, outcome, gap, remaining)
                    scores.append(-value if me else value)
                ranked.append((rating(scores), moves, outcomes, scores))
                if perf_counter() >= deadline:
                    break
            ranked.sort(key=lambda row: -row[0])
            if perf_counter() >= deadline:
                break
        best, choice, _, _ = ranked[0]
        if not remaining or len(ranked) == 1 or best >= 9999:
            return choice
        return self.look_ahead(ranked, deadline, gap, remaining)

    def look_ahead(self, ranked, deadline, gap, remaining):
        """只比较已完成整行评估的方案，超时时至少有一层的答案。"""
        best, choice, _, _ = ranked[0]
        new_best = -float("inf")
        cache = {}
        for immediate, moves, outcomes, scores in ranked[:5]:
            if immediate < best - 17 or perf_counter() >= deadline:
                break
            values = []
            for outcome, score in zip(outcomes, scores):
                if outcome[3]:
                    values.append(score)
                    continue
                key = (tuple(outcome[0]), tuple(outcome[1]))
                if key not in cache:
                    cache[key] = self.next_value(outcome, gap, remaining - 1)
                values.append(0.52 * score + 0.48 * cache[key])
                if perf_counter() >= deadline:
                    break
            if len(values) != len(scores):
                break
            estimate = rating(values)
            if estimate > new_best:
                new_best = estimate
                choice = moves
        return choice

    def next_value(self, outcome, gap, remaining):
        owner, troops, income, _ = outcome
        gap += income[0] - income[1]
        options = []
        for p in (0, 1):
            front = strategy.Front(self, owner, troops, p, {})
            plans = {
                tuple(front.actions(True, "attack")),
                tuple(front.actions(True, "hold")),
                tuple(front.actions(False, "cover")),
            }
            options.append([battle.prepare(troops, moves) for moves in plans])
        me = self.side
        best = -float("inf")
        for plan in options[me]:
            scores = []
            for reply in options[1 - me]:
                first, second = (reply, plan) if me else (plan, reply)
                state = battle.step(self, owner, troops, first, second)
                value = battle.score(self, state, gap, remaining)
                scores.append(-value if me else value)
            best = max(best, rating(scores))
        return max(-300, min(300, best))


def rating(scores):
    """在最坏情况与对各候选应手的平均收益之间折中。"""
    return min(scores) * 0.4 + sum(scores) / len(scores) * 0.6


def main():
    for line in sys.stdin:
        msg = json.loads(line)
        if msg["type"] == "init":
            bot = Bot(msg)
            reply = {"ready": True}
        elif msg["type"] == "turn":
            reply = {"orders": bot.play(msg)}
        else:
            return
        print(json.dumps(reply), flush=True)


if __name__ == "__main__":
    main()
