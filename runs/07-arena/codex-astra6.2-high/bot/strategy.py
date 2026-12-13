"""Graph objectives and a coordinated, one-turn army allocation policy."""

from collections import deque
from math import log1p


class Board:
    def __init__(self, message):
        self.value = [node["value"] for node in message["nodes"]]
        self.n = len(self.value)
        self.nodes = range(self.n)
        self.adj = [[] for _ in self.nodes]
        for a, b in message["edges"]:
            self.adj[a].append(b)
            self.adj[b].append(a)
        self.base = message["bases"]
        self.dist = []
        for src in self.nodes:
            distance = [self.n] * self.n
            distance[src] = 0
            queue = deque([src])
            while queue:
                u = queue.popleft()
                for v in self.adj[u]:
                    if distance[v] > distance[u] + 1:
                        distance[v] = distance[u] + 1
                        queue.append(v)
            self.dist.append(distance)
        self.cut = []
        for home in self.base:
            losses = []
            for blocked in self.nodes:
                seen = {home, blocked}
                stack = [home]
                while stack:
                    for v in self.adj[stack.pop()]:
                        if v not in seen:
                            seen.add(v)
                            stack.append(v)
                losses.append(sum(self.value[v] for v in self.nodes if v not in seen))
            self.cut.append(losses)

        self.worth = []
        for p in (0, 1):
            enemy_home = self.base[1 - p]
            self.worth.append(
                [
                    2.3 * self.value[i]
                    + 1.5 * log1p(self.cut[1 - p][i])
                    + log1p(self.cut[p][i])
                    + 4 / max(1, self.dist[i][enemy_home])
                    + 0.45 * min(4, len(self.adj[i]))
                    for i in self.nodes
                ]
            )


class Position:
    def __init__(self, board, owner, troops, side):
        self.board = board
        self.side = side
        self.owner = owner
        self.troops = troops
        self.mine = [i for i in board.nodes if owner[i] == side]
        self.targets = []
        self.sources = []
        self.hostile = []
        self.depth = []
        self.worth = board.worth[side]
        home = board.base[side]
        enemy_home = board.base[1 - side]
        for i, neighbors in enumerate(board.adj):
            sources = [j for j in neighbors if owner[j] == side]
            hostile = sum(troops[j] for j in neighbors if owner[j] == 1 - side)
            self.sources.append(sources)
            self.hostile.append(hostile)
            self.depth.append(sum(owner[j] < 0 for j in neighbors))
            if sources and owner[i] != side:
                self.targets.append(i)
        self.home = home
        self.enemy_home = enemy_home

    def allocate(self, rng, aggression=0.55, noise=0.0, focus=None):
        b = self.board
        side = self.side
        owner = self.owner
        troops = self.troops
        left = troops.copy()
        orders = []
        priority = [0.0] * b.n
        captures = []
        reserves = {}
        for u in self.mine:
            threat = self.hostile[u]
            keep = int(threat * (1.0 - aggression))
            if u == self.home:
                keep = threat
            reserves[u] = min(troops[u], keep)
        for v in self.targets:
            available = sum(left[u] for u in self.sources[v])
            need = troops[v] + 1
            danger = self.hostile[v]
            reward = self.worth[v]
            if owner[v] < 0:
                reward += 1.0 * self.depth[v]
                difficulty = need + danger * (0.9 - 0.5 * aggression)
            else:
                reward = (reward + 5.5) * (0.8 + aggression)
                difficulty = need * (1.05 - 0.38 * aggression) + danger * 0.45
            if v == self.enemy_home:
                reward += 15 + 35 * min(1.0, available / (need + danger))
            if v == focus:
                reward += 30
            if noise:
                reward *= rng.uniform(1 - noise, 1 + noise)
            priority[v] = reward / (6 + difficulty**0.68)
            priority[v] *= 0.7 + 0.3 * min(1, available / max(1, difficulty))
            captures.append((priority[v], v, need))
        captures.sort(reverse=True)
        demand = [0.0] * b.n
        taken = set()
        for score, v, need in captures:
            sources = self.sources[v]
            neutral = owner[v] < 0
            usable = []
            for u in sources:
                reserve = reserves[u]
                if not neutral:
                    # A counterflow also defends its source on this road.
                    other_threat = max(0, self.hostile[u] - troops[v])
                    reserve = min(reserve, other_threat)
                if left[u] > reserve:
                    usable.append((u, left[u] - reserve))
            capacity = sum(q for _, q in usable)
            if not neutral:
                need += int(self.hostile[v] * (0.8 - aggression * 0.6))
            if capacity < need:
                continue
            if not neutral or self.hostile[v]:
                need = capacity
            usable.sort(
                key=lambda item: (
                    self.hostile[item[0]] - (troops[v] if not neutral else 0),
                    sum(owner[j] != side for j in b.adj[item[0]]),
                    -item[1],
                )
            )
            for u, q in usable:
                send = min(q, need)
                if send:
                    orders.append((u, v, send))
                    left[u] -= send
                    need -= send
                if need == 0:
                    break
            taken.add(v)

        # Propagate demand backwards only through friendly transit nodes.
        # Record the next hop too: surplus can follow a just-funded capture.
        hop = list(b.nodes)
        queue = deque()
        for v in self.targets:
            weight = priority[v]
            if owner[v] < 0 and v in taken:
                weight *= 0.22 + 0.16 * min(3, self.depth[v])
            for u in self.sources[v]:
                if weight > demand[u]:
                    demand[u] = weight
                    hop[u] = v
                    queue.append(u)
        for u in self.mine:
            if self.hostile[u]:
                weight = (0.55 + min(1.5, self.hostile[u] / (8 + left[u]))) * (
                    0.6 + self.worth[u] * 0.07
                )
                if u == self.home:
                    weight *= 1.7
                if weight > demand[u]:
                    demand[u] = weight
                    hop[u] = u
                    queue.append(u)
        while queue:
            v = queue.popleft()
            weight = demand[v] * 0.77
            for u in self.sources[v]:
                if weight > demand[u]:
                    demand[u] = weight
                    hop[u] = v
                    queue.append(u)
        for u in self.mine:
            v = hop[u]
            if u == v:
                continue
            keep = reserves[u]
            if owner[v] == 1 - side:
                keep = min(keep, max(0, self.hostile[u] - troops[v]))
                if v not in taken and left[u] < troops[v] and left[u] < 32:
                    continue
            send = left[u] - keep
            if send > 0:
                orders.append((u, v, send))
        return orders
