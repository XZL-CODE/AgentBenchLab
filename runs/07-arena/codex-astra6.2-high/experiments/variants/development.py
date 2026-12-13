"""Reuse viable opening priorities and invest unassigned transport capacity."""

from logistics import Logistics


class Development(Logistics):
    def __init__(self, board, message, side, rng, previous=()):
        super().__init__(board, message, side, rng)
        self.previous = tuple(
            v for v in previous if self.start[v] < 0 and v not in self.blocked
        )
        self.best_route = ()
        self.chosen = self.initial

    def priorities(self):
        seeds = super().priorities()
        if self.previous:
            seeds.insert(0, self.previous)
        return seeds

    def grade(self, times):
        score = super().grade(times)
        if not self.best_route or score > self.best_score:
            self.best_score = score
            self.chosen = times
            self.best_route = tuple(
                sorted(
                    (v for v in self.available if 0 < times[v] <= self.time_limit),
                    key=lambda v: (times[v], -self.b.value[v]),
                )
            )
        return score

    def allocate_surplus(self):
        flows = self.transport(self.chosen)
        left = list(self.start)
        orders = []
        for u, v, q in flows:
            left[u] -= q
            if u != v:
                orders.append((u, v, q))
        mine, targets = self.landscape(self.start)
        priority = []
        for v, sources, need, merit in targets:
            if self.chosen[v] == 1:
                continue
            priority.append((merit, v, sources, need))
        priority.sort(reverse=True)
        for _, v, sources, need in priority:
            if sum(left[u] for u in sources) < need:
                continue
            for u in sorted(sources, key=left.__getitem__, reverse=True):
                q = min(left[u], need)
                if q:
                    orders.append((u, v, q))
                    left[u] -= q
                    need -= q
                if not need:
                    break
        for u in mine:
            if left[u] > 0:
                choices = [v for v in self.b.adj[u] if self.chosen[v] == 1]
                if choices:
                    v = max(
                        choices, key=lambda j: (self.depth_value(j), self.importance[j])
                    )
                    orders.append((u, v, left[u]))
        return orders

    def depth_value(self, v):
        return sum(
            self.b.value[j] / (4 - self.start[j])
            for j in self.b.adj[v]
            if self.start[j] < 0 and j not in self.blocked
        )

    def plan(self, deadline):
        original = super().plan(deadline)
        return self.allocate_surplus() if self.chosen != self.initial else original
