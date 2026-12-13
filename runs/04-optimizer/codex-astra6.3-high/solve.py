"""Price competing orders, search for individual routes, then pack them jointly."""

import json
import random
import sys
from functools import cache
from heapq import heappop, heappush
from operator import itemgetter
from time import perf_counter
from typing import NamedTuple


class Route(NamedTuple):
    profit: int
    mask: int
    orders: list[int]


class TimeLimit(Exception):
    """Leave the current search with the best complete assignment so far."""


def total(solution):
    return sum(r.profit for r in solution)


class Fleet:
    def __init__(self, case):
        points = case["stations"]
        orders = case["orders"]
        ships = case["ships"]
        self.n = len(orders)
        self.m = len(ships)
        self.bits = [1 << j for j in range(self.n)]
        dist = [[abs(x - u) + abs(y - v) for u, v in points] for x, y in points]
        origin = [o["origin"] for o in orders]
        dest = [o["dest"] for o in orders]
        # Vertex n+i represents the initial state of ship i.
        dest.extend(s["start"] for s in ships)
        self.trip = [dist[a][b] for a, b in zip(origin, dest)]
        self.early = [o["ready"] + d for o, d in zip(orders, self.trip)]
        self.due = [o["due"] for o in orders]
        self.horizon = max(self.due, default=0)
        self.time = [[dist[a][b] + d for b, d in zip(origin, self.trip)] for a in dest]
        self.arcs = []
        self.short = []
        self.learned = []
        self.unseen = []
        for i, ship in enumerate(ships):
            allowed = [
                j
                for j, o in enumerate(orders)
                if o["mass"] <= ship["capacity"] and self.early[j] <= self.due[j]
            ]
            arcs = [[] for _ in dest]
            short = [[] for _ in dest]
            for a in allowed + [self.n + i]:
                start = self.early[a] if a < self.n else 0
                for b in allowed:
                    dt = self.time[a][b]
                    latest = self.due[b] - dt
                    if a == b or start > latest:
                        continue
                    gain = orders[b]["reward"] - ship["cost"] * dt
                    arc = (latest, b, dt, self.early[b], gain, self.bits[b])
                    arcs[a].append(arc)
                    if a >= self.n or (
                        dt - self.trip[b] <= 21
                        and orders[b]["ready"] - self.due[a] <= 32
                    ):
                        short[a].append(arc)
                # Once the first deadline fails, the rest will fail too.
                arcs[a].sort(reverse=True)
                short[a].sort(reverse=True)
            self.arcs.append(arcs)
            self.short.append(short)
            self.learned.append([[] for _ in dest])
            self.unseen.append([{arc[1]: arc for arc in row} for row in arcs])

    def remember(self, i, route):
        """Retain observed transitions for cheap recombinations in later calls."""
        last = self.n + i
        for j in route.orders:
            arc = self.unseen[i][last].pop(j, None)
            if arc is not None:
                row = self.learned[i][last]
                row.append(arc)
                row.sort(reverse=True)
            last = j

    def path(self, i, graph, prices, banned=0):
        """Fast approximate pricing. Labels carry the actual used-order mask."""
        arcs = graph[i]
        queue = [[] for _ in range(self.horizon + 1)]
        best = (0, self.n + i, banned, None)
        queue[0].append(best)
        high = [-1] * (self.n + self.m)
        earliest = [-1] * self.n
        for t, bucket in enumerate(queue):
            if len(bucket) > 1:
                bucket.sort(reverse=True, key=itemgetter(0))
            for label in bucket:
                score, j, mask, _ = label
                # Approximate dominance ignores differences in visited sets.
                if score <= high[j]:
                    continue
                high[j] = score
                if score > best[0]:
                    best = label
                for latest, k, dt, early, gain, bit in arcs[j]:
                    if latest < t:
                        break
                    value = score + gain - prices[k]
                    if value <= earliest[k] or value <= high[k] or mask & bit:
                        continue
                    finish = t + dt
                    if finish <= early:
                        finish = early
                        earliest[k] = value
                    queue[finish].append((value, k, mask | bit, label))
        route = []
        label = best
        while label[3] is not None:
            route.append(label[1])
            label = label[3]
        route.reverse()
        # Prices are artificial. The input rewards and costs are integral.
        profit = round(best[0] + sum(prices[k] for k in route))
        return Route(profit, best[2] ^ banned, route)

    def live_masks(self):
        """Orders reachable directly after finishing k at t, ignoring capacity."""
        active = []
        for k in range(self.n):
            expire = [0] * (self.due[k] + 1)
            mask = 0
            for j, dt in enumerate(self.time[k]):
                latest = self.due[j] - dt
                if latest >= 0:
                    mask |= self.bits[j]
                    if latest < self.due[k]:
                        expire[latest + 1] |= self.bits[j]
            for t, removed in enumerate(expire):
                mask ^= removed
                expire[t] = mask
            active.append(expire)
        return active


