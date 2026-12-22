"""Beta: rule-based strategist for DuanLiang. No rollouts, just threat maps, missions and logistics."""
import json
import random
import sys
import time

P = dict(H=22.0, rho=0.55, contest=0.7, unlock=0.3, wait=1.0, tmax=14, pmin=0.45, foc=0.5, dc=6.0, stay=1.0,
         nfront=0.6, late=18.0,
         ht=4, kt=5, km=2.0, hw=0.9, foc2=1.0, nfe=1.0, nfa=1.0, late2=0.0, cr=0.0, ps=1, op=0.0, os=0.0, ot=15, oh=11.0, om=0.55, hc=40, b2=1.5, cw=0.7, fd=0.8, fs=12.0, eh=14.0, c1=1.0, c2=0.2, wmin=0.35, bq=60.0, uf=0.5, vet=1.0, tb=0.0,
         c3=0.5,  dn=8.0, cutw=1.0, want=1.0)


REPLIES = [{}, {"pmin": 0.9}, {"nfa": 0.0, "nfe": 0.0, "pmin": 0.1, "ht": 0}]
VARIANTS = [{}, {"pmin": 0.9}, {"pmin": 0.2, "nfa": 0.5}, {"nfe": 0.0}, {"nfe": 0.0, "pmin": 0.9}, {"ht": 0},
            {"nfa": 0.0, "nfe": 0.0, "pmin": 0.1, "ht": 0}, {"foc": 0.8}, {"contest": 1.3, "foc": 0.35}]


