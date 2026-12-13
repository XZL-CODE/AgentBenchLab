"""Fleet routing by priced single-ship paths and coordinated re-optimization."""
import json
import random
import sys
from bisect import bisect_right, bisect_left
from time import monotonic


# Fixed iteration counts are the primary budget; the clock is a fail-safe.
REBUILD_ROUNDS = (100, 36)
WINDOW_ROUNDS = (360, 128)


class Ship:
    def __init__(self, ship, orders, dist):
        self.cost = c = ship['cost']
        start = ship['start']
        self.init = [(dist[start][o], -dist[start][o] * c) for o in range(len(dist))]
        rows = []
        for k, order in enumerate(orders):
            o, d = order['origin'], order['dest']
            trip = dist[o][d]
            a, b = order['ready'], order['due'] - trip
            if ship['capacity'] >= order['mass'] and max(dist[start][o], a) <= b:
                rows.append((a + order['due'], k, o, d, a, b, trip, order['reward'] - c*trip))
        parts = []
        for _,k,o,d,a,b,trip,g in rows:
            count = 1+(b-a)//18
            for j in range(count):
                lo = a+(b+1-a)*j//count
                hi = a+(b+1-a)*(j+1)//count-1
                parts.append((lo+hi+trip,k,o,d,lo,hi,trip,g))
        self.parts = sorted(parts)
        self.origins = set(r[2] for r in rows)
        self.targets = [[(o, dist[d][o], c*dist[d][o]) for o in sorted(self.origins)] for d in range(len(dist))]

    def path(self, banned, prices, rng=None):
        # Frontier at each pickup station: (increasing arrival times, increasing
        # adjusted profits, immutable backpointers). Initial empty approach.
        fr = [([t], [v], [(0, None)]) for t, v in self.init]
        rows = self.parts
        if rng is not None:
            rows = sorted(rows, key=lambda r:r[0] + rng.randrange(-16, 17))
        best = 0
        path = None
        for _, k, o, d, a, b, trip, gain in rows:
            if k in banned:
                continue
            ts, vs, ps = fr[o]
            end = bisect_right(ts, b)
            gain -= prices[k]
            if not end or gain <= 0:
                continue
            first = max(0, bisect_right(ts, a, 0, end)-1)
            bit = 1 << k
            # A repeated order can dominate another pointer at the same
            # station. Look back for an earlier usable label when waiting.
            while first and ps[first][0] & bit:
                first -= 1
            labels = [(max(a, ts[i]) + trip, vs[i] + gain, (ps[i][0]|bit, (k, ps[i][1])))
                      for i in range(first, end) if not ps[i][0] & bit]
            if not labels: continue
            if labels[-1][1] > best:
                best, (_, path) = labels[-1][1:]
            for s, delay, cost in self.targets[d]:
                times, vals, ptr = fr[s]
                # If even the highest new value is dominated at the earliest
                # arrival, the entire batch can be discarded.
                i = bisect_right(times, labels[0][0]+delay)
                if i and vals[i-1] >= labels[-1][1]-cost:
                    continue
                for t, v, p in labels:
                    t += delay
                    v -= cost
                    i = bisect_right(times, t)
                    if i and vals[i-1] >= v:
                        continue
                    lo = i - (i > 0 and times[i-1] == t)
                    hi = bisect_right(vals, v, i)
                    times[lo:hi] = [t]
                    vals[lo:hi] = [v]
                    ptr[lo:hi] = [p]
        route = []
        while path is not None:
            k, path = path
            route.append(k)
        route.reverse()
        return route, best + sum(prices[k] for k in route)


