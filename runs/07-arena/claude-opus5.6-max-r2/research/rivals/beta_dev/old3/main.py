"""Beta: rule-based strategist for DuanLiang. No rollouts, just threat maps, missions and logistics."""
import json
import sys

P = dict(H=22.0, rho=0.55, contest=0.7, unlock=0.3, wait=1.0, tmax=14, pmin=0.45, foc=0.5, dc=6.0, stay=1.0,
         nfront=0.6, late=18.0,
         ht=4, kt=5, km=2.0, hw=0.9, foc2=1.0, nfe=1.0, nfa=1.0, late2=0.0, dn=8.0, cutw=1.0, want=1.0)


class Bot:
    def __init__(self, m):
        self.me = m["you"]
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

    def act(self, s):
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
            c = self.neutral_plan(j, order, free, T, en1, fed, left)
            if c:
                cand.append(c + (j, order))
        cand.sort(key=lambda c: c[0])
        reserved = [0] * n
        first = True
        for _, _, _, j, order in cand:
            c = self.neutral_plan(j, order, free, T, en1, fed, left)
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
        self.guard_base(owner, T, flow, av, eb_in, own)
        return [[a, b, k] for (a, b), k in flow.items() if k > 0]

    def guard_base(self, owner, T, flow, av, eb_in, own):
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

    def neutral_plan(self, j, order, free, T, en1, fed, left):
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
        be = t * P["wait"] + (g + 1) / (v + P["unlock"] * u * 10)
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
