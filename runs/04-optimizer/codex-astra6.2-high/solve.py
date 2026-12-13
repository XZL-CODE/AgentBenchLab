"""Fleet scheduling by priced single-ship route search and fleet improvement."""

import heapq
import json
import random
import sys
from bisect import bisect_right


class Planner:
    def __init__(self, case):
        stations = case["stations"]
        self.distance = [
            [abs(x - u) + abs(y - v) for u, v in stations] for x, y in stations
        ]
        self.orders = case["orders"]
        self.ships = case["ships"]
        self.bits = [1 << i for i in range(len(self.orders))]
        self.models = [self.make_model(ship) for ship in self.ships]
        self.zero = [0] * len(self.orders)
        self.cache = [{} for _ in self.ships]
        self.random = random.Random(72819)

    def make_model(self, ship):
        """Build time-ordered delivery nodes and feasible pickup transitions."""
        distance = self.distance
        jobs = []
        for i, order in enumerate(self.orders):
            if order["mass"] > ship["capacity"]:
                continue
            origin = order["origin"]
            dest = order["dest"]
            trip = distance[origin][dest]
            first = max(order["ready"], distance[ship["start"]][origin])
            last = order["due"] - trip
            if first <= last:
                jobs.append((i, origin, dest, trip, first, last))

        # Separate the two cases in max(ready, arrival). For a first pickup
        # we query earlier station labels. Later pickups must leave immediately.
        possible = {
            (t + trip, dest)
            for _, _, dest, trip, first, last in jobs
            for t in range(first, last + 1)
        }
        possible.update((first, -1) for _, _, _, _, first, _ in jobs)
        points = sorted(possible)
        node = {point: k for k, point in enumerate(points)}
        deliveries = [[] for _ in distance]
        for k, (t, dest) in enumerate(points):
            if dest >= 0:
                deliveries[dest].append((t, k))
        openings = {}
        for i, origin, dest, trip, first, _ in jobs:
            options = []
            for station, row in enumerate(distance):
                empty = row[origin]
                prior = deliveries[station]
                # Same-time deliveries follow the opening node. Their own
                # outgoing edges handle a pickup with exactly zero wait.
                limit = (first - empty, node[first, -1] - 1)
                index = bisect_right(prior, limit) - 1
                if index >= 0:
                    options.append((prior[index][1], ship["cost"] * empty))
            direct = -ship["cost"] * distance[ship["start"]][origin]
            openings.setdefault(first, []).append(
                (i, node[first + trip, dest], direct, options)
            )
        edges = []
        for k, (t, dest) in enumerate(points):
            if dest < 0:
                edges.append(openings[t])
                continue
            outgoing = []
            for j, origin, end, trip, first, last in jobs:
                empty = distance[dest][origin]
                pickup = t + empty
                if first <= pickup <= last:
                    target = node[pickup + trip, end]
                    if target > k:
                        outgoing.append((j, target, ship["cost"] * empty))
            edges.append(outgoing)
        gains = [
            o["reward"] - ship["cost"] * distance[o["origin"]][o["dest"]]
            for o in self.orders
        ]
        return points, edges, gains

    def route(self, s, prices, blocked):
        points, edges, gains = self.models[s]
        # Each label carries its priced profit, its used-order mask and a
        # linked route. Keep the highest profit reaching each delivery node.
        labels = [None] * len(points)
        station_best = [None] * len(self.distance)
        bits = self.bits
        gains = [g - p for g, p in zip(gains, prices)]
        best = (0, 0, None)
        for k, (t, dest) in enumerate(points):
            if dest < 0:
                for i, target, access, options in edges[k]:
                    if blocked[i]:
                        continue
                    used = 0
                    path = None
                    for source, cost in options:
                        label = labels[source]
                        if label is None:
                            continue
                        value, mask, prefix = label
                        if value - cost > access and not mask & bits[i]:
                            access, used, path = value - cost, mask, prefix
                    score = access + gains[i]
                    old = labels[target]
                    if old is None or score > old[0]:
                        labels[target] = (score, used | bits[i], (i, path))
                continue
            label = labels[k]
            earlier = station_best[dest]
            if label is None or (earlier is not None and earlier[0] >= label[0]):
                labels[k] = earlier
                continue
            station_best[dest] = label
            if label[0] > best[0]:
                best = label
            value, used, path = label
            for i, target, cost in edges[k]:
                if blocked[i] or used & bits[i]:
                    continue
                score = value + gains[i] - cost
                old = labels[target]
                if old is None or score > old[0]:
                    labels[target] = (score, used | bits[i], (i, path))
        route = []
        path = best[2]
        while path is not None:
            i, path = path
            route.append(i)
        route.reverse()
        return route

    def available_route(self, s, blocked):
        key = bytes(blocked)
        cache = self.cache[s]
        if key not in cache:
            cache[key] = self.route(s, self.zero, blocked)
        return cache[key]

    def profit(self, s, route):
        ship = self.ships[s]
        pos = ship["start"]
        value = 0
        for i in route:
            order = self.orders[i]
            origin, dest = order["origin"], order["dest"]
            value += order["reward"] - ship["cost"] * (
                self.distance[pos][origin] + self.distance[origin][dest]
            )
            pos = dest
        return value

    def advance(self, ship, pos, time, i):
        order = self.orders[i]
        if order["mass"] > ship["capacity"]:
            return None
        origin, dest = order["origin"], order["dest"]
        empty = self.distance[pos][origin]
        trip = self.distance[origin][dest]
        finish = max(time + empty, order["ready"]) + trip
        if finish > order["due"]:
            return None
        return finish, order["reward"] - ship["cost"] * (empty + trip)

    def deadline_routes(self):
        routes = [[] for _ in self.ships]
        states = [(ship["start"], 0) for ship in self.ships]
        for i in sorted(range(len(self.orders)), key=lambda j: self.orders[j]["due"]):
            choices = []
            for s, ship in enumerate(self.ships):
                step = self.advance(ship, *states[s], i)
                if step is not None and step[1] > 0:
                    finish, gain = step
                    choices.append((gain, s, finish))
            if choices:
                _, s, finish = max(choices)
                routes[s].append(i)
                states[s] = (self.orders[i]["dest"], finish)
        return routes

    def fill_gaps(self, routes):
        """Insert profitable unused orders between a fixed prefix and suffix."""
        remaining = set(range(len(self.orders)))
        for route in routes:
            remaining.difference_update(route)
        while remaining:
            best_gain = 0
            best_move = None
            candidates = sorted(remaining)
            for s, (ship, route) in enumerate(zip(self.ships, routes)):
                # Latest pickup of each fixed suffix, including onward travel.
                latest = [0] * len(route)
                for k in reversed(range(len(route))):
                    order = self.orders[route[k]]
                    origin, dest = order["origin"], order["dest"]
                    deadline = order["due"]
                    if k + 1 < len(route):
                        next_origin = self.orders[route[k + 1]]["origin"]
                        deadline = min(
                            deadline, latest[k + 1] - self.distance[dest][next_origin]
                        )
                    latest[k] = deadline - self.distance[origin][dest]
                pos, time = ship["start"], 0
                for k in range(len(route) + 1):
                    following = (
                        self.orders[route[k]]["origin"] if k < len(route) else None
                    )
                    for i in candidates:
                        step = self.advance(ship, pos, time, i)
                        if step is None:
                            continue
                        finish, gain = step
                        if following is not None:
                            onward = self.distance[self.orders[i]["dest"]][following]
                            if finish + onward > latest[k]:
                                continue
                            gain += ship["cost"] * (
                                self.distance[pos][following] - onward
                            )
                        if gain > best_gain:
                            best_gain = gain
                            best_move = (s, k, i)
                    if following is not None:
                        time, _ = self.advance(ship, pos, time, route[k])
                        pos = self.orders[route[k]]["dest"]
            if best_move is None:
                break
            s, k, i = best_move
            # Replace the list because the old route can be a cached answer.
            routes[s] = routes[s][:k] + [i] + routes[s][k:]
            remaining.remove(i)
        return routes

    def refine(self, routes, blocked, order):
        for s in order:
            old = routes[s]
            for i in old:
                blocked[i] = 0
            new = self.available_route(s, blocked)
            if self.profit(s, new) > self.profit(s, old):
                routes[s] = new
            for i in routes[s]:
                blocked[i] = 1

    def improve(self, initial, prices):
        rng = self.random
        indices = list(range(len(initial)))
        zero = self.zero
        best = current = initial
        best_profit = current_profit = sum(
            self.profit(s, route) for s, route in enumerate(initial)
        )
        for iteration in range(100):
            routes = current.copy()
            rng.shuffle(indices)
            s = indices[0]
            penalty = zero.copy()
            scale = rng.uniform(0.55, 1.6)
            for other in indices[1:]:
                for i in routes[other]:
                    penalty[i] = int((prices[i] + 12) * scale * rng.uniform(0.55, 1.5))
            proposal = self.route(s, penalty, zero)
            used = set(proposal)
            routes[s] = proposal
            for other in indices[1:]:
                routes[other] = [i for i in routes[other] if i not in used]
            blocked = zero.copy()
            for route in routes:
                for i in route:
                    blocked[i] = 1
            self.refine(routes, blocked, indices[1:] + [s])
            value = sum(self.profit(k, route) for k, route in enumerate(routes))
            if value >= current_profit - rng.randrange(35):
                current, current_profit = routes, value
            if value > best_profit:
                best, best_profit = routes, value
            if iteration % 12 == 11:
                current, current_profit = best, best_profit
        return best

    def improve_pairs(self, initial, prices):
        """Reassign contested orders by branching on which ship may use them."""
        routes = initial.copy()
        zero = self.zero
        pairs = [(a, b) for a in range(len(routes)) for b in range(a)]
        for _ in range(2):
            self.random.shuffle(pairs)
            for a, b in pairs:
                ships = (a, b)
                taken = zero.copy()
                for k, route in enumerate(routes):
                    if k not in ships:
                        for i in route:
                            taken[i] = 1
                routes[a], routes[b] = self.resolve_pair(
                    ships, (routes[a], routes[b]), taken, prices
                )
        return routes

    def resolve_pair(self, ships, incumbents, taken, prices):
        incumbent_value = sum(self.profit(s, r) for s, r in zip(ships, incumbents))
        serial = 0
        queue = []
        memo = ({}, {})

        def get(side, bans):
            cache = memo[side]
            if bans not in cache:
                flags = taken.copy()
                for i in bans:
                    flags[i] = 1
                line = self.available_route(ships[side], flags)
                cache[bans] = (line, set(line), self.profit(ships[side], line))
            return cache[bans]

        def enqueue(left, right):
            nonlocal serial, incumbents, incumbent_value
            x, y = get(0, left), get(1, right)
            total = x[2] + y[2]
            if total <= incumbent_value:
                return
            shared = x[1] & y[1]
            if not shared:
                incumbents = (x[0], y[0])
                incumbent_value = total
                return
            # Estimate the cost of resolving conflicts to prioritize the queue.
            hint = total - sum(prices[i] for i in shared) * 0.7
            conflict = max(sorted(shared), key=prices.__getitem__)
            serial += 1
            heapq.heappush(queue, (-hint, serial, left, right, conflict))

        enqueue(frozenset(), frozenset())
        for _ in range(22):
            if not queue:
                break
            _, _, left, right, i = heapq.heappop(queue)
            enqueue(left | {i}, right)
            enqueue(left, right | {i})
        return incumbents

    def solve(self):
        count = len(self.ships)
        zero = self.zero
        if not count:
            return []
        prices = zero.copy()
        best = self.deadline_routes()
        best_profit = sum(self.profit(s, r) for s, r in enumerate(best))
        for iteration in range(30):
            demand = zero.copy()
            plans = []
            for s in range(count):
                route = self.route(s, prices, zero)
                plans.append(route)
                for i in route:
                    demand[i] += 1
            # Preserve each ship's uncontested orders, then rebuild one ship at a time.
            routes = [[i for i in route if demand[i] == 1] for route in plans]
            indices = list(range(count))
            self.random.shuffle(indices)
            blocked = zero.copy()
            for route in routes:
                for i in route:
                    blocked[i] = 1
            self.refine(routes, blocked, indices)
            value = sum(self.profit(s, r) for s, r in enumerate(routes))
            if value > best_profit:
                best_profit, best = value, routes
            step = max(4, 30 - iteration)
            prices = [max(0, p + step * (d - 1)) for p, d in zip(prices, demand)]
        best = self.improve(best, prices)
        best = self.improve_pairs(best, prices)
        return self.fill_gaps(best)


if __name__ == "__main__":
    case = json.load(sys.stdin)
    json.dump(Planner(case).solve(), sys.stdout, separators=(",", ":"))
    sys.stdout.write("\n")