class Neighborhood:
    """Remove a band of visits; jointly reconnect fixed prefixes and suffixes."""
    def __init__(self, case, dist):
        self.dist = dist
        self.ships = case['ships']
        self.jobs = [(o['origin'],o['dest'],o['ready'],o['due'],o['mass'],o['reward'],
                      dist[o['origin']][o['dest']]) for o in case['orders']]
        self.horizon = max((j[3] for j in self.jobs), default=0)

    def revise(self, sol, seq, center, width):
        jobs,dist = self.jobs,self.dist
        frozen = {k for i,(r,_) in enumerate(sol) if i not in seq for k in r}
        gaps = []
        for i in seq:
            route = sol[i][0]
            pos = self.ships[i]['start']; t = 0
            stamps = []; states = [(pos,t)]
            for k in route:
                o,d,a,_,_,_,trip = jobs[k]
                load = max(t+dist[pos][o],a)
                stamps.append(load+trip/2)
                pos,t = d,load+trip
                states.append((pos,t))
            l = bisect_left(stamps,center-width)
            h = bisect_right(stamps,center+width)
            frozen.update(route[:l]); frozen.update(route[h:])
            # Latest permissible pickup at first fixed suffix order.
            stop = None; limit = self.horizon
            for k in reversed(route[h:]):
                o,d,_,b,_,_,trip = jobs[k]
                limit = min(b,limit-dist[d][stop] if stop is not None else b)-trip
                stop = o
            gaps.append((i,l,h,*states[l],stop,limit))

        pools = []; oldsum = 0
        for i,l,h,pos,t,stop,limit in gaps:
            route = sol[i][0]; ship = self.ships[i]; c = ship['cost']
            tail = [row[stop] if stop is not None else 0 for row in dist]
            old = tuple(route[l:h]); p = pos; value = 0; mask = 0
            for k in old:
                o,d,a,_,_,reward,trip = jobs[k]
                value += reward-c*(dist[p][o]+trip); p=d; mask |= 1<<k
            value -= c*tail[p]; oldsum += value
            options = {mask:(value,old)}
            avail = []
            for k,(o,d,a,b,mass,reward,trip) in enumerate(jobs):
                if mass>ship['capacity'] or k in frozen: continue
                end = min(b,limit-tail[d])
                if max(t+dist[pos][o],a)+trip <= end:
                    avail.append((k,1<<k,o,d,a+trip,end,trip,reward-trip*c))
            # For each position, sort by latest departure. Stop as soon as
            # none of the remaining transitions can meet its deadline.
            arcs = {}
            for p in {pos}|{x[3] for x in avail}:
                arcs[p] = sorted(((b-trip-dist[p][o],k,bit,d,early,trip+dist[p][o],g-c*dist[p][o])
                        for k,bit,o,d,early,b,trip,g in avail), reverse=True)
            steps = 0
            def visit(p,tm,value,mask,path):
                nonlocal steps
                steps += 1
                v = value-c*tail[p]
                if mask not in options or v>options[mask][0]: options[mask] = (v,path)
                for late,k,bit,d,early,dt,g in arcs[p]:
                    if tm>late or steps>=2400: break
                    if not mask&bit:
                        visit(d,max(early,tm+dt),value+g,mask|bit,path+(k,))
            visit(pos,t,0,0,())
            pool = sorted(((v,r,m) for m,(v,r) in options.items()),reverse=True)
            pools.append(pool[:160])
        # Combine one path per ship using a bounded branch-and-bound search.
        order = sorted(range(len(seq)),key=lambda j:len(pools[j]))
        pools = [pools[j] for j in order]; gaps = [gaps[j] for j in order]
        if sum(p[0][0] for p in pools)<=oldsum:
            return sol
        # Each bit stands for a candidate not excluded by earlier choices.
        # Longest remaining bit index gives the best compatible candidate.
        conflicts = []; remaining = []
        for pool in pools:
            pool.reverse()  # highest profit at highest bit
            forb = [0]*len(jobs)
            for j,(_,r,_) in enumerate(pool):
                bit = 1<<j
                for k in r: forb[k] |= bit
            conflicts.append(forb); remaining.append((1<<len(pool))-1)
        top = oldsum; answer = None; budget = 540
        def pack(depth,avail,score,picked,other_bound):
            nonlocal budget,answer,top
            bits = avail[0]; pool = pools[depth]
            while bits and budget:
                j = bits.bit_length()-1; v,r,_ = pool[j]
                score2 = score+v
                if score2+other_bound <= top: break
                if len(avail)==1:
                    top = score2; answer = picked+[r]; break
                budget -= 1; bits ^= 1<<j
                avail2 = []; bound = 0
                for ix,free in enumerate(avail[1:],depth+1):
                    f = conflicts[ix]; used = 0
                    for k in r: used |= f[k]
                    free &= ~used
                    if not free: break
                    avail2.append(free)
                    bound += pools[ix][free.bit_length()-1][0]
                else:
                    if score2+bound>top:
                        pack(depth+1,avail2,score2,picked+[r],bound-pools[depth+1][avail2[0].bit_length()-1][0])
        pack(0,remaining,0,[],sum(p[-1][0] for p in pools[1:]))
        if answer is not None:
            sol = sol.copy()
            for (i,l,h,*_),r in zip(gaps,answer):
                old = sol[i][0]; new = old[:l]+list(r)+old[h:]
                p = self.ships[i]['start']; value = 0
                for k in new:
                    o,d,_,_,_,reward,trip = jobs[k]
                    value+=reward-self.ships[i]['cost']*(dist[p][o]+trip); p=d
                sol[i] = new,value
        return sol


