"""断粮参赛程序。"""

import json
import sys
from time import perf_counter

import opening
import battle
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

    def play(self, msg):
        turn = msg["turn"]
        owner = msg["owner"]
        troops = msg["troops"]
        me = self.side
        if turn == 0:
            self.schedule = opening.plan(self, troops, perf_counter() + 0.25)
        enemy_dist = distances(self.adj, [i for i in self.nodes if owner[i] == 1 - me])
        if turn < len(self.schedule):
            orders = self.schedule[turn]
            if all(enemy_dist[i] > 1 for i in self.nodes if owner[i] == me):
                if not any(enemy_dist[v] == 1 and owner[v] < 0 for _, v, _ in orders):
                    return orders
            self.schedule = []
        return self.command(msg)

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
        if msg["clock"] < 0.12:
            return ours.actions()
        replies = [battle.prepare(troops, plan) for plan in sides[1 - me].candidates()]
        best = -float("inf")
        deadline = perf_counter() + (msg["clock"] - 0.1) / (remaining + 1) * 1.3
        seen = set()

        def choices():
            yield from ours.candidates()
            yield from ours.refine(choice)

        for moves in choices():
            key = tuple(sorted(moves))
            if key in seen:
                continue
            seen.add(key)
            plan = battle.prepare(troops, moves)
            scores = []
            for reply in replies:
                first, second = (reply, plan) if me else (plan, reply)
                outcome = battle.step(self, owner, troops, first, second)
                value = battle.score(self, outcome, gap, remaining)
                scores.append(-value if me else value)
            rating = min(scores) * 0.4 + sum(scores) / len(scores) * 0.6
            if rating > best:
                best = rating
                choice = moves
            if perf_counter() >= deadline:
                break
        return choice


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
