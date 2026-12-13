"""Economic beam search with alternative commitments and a territorial horizon."""

from collections import deque

from growth import Opening


class Investment(Opening):
    def __init__(self, board, message, side, rng):
        super().__init__(board, message, side, rng)
        self.side = side
        self.region = {}
        self.home = board.base[side]
        self.passage = [
            max(
                0.0,
                3
                - (
                    board.dist[self.home][i]
                    + self.enemy_distance[i]
                    - self.enemy_distance[self.home]
                ),
            )
            for i in board.nodes
        ]

    def influence(self, state):
        owned = tuple(v for v in self.b.nodes if state[v] >= 0)
        if owned in self.region:
            return self.region[owned]
        distance = [self.b.n] * self.b.n
        queue = deque(owned)
        for u in owned:
            distance[u] = 0
        while queue:
            u = queue.popleft()
            for v in self.b.adj[u]:
                if distance[v] == self.b.n and v not in self.blocked:
                    distance[v] = distance[u] + 1
                    queue.append(v)
        score = sum(
            self.b.value[v] * max(-2, min(2, self.enemy_distance[v] - distance[v] - 1))
            for v in self.b.nodes
            if v not in self.blocked
        )
        self.region[owned] = score
        return score

    def grade(self, state, production, points):
        score = 7.5 * production + 0.95 * points + 2.8 * self.influence(state)
        for v, n in enumerate(state):
            if n >= 0:
                proximity = self.enemy_distance[v]
                score += n * (0.58 + 0.46 / (1 + proximity))
                score += self.importance[v] + 0.50 * self.passage[v]
                if proximity == 1:
                    score -= 4.5
            elif v not in self.blocked:
                score += 0.42 * (n - self.start[v])
        return score

    def search(self, width, depth, samples):
        beam = [(self.start, [], 0)]
        for ply in range(depth):
            children = {}
            for state, first, points in beam:
                mine, targets = self.landscape(state)
                for sample in range(samples):
                    pool = targets
                    if sample == 1:
                        # Commit to one accessible town even when several
                        # cheaper side towns could be purchased immediately.
                        pool = sorted(
                            targets,
                            key=lambda target: (
                                self.enemy_distance[target[0]],
                                -target[3],
                            ),
                        )[:1]
                    elif sample in (2, 3) and len(targets) >= 2:
                        chosen = self.rng.choice(targets)
                        pool = (
                            [chosen]
                            if sample == 2
                            else [t for t in targets if t != chosen]
                        )
                    child, moves, prod = self.child(state, mine, pool, sample)
                    total = points + prod
                    previous = children.get(child)
                    if previous is None or total > previous[3]:
                        children[child] = (
                            self.grade(child, prod, total),
                            child,
                            first if ply else moves,
                            total,
                        )
            best = sorted(children.values(), key=lambda item: item[0], reverse=True)[
                :width
            ]
            beam = [(state, first, total) for _, state, first, total in best]
        return beam[0][1]
