"""断粮参赛程序。"""

import json
import sys
from time import perf_counter

import opening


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
            if all(enemy_dist[i] > 2 for i in self.nodes if owner[i] == me):
                return orders
            self.schedule = []
        return self.command(owner, troops, enemy_dist)

    def command(self, owner, troops, enemy_dist):
        me = self.side
        adj = self.adj
        ours = [i for i in self.nodes if owner[i] == me]
        border = {j for i in ours for j in adj[i] if owner[j] != me}
        left = troops.copy()
        orders = []
        targets = {}
        for j in border:
            sources = [s for s in adj[j] if owner[s] == me]
            power = sum(troops[s] for s in sources)
            enemy = sum(troops[s] for s in adj[j] if owner[s] == 1 - me)
            if j == self.away and power > troops[j] + enemy:
                return [(s, j, troops[s]) for s in sources if troops[s]]
            if owner[j] < 0:
                priority = (self.value[j] + 1) * 6 / (troops[j] + 2)
                priority += 3 / enemy_dist[j]
            else:
                priority = 4 + self.value[j] * 0.6
                if j == self.away:
                    priority += 15
            targets[j] = priority, sources, power, enemy

        def send(u, v, count):
            if count:
                orders.append((u, v, count))
                left[u] -= count

        for j in sorted(border, key=lambda i: -targets[i][0]):
            priority, sources, power, enemy = targets[j]
            if owner[j] >= 0:
                continue
            need = max(enemy, troops[j]) + 1
            safe = [s for s in sources if enemy_dist[s] > 1]
            if sum(left[s] for s in safe) >= need:
                for s in sorted(safe, key=lambda i: -enemy_dist[i]):
                    count = min(need, left[s])
                    send(s, j, count)
                    need -= count
                if enemy_dist[j] >= 3:
                    targets[j] = (0.1, sources, power, enemy)

        # 后方沿己方连通路径向目标集结。
        best = {}
        for target, (priority, sources, power, enemy) in targets.items():
            queue = [target]
            dist = {target: 0}
            for v in queue:
                for s in adj[v]:
                    if owner[s] != me or s in dist:
                        continue
                    queue.append(s)
                    d = dist[s] = dist[v] + 1
                    weight = priority / (d + 0.25) ** 1.7
                    if s not in best or weight > best[s][0]:
                        best[s] = weight, v
        for i in ours:
            if i not in best or not left[i]:
                continue
            enemies = [j for j in adj[i] if owner[j] == 1 - me]
            if enemies:
                target = max(
                    enemies,
                    key=lambda j: targets[j][0] + (2 if troops[j] < left[i] else 0),
                )
                if len(enemies) == 1 or i != self.home:
                    send(i, target, left[i])
            else:
                target = best[i][1]
                if (
                    owner[target] == me
                    or left[target] != troops[target]
                    or any(v == target for _, v, _ in orders)
                ):
                    send(i, target, left[i])
        return orders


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
