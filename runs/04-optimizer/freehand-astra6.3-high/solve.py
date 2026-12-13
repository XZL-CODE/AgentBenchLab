"""Single-process fleet scheduler: order prices, route DAGs and joint beam search."""

import gc
import json
import random
import sys
from time import perf_counter


class Scheduler:
    def __init__(self, case, deadline):
        self.deadline = deadline
        stations = case['stations']
        ships = case['ships']
        orders = case['orders']
        self.n = n = len(orders)
        self.m = len(ships)
        self.bits = [1 << i for i in range(n)]
        self.cost = [s['cost'] for s in ships]
        self.due = [o['due'] for o in orders]
        self.reward = [o['reward'] for o in orders]
        self.horizon = max(self.due, default=0)
        d = [[abs(x-u) + abs(y-v) for u, v in stations] for x, y in stations]
        origins = [o['origin'] for o in orders]
        dest = [o['dest'] for o in orders]
        trip = [d[i][j] for i, j in zip(origins, dest)]
        self.early = [o['ready'] + t for o, t in zip(orders, trip)]
        # Rows 0..n-1 are previous deliveries; n+h is ship h's initial state.
        self.dist = [[d[pos][a] + t for a, t in zip(origins, trip)]
                     for pos in dest + [s['start'] for s in ships]]
        self.jobs = [[i for i, o in enumerate(orders)
                      if o['mass'] <= s['capacity'] and
                      max(self.early[i], self.dist[n+h][i]) <= self.due[i]]
                     for h, s in enumerate(ships)]
        self.best = 0
        self.routes = [[] for _ in ships]

    def check_time(self):
        if perf_counter() >= self.deadline:
            raise TimeoutError

    def consider(self, routes):
        """Only save a complete, conflict-free plan. Ignore all search prices."""
        seen = set()
        value = 0
        for h, route in enumerate(routes):
            prev, t = self.n + h, 0
            for j in route:
                if j in seen or j not in self.jobs[h]:
                    return
                seen.add(j)
                length = self.dist[prev][j]
                t = max(t + length, self.early[j])
                if t > self.due[j]:
                    return
                value += self.reward[j] - length * self.cost[h]
                prev = j
        if value > self.best:
            self.best = value
            self.routes = [list(r) for r in routes]

    def greedy(self):
        # Cheap incumbent, also useful when the horizon is too large to tabulate.
        prev = list(range(self.n, self.n + self.m))
        times = [0] * self.m
        routes = [[] for _ in prev]
        for j in sorted(range(self.n), key=self.due.__getitem__):
            gain = 0
            for h in range(self.m):
                if j not in self.jobs[h]:
                    continue
                length = self.dist[prev[h]][j]
                finish = max(times[h] + length, self.early[j])
                v = self.reward[j] - self.cost[h] * length
                if finish <= self.due[j] and v >= gain and v > 0:
                    gain, ship, arrival = v, h, finish
            if gain:
                routes[ship].append(j)
                prev[ship], times[ship] = j, arrival
        self.consider(routes)

    def prepare(self):
        self.first, self.full, self.short = [], [], []
        for h, jobs in enumerate(self.jobs):
            self.check_time()
            cost = self.cost[h]
            start = self.dist[self.n + h]
            self.first.append([(max(self.early[j], start[j]), j,
                                self.reward[j] - cost * start[j]) for j in jobs])
            full = [None] * self.n
            short = [None] * self.n
            speed = max(3, len(jobs)**0.4)
            for i in jobs:
                # Group by 8 ticks solely for indexing. Always use exact times
                # to enforce the deadline b = latest possible departure from i.
                edges = [(j, l, self.early[j], self.due[j]-l,
                          self.reward[j]-cost*l, self.bits[j])
                         for j in jobs if j != i and
                         self.early[i] + (l := self.dist[i][j]) <= self.due[j]]
                full[i] = [None] * (self.early[i] >> 3)
                short[i] = full[i].copy()
                for slot in range(self.early[i] >> 3, (self.due[i] >> 3) + 1):
                    t = slot * 8
                    options = [e for e in edges if e[3] >= t and e[2] <= t+e[1]+60]
                    options.sort(key=lambda e: speed*max(e[1], e[2]-t-4) - .60*e[4])
                    full[i].append(options)
                    short[i].append(options[:10])
            self.full.append(full)
            self.short.append(short)
        self.scores = [[0]*self.n for _ in range(self.horizon+1)]
        self.states = [[None]*self.n for _ in range(self.horizon+1)]

    def bid(self, h, prices, exclude=0):
        """Fast approximate single-ship DP, with one label per (order,time)."""
        queue = [[] for _ in range(self.horizon+1)]
        scores, states, bits = self.scores, self.states, self.bits
        for t, j, v in self.first[h]:
            if not bits[j] & exclude and v > 0:
                queue[t].append(j)
                scores[t][j] = v
                states[t][j] = (0, ())
        best = [0]*self.n
        succ = (self.full if exclude else self.short)[h]
        top, answer, mask = 0, (), 0
        for t, bucket in enumerate(queue):
            for i in bucket:
                val = scores[t][i]
                scores[t][i] = 0
                if val <= best[i]:
                    continue
                best[i] = val
                used, route = states[t][i]
                val -= prices[i]
                used |= bits[i]
                route += (i,)
                if val > top:
                    top, answer, mask = val, route, used
                block = used | exclude
                for j, length, early, latest, gain, bit in succ[i][t >> 3]:
                    if t <= latest and (v := val+gain) > best[j] and not block & bit:
                        u = t + length
                        if u < early:
                            u = early
                        row = scores[u]
                        if v > row[j]:
                            if not row[j]:
                                queue[u].append(j)
                            row[j] = v
                            states[u][j] = (used, route)
        return top + sum(prices[j] for j in answer), mask, answer

    def repair(self, bids, prices, order, rng):
        plan = bids.copy()
        rng.shuffle(order)
        mask = 0
        for h in order:
            if plan[h][1] & mask:
                plan[h] = self.bid(h, prices, mask)
            mask |= plan[h][1]
        rng.shuffle(order)
        zero = [0]*self.n
        for h in order:
            others = mask ^ plan[h][1]
            candidate = self.bid(h, zero, others)
            if candidate[0] > plan[h][0]:
                plan[h] = candidate
                mask = others | candidate[1]
        self.consider([r for _, _, r in plan])

    def auction(self):
        rng = random.Random(12345)
        prices, count, total = [0]*self.n, [0]*self.n, [0]*self.n
        bids = [(0, 0, ())]*self.m
        order = list(range(self.m))
        for it in range(55):
            self.check_time()
            step = round(26*max(0, 1-it/48)**2 + 3)
            penalty = step if it < 45 else 3 + int((it-45)*.9)
            rng.shuffle(order)
            for h in order:
                for i in bids[h][2]:
                    count[i] -= 1
                # Account for other ships' bids in this very sweep.
                quote = [max(0, p + penalty*k - penalty//2)
                         for p, k in zip(prices, count)]
                bids[h] = self.bid(h, quote)
                for i in bids[h][2]:
                    count[i] += 1
            if it in (39, 44, 49, 54):
                self.repair(bids, prices, order, rng)
            if it >= 35:
                total = [a+p for a, p in zip(total, prices)]
            prices = [max(0, p + step*(k-1)) for p, k in zip(prices, count)]
        return [round(x/20) for x in total]

    def build_ship(self, h, prices):
        """Postorder number the route DAG. State 0 means retire this ship."""
        n, bits, jobs = self.n, self.bits, self.jobs[h]
        adj, future = self.full[h], self.future
        cache = [{} for _ in self.dist]
        reach = [None] * len(self.dist)
        for i in jobs + [n+h]:
            row = [0]*((self.due[i] if i < n else 0)+1)
            for j in jobs:
                b = self.due[j] - self.dist[i][j]
                if i != j and b >= 0:
                    row[min(b, len(row)-1)] |= bits[j]
            live = 0
            for t in range(len(row)-1, -1, -1):
                live |= row[t]
                row[t] = live
            reach[i] = row
        initial = [(j, t, t, 0, gain, bits[j]) for t, j, gain in self.first[h]]

        def visit(i, t, used):
            # A past job not directly reachable now cannot become reachable
            # later, by the triangle inequality. Thus its bit can be forgotten.
            key = t, used
            saved = cache[i].get(key)
            if saved is not None:
                return saved
            if i < n:
                used |= bits[i]
                edges = adj[i][t >> 3][:24]
            else:
                edges = initial
            top, choices = 0, [(0, 0, 0)]
            for j, length, early, latest, gain, bit in edges:
                if t > latest or used & bit:
                    continue
                u = t + length
                if u < early:
                    u = early
                child = visit(j, u, used & reach[j][u])
                val = gain - prices[j] + future[child]
                if val > top:
                    top = val
                choices.append((val, bit, child))
            x = len(future)
            if x % 512 == 0:
                self.check_time()
            cache[i][key] = x
            future.append(top)
            self.avail.append(reach[i][t])
            self.times.append(t)
            self.job.append(i)
            self.owner.append(h)
            # Store opportunity loss, not profit. The best edge costs zero.
            self.arcs.append(sorted((top-v, bit, k) for v, bit, k in choices
                                    if top-v < 150))
            return x

        root = visit(n+h, 0, 0)
        del visit
        return root

    def refine(self, prices):
        """Reprice on the subgraph of paths close to each ship's best bid."""
        arcs, job, n = self.arcs, self.job, self.n
        limit = 80
        extra = [limit+1]*len(arcs)
        for x in self.roots:
            extra[x] = 0
        sub = []
        for x in range(len(arcs)-1, 0, -1):
            if extra[x] > limit:
                continue
            options = []
            for loss, _, k in arcs[x]:
                d = extra[x] + loss
                if d > limit:
                    break
                if d < extra[k]:
                    extra[k] = d
                options.append((loss, k, job[k]))
            sub.append((x, options))
        sub.reverse()
        delta, nxt = [0]*len(arcs), [0]*len(arcs)
        # job[0] == -1 indexes a dummy zero adjustment for stopping.
        move, total = [0]*(n+1), [0]*n
        for it in range(70):
            if it % 8 == 0:
                self.check_time()
            for x, options in sub:
                low = 10**12
                for loss, k, j in options:
                    val = loss + move[j] + delta[k]
                    if val < low:
                        low, nxt[x] = val, k
                delta[x] = low
            count = [-1]*n
            for root in self.roots:
                k = nxt[root]
                while k:
                    count[job[k]] += 1
                    k = nxt[k]
            step = 1 + int(5*(1-it/70)**2)
            for i, c in enumerate(count):
                move[i] = max(-prices[i], move[i] + step*c)
                if it >= 45:
                    total[i] += move[i]
        move = [max(-17, min(17, round(v/26))) for v in total] + [0]
        for x, options in enumerate(arcs):
            if not options:
                continue
            adjusted = [(loss+move[job[k]]+delta[k], bit, k) for loss, bit, k in options]
            adjusted.sort()
            cost = delta[x] = adjusted[0][0]
            self.future[x] -= cost
            arcs[x] = [(v-cost, bit, k) for v, bit, k in adjusted]
        return [p+d for p, d in zip(prices, move)]

    def beam(self, prices, width):
        avail, times, arcs = self.avail, self.times, self.arcs
        reachable = 0
        for x in self.roots:
            reachable |= avail[x]
        price = {bit: p for bit, p in zip(self.bits, prices) if p}
        priced = sum(price)
        # Relax future conflicts, but give back each reachable price only once.
        upper = sum(self.future[x] for x in self.roots)
        upper += sum(p for bit, p in price.items() if bit & reachable)
        level = [(upper, upper, self.roots, reachable, ())]

        # Best single-ship suffix and the penalty if another ship has already
        # taken some of it. Only descend into blocked suffixes, lazily.
        paths = [0]*len(arcs)
        cache = [{} for _ in arcs]
        for x, options in enumerate(arcs):
            if options:
                _, bit, k = options[0]
                paths[x] = bit | paths[k]

        def penalty(x, missing):
            missing &= avail[x]
            row = cache[x]
            if missing in row:
                return row[missing]
            low = 150
            for loss, bit, k in arcs[x]:
                if loss >= low:
                    break
                if bit & missing:
                    continue
                if paths[k] & missing:
                    loss += penalty(k, missing)
                if loss < low:
                    low = loss
            row[missing] = low
            return low

        while level:
            self.check_time()
            new = {}
            cut, next_cut = self.best, width*2
            for rank, bound, state, remaining, path in level:
                if rank <= cut:
                    break
                # Decide for the earliest-free ship. Other ships' routes are
                # independent except for the mask of still selectable orders.
                x = min(state, key=times.__getitem__)
                if x == 0:
                    routes = [[] for _ in state]
                    while path:
                        path, k = path
                        if k:
                            routes[self.owner[k]].append(self.job[k])
                    for route in routes:
                        route.reverse()
                    self.consider(routes)
                    break
                idx = state.index(x)
                left, right = state[:idx], state[idx+1:]
                other = 0
                for k in left:
                    other |= avail[k]
                for k in right:
                    other |= avail[k]
                at_risk = remaining & ~other & priced
                for loss, bit, k in arcs[x]:
                    val = bound - loss
                    if val <= cut:
                        break
                    if bit and not bit & remaining:
                        continue
                    # The chosen job realizes its price. Any other job that
                    # becomes unreachable loses its price from the bound.
                    missed = at_risk & ~(avail[k] | bit)
                    while missed:
                        lsb = missed & -missed
                        val -= price[lsb]
                        missed ^= lsb
                    if val <= cut:
                        continue
                    rest = (remaining ^ bit) & (avail[k] | other)
                    ships = left + (k,) + right
                    key = ships, rest
                    if key in new and val <= new[key][1]:
                        continue
                    missing, priority = ~rest, val
                    for y in ships:
                        if paths[y] & missing:
                            priority -= penalty(y, missing)
                            if priority <= cut:
                                break
                    if priority > cut:
                        new[key] = (priority, val, ships, rest, (path, k))
                if len(new) >= next_cut:
                    cut = max(cut, sorted(z[0] for z in new.values())[-width]-1)
                    next_cut += width
            level = sorted(new.values(), key=lambda z: -z[0])[:width]
        del penalty

    def polish(self):
        # Let each ship use its own jobs and any unassigned jobs, at true cost.
        zero = [0]*self.n
        for h in range(self.m):
            self.check_time()
            used = sum(self.bits[j] for g, r in enumerate(self.routes) if g != h for j in r)
            routes = self.routes.copy()
            routes[h] = self.bid(h, zero, used)[2]
            self.consider(routes)

    def solve(self):
        if not self.m or not self.n:
            return self.routes
        self.greedy()
        if self.horizon > 2000 or self.n > 300:
            return self.routes
        try:
            self.prepare()
            prices = self.auction()
            self.future, self.avail, self.times = [0], [0], [self.horizon+1]
            self.job, self.owner, self.arcs = [-1], [-1], [[]]
            self.roots = tuple(self.build_ship(h, prices) for h in range(self.m))
            prices = self.refine(prices)
            width = min(1200, max(340, 28000000 // len(self.arcs)))
            self.beam(prices, width)
            self.polish()
        except TimeoutError:
            # No partially constructed plan is ever returned.
            pass
        return self.routes


if __name__ == '__main__':
    deadline = perf_counter() + 2.47
    gc.disable()  # One short-lived process; avoid collection during search.
    result = Scheduler(json.load(sys.stdin), deadline).solve()
    print(json.dumps(result, separators=(',', ':')))
