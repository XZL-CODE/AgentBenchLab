"""Fit capture deadlines to an exact time-expanded friendly transport network."""

from collections import deque
from time import perf_counter

from growth import Opening


class Network:
    def __init__(self, size):
        self.adj = [[] for _ in range(size)]
        self.dst = []
        self.cap = []

    def add(self, u, v, capacity):
        edge = len(self.dst)
        self.adj[u].append(edge)
        self.adj[v].append(edge + 1)
        self.dst.extend((v, u))
        self.cap.extend((capacity, 0))
        return edge

    def fill(self, required):
        adj, dst, cap = self.adj, self.dst, self.cap
        delivered = 0
        while delivered < required:
            level = [-1] * len(adj)
            level[0] = 0
            queue = deque([0])
            while queue and level[1] < 0:
                u = queue.popleft()
                for e in adj[u]:
                    v = dst[e]
                    if cap[e] and level[v] < 0:
                        level[v] = level[u] + 1
                        queue.append(v)
            if level[1] < 0:
                return False
            cursor = [0] * len(adj)

            def send(u, quantity):
                if u == 1:
                    return quantity
                row = adj[u]
                while cursor[u] < len(row):
                    e = row[cursor[u]]
                    v = dst[e]
                    if cap[e] and level[v] == level[u] + 1:
                        amount = send(v, min(quantity, cap[e]))
                        if amount:
                            cap[e] -= amount
                            cap[e ^ 1] += amount
                            return amount
                    cursor[u] += 1
                return 0

            while delivered < required:
                amount = send(0, required - delivered)
                if not amount:
                    break
                delivered += amount
        return True


class Logistics(Opening):
    def __init__(self, board, message, side, rng):
        super().__init__(board, message, side, rng)
        self.time_limit = 8
        self.initial = tuple(0 if q >= 0 else self.time_limit + 1 for q in self.start)
        self.available = [i for i in board.nodes if i not in self.blocked]
        self.memo = {}
        self.schedule_cache = {(): self.initial}

    def transport(self, times):
        if times in self.memo:
            return self.memo[times]
        b = self.b
        booked = [v for v in self.available if 0 < times[v] <= self.time_limit]
        last = max(times[v] for v in booked)
        required = sum(-self.start[v] for v in booked)
        # The extra vertex for each capture separates its garrison cost from
        # its first production, so a town can never finance its own capture.
        gates = {v: 2 + last * b.n + j for j, v in enumerate(booked)}
        network = Network(2 + last * b.n + len(booked))
        for v in booked:
            network.add(gates[v], 1, -self.start[v])
            if times[v] < last:
                network.add(gates[v], 2 + times[v] * b.n + v, required)
        first = []
        for t in range(last):
            for u in self.available:
                if times[u] > t:
                    continue
                src = 2 + t * b.n + u
                supply = self.start[u] if t == 0 else b.value[u] + int(t == times[u])
                if supply:
                    network.add(0, src, supply)
                if t + 1 < last:
                    index = network.add(src, src + b.n, required)
                    if not t:
                        first.append((u, u, index))
                for v in b.adj[u]:
                    if times[v] == t + 1:
                        target = gates[v]
                    elif times[v] <= t and t + 1 < last:
                        target = 2 + (t + 1) * b.n + v
                    else:
                        continue
                    index = network.add(src, target, required)
                    if not t:
                        first.append((u, v, index))
        if network.fill(required):
            result = [
                (u, v, network.cap[e ^ 1]) for u, v, e in first if network.cap[e ^ 1]
            ]
        else:
            result = None
        self.memo[times] = result
        return result

    def schedule(self, priorities):
        if priorities in self.schedule_cache:
            return self.schedule_cache[priorities]
        prefix = self.schedule(priorities[:-1])
        v = priorities[-1]
        times = list(prefix)
        earliest = 1 + min(times[u] for u in self.b.adj[v])
        for t in range(earliest, self.time_limit + 1):
            times[v] = t
            key = tuple(times)
            if self.transport(key) is not None:
                self.schedule_cache[priorities] = key
                return key
        self.schedule_cache[priorities] = prefix
        return prefix

    def priorities(self):
        beam = [(self.start, (), 0)]
        for _ in range(self.time_limit):
            children = {}
            for state, route, points in beam:
                mine, targets = self.landscape(state)
                for sample in range(6):
                    result, _, production = self.child(state, mine, targets, sample)
                    total = points + production
                    if result in children and children[result][-1] >= total:
                        continue
                    new = sorted(
                        (v for v, _, _, _ in targets if result[v] >= 0),
                        key=lambda v: self.b.value[v],
                        reverse=True,
                    )
                    children[result] = (
                        self.evaluate(result, production, total),
                        result,
                        route + tuple(new),
                        total,
                    )
            ranked = sorted(children.values(), key=lambda row: row[0], reverse=True)[:7]
            beam = [row[1:] for row in ranked]
        return list(dict.fromkeys(row[1] for row in beam))

    def grade(self, times):
        score = 0.0
        for v in self.available:
            t = times[v]
            if 0 < t <= self.time_limit:
                v_income = self.b.value[v]
                score += (
                    v_income * (self.time_limit + 6 - t)
                    + 0.48 * self.importance[v]
                    + 0.40 * self.start[v]
                ) / (1 + 0.085 * t)
        return score

    def plan(self, deadline):
        seeds = self.priorities()
        best_score, best, route = -1.0, self.initial, ()
        for attempt in range(50):
            if attempt and perf_counter() >= deadline:
                break
            if attempt < len(seeds):
                candidate = seeds[attempt]
            else:
                candidate = list(route)
                extras = [
                    v
                    for v in self.available
                    if best[v] > self.time_limit
                    and min(best[j] for j in self.b.adj[v]) < self.time_limit
                ]
                if extras and (not candidate or self.rng.random() < 0.55):
                    candidate.insert(
                        self.rng.randrange(len(candidate) + 1), self.rng.choice(extras)
                    )
                elif len(candidate) > 1:
                    v = candidate.pop(self.rng.randrange(len(candidate)))
                    candidate.insert(self.rng.randrange(len(candidate) + 1), v)
                candidate = tuple(candidate)
            times = self.schedule(candidate)
            score = self.grade(times)
            if score > best_score:
                best_score, best, route = score, times, candidate
        if best == self.initial:
            return self.search(5, 4, 5)
        flows = self.transport(best)
        orders = [(u, v, q) for u, v, q in flows if u != v]
        # Route only uncommitted soldiers. Units assigned a future departure
        # by the flow stay in their scheduled positions.
        surplus = list(self.start)
        for u, v, q in flows:
            surplus[u] -= q
        for u in self.b.nodes:
            if surplus[u] > 0:
                options = [v for v in self.b.adj[u] if best[v] == 1]
                if options:
                    v = max(options, key=lambda i: self.importance[i])
                    orders.append((u, v, surplus[u]))
        return orders