def schedule(case, until):
    stations = case['stations']
    dist = [[abs(x-u)+abs(y-v) for u,v in stations] for x,y in stations]
    ships = [Ship(s, case['orders'], dist) for s in case['ships']]
    n = len(case['orders'])
    m = len(ships)
    zero = [0]*n
    rng = random.Random(38271)
    best = [([], 0) for _ in ships]
    incumbent = 0
    inds = list(range(m))
    def save(sol):
        nonlocal incumbent, best
        value = sum(v for _,v in sol)
        if value > incumbent:
            incumbent, best = value, sol.copy()
        return value

    # Lower capacity ships get first pick in the initial feasible solution.
    sol = best.copy()
    ban = set()
    for i in sorted(inds, key=lambda i:case['ships'][i]['capacity']):
        sol[i] = ships[i].path(ban, zero)
        ban.update(sol[i][0])
    save(sol)
    prices = zero.copy()
    avg = zero.copy()
    empty = set()
    for it in range(48):
        if monotonic() >= until: break
        demand = [0]*n
        dual = sum(prices)
        sub = []
        for s in ships:
            r, v = s.path(empty, prices)
            dual += v - sum(prices[k] for k in r)
            for k in r: demand[k] += 1
            sub.append((r,v))
        if it % 3 == 0:
            rng.shuffle(inds)
            sol = best.copy()
            ban = set()
            for i in inds:
                r,v = sub[i]
                if not ban.isdisjoint(r): r,v = ships[i].path(ban, prices)
                sol[i] = r,v
                ban.update(r)
            save(sol)
        norm = sum((d-1)**2 for d,p in zip(demand,prices) if d>1 or p>0)
        step = max(2, min(48, (dual-incumbent) * (1.6 - it/48) / max(1,norm)))
        prices = [max(0, round(p+step*(d-1))) for p,d in zip(prices,demand)]
        avg = [0.85*a + 0.15*p for a,p in zip(avg,prices)]

    windows = Neighborhood(case, dist)
    for rebuilds, windows_to_try in zip(REBUILD_ROUNDS, WINDOW_ROUNDS):
        cur = best.copy()
        value = incumbent
        for it in range(rebuilds):
            if monotonic() >= until or not m: break
            count = rng.randint(min(2,m),m) if it%3 == 0 else min(2+(it%5==0), m)
            seq = rng.sample(inds, count)
            # Only the ships being rebuilt compete for the free jobs.
            w = rng.uniform(0.4, 1.25)
            pr = [round(v*w*rng.uniform(0.7,1.3)) for v in avg]
            sol = cur.copy()
            ban = {k for i,(r,_) in enumerate(sol) if i not in seq for k in r}
            for j,i in enumerate(seq):
                sol[i] = ships[i].path(ban, pr if j < count-1 else zero, rng if it%4 else None)
                ban.update(sol[i][0])
            score = save(sol)
            if score >= value or rng.random() < 0.18 and score > value-100:
                cur,value = sol,score
            if it%13 == 12:
                cur,value = best.copy(),incumbent
        for it in range(windows_to_try):
            if monotonic() >= until or not n or not m: break
            seq = rng.sample(inds,rng.randint(min(3,m),m))
            center = rng.randint(0,windows.horizon)
            save(windows.revise(best,seq,center,rng.randint(17,48)))
    return [r for r,_ in best]


if __name__ == '__main__':
    deadline = monotonic()+2.55
    print(json.dumps(schedule(json.load(sys.stdin), deadline), separators=(',',':')))
