"""「参谋」：精细启发式战术 bot。

每回合：先算清威胁、补给割点和各目标的最早到兵时间，再按 必胜一击 -> 大本营安全 ->
协同进攻 -> 守前线 -> 按回本速度抢点 -> 后方兵力前送 的顺序排指令；用几种冒险程度各排一份，
对着预估的敌方几种应手做一回合沙盘，取最稳的那份。
"""
import json
import random
import sys
import time


class Tactician:
    def __init__(self, m):
        self.me = m["you"]
        self.T = m["turns"]
        self.cap = m["cap"]
        n = self.n = len(m["nodes"])
        self.val = [0] * n
        for nd in m["nodes"]:
            self.val[nd["id"]] = nd["value"]
        self.adj = [[] for _ in range(n)]
        for a, b in m["edges"]:
            self.adj[a].append(b)
            self.adj[b].append(a)
        self.am = [0] * n
        for i in range(n):
            for v in self.adj[i]:
                self.am[i] |= 1 << v
        self.bases = list(m["bases"])
        self.D = [self._bfs(i) for i in range(n)]
        self.memo = {}
        self.rings = []
        for b in self.bases:
            self.rings.append([[i for i in range(n) if self.D[b][i] == d] for d in range(4)])
        self.bias = None
        self.rng = random.Random(20)

    def _bfs(self, s):
        d = [99] * self.n
        d[s] = 0
        q = [s]
        for u in q:
            for v in self.adj[u]:
                if d[v] == 99:
                    d[v] = d[u] + 1
                    q.append(v)
        return d

    # ---------- 补给与割点 ----------
    def reach(self, start, allowed):
        am = self.am
        seen = front = 1 << start
        while front:
            nxt = 0
            while front:
                low = front & -front
                nxt |= am[low.bit_length() - 1]
                front ^= low
            front = nxt & allowed & ~seen
            seen |= front
        return seen

    def fed(self, p, owner):
        b = self.bases[p]
        if owner[b] != p:
            return 0
        allowed = 0
        for i, o in enumerate(owner):
            if o == p:
                allowed |= 1 << i
        return self.reach(b, allowed)

    def cuts(self, p, fed, troops):
        """每个据点被拿掉后，连带断粮的那片有多值钱。"""
        parts = self.memo.get((p, fed))
        if parts is None:
            parts = []
            b = self.bases[p]
            for x in range(self.n):
                bit = 1 << x
                if not fed & bit or x == b:
                    continue
                nb = self.am[x] & fed
                if nb & (nb - 1) == 0:
                    continue
                lost = fed & ~bit & ~self.reach(b, fed & ~bit)
                if lost:
                    parts.append((x, [k for k in range(self.n) if lost >> k & 1]))
            self.memo[(p, fed)] = parts
        res = [0.0] * self.n
        val = self.val
        for x, ks in parts:
            s = 0.0
            for k in ks:
                s += val[k] + 0.08 * troops[k]
            res[x] = s
        return res

    # ---------- 排指令 ----------
    def plan(self, p, owner, troops, turn, rho=0.5, guard=1.0, bias=None):
        n, adj, val, D = self.n, self.adj, self.val, self.D
        q = 1 - p
        base, foe = self.bases[p], self.bases[q]
        rem = self.T - turn
        mine = [i for i in range(n) if owner[i] == p]
        foes = [i for i in range(n) if owner[i] == q]
        out = {}
        if not mine:
            return out
        E = [0] * n
        for k in foes:
            t = troops[k]
            if t:
                for v in adj[k]:
                    E[v] += t
        free = [0] * n
        for i in mine:
            free[i] = troops[i]

        def send(i, j, k):
            if k > 0:
                out[(i, j)] = out.get((i, j), 0) + k
                free[i] -= k

        # 必胜一击：就算对方全部回防也守不住大本营
        S = [i for i in adj[foe] if owner[i] == p and troops[i] > 0]
        if S:
            pot = sum(troops[i] for i in S)
            sup = sum(troops[k] for k in adj[foe] if owner[k] == q)
            if pot > troops[foe] + sup * (0.0 if rem <= 1 else min(1.0, 0.35 + rho)):
                for i in S:
                    send(i, foe, troops[i])
                return out

        fedP = self.fed(p, owner)
        fedQ = self.fed(q, owner)
        cutP = self.cuts(p, fedP, troops)
        cutQ = self.cuts(q, fedQ, troops)

        # 驻军需求：相邻敌军最大来兵
        res = [0] * n
        for i in mine:
            if E[i]:
                res[i] = int(E[i] * guard + 0.999)
        ring = sum(troops[i] for i in adj[base] if owner[i] == p)
        far2 = sum(troops[k] for k in foes if D[base][k] == 2)
        res[base] = max(E[base], E[base] + far2 - ring - val[base])
        if rem <= 1:
            res[base] = E[base]

        # 大本营告急：先把旁边的兵叫回来
        lack = E[base] - troops[base]
        if lack > 0:
            for h in sorted((h for h in adj[base] if owner[h] == p and free[h] > 0), key=lambda h: E[h]):
                k = min(free[h], lack)
                send(h, base, k)
                lack -= k
                if lack <= 0:
                    break

        taken = set()
        neutral_out = [0] * n  # 本据点对某敌邻的攻击已抵掉的威胁

        def strikes(r):
            """对敌方据点的协同进攻（一步可达）。"""
            while True:
                best = None
                for j in foes:
                    if j in taken:
                        continue
                    tj = troops[j]
                    P = 0
                    src = []
                    for i in adj[j]:
                        if owner[i] == p and free[i] > 0:
                            keep = res[i] - tj - neutral_out[i]
                            c = free[i] - (keep if keep > 0 else 0)
                            if c > 0:
                                P += c
                                src.append((c, i))
                    if not src:
                        continue
                    sup = 0
                    for k in adj[j]:
                        if owner[k] == q:
                            sup += troops[k]
                    need = tj + 1 + int(r * sup)
                    if P < need:
                        continue
                    g = 2.0 * val[j] + (cutQ[j] * 1.5 if fedQ >> j & 1 else -val[j])
                    if j == foe:
                        g += 60
                    hold = min(1.0, (P - tj + val[j]) / (sup + 1.0))
                    s = g * (0.45 + 0.55 * hold) / (need + 4.0)
                    if best is None or s > best[0]:
                        best = (s, j, need, sup, src, P)
                if best is None:
                    return
                _, j, need, sup, src, P = best
                want = max(need, troops[j] + 1 + sup)
                src.sort(reverse=True)
                for c, i in src:
                    k = min(c, want)
                    if k <= 0:
                        break
                    send(i, j, k)
                    neutral_out[i] += troops[j]
                    want -= k
                taken.add(j)

        strikes(max(rho, 0.0))

        # 守前线：缺口能补上就补，补不上就不白送
        fronts = [i for i in mine if E[i] and i != base]
        fronts.sort(key=lambda i: -(2 * val[i] + cutP[i]))
        for i in fronts:
            sent = troops[i] - free[i]
            if sent > 0:
                continue
            lack = res[i] - free[i]
            if lack <= 0:
                continue
            hs = []
            tot = 0
            for h in adj[i]:
                if owner[h] == p:
                    c = free[h] - max(0, res[h] - neutral_out[h])
                    if c > 0:
                        hs.append((E[h] > 0, -c, h, c))
                        tot += c
            if tot >= lack:
                hs.sort()
                for _, _, h, c in hs:
                    k = min(c, lack)
                    send(h, i, k)
                    lack -= k
                    if lack <= 0:
                        break
            else:
                res[i] = 0 if rem > 1 else res[i]

        # 按回本速度排任务：最早什么时候能凑够兵、多久回本
        passable = set(i for i in mine if fedP >> i & 1)
        booked = set()
        Tmax = min(9, rem)
        cw = min(1.0, rem / 14.0)
        cand = set()
        for i in mine:
            for v in adj[i]:
                if owner[v] != p and v not in taken:
                    cand.add(v)

        def scan(j):
            enemy = owner[j] == q
            G = troops[j]
            nb_sup = 0
            for k in adj[j]:
                if owner[k] == q:
                    nb_sup += troops[k]
            seen = {j}
            layer = [j]
            S = prod = 0
            layers = []
            for t in range(1, Tmax + 1):
                new = []
                S += prod
                for u in layer:
                    for w in adj[u]:
                        if w not in seen and w in passable:
                            seen.add(w)
                            new.append((w, u))
                add = []
                for w, u in new:
                    if owner[w] == p:
                        c = free[w] - max(0, res[w] - neutral_out[w])
                        if c < 0:
                            c = 0
                        pr = val[w] if (w not in booked and not E[w]) else 0
                        S += c
                        prod += pr
                        add.append((w, u, c, pr))
                    else:
                        add.append((w, u, 0, 0))
                layers.append(add)
                layer = [w for w, _ in new]
                if enemy:
                    near = 0
                    for k in foes:
                        if k != j and D[k][j] <= t:
                            near += troops[k]
                    need = G + val[j] * (t - 1) + 1 + int(max(rho, 0.3) * near)
                else:
                    need = G + 1
                    if nb_sup:
                        need += max(0, int(nb_sup * max(0.6, rho)) - val[j])
                if S >= need:
                    return t, need, layers
                if not layer and not prod:
                    return None
            return None

        rounds = 0
        while cand and rounds < 8:
            rounds += 1
            best = None
            for j in cand:
                r = scan(j)
                if r is None:
                    continue
                t, need, layers = r
                if owner[j] == q:
                    g = 2.0 * val[j] + cutQ[j]
                    cost = 0.35 * troops[j]
                else:
                    g = val[j]
                    acc = 0.0
                    for k in adj[j]:
                        if owner[k] == -1 and k not in passable:
                            acc += val[k] / (6.0 + troops[k])
                    g += 1.2 * acc
                    if D[foe][j] <= D[base][j] + 1:
                        g *= 1.15
                    cost = troops[j]
                if t > rem:
                    continue
                s = t + cw * cost / g
                if bias:
                    s += bias[j]
                if best is None or s < best[0]:
                    best = (s, j, t, need, layers)
            if best is None:
                break
            _, j, t, need, layers = best
            N = need
            for d, add in enumerate(layers, 1):
                for w, u, c, pr in add:
                    if N <= 0:
                        break
                    fut = pr * (t - d)
                    if fut:
                        booked.add(w)
                        N -= fut
                        if N <= 0:
                            break
                    k = min(N, c)
                    if k > 0:
                        N -= k
                        if d == t:
                            send(w, u, k)
                        else:
                            free[w] -= k
            cand.discard(j)
            if t == 1:
                passable.add(j)
                for v in adj[j]:
                    if owner[v] != p and v not in taken and v not in passable:
                        cand.add(v)

        # 剩余兵力前送
        pull = {}
        contact = False
        for i in mine:
            if not fedP >> i & 1:
                continue
            if E[i]:
                contact = True
                x = 4.0 + max(-2.0, min(2.0, (E[i] - troops[i]) / 12.0)) + 0.25 * (val[i] + min(8.0, cutP[i]))
                bt = 0.0
                for j in adj[i]:
                    if owner[j] == q:
                        bt = max(bt, 2 * val[j] + min(10.0, cutQ[j]) + (6 if j == foe else 0))
                pull[i] = x + 0.2 * bt - 0.15 * D[i][foe]
        if not contact:
            for i in mine:
                if fedP >> i & 1:
                    for j in adj[i]:
                        if owner[j] != p:
                            pull[i] = max(pull.get(i, 0.0), 3.0 - 0.5 * D[i][foe])
        phi = {i: -99.0 for i in mine}
        phi.update(pull)
        for _ in range(8):
            ch = False
            for i in mine:
                b = phi[i]
                for v in adj[i]:
                    if owner[v] == p and phi[v] - 1.0 > b:
                        b = phi[v] - 1.0
                if b > phi[i]:
                    phi[i] = b
                    ch = True
            if not ch:
                break
        for i in mine:
            k = free[i] - max(0, res[i] - neutral_out[i])
            if k <= 0:
                continue
            b, bv = phi[i] + (0.5 if E[i] else 0.0), None
            for v in adj[i]:
                if owner[v] == p and phi[v] > b + 1e-9:
                    b, bv = phi[v], v
            if bv is not None and (contact or troops[i] >= 30):
                send(i, bv, k)
        return out

    # ---------- 一回合沙盘 ----------
    def step(self, owner, troops, od0, od1):
        o = owner[:]
        t = troops[:]
        a0 = {}
        a1 = {}
        for (s, d), k in od0.items():
            t[s] -= k
            b = od1.get((d, s), 0)
            if k > b:
                a0[d] = a0.get(d, 0) + k - b
        for (s, d), k in od1.items():
            t[s] -= k
            b = od0.get((d, s), 0)
            if k > b:
                a1[d] = a1.get(d, 0) + k - b
        for d in set(a0) | set(a1):
            x, y, z = a0.get(d, 0), a1.get(d, 0), 0
            if o[d] == 0:
                x += t[d]
            elif o[d] == 1:
                y += t[d]
            else:
                z = t[d]
            m = max(x, y, z)
            s = x + y + z - m - min(x, y, z)
            if m == s:
                t[d] = 0
            else:
                t[d] = m - s
                o[d] = 0 if m == x else 1 if m == y else -1
        return o, t

    def judge(self, p, o, t, turn, pts):
        q = 1 - p
        bp, bq = self.bases[p], self.bases[q]
        lp, lq = o[bp] == q, o[bq] == p
        if lp or lq:
            if lp and lq:
                return 5e4 if pts[p] > pts[q] else -5e4
            return -1e5 if lp else 1e5
        rem = self.T - turn - 1
        fp, fq = self.fed(p, o), self.fed(q, o)
        val = self.val
        n = self.n
        E = [0] * n
        prod = [0, 0]
        army = [0.0, 0.0]
        for i in range(n):
            w = o[i]
            if w < 0:
                continue
            k = t[i]
            f = fp if w == p else fq
            if f >> i & 1:
                prod[w] += val[i]
                if k < self.cap:
                    k = min(self.cap, k + val[i])
                army[w] += k
            else:
                k -= -(-k // 5)
                army[w] += 0.5 * k
            t[i] = k
        for i in range(n):
            w = o[i]
            if w >= 0 and t[i]:
                for v in self.adj[i]:
                    if o[v] == 1 - w:
                        E[v] += t[i]
        risk = [0.0, 0.0]
        for i in range(n):
            w = o[i]
            if w >= 0 and E[i] > t[i]:
                back = 0
                for v in self.adj[i]:
                    if o[v] == w:
                        back += t[v]
                gap = E[i] - t[i]
                r = 1.0 if gap > back else 0.35
                risk[w] += r * (val[i] + (40 if i == self.bases[w] and gap > back else 0))
        H = min(rem, 13)
        wa = min(1.0, rem / 12.0)
        sc = (army[p] - army[q]) * wa + (prod[p] - prod[q]) * (H + 1)
        sc += (risk[q] - risk[p]) * 0.3 * H
        # 大本营三步之内的兵力对比：对方能到的比我能回防的多，就是真危险
        dg = [0.0, 0.0]
        for w in (0, 1):
            fm = fe = 0
            for d, ring in enumerate(self.rings[w]):
                for i in ring:
                    if o[i] == w:
                        fm += t[i]
                    elif o[i] >= 0:
                        fe += t[i]
                if d:
                    gap = fe - fm - 3 * (d - 1)
                    if gap > 0:
                        x = (120.0, 30.0, 8.0)[d - 1] + gap * (5.0, 2.0, 0.8)[d - 1]
                        if x > dg[w]:
                            dg[w] = x
        sc += min(dg[q], 150.0) * 0.6 - dg[p]
        lead = pts[p] - pts[q]
        if rem <= 25:
            # 收尾：看预计终局积分差
            fin = lead + (prod[p] - prod[q]) * (rem + 1)
            sc += max(-60.0, min(60.0, fin)) * (25 - rem) / 25.0
        return sc

    def advance(self, o, t):
        """补给结算，原地修改，返回双方本回合得分。"""
        val = self.val
        pts = [0, 0]
        f = (self.fed(0, o), self.fed(1, o))
        for i in range(self.n):
            w = o[i]
            if w < 0:
                continue
            if f[w] >> i & 1:
                pts[w] += val[i]
                if t[i] < self.cap:
                    t[i] = min(self.cap, t[i] + val[i])
            else:
                t[i] -= -(-t[i] // 5)
                if t[i] <= 0:
                    t[i] = 0
                    o[i] = -1
        return pts

    def opening(self, owner, troops, turn, pts, deadline):
        """开局沙盘：对手按默认打法走，自己随机扰动抢点次序，留下十几回合后最占便宜的那套偏好。"""
        me = self.me
        foe = 1 - me
        depth = min(max(6, 13 - turn), self.T - turn)
        script = []

        def roll(bias, rec):
            o, t = owner[:], troops[:]
            ps = pts[:]
            for d in range(depth):
                a = self.plan(me, o, t, turn + d, 0.5, 1.0, bias)
                if rec:
                    b = self.plan(foe, o, t, turn + d, 0.5)
                    script.append(b)
                else:
                    b = {}
                    left = {}
                    for (s, x), k in (script[d].items() if d < len(script) else ()):
                        if o[s] == foe:
                            c = min(k, left.get(s, t[s]))
                            if c > 0:
                                b[(s, x)] = c
                                left[s] = left.get(s, t[s]) - c
                o, t = self.step(o, t, a, b) if me == 0 else self.step(o, t, b, a)
                if o[self.bases[0]] == 1 or o[self.bases[1]] == 0:
                    return self.judge(me, o, t, turn + d, ps)
                g = self.advance(o, t)
                ps[0] += g[0]
                ps[1] += g[1]
                if d == depth - 1:
                    # 开局只比自己的成长：兵力 + 产能的后续收益 + 已得积分；对手只当障碍物
                    army = sum(t[i] for i in range(self.n) if o[i] == me)
                    away = sum(t[i] for i in range(self.n) if o[i] == foe)
                    return army + 11.0 * g[me] + 0.4 * ps[me] - 0.3 * (away + 11.0 * g[foe])

        cur = self.bias or [0.0] * self.n
        best = roll(cur, True)
        rng = self.rng
        cnt = 0
        while time.perf_counter() < deadline:
            cnt += 1
            b = cur[:]
            if cnt % 3 == 0:
                b = [x + rng.gauss(0, 1.5) for x in b]
            else:
                for _ in range(rng.randint(1, 3)):
                    b[rng.randrange(self.n)] += rng.gauss(0, 4)
            v = roll(b, False)
            if v > best + 1e-9:
                best, cur = v, b
        self.bias = cur

    DEEP = 4
    WIDE = 5

    def foresee(self, owner, troops, turn, pts, a, b, more):
        """先走双方给定的一回合，再让双方按默认打法多走几回合，最后估值。"""
        me = self.me
        o, t = self.step(owner, troops, a, b) if me == 0 else self.step(owner, troops, b, a)
        ps = pts[:]
        for d in range(1, more + 1):
            if o[self.bases[0]] == 1 or o[self.bases[1]] == 0 or turn + d >= self.T:
                break
            g = self.advance(o, t)
            ps[0] += g[0]
            ps[1] += g[1]
            x = self.plan(0, o, t, turn + d, 0.5)
            y = self.plan(1, o, t, turn + d, 0.5)
            o, t = self.step(o, t, x, y)
        else:
            d = more + 1
        return self.judge(me, o, t, min(turn + d - 1, self.T - 1), ps)

    def act(self, msg):
        t0 = time.perf_counter()
        me = self.me
        owner, troops, turn, pts = msg["owner"], msg["troops"], msg["turn"], msg["points"]
        clock = msg.get("clock", 1.0)
        rem = self.T - turn
        budget = max(0.0, (clock - 0.95) / max(1, min(rem, 45))) if clock > 0.95 else 0.0
        contact = False
        for i in range(self.n):
            if owner[i] == 1 - me:
                for v in self.adj[i]:
                    if owner[v] == me or owner[v] == -1 and any(owner[w] == me for w in self.adj[v]):
                        contact = True
                        break
            if contact:
                break
        if turn == 0:
            self.opening(owner, troops, turn, pts, t0 + 0.25)
        elif turn <= 7 and clock > 1.2:
            self.opening(owner, troops, turn, pts, t0 + 0.02)
        elif turn == 10:
            self.bias = None
        base_plan = self.plan(me, owner, troops, turn, 0.5, 1.0, self.bias)
        if not contact or budget < 0.002:
            return base_plan
        t0 = time.perf_counter()
        limit = budget * 1.5
        plans = [base_plan]
        for r, g in ((1.0, 1.0), (0.15, 1.0), (0.15, 0.4), (1.0, 0.5)):
            if time.perf_counter() - t0 > limit * 0.5:
                break
            x = self.plan(me, owner, troops, turn, r, g, self.bias)
            if x not in plans:
                plans.append(x)
        foes = [{}]
        for r, g in ((0.5, 1.0), (0.0, 0.3), (1.0, 1.0)):
            if time.perf_counter() - t0 > limit * 0.7:
                break
            x = self.plan(1 - me, owner, troops, turn, r, g)
            if x not in foes:
                foes.append(x)

        def value(a):
            sc = []
            for b in foes:
                o, t = self.step(owner, troops, a, b) if me == 0 else self.step(owner, troops, b, a)
                sc.append(self.judge(me, o, t, turn, pts))
            return 0.65 * sum(sc) / len(sc) + 0.35 * min(sc)

        ranked = sorted(((value(a), k) for k, a in enumerate(plans)), reverse=True)
        best, cur = ranked[0][0], plans[ranked[0][1]]
        # 局部修正：逐个前线据点试「留守 / 全压某个邻点」，一回合沙盘明显更好才改
        hot = []
        for i in range(self.n):
            if owner[i] == me and troops[i] > 0:
                x = sum(troops[v] for v in self.adj[i] if owner[v] == 1 - me)
                near = any(owner[w] == 1 - me for v in self.adj[i] for w in self.adj[v])
                if x or near:
                    hot.append((-(x + troops[i]), i))
        hot.sort()
        stop = t0 + limit * 0.45
        changed = True
        while changed and time.perf_counter() < stop:
            changed = False
            for _, i in hot:
                if time.perf_counter() > stop:
                    break
                for d in [None] + self.adj[i]:
                    c = {k: v for k, v in cur.items() if k[0] != i}
                    if d is not None:
                        c[(i, d)] = troops[i]
                    if c == cur:
                        continue
                    s = value(c)
                    if s > best + 1.5:
                        best, cur, changed = s, c, True
        if cur not in plans:
            plans.append(cur)
            ranked.insert(0, (best, len(plans) - 1))
        if len(plans) < 2:
            return cur
        # 推演：每份候选往后走几回合再比，压过一回合沙盘的短视
        top = None
        rs = foes[1:3] if len(foes) > 1 else foes
        for sv, k in ranked[:self.WIDE]:
            if top is not None and time.perf_counter() - t0 > limit:
                break
            v = 0.0
            m = 1e9
            for b in rs:
                x = self.foresee(owner, troops, turn, pts, plans[k], b, self.DEEP)
                v += x / len(rs)
                m = min(m, x)
            v = 0.65 * v + 0.35 * m + 0.25 * sv
            if top is None or v > top[0]:
                top = (v, k)
        return plans[top[1]]


def main():
    bot = None
    for line in sys.stdin:
        msg = json.loads(line)
        kind = msg.get("type")
        if kind == "init":
            bot = Tactician(msg)
            print(json.dumps({"ready": True}), flush=True)
        elif kind == "turn":
            try:
                od = bot.act(msg)
                orders = [[s, d, int(k)] for (s, d), k in od.items() if k > 0]
            except Exception as err:  # 宁可少走一步也不能崩
                print("turn", msg.get("turn"), repr(err), file=sys.stderr)
                orders = []
            print(json.dumps({"orders": orders}), flush=True)
        else:
            break


if __name__ == "__main__":
    main()
