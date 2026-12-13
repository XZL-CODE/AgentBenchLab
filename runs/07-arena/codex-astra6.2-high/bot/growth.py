"""Short economic opening search. Each beam state represents a full friendly turn."""

from collections import deque


class Opening:
    def __init__(self, board, message, side, rng):
        self.b = board
        self.rng = rng
        owner = message["owner"]
        self.start = tuple(
            count if owner[v] == side else -count - 1
            for v, count in enumerate(message["troops"])
        )
        self.blocked = {v for v in board.nodes if owner[v] == 1 - side}
        self.enemy_distance = [min(row[v] for v in self.blocked) for row in board.dist]
        self.importance = [
            (
                0.8 * min(4, len(board.adj[v]))
                + 4.0 / self.enemy_distance[v]
                + 0.2 * min(12, board.cut[1 - side][v])
                if v not in self.blocked
                else 0.0
            )
            for v in board.nodes
        ]
        self.cap = message.get("cap", 40)

    def landscape(self, state):
        b = self.b
        mine = [v for v in b.nodes if state[v] >= 0]
        targets = []
        for v in b.nodes:
            if state[v] >= 0 or v in self.blocked:
                continue
            sources = [u for u in b.adj[v] if state[u] >= 0]
            if sources:
                need = -state[v]
                future = sum(
                    b.value[u] / (5 - state[u])
                    for u in b.adj[v]
                    if state[u] < 0 and u not in self.blocked
                )
                desirability = (
                    1.6 + b.value[v] + 0.32 * self.importance[v] + 1.8 * future
                ) / (3.5 + need)
                targets.append((v, sources, need, desirability))
        return mine, targets

    def child(self, state, mine, targets, sample):
        b = self.b
        left = list(state)
        arrives = [0] * b.n
        moves = []
        ranked = []
        demand = [0.0] * b.n
        hop = list(b.nodes)
        queue = deque()
        for v, sources, need, merit in targets:
            if sample:
                merit *= self.rng.uniform(0.48, 1.52)
            ranked.append((merit, v, sources, need))
        ranked.sort(reverse=True)
        for merit, v, sources, need in ranked:
            if sum(left[u] for u in sources) >= need:
                for u in sorted(sources, key=left.__getitem__, reverse=True):
                    send = min(left[u], need)
                    if send:
                        left[u] -= send
                        arrives[v] += send
                        moves.append((u, v, send))
                        need -= send
                    if not need:
                        break
                merit *= 0.2 + 0.18 * sum(state[j] < 0 for j in b.adj[v])
            if sample:
                merit *= self.rng.uniform(0.35, 1.65)
            for u in sources:
                if merit > demand[u]:
                    demand[u] = merit
                    hop[u] = v
                    queue.append(u)
        while queue:
            v = queue.popleft()
            merit = demand[v] * 0.75
            for u in b.adj[v]:
                if state[u] >= 0 and merit > demand[u]:
                    demand[u] = merit
                    hop[u] = v
                    queue.append(u)
        for u in mine:
            v = hop[u]
            if u != v and left[u]:
                send = left[u]
                arrives[v] += send
                moves.append((u, v, send))
                left[u] = 0
        production = 0
        for v in b.nodes:
            count = left[v] + arrives[v]
            if count >= 0:
                if left[v] < 0:
                    count += 1
                production += b.value[v]
                if count < self.cap:
                    count = min(self.cap, count + b.value[v])
            left[v] = count
        return tuple(left), moves, production

    def evaluate(self, state, production, points):
        b = self.b
        score = 7 * production + 0.65 * points
        for v, count in enumerate(state):
            if count >= 0:
                score += 0.68 * count + self.importance[v]
                if self.enemy_distance[v] == 1:
                    score -= 4
            elif v not in self.blocked:
                score += 0.40 * (count - self.start[v])
        return score

    def search(self, width, depth, samples):
        beam = [(self.start, [], 0)]
        for ply in range(depth):
            children = {}
            for state, first, points in beam:
                mine, targets = self.landscape(state)
                for sample in range(samples):
                    child, moves, production = self.child(state, mine, targets, sample)
                    total = points + production
                    previous = children.get(child)
                    if previous is None or total > previous[3]:
                        children[child] = (
                            self.evaluate(child, production, total),
                            child,
                            first if ply else moves,
                            total,
                        )
            best = sorted(children.values(), key=lambda item: item[0], reverse=True)[
                :width
            ]
            beam = [(state, first, total) for _, state, first, total in best]
        return beam[0][1]
