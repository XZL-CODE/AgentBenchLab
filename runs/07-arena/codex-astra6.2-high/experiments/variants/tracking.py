"""Fit the enemy's last transport plan to the public troop counts."""

from planner import Opponent


class Tracker(Opponent):
    def __init__(self):
        super().__init__()
        self.error["repeat"] = 0.35
        self.record = None
        self.last = None

    def ranked(self):
        return sorted(self.error, key=self.error.get)

    def observe(self, message):
        super().observe(message)
        if self.record is not None:
            self.last = self.fit(message)
            self.record = None
        else:
            self.last = None

    def repeat(self, pos, fallback):
        if self.last is None:
            return fallback
        prior, flows = self.last
        baseline = [[] for _ in pos.owner]
        for u, v, q in fallback:
            baseline[u].append((u, v, q))
        moves = []
        for u in pos.mine:
            original = prior.troops[u]
            if (
                not original
                or u not in flows
                or any(pos.owner[v] != prior.owner[v] for v in pos.board.adj[u])
            ):
                moves.extend(baseline[u])
                continue
            left = pos.troops[u]
            for v, q in sorted(flows[u].items(), key=lambda pair: -pair[1]):
                if v != u and q and left:
                    send = min(left, round(q * pos.troops[u] / original))
                    if send:
                        moves.append((u, v, send))
                        left -= send
        return moves

    @staticmethod
    def curve(pos, message, ours, i, fed):
        enemy = pos.side
        old = pos.owner[i]
        guard = pos.troops[i]
        observed = message["owner"][i]
        actual = message["troops"][i]
        friendly = ours.force[i]
        maximum = sum(pos.troops[u] for u in pos.sources[i])
        if old == enemy:
            maximum += guard
        cost = []
        for q in range(maximum + 1):
            if old >= 0:
                winner = old if q == friendly else enemy if q > friendly else 1 - enemy
                remaining = abs(q - friendly)
            elif guard >= max(q, friendly):
                winner, remaining = -1, guard - max(q, friendly)
            elif q == friendly:
                winner, remaining = -1, 0
            elif q > friendly:
                winner, remaining = enemy, q - max(guard, friendly)
            else:
                winner, remaining = 1 - enemy, friendly - max(guard, q)
            if winner >= 0:
                if fed[i]:
                    if remaining < 40:
                        remaining = min(40, remaining + pos.board.value[i])
                else:
                    remaining = remaining * 4 // 5
                    if not remaining:
                        winner = -1
            cost.append(
                abs(remaining - actual)
                if winner == observed
                else remaining + actual + 4
            )
        return cost

    def fit(self, message):
        pos, ours, initial = self.record
        b = pos.board
        fed = [False] * b.n
        for p, home in enumerate(b.base):
            fed[home] = True
            stack = [home]
            while stack:
                for v in b.adj[stack.pop()]:
                    if message["owner"][v] == p and not fed[v]:
                        fed[v] = True
                        stack.append(v)
        cost = [self.curve(pos, message, ours, v, fed) for v in b.nodes]
        raw = {u: {u: pos.troops[u]} for u in pos.mine}
        count = [0] * b.n
        for u in pos.mine:
            count[u] = pos.troops[u]
        for u, v, q in initial.moves:
            raw[u][u] -= q
            raw[u][v] = q
            crossing = min(q, ours.crossings.get((v, u), 0))
            count[u] -= q - crossing
            count[v] += q - crossing
        for _ in range(3):
            improved = False
            for u, flow in raw.items():
                for src, old in list(flow.items()):
                    available = flow[src]
                    if not old or not available:
                        continue
                    top = 0
                    change = None
                    for dst in [u] + b.adj[u]:
                        if dst == src:
                            continue
                        old_dst = flow.get(dst, 0)
                        reverse_src = ours.crossings.get((src, u), 0)
                        reverse_dst = ours.crossings.get((dst, u), 0)
                        nodes = {src, u, dst}
                        if not any(cost[v][count[v]] for v in nodes):
                            continue
                        amount = (
                            range(1, available + 1)
                            if available < 36
                            else (
                                1,
                                3,
                                7,
                                available // 4,
                                available // 2,
                                available - 1,
                                available,
                            )
                        )
                        for q in amount:
                            # Counterflow stays at its source in the signed
                            # post-combat balance: both arrivals were cancelled.
                            remove = (
                                0
                                if src == u
                                else min(q, max(0, available - reverse_src))
                            )
                            add = (
                                0
                                if dst == u
                                else max(0, q - max(0, reverse_dst - old_dst))
                            )
                            delta = 0
                            if src != u:
                                delta += (
                                    cost[src][count[src]]
                                    - cost[src][count[src] - remove]
                                )
                            if dst != u:
                                delta += (
                                    cost[dst][count[dst]] - cost[dst][count[dst] + add]
                                )
                            delta += (
                                cost[u][count[u]] - cost[u][count[u] + remove - add]
                            )
                            if delta > top:
                                top = delta
                                change = (dst, q, remove, add)
                    if change is not None:
                        dst, q, remove, add = change
                        flow[src] -= q
                        flow[dst] = flow.get(dst, 0) + q
                        count[src] -= remove
                        count[dst] += add
                        count[u] += remove - add
                        improved = True
            if not improved:
                break
        return pos, raw
