"""A two-sided opening beam with production and contested territory valuation."""

from collections import deque

from combat import Deployment, Referee
from march import march
from strategy import Position


class Race:
    def __init__(self, board, message, side, rng):
        self.board = board
        self.side = side
        self.rng = rng
        self.msg = message
        self.pos = [
            Position(board, message["owner"], message["troops"], p) for p in (0, 1)
        ]
        self.rules = Referee(board, message, self.pos)
        self.home = board.base[side]
        self.enemy = board.base[1 - side]
        self.sign = 1 - 2 * side

    def territory(self, owner):
        # Distances through the remaining neutral territory. A captured pass
        # can affect the economic prospects of several still-neutral towns.
        b = self.board
        arrivals = []
        for p in (0, 1):
            distance = [b.n] * b.n
            queue = deque()
            for i in b.nodes:
                if owner[i] == p:
                    distance[i] = 0
                    queue.append(i)
            while queue:
                u = queue.popleft()
                for v in b.adj[u]:
                    if owner[v] < 0 and distance[v] == b.n:
                        distance[v] = distance[u] + 1
                        queue.append(v)
            arrivals.append(distance)
        return sum(
            b.value[v] * max(-2, min(2, arrivals[1][v] - arrivals[0][v]))
            for v in b.nodes
        )

    def grade(self, owner, troops, points, fed, incomes):
        score = self.rules.estimate(owner, troops, fed, incomes) + 1.7 * self.territory(
            owner
        )
        return self.sign * (score + 0.8 * (points[0] - points[1]))

    def branch(self, pos, sample):
        if sample == 0:
            return pos.allocate(self.rng)
        if sample == 1:
            return march(pos, 1.35)
        if sample == 2 and pos.targets:
            goal = min(
                pos.targets,
                key=lambda v: (
                    pos.board.dist[v][pos.enemy_home],
                    pos.troops[v] - 2 * pos.board.value[v],
                ),
            )
            return pos.allocate(self.rng, 0.85, focus=goal)
        return pos.allocate(self.rng, self.rng.uniform(0.25, 0.95), 0.75)

    def search(self, depth, width, samples):
        msg = self.msg
        p = self.side
        b = self.board
        beam = [(msg["owner"], msg["troops"], msg["points"], [], 0.0)]
        for ply in range(depth):
            children = {}
            for owner, troops, points, first, running in beam:
                if ply:
                    ours = Position(b, owner, troops, p)
                    enemy = Position(b, owner, troops, 1 - p)
                else:
                    ours = self.pos[p]
                    enemy = self.pos[1 - p]
                reply = Deployment(enemy, march(enemy, 1.25))
                seen = set()
                for sample in range(samples):
                    move = Deployment(ours, self.branch(ours, sample))
                    if move.key in seen:
                        continue
                    seen.add(move.key)
                    a, z = (move, reply) if p == 0 else (reply, move)
                    state = self.rules.transition(
                        a, z, owner, troops, points, self.rules.turns_left - ply
                    )
                    owners, counts, pts, fed, terminal = state
                    root = first if ply else move.moves
                    if terminal is not None:
                        if self.sign * terminal > 0:
                            return root
                        continue
                    income = pts[0] - points[0] - pts[1] + points[1]
                    score = self.grade(owners, counts, pts, fed, income)
                    trace = 0.7 * running + 0.3 * score
                    rank = 0.8 * score + 0.2 * trace
                    key = (tuple(owners), tuple(counts))
                    if key not in children or rank > children[key][0]:
                        children[key] = (rank, owners, counts, pts, root, trace)
            if not children:
                return beam[0][3]
            best = sorted(children.values(), key=lambda row: row[0], reverse=True)[
                :width
            ]
            beam = [row[1:] for row in best]
        return beam[0][3]
