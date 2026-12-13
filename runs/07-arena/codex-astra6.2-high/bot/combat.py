"""Resolve simultaneous movement and score the resulting supplied position."""


class Deployment:
    def __init__(self, position, moves):
        force = [0] * position.board.n
        for u in position.mine:
            force[u] = position.troops[u]
        outgoing = {}
        crossings = {}
        for u, v, q in moves:
            if q:
                edge = (u, v)
                outgoing[edge] = outgoing.get(edge, 0) + q
                force[u] -= q
                force[v] += q
                if position.owner[v] == 1 - position.side:
                    crossings[edge] = outgoing[edge]
        self.force = force
        self.crossings = crossings
        self.moves = [(u, v, q) for (u, v), q in outgoing.items()]
        self.key = tuple(sorted(outgoing.items()))


class Referee:
    def __init__(self, b, msg, positions):
        self.board = b
        self.owner = msg["owner"]
        self.troops = msg["troops"]
        self.turns_left = 100 - msg["turn"] - 1
        self.points = msg["points"]
        self.cap = msg.get("cap", 40)
        self.pace = []
        self.position_value = []
        for p in (0, 1):
            distances = [
                min(b.dist[i][j] for j in positions[1 - p].mine) for i in b.nodes
            ]
            self.pace.append(
                [
                    0.68
                    + 0.52 / (0.75 + d * 0.5)
                    + 0.15 / (1 + b.dist[i][b.base[1 - p]])
                    for i, d in enumerate(distances)
                ]
            )
            self.position_value.append(
                [
                    2.0
                    + 0.28 * min(20, b.cut[1 - p][i])
                    + 6 / (1 + b.dist[i][b.base[1 - p]])
                    for i in b.nodes
                ]
            )

    def resolve(self, a, b, old_owner, old_troops):
        board = self.board
        fa = a.force.copy()
        fb = b.force.copy()
        for (u, v), q in a.crossings.items():
            against = b.crossings.get((v, u))
            if against:
                loss = min(q, against)
                fa[v] -= loss
                fb[u] -= loss
        owner = old_owner.copy()
        troops = old_troops.copy()
        for i in board.nodes:
            x, y = fa[i], fb[i]
            if owner[i] < 0:
                if x or y:
                    guard = troops[i]
                    high = max(x, y)
                    if guard >= high:
                        troops[i] = guard - high
                    elif x == y:
                        troops[i] = 0
                    else:
                        owner[i] = int(y > x)
                        troops[i] = high - max(guard, min(x, y))
            else:
                if x != y:
                    owner[i] = int(y > x)
                troops[i] = abs(x - y)
        return owner, troops

    def transition(self, a, b, old_owner, old_troops, points, turns_left):
        owner, troops = self.resolve(a, b, old_owner, old_troops)
        board = self.board
        home_a, home_b = board.base
        lost_a = owner[home_a] == 1
        lost_b = owner[home_b] == 0
        if lost_a or lost_b:
            if lost_a and lost_b:
                return owner, troops, points, None, self.outcome(points[0] - points[1])
            return owner, troops, points, None, 10000 if lost_b else -10000

        income = [0, 0]
        fed = [False] * board.n
        for p, base in enumerate(board.base):
            fed[base] = True
            stack = [base]
            while stack:
                u = stack.pop()
                income[p] += board.value[u]
                for v in board.adj[u]:
                    if owner[v] == p and not fed[v]:
                        fed[v] = True
                        stack.append(v)
        points = [points[0] + income[0], points[1] + income[1]]
        for i, p in enumerate(owner):
            if p < 0:
                continue
            if fed[i]:
                if troops[i] < self.cap:
                    troops[i] = min(self.cap, troops[i] + board.value[i])
            else:
                troops[i] = troops[i] * 4 // 5
                if not troops[i]:
                    owner[i] = -1
        terminal = self.outcome(points[0] - points[1]) if not turns_left else None
        return owner, troops, points, fed, terminal

    def evaluate(self, a, b):
        owner, troops, points, fed, terminal = self.transition(
            a, b, self.owner, self.troops, self.points, self.turns_left
        )
        if terminal is not None:
            return terminal
        diff = points[0] - self.points[0] - points[1] + self.points[1]
        return self.estimate(owner, troops, fed, diff)

    def estimate(self, owner, troops, fed, diff):
        board = self.board
        score = 0.0
        for i, p in enumerate(owner):
            if p < 0:
                if self.owner[i] < 0:
                    damage = self.troops[i] - troops[i]
                    score += damage * (self.pace[1][i] - self.pace[0][i])
                continue
            value = self.pace[p][i] * troops[i] + self.position_value[p][i]
            if not fed[i]:
                value *= 0.65
            score += value if p == 0 else -value

        # Discount precarious occupations, particularly a base that can be
        # overrun even with every adjacent defending army coming home.
        for p in (0, 1):
            capital = board.base[p]
            friendly = troops[capital]
            hostile = 0
            for u in board.adj[capital]:
                if owner[u] == p:
                    friendly += troops[u]
                elif owner[u] == 1 - p:
                    hostile += troops[u]
            exposure = 0
            if hostile:
                exposure = 0.55 * max(0, hostile - troops[capital] * 0.65)
                if hostile > friendly:
                    exposure += 95 + 2 * min(60, hostile - friendly)
            score += exposure if p else -exposure
        weight = min(8, self.turns_left + 1)
        return score + weight * diff

    @staticmethod
    def outcome(margin):
        if not margin:
            return 0
        return 10000 if margin > 0 else -10000


class Influence(Referee):
    def estimate(self, owner, troops, fed, diff):
        b = self.board
        score = super().estimate(owner, troops, fed, diff)
        pressure = [[0] * b.n for _ in (0, 1)]
        for u, p in enumerate(owner):
            if p >= 0:
                for v in b.adj[u]:
                    pressure[p][v] += troops[u]
        for u, p in enumerate(owner):
            a, z = pressure[0][u], pressure[1][u]
            if p < 0:
                # Partial control over a neutral is valuable before capture.
                advantage = (a - z) / (5 + troops[u] + a + z)
                score += (5 + 2.5 * b.value[u]) * advantage
                continue
            enemy = 1 - p
            attacking = pressure[enemy][u]
            if not attacking or not fed[u]:
                continue
            defending = troops[u] + pressure[p][u]
            vulnerability = (attacking + max(0, attacking - defending)) / (
                5 + attacking + defending
            )
            asset = (
                7 + 5 * b.value[u] + 1.5 * min(18, b.cut[p][u]) + 0.10 * pressure[p][u]
            )
            if u == b.base[p]:
                asset += 32
                if attacking > defending and not pressure[p][b.base[enemy]]:
                    asset += 800
            score += (1 if p else -1) * vulnerability * asset
        if self.turns_left < 22:
            projected = (self.points[0] - self.points[1]) / (self.turns_left + 1) + diff
            score += 75 * projected / (4 + abs(projected))
        return score