def enumerate_paths(f, i, prices, active, check, limit=3000):
    """Generate high-scoring routes on the learned and nearby transitions."""
    arcs = []
    for j, row in enumerate(f.arcs[i]):
        unseen = f.unseen[i][j]
        last_due = f.due[j] if j < f.n else 0
        arcs.append(
            [
                (latest, k, dt, early, gain, bit, gain - prices[k])
                for latest, k, dt, early, gain, bit in row
                if k not in unseen
                or (dt - f.trip[k] <= 14 and early - f.trip[k] - last_due <= 18)
            ]
        )

    @cache
    def tail(a, t, mask):
        # By the triangle inequality, a job already unreachable directly
        # cannot be reached via a detour. Drop only those bits from the key.
        check()
        value = 0
        for latest, k, dt, early, _, bit, net in arcs[a]:
            if latest < t:
                break
            if mask & bit:
                continue
            finish = max(t + dt, early)
            future = tail(k, finish, (mask | bit) & active[k][finish])
            value = max(value, net + future)
        return value

    @cache
    def children(a, t, mask):
        # The losses along a path telescope to best - path score.
        value = tail(a, t, mask)
        row = [(value, -1, 0, 0, 0)]  # Stopping is always legal.
        for latest, k, dt, early, gain, bit, net in arcs[a]:
            if latest < t:
                break
            if mask & bit:
                continue
            finish = max(t + dt, early)
            future = tail(k, finish, (mask | bit) & active[k][finish])
            loss = value - net - future
            if loss <= 150:
                row.append((loss, k, finish, gain, bit))
        row.sort()
        return row

    heap = [(0, 0, 0, 0, [], 0, children(f.n + i, 0, 0))]
    paths = []
    serial = 0
    while heap and len(paths) < limit:
        check()
        cost, _, score, mask, route, index, row = heappop(heap)
        if cost > 150:
            break
        # Queue the next sibling and follow zero-loss children to the end.
        while True:
            loss, k, t, gain, bit = row[index]
            if index + 1 < len(row):
                serial += 1
                alternative = cost + row[index + 1][0] - loss
                entry = (alternative, serial, score, mask, route, index + 1, row)
                heappush(heap, entry)
            if k < 0:
                paths.append(Route(score, mask, route))
                break
            mask |= bit
            score += gain
            route = route + [k]
            row = children(k, t, mask & active[k][t])
            index = 0
    tail.cache_clear()
    children.cache_clear()
    return paths