class Bot:
    def __init__(self, m):
        self.me = m["you"]
        self.m = m
        self.foe = None
        self.memo = {}
        self.turns = m.get("turns", 100)
        self.cap = m.get("cap", 40)
        self.val = [0] * len(m["nodes"])
        for x in m["nodes"]:
            self.val[x["id"]] = x["value"]
        n = self.n = len(self.val)
        self.adj = [[] for _ in range(n)]
        for a, b in m["edges"]:
            self.adj[a].append(b)
            self.adj[b].append(a)
        self.nb = [sum(1 << k for k in self.adj[i]) for i in range(n)]
        self.base = m["bases"][self.me]
        self.ebase = m["bases"][1 - self.me]
        self.dist = [self.bfs(i) for i in range(n)]
        self.ring = [[i for i in range(n) if 0 < self.dist[b][i] <= 2] for b in (self.base, self.ebase)]
        self.wm = self.val
        self.we = self.val
        self.last = None
        self.fit = [0.0] * 8
        self.bias = [1.0] * n
        self.pq = {}
        self.order = [sorted(range(n), key=lambda i, d=self.dist[k]: d[i]) for k in range(n)]

    def bfs(self, s):
        d = [99] * self.n
        d[s] = 0
        q = [s]
        for u in q:
            for v in self.adj[u]:
                if d[v] == 99:
                    d[v] = d[u] + 1
                    q.append(v)
        return d

    def inflow(self, target, owner, T, side):
        """per distance t: troops of side that can stand at target within t turns (neutral guards on the way are paid)."""
        n = self.n
        cost = [0] * n
        d = self.dist[target]
        by = [0] * 12
        for i in self.order[target]:
            if i != target:
                c = 1 << 20
                for u in self.adj[i]:
                    if d[u] < d[i]:
                        x = cost[u] + (T[u] if owner[u] == -1 and u != target else 0)
                        if x < c:
                            c = x
                cost[i] = c
            if owner[i] == side:
                x = T[i] - cost[i]
                if x > 0:
                    by[min(d[i], 11)] += x
        return by

    def flood(self, start, allowed):
        nb = self.nb
        seen = fr = (1 << start) & allowed
        while fr:
            nx = 0
            while fr:
                b = fr & -fr
                nx |= nb[b.bit_length() - 1]
                fr ^= b
            fr = nx & allowed & ~seen
            seen |= fr
        return seen

    def wsum(self, mask, w):
        s = 0
        while mask:
            b = mask & -mask
            s += w[b.bit_length() - 1]
            mask ^= b
        return s

    def cuts(self, base, own, fed, T):
        """value and troops that starve when a node falls."""
        n = self.n
        cv = [0] * n
        ct = [0] * n
        for i in range(n):
            if fed >> i & 1 and i != base:
                rest = self.flood(base, own & ~(1 << i))
                lost = fed & ~rest & ~(1 << i)
                if lost:
                    cv[i] = self.wsum(lost, self.val)
                    ct[i] = self.wsum(lost, T)
        return cv, ct

    def plan(self, s, P=P):
        n, adj, val, me = self.n, self.adj, self.val, self.me
        opp = 1 - me
        owner, T = s["owner"], s["troops"]
        turn = s["turn"]
        left = self.turns - turn
        base, eb = self.base, self.ebase
        own = en = 0
        for i in range(n):
            if owner[i] == me:
                own |= 1 << i
            elif owner[i] == opp:
                en |= 1 << i
        if not own:
            return []
        mine = [i for i in range(n) if owner[i] == me]
        foes = [i for i in range(n) if owner[i] == opp]
        fed = self.flood(base, own)
        efed = self.flood(eb, en)
        en1 = [0] * n
        my1 = [0] * n
        for i in range(n):
            if T[i]:
                if owner[i] == opp:
                    for k in adj[i]:
                        en1[k] += T[i]
                elif owner[i] == me:
                    for k in adj[i]:
                        my1[k] += T[i]
        cv, ct = self.cuts(base, own, fed, T)
        ecv, ect = self.cuts(eb, en, efed, T)
        H = min(P["H"], left)
        flow = {}
        av = [T[i] if owner[i] == me else 0 for i in range(n)]

        def send(a, b, k):
            k = int(min(k, av[a]))
            if k > 0:
                av[a] -= k
                flow[a, b] = flow.get((a, b), 0) + k
            return k

        # 1. winning strike
        if my1[eb] > T[eb] + en1[eb] and owner[eb] == opp:
            for a in adj[eb]:
                if owner[a] == me:
                    send(a, eb, av[a])
            return [[a, b, k] for (a, b), k in flow.items()]

        # 1b. distant base strike: more troops within t steps than the defender can bring back
        eb_in = self.inflow(base, owner, T, opp)
        my_k = self.inflow(eb, owner, T, me)
        en_k = self.inflow(eb, owner, T, opp)
        my_b = self.inflow(base, owner, T, me)
        if owner[eb] == opp:
            a = b = 0
            for t in range(0, int(P["kt"]) + 1):
                a += my_k[t]
                b += en_k[t]
                if t and a > b + val[eb] * (t - 1) + P["km"] and a > 0:
                    # own base must survive at least as long
                    x = y = 0
                    ok = True
                    for u in range(0, t + 1):
                        x += eb_in[u]
                        y += my_b[u] if u == 0 else 0
                        if x > T[base] + val[base] * max(0, u - 1) and u <= t:
                            ok = False
                    if ok:
                        de = self.dist[eb]
                        for i in mine:
                            if 0 < de[i] <= t and i != base:
                                nx = min((k for k in adj[i] if de[k] < de[i]), key=lambda k: (T[k] if owner[k] != me else 0, k))
                                send(i, nx, av[i])
                        break

        # 2. garrison requirements
        need = [0] * n
        for i in mine:
            need[i] = min(T[i], int(en1[i] * P["nfa"] + 0.99))
        b2 = 0
        for e in foes:
            if self.dist[base][e] == 2:
                b2 += T[e]
        nbt = sum(T[k] for k in adj[base] if owner[k] == me)
        need[base] = max(en1[base], en1[base] + b2 - nbt - val[base])
        extra = [0] * n   # troops arriving to hold
        d = need[base] - T[base]
        if d > 0:
            hs = sorted((k for k in adj[base] if owner[k] == me and av[k] > 0), key=lambda k: (need[k] * 1.0 / (av[k] or 1), -av[k]))
            for k in hs:
                if d <= 0:
                    break
                d -= send(k, base, min(d, av[k]))
            need[base] = T[base]

        # 3. attacks on enemy nodes
        att = []
        for j in foes:
            D, R = T[j], en1[j]
            F = 0
            src = []
            for a in adj[j]:
                if owner[a] == me and av[a] > 0:
                    nd = need[a] - D
                    f = av[a] - (nd if nd > 0 else 0)
                    if f > 0:
                        src.append((f, a))
                        F += f
            if not src:
                continue
            if j == eb:
                gain = 60.0 + 4 * H
            else:
                gain = (2 * val[j] + P["cutw"] * ecv[j]) * H + 0.3 * ect[j]
                if not efed >> j & 1:
                    gain = val[j] * H
            if F > D + R:
                p = 1.0
            elif F > D:
                p = (F - D) / (F - D + P["rho"] * R + 0.01)
            else:
                p = 0.0
            att.append((p * gain / (D + P["dc"]), p, gain, j, F, src))
        att.sort(reverse=True)
        hit = {}
        for sc, p, gain, j, F0, _ in att:
            if p < P["pmin"]:
                continue
            D, R = T[j], en1[j]
            src = []
            F = 0
            for a in adj[j]:
                if owner[a] == me and av[a] > 0:
                    nd = need[a] - D
                    f = av[a] - (nd if nd > 0 else 0)
                    if f > 0:
                        src.append((f, a))
                        F += f
            if F <= D + R * P["rho"] * 0.5:
                continue
            want = min(F, D + R + 1 + val[j])
            src.sort(reverse=True)
            for f, a in src:
                k = send(a, j, min(f, want))
                need[a] = max(0, need[a] - D)
                want -= k
                if want <= 0:
                    break
            hit[j] = 1

        # 4. just-sufficient reinforcement of threatened nodes
        for i in sorted(mine, key=lambda i: -(2 * val[i] + cv[i])):
            if i == base or not en1[i]:
                continue
            th = en1[i] - sum(T[j] for j in adj[i] if j in hit)
            d = th - av[i]
            if d <= 0:
                continue
            hs = [(av[k] - need[k], k) for k in adj[i] if owner[k] == me and av[k] > need[k]]
            if sum(h[0] for h in hs) >= d:
                hs.sort(reverse=True)
                for h, k in hs:
                    x = send(k, i, min(h, d))
                    d -= x
                    if d <= 0:
                        break

        # 5. neutral expansion, ordered by break-even time
        free = [max(0, av[i] - (need[i] if i == base else int(P["nfe"] * need[i] + 0.99))) if owner[i] == me else 0 for i in range(n)]
        cand = []
        for j in range(n):
            if owner[j] != -1 or not (self.nb[j] & own):
                continue
            order = self.path_order(j, own)
            c = self.neutral_plan(j, order, free, T, en1, fed, left, P)
            if c:
                cand.append(c + (j, order))
        cand.sort(key=lambda c: c[0])
        reserved = [0] * n
        first = True
        for _, _, _, j, order in cand:
            c = self.neutral_plan(j, order, free, T, en1, fed, left, P)
            if not c:
                continue
            _, t, nd = c
            for a, dd, nxt in order:
                if nd <= 0:
                    break
                if dd > t or free[a] <= 0:
                    continue
                k = min(free[a], nd)
                nd -= k
                free[a] -= k
                if dd == t and (dd > 1 or t == 1):
                    send(a, nxt, k)
                elif dd > 1:
                    send(a, nxt, k)
                else:
                    reserved[a] += k

        # 6. forward the rest
        goals = []
        for sc, p, gain, j, F, src in att:
            if j in hit:
                short = 1
            else:
                short = max(1, T[j] + en1[j] + 1 - F)
            goals.append((gain / (short + P["dn"]), j))
        for j in range(n):
            if owner[j] == -1 and self.nb[j] & own:
                goals.append((P["nfront"] * val[j] * H / (T[j] + 8.0), j))
        if goals:
            tab = [(g, self.path_order(j, own)) for g, j in goals]
            best = [(-1.0, -1)] * n
            for g, order in tab:
                for a, dd, nxt in order:
                    w = g * P["foc"] ** dd
                    if w > best[a][0]:
                        best[a] = (w, nxt if dd > 1 else -1)
            for a in mine:
                if free[a] > 0 and best[a][1] >= 0:
                    send(a, best[a][1], free[a])
        self.guard_base(owner, T, flow, av, eb_in, own, P)
        return [[a, b, k] for (a, b), k in flow.items() if k > 0]

    def guard_base(self, owner, T, flow, av, eb_in, own, P=P):
        """after our orders, troops within t steps of base must match enemies within t+1 steps."""
        base, d, adj, me = self.base, self.dist[self.base], self.adj, self.me
        cum = [0] * 12
        x = 0
        for t in range(12):
            x += eb_in[t]
            cum[t] = x
        for t in range(1, int(P["ht"]) + 1):
            want = cum[t + 1] * (1.0 if t <= 1 else P["hw"])
            if want <= 0:
                continue
            have = 0
            for i in range(self.n):
                if d[i] <= t and owner[i] == me:
                    have += av[i]
            for (a, b), k in flow.items():
                if d[b] <= t:
                    have += k
            have += self.val[base]
            lack = want - have
            if lack <= 0:
                continue
            # cancel orders that leave the zone or fail to enter it
            for (a, b), k in sorted(flow.items(), key=lambda e: (d[e[0][1]] - d[e[0][0]] <= 0, e[1])):
                if lack <= 0:
                    break
                if d[b] <= t or k <= 0:
                    continue
                if d[a] <= t:
                    x = int(min(k, lack + 0.999))
                    flow[a, b] -= x
                    av[a] += x
                    lack -= x
                else:
                    c = [u for u in adj[a] if d[u] < d[a] and own >> u & 1]
                    if c and d[a] == t + 1:
                        x = int(min(k, lack + 0.999))
                        flow[a, b] -= x
                        u = min(c, key=lambda u: d[u])
                        flow[a, u] = flow.get((a, u), 0) + x
                        lack -= x
            for a in self.order[base]:
                if lack <= 0:
                    break
                if owner[a] == me and av[a] > 0 and d[a] > t:
                    c = [u for u in adj[a] if d[u] < d[a] and own >> u & 1]
                    if c:
                        x = int(min(av[a], lack + 0.999))
                        av[a] -= x
                        flow[a, c[0]] = flow.get((a, c[0]), 0) + x
                        lack -= x

    def solo(self, turns, q):
        """run our own expansion rule on an empty map (no opponent): the yardstick for opening schedules."""
        me, n, val = self.me, self.n, self.val
        owner, T = list(self.o0), list(self.t0)
        owner[self.ebase] = -1
        T[self.ebase] = 99
        for i in range(n):
            if owner[i] == -1 and self.dist[self.base][i] > self.dist[self.ebase][i] + P["os"]:
                T[i] = 99
        pts = 0.0
        prod = 0
        for t in range(turns):
            c = self.plan({"owner": owner, "troops": T, "turn": t, "points": [0, 0]}, q)
            owner, T = self.sim(owner, T, c, ())
            own = 0
            for i in range(n):
                if owner[i] == me:
                    own |= 1 << i
            fed = self.flood(self.base, own)
            prod = 0
            for i in range(n):
                if fed >> i & 1:
                    prod += val[i]
                    if T[i] < 40:
                        T[i] += val[i]
            pts += prod
        return sum(T[i] for i in range(n) if owner[i] == me) + prod * P["oh"] + 0.3 * pts

    def open_book(self, owner, T, limit):
        """search capture orders for the opening against the solitaire yardstick (runs before the clock starts)."""
        t0 = time.perf_counter()
        self.o0, self.t0 = list(owner), list(T)
        rng = random.Random(5)
        turns = int(P["ot"])
        # nodes on the far side are not ours to plan
        mine = [j for j in range(self.n) if self.dist[self.base][j] <= self.dist[self.ebase][j] and j != self.base]
        best = None
        for un in (0.3, 0.0, 0.6, 1.2):
            for wt in (1.0, 0.5, 2.0):
                self.zz = getattr(self, 'zz', None) or 0
                q = dict(P)
                q.update(unlock=un, wait=wt)
                z = self.solo(turns, q)
                if best is None or z > best[0]:
                    best = (z, q, list(self.bias))
                if time.perf_counter() - t0 > limit:
                    break
        self.z0 = best[0]
        self.bias = list(best[2])
        q = best[1]
        k = 0
        while time.perf_counter() - t0 < limit and k < 400:
            k += 1
            b = list(best[2])
            for _ in range(rng.choice((1, 1, 2, 3))):
                b[rng.choice(mine)] *= rng.choice((0.4, 0.6, 0.8, 1.3, 1.8, 2.5))
            self.bias = b
            z = self.solo(turns, q)
            if z >= best[0]:
                best = (z, q, b)
        self.bias = list(best[2])
        self.pq = {"unlock": q["unlock"], "wait": q["wait"]}
        self.z1 = best[0]
        self.tries = k

    def act(self, s):
        # clock discipline: a per-turn deadline from the remaining clock, plain rules when it runs low
        clock = s.get("clock", 2.0)
        self.until = time.perf_counter() + max(0.0, clock - 0.35) / max(10, min(self.turns - s["turn"], 60)) * 1.5
        if clock < 0.35:
            self.last = None
            return self.plan(s, P)
        if s["turn"] == 0 and P["op"] > 0:
            self.open_book(s["owner"], s["troops"], P["op"])
        if P["vet"] < 1:
            return self.plan(s, P)
        if self.foe is None:
            m = dict(self.m)
            m["you"] = 1 - self.me
            self.foe = Bot(m)
        owner, T = s["owner"], s["troops"]
        left = self.turns - s["turn"]
        if len(self.memo) > 20000:
            self.memo.clear()
        if P["cw"] > 0:
            own = en = 0
            for i in range(self.n):
                if owner[i] == self.me:
                    own |= 1 << i
                elif owner[i] >= 0:
                    en |= 1 << i
            cv, _ = self.cuts(self.base, own, self.flood(self.base, own), T)
            ce, _ = self.cuts(self.ebase, en, self.flood(self.ebase, en), T)
            self.wm = [self.val[i] + P["cw"] * cv[i] for i in range(self.n)]
            self.we = [self.val[i] + P["cw"] * ce[i] for i in range(self.n)]
        if self.last:
            o0, t0, c0, r0 = self.last
            for x, r in enumerate(r0):
                o1, t1 = self.sim(o0, t0, c0, r)
                e = 0
                for i in range(self.n):
                    f = t1[i] if o1[i] == self.me else -t1[i] if o1[i] >= 0 else 0
                    g = T[i] - self.val[i] if T[i] else 0
                    g = g if owner[i] == self.me else -g if owner[i] >= 0 else 0
                    e += abs(f - g)
                self.fit[x] = P["fd"] * self.fit[x] + e
        reps = []
        for v in REPLIES:
            q = dict(P)
            q.update(v)
            reps.append(self.foe.plan(s, q))
        reps.append([])
        lo = min(self.fit[:len(reps)])
        ws = [2.0 ** (-(f - lo) / P["fs"]) + 0.08 for f in self.fit[:len(reps)]]
        tot = sum(ws)
        self.ws = [w / tot for w in ws]
        cands = []
        for v in VARIANTS:
            q = dict(P)
            q.update(self.pq)
            q.update(v)
            c = self.plan(s, q)
            if c not in cands:
                cands.append(c)
        cands.append([])
        best = None
        for c in cands:
            if best is not None and time.perf_counter() > self.until:
                break
            sc = [self.score(owner, T, c, r, left, s["points"]) for r in reps]
            z = (1 - P["wmin"]) * sum(x * w for x, w in zip(sc, self.ws)) + P["wmin"] * min(sc)
            if best is None or z > best[0] + 1e-9:
                best = (z, c)
        if P["cr"] > 0:
            worst = None
            for v in VARIANTS[1:]:
                q = dict(P)
                q.update(v)
                r = self.foe.plan(s, q)
                if r in reps:
                    continue
                x = self.score(owner, T, best[1], r, left, s["points"])
                if worst is None or x < worst[0]:
                    worst = (x, r)
            if worst:
                reps.append(worst[1])
                self.ws = [w * (1 - P["cr"]) for w in self.ws] + [P["cr"]]
                best = None
                for c in cands:
                    sc = [self.score(owner, T, c, r, left, s["points"]) for r in reps]
                    z = (1 - P["wmin"]) * sum(x * w for x, w in zip(sc, self.ws)) + P["wmin"] * min(sc)
                    if best is None or z > best[0] + 1e-9:
                        best = (z, c)
        res = best[1]
        if P["hc"] > 0:
            res = self.refine(s, res, best[0], reps, left)
        self.last = (list(owner), list(T), res, reps[:4])
        return res

    def refine(self, s, plan, z, reps, left):
        """try single-node corrections of the chosen plan: stay, or move everything to one neighbour."""
        owner, T, me, adj = s["owner"], s["troops"], self.me, self.adj
        cur = {}
        for a, b, k in plan:
            cur.setdefault(a, {})
            cur[a][b] = cur[a].get(b, 0) + k
        nodes = [i for i in range(self.n) if owner[i] == me and T[i] > 0]
        # nodes in contact first, then big stacks
        hot = {i: sum(T[k] for k in adj[i] if owner[k] == 1 - me) for i in nodes}
        nodes.sort(key=lambda i: (-(hot[i] > 0), -T[i]))
        budget = int(P["hc"])
        wm = P["wmin"]
        for a in nodes * int(P["ps"]):
            if time.perf_counter() > self.until:
                break
            old = cur.get(a, {})
            alts = [{}]
            for b in adj[a]:
                alts.append({b: T[a]})
                if hot[a] and owner[b] != me and T[a] > T[b] + 1:
                    alts.append({b: T[b] + 1 + (T[a] - T[b] - 1) // 2})
                if hot[a] and owner[b] == me and T[a] > 3:
                    alts.append({b: T[a] // 2})
            bestalt = None
            for alt in alts:
                if alt == old:
                    continue
                if budget <= 0:
                    break
                budget -= 1
                cur[a] = alt
                o = [(x, y, k) for x, d in cur.items() for y, k in d.items()]
                sc = [self.score(owner, T, o, r, left, s["points"]) for r in reps]
                q = (1 - wm) * sum(x * w for x, w in zip(sc, self.ws)) + wm * min(sc)
                if q > z + 0.5:
                    z = q
                    bestalt = alt
            cur[a] = bestalt if bestalt is not None else old
            if budget <= 0:
                break
        return [[x, y, k] for x, d in cur.items() for y, k in d.items() if k > 0]

    def sim(self, owner, T, mine, foes):
        """exact combat of one turn (before supply)."""
        me = self.me
        opp = 1 - me
        T = list(T)
        owner = list(owner)
        fa = {}
        for a, b, k in mine:
            T[a] -= k
            fa[a, b] = fa.get((a, b), 0) + k
        fb = {}
        for a, b, k in foes:
            T[a] -= k
            x = fa.get((b, a), 0)
            if x:
                if x >= k:
                    fa[b, a] = x - k
                    continue
                fa[b, a] = 0
                k -= x
            fb[a, b] = fb.get((a, b), 0) + k
        ia = {}
        ib = {}
        for (a, b), k in fa.items():
            if k:
                ia[b] = ia.get(b, 0) + k
        for (a, b), k in fb.items():
            if k:
                ib[b] = ib.get(b, 0) + k
        for i in set(ia) | set(ib):
            x, y, z = ia.get(i, 0), ib.get(i, 0), 0
            o = owner[i]
            if o == me:
                x += T[i]
            elif o == opp:
                y += T[i]
            else:
                z = T[i]
            if x > y and x > z:
                owner[i] = me
                T[i] = x - max(y, z)
            elif y > x and y > z:
                owner[i] = opp
                T[i] = y - max(x, z)
            elif z > x and z > y:
                T[i] = z - max(x, y)
            else:
                T[i] = 0
        return owner, T

    def score(self, owner, T, mine, foes, left, pts):
        """one turn ahead, then a static look at production, troops and next-turn threats."""
        n, me, adj, val = self.n, self.me, self.adj, self.val
        opp = 1 - me
        owner, T = self.sim(owner, T, mine, foes)
        base, eb = self.base, self.ebase
        la, lb = owner[base] == opp, owner[eb] == me
        if la or lb:
            if la and lb:
                return 5000.0 if pts[me] > pts[opp] else -5000.0
            return -10000.0 if la else 10000.0
        own = en = 0
        for i in range(n):
            if owner[i] == me:
                own |= 1 << i
            elif owner[i] == opp:
                en |= 1 << i
        memo = self.memo
        fed = memo.get(own)
        if fed is None:
            fed = memo[own] = self.flood(base, own)
        efed = memo.get(~en)
        if efed is None:
            efed = memo[~en] = self.flood(eb, en)
        left -= 1
        H = min(P["eh"], left)
        tw = min(1.0, left / 12.0)
        sc = 0.0
        near = [0] * n
        far = [0] * n
        for i in range(n):
            o = owner[i]
            if o < 0:
                continue
            if o == me:
                if fed >> i & 1:
                    sc += val[i] * (H + 1) + T[i] * tw
                    if T[i] < 40:
                        T[i] += val[i]
                else:
                    sc += T[i] * tw * P["uf"]
                for k in adj[i]:
                    near[k] += T[i]
            else:
                if efed >> i & 1:
                    sc -= val[i] * (H + 1) + T[i] * tw
                    if T[i] < 40:
                        T[i] += val[i]
                else:
                    sc -= T[i] * tw * P["uf"]
                for k in adj[i]:
                    far[k] += T[i]
        c1, c2 = P["c1"], P["c2"]
        wm, we = self.wm, self.we
        for i in range(n):
            o = owner[i]
            if o == me:
                e = far[i]
                if e > T[i]:
                    x = c1 if e > T[i] + near[i] else c2
                    if i == base:
                        sc -= P["bq"] * 4 * x
                    else:
                        sc -= x * wm[i] * H
            elif o == opp:
                e = near[i]
                if e > T[i]:
                    x = c1 if e > T[i] + far[i] else c2
                    if i == eb:
                        sc += P["bq"] * 4 * x
                    else:
                        sc += x * we[i] * H
            else:
                x, y = near[i], far[i]
                if x > T[i] and x > y:
                    sc += c2 * val[i] * H
                elif y > T[i] and y > x:
                    sc -= c2 * val[i] * H
        if P["b2"] > 0:
            x = y = u = v = 0
            for i in self.ring[0]:
                if owner[i] == opp:
                    x += T[i]
            for i in self.ring[1]:
                if owner[i] == me:
                    u += T[i]
            y = T[base] + near[base] + val[base] - x
            if y < 0:
                sc += P["b2"] * max(y, -25)
            v = T[eb] + far[eb] + val[eb] - u
            if v < 0:
                sc -= P["b2"] * max(v, -25)
        return sc

    def path_order(self, j, own):
        """own nodes in BFS order around j: (node, distance, next hop towards j)."""
        res = []
        seen = 1 << j
        q = [(j, 0)]
        for u, d in q:
            for v in self.adj[u]:
                if not seen >> v & 1 and own >> v & 1:
                    seen |= 1 << v
                    q.append((v, d + 1))
                    res.append((v, d + 1, u))
        return res

    def neutral_plan(self, j, order, free, T, en1, fed, left, P=P):
        val = self.val
        g = T[j]
        nd = g + 1 + int(P["contest"] * en1[j])
        t = 1
        tm = min(P["tmax"], left)
        while t <= tm:
            F = 0
            for a, d, _ in order:
                if d > t:
                    break
                F += free[a]
                if fed >> a & 1:
                    F += val[a] * (t - d)
            if F >= nd:
                break
            t += 1
        else:
            return None
        v = val[j]
        u = 0.0
        for k in self.adj[j]:
            if not self.nb[k] >> 0 & 0 and T[k] >= 0:
                pass
        for k in self.adj[j]:
            r = val[k] / (T[k] + 4.0)
            if r > u:
                u = r
        be = (t * P["wait"] + (g + 1) / (v + P["unlock"] * u * 10)) * self.bias[j]
        return be, t, nd


def main():
    bot = None
    for line in sys.stdin:
        m = json.loads(line)
        k = m.get("type")
        if k == "init":
            bot = Bot(m)
            print(json.dumps({"ready": True}), flush=True)
        elif k == "turn":
            try:
                o = bot.act(m)
            except Exception as e:
                print(repr(e), file=sys.stderr)
                o = []
            print(json.dumps({"orders": o}), flush=True)
        else:
            break


if __name__ == "__main__":
    main()