class Search:
    def __init__(self, fleet, deadline):
        self.f = fleet
        self.deadline = deadline
        self.rng = random.Random(13)
        self.ships = list(range(fleet.m))
        self.zero = [0] * fleet.n
        self.avg = self.zero[:]
        self.candidates = {}
        self.best = [Route(0, 0, []) for _ in self.ships]

    def check(self):
        if perf_counter() >= self.deadline:
            raise TimeLimit

    def record(self, solution):
        value = total(solution)
        self.candidates[value] = solution
        if value > total(self.best):
            self.best = solution

    def reassign(self, base, order, graph, common_factor=None):
        """Keep the other ships fixed. Claim each order at most once."""
        mask = 0
        child = base[:]
        for i in self.ships:
            if i not in order:
                mask |= base[i].mask
        for a, i in enumerate(order):
            factor = common_factor
            if factor is None:
                factor = self.rng.uniform(0.35, 1.1)
            prices = self.zero
            if a < len(order) - 1:
                prices = [p * factor for p in self.avg]
            route = self.f.path(i, graph, prices, mask)
            self.f.remember(i, route)
            mask |= route.mask
            child[i] = route
        return child

    def price(self):
        """Raise prices on oversubscribed orders and decay unused prices."""
        f = self.f
        prices = [0.0] * f.n
        trend = [0.0] * f.n
        for iteration in range(95):
            self.check()
            demand = [-1] * f.n
            graph = f.learned
            if iteration % 21 == 0:
                graph = f.arcs
            elif iteration < 20 or iteration % 7 == 0:
                graph = f.short
            for i in self.ships:
                route = f.path(i, graph, prices)
                if graph is not f.learned:
                    f.remember(i, route)
                for j in route.orders:
                    demand[j] += 1
            rate = 15 * 0.967**iteration
            for j, x in enumerate(demand):
                trend[j] = 0.5 * trend[j] + x
                prices[j] = max(0.0, prices[j] + rate * trend[j])
                self.avg[j] = 0.75 * self.avg[j] + 0.25 * prices[j]
            if iteration % 5 == 2:
                order = self.rng.sample(self.ships, f.m)
                factor = self.rng.uniform(0.78, 1.01)
                self.record(self.reassign(self.best, order, f.short, factor))

    def rebuild(self):
        """Rebuild a small set of ships, then retrace it without prices."""
        f = self.f
        rng = self.rng
        for step in range(150):
            self.check()
            if step % 30 == 0:
                current = self.candidates[rng.choice(sorted(self.candidates)[-5:])]
            count = rng.choice([2, 2, 3, 4])
            order = rng.sample(self.ships, min(count, f.m))
            graph = f.learned if step % 10 else f.short
            child = self.reassign(current, order, graph)
            # These routes are disjoint, so adding their masks is a union.
            mask = sum(r.mask for r in child)
            for i in reversed(order[:-1]):
                mask ^= child[i].mask
                route = f.path(i, f.learned, self.zero, mask)
                if route.profit > child[i].profit:
                    child[i] = route
                mask |= child[i].mask
            if total(child) >= total(current) - rng.expovariate(1 / 15):
                self.record(child)
                current = child

    def negotiate(self):
        """Temporarily allow contested orders, then repair every conflict."""
        f = self.f
        rng = self.rng
        for step in range(50):
            self.check()
            sol = self.candidates[rng.choice(sorted(self.candidates)[-8:])][:]
            order = rng.sample(self.ships, f.m)
            noise = rng.uniform(2, 12)
            for phase, (free, fee) in enumerate(
                [(0.85, 3), (0.45, 16), (0, 0), (0, 0)]
            ):
                if phase:
                    rng.shuffle(order)
                for i in order:
                    mask = 0
                    for k in self.ships:
                        if i != k:
                            mask |= sol[k].mask
                    if fee:
                        graph = f.short if step % 9 == phase else f.learned
                        prices = [
                            (p + fee if mask & bit else free * p)
                            + rng.uniform(-noise, noise)
                            for p, bit in zip(self.avg, f.bits)
                        ]
                        route = f.path(i, graph, prices)
                        f.remember(i, route)
                    else:
                        route = f.path(i, f.learned, self.zero, mask)
                        if route.profit <= sol[i].profit and not mask & sol[i].mask:
                            continue
                    sol[i] = route
            self.record(sol)

    def route_pool(self):
        """Index each order by the bitset of candidate routes using it."""
        f = self.f
        active = f.live_masks()
        options = []
        use = []
        for i in self.ships:
            prices = self.avg[:]
            for j in self.best[i].orders:
                prices[j] -= 7
            pool = enumerate_paths(f, i, prices, active, self.check)
            # A tie in the archive can replace the original incumbent.
            pool.append(self.best[i])
            pool.extend(sol[i] for sol in self.candidates.values())
            unique = {}
            for route in pool:
                old = unique.get(route.mask)
                if old is None or route.profit > old.profit:
                    unique[route.mask] = route
            routes = sorted(unique.values())
            options.append(routes)
            row = [0] * f.n
            for index, route in enumerate(routes):
                bit = 1 << index
                for j in route.orders:
                    row[j] |= bit
            use.append(row)
        return options, use

    def pack(self):
        options, use = self.route_pool()

        @cache
        def allowed(i, index, k):
            banned = 0
            for j in options[i][index].orders:
                banned |= use[k][j]
            return ~banned

        choice = [None] * self.f.m
        target = total(self.best)

        def visit(rest, score):
            nonlocal target, budget
            self.check()
            budget -= 1
            top = score
            size = float("inf")
            for i, available in rest:
                # Lists are sorted by profit. Ignore future conflicts for a bound.
                top += options[i][available.bit_length() - 1].profit
                count = available.bit_count()
                if count < size:
                    size = count
                    nxt = i
                    bits = available
            if top <= target:
                return
            if len(rest) == 1:
                choice[nxt] = options[nxt][bits.bit_length() - 1]
                target = top
                self.best = choice[:]
                return
            remain = [(i, available) for i, available in rest if i != nxt]
            base = top - options[nxt][bits.bit_length() - 1].profit
            while bits and budget > 0:
                index = bits.bit_length() - 1
                route = options[nxt][index]
                if base + route.profit <= target:
                    break
                child = []
                for i, available in remain:
                    available &= allowed(nxt, index, i)
                    if not available:
                        break
                    child.append((i, available))
                else:
                    choice[nxt] = route
                    visit(child, score + route.profit)
                bits ^= 1 << index

        rng = self.rng
        for step in range(80):
            sol = self.best
            if step % 3 == 0:
                sol = self.candidates[rng.choice(sorted(self.candidates)[-8:])]
            left = rng.randrange(-30, 100)
            right = left + rng.randrange(150, 245)
            prob = rng.uniform(0.04, 0.28)
            fixed = []
            for route in sol:
                if step % 2:
                    fixed.append([j for j in route.orders if rng.random() < prob])
                else:
                    fixed.append(
                        [
                            j
                            for j in route.orders
                            if not left <= self.f.early[j] <= right
                        ]
                    )
            rest = []
            for i in self.ships:
                bits = (1 << len(options[i])) - 1
                for k, row in enumerate(fixed):
                    for j in row:
                        bits &= use[i][j] if k == i else ~use[i][j]
                rest.append((i, bits))
            budget = 1700
            visit(rest, 0)
        allowed.cache_clear()

    def polish(self):
        mask = sum(r.mask for r in self.best)
        self.best = self.best[:]
        for i in self.ships:
            self.check()
            mask ^= self.best[i].mask
            route = self.f.path(i, self.f.arcs, self.zero, mask)
            if route.profit > self.best[i].profit:
                self.best[i] = route
            mask |= self.best[i].mask

    def solve(self):
        if self.f.m and self.f.n:
            try:
                self.price()
                self.rebuild()
                self.negotiate()
                self.pack()
                self.polish()
            except TimeLimit:
                pass
        return [route.orders for route in self.best]


def main():
    deadline = perf_counter() + 2.45
    fleet = Fleet(json.load(sys.stdin))
    print(json.dumps(Search(fleet, deadline).solve(), separators=(",", ":")))


if __name__ == "__main__":
    main()
