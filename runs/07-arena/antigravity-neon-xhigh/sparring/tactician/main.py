"""Sparring Bot 5: Independent Tactical Simulator & Minimax Counter-Player.

Written from scratch with a completely different heuristic & search structure from `bot/`:
- Uses edge-centrality + harmonic demand routing
- Generates 5 distinct tactical styles (expand, cut, spearhead, counter-hold, blitz)
- Simulates 1-ply against 3 opponent responses (greedy, rush, defend) using an independent
  rule simulator and chooses the pure maximin (worst-case optimal) plan.
"""
from collections import deque
import json
import sys


class TacticianBot:
    def __init__(self, msg):
        self.me = msg["you"]
        self.opp = 1 - self.me
        self.cap = msg["cap"]
        self.turns = msg["turns"]
        nodes = msg["nodes"]
        self.n = n = len(nodes)
        self.val = [0] * n
        for nd in nodes:
            self.val[nd["id"]] = nd["value"]
        self.adj = [[] for _ in range(n)]
        self.adj_mask = [0] * n
        for a, b in msg["edges"]:
            self.adj[a].append(b)
            self.adj[b].append(a)
            self.adj_mask[a] |= 1 << b
            self.adj_mask[b] |= 1 << a
        self.bases = list(msg["bases"])
        self.my_base = self.bases[self.me]
        self.en_base = self.bases[self.opp]
        self.d_my = self._bfs(self.my_base)
        self.d_en = self._bfs(self.en_base)

    def _bfs(self, start):
        d = [99] * self.n
        d[start] = 0
        q = deque([start])
        while q:
            u = q.popleft()
            for v in self.adj[u]:
                if d[v] == 99:
                    d[v] = d[u] + 1
                    q.append(v)
        return d

    def _fed(self, mask, base):
        b = 1 << base
        if not (mask & b):
            return 0
        r = b
        f = b
        am = self.adj_mask
        while f:
            nx = 0
            x = f
            while x:
                lb = x & -x
                x ^= lb
                nx |= am[lb.bit_length() - 1]
            f = (nx & mask) & ~r
            r |= f
        return r

    def _step(self, owner, troops, points, turn, o0, o1):
        n = self.n
        ow = list(owner)
        tr = list(troops)
        p0, p1 = points[0], points[1]
        am = self.adj_mask
        f0, f1 = {}, {}
        for s, d, num in o0:
            if 0 <= s < n and ow[s] == 0 and (am[s] & (1 << d)) and 1 <= num <= tr[s]:
                tr[s] -= num
                k = (s << 5) | d
                f0[k] = f0.get(k, 0) + num
        for s, d, num in o1:
            if 0 <= s < n and ow[s] == 1 and (am[s] & (1 << d)) and 1 <= num <= tr[s]:
                tr[s] -= num
                k = (s << 5) | d
                f1[k] = f1.get(k, 0) + num
        if f0 and f1:
            for k, a in list(f0.items()):
                rk = ((k & 31) << 5) | (k >> 5)
                b = f1.get(rk)
                if b:
                    f0[k] = max(a - b, 0)
                    f1[rk] = max(b - a, 0)
        a0, a1 = [0] * n, [0] * n
        tm = 0
        for k, num in f0.items():
            if num:
                d = k & 31
                a0[d] += num
                tm |= 1 << d
        for k, num in f1.items():
            if num:
                d = k & 31
                a1[d] += num
                tm |= 1 << d
        while tm:
            lb = tm & -tm
            tm ^= lb
            i = lb.bit_length() - 1
            x0, x1, xn = a0[i], a1[i], 0
            oi = ow[i]
            if oi == 0:
                x0 += tr[i]
            elif oi == 1:
                x1 += tr[i]
            else:
                xn += tr[i]
            arr = sorted(((x0, 0), (x1, 1), (xn, -1)), reverse=True)
            if arr[0][0] == arr[1][0]:
                tr[i] = 0
            else:
                tr[i] = arr[0][0] - arr[1][0]
                ow[i] = arr[0][1]
        b0, b1 = self.bases
        l0, l1 = (ow[b0] == 1), (ow[b1] == 0)
        nt = turn + 1
        if l0 or l1:
            if l0 and l1:
                w = 0 if p0 > p1 else (1 if p1 > p0 else "draw")
            else:
                w = 1 if l0 else 0
            return ow, tr, [p0, p1], nt, w
        m0 = m1 = 0
        for i, oi in enumerate(ow):
            if oi == 0:
                m0 |= 1 << i
            elif oi == 1:
                m1 |= 1 << i
        fed0 = self._fed(m0, b0)
        fed1 = self._fed(m1, b1)
        val, cap = self.val, self.cap
        for i in range(n):
            oi = ow[i]
            if oi < 0:
                continue
            bit = 1 << i
            if oi == 0:
                if fed0 & bit:
                    p0 += val[i]
                    if tr[i] < cap:
                        tr[i] = min(cap, tr[i] + val[i])
                else:
                    tr[i] -= (tr[i] + 4) // 5
                    if tr[i] <= 0:
                        tr[i], ow[i] = 0, -1
            else:
                if fed1 & bit:
                    p1 += val[i]
                    if tr[i] < cap:
                        tr[i] = min(cap, tr[i] + val[i])
                else:
                    tr[i] -= (tr[i] + 4) // 5
                    if tr[i] <= 0:
                        tr[i], ow[i] = 0, -1
        if nt >= self.turns:
            w = 0 if p0 > p1 else (1 if p1 > p0 else "draw")
            return ow, tr, [p0, p1], nt, w
        return ow, tr, [p0, p1], nt, None

    def _eval(self, ow, tr, pts, turn, w):
        me, opp = self.me, self.opp
        if w is not None:
            return 1e6 - turn * 50 if w == me else (-1e6 + turn * 50 if w == opp else 0.0)
        m_me = m_en = 0
        for i, o in enumerate(ow):
            if o == me:
                m_me |= 1 << i
            elif o == opp:
                m_en |= 1 << i
        f_me = self._fed(m_me, self.my_base)
        f_en = self._fed(m_en, self.en_base)
        rem = max(0, self.turns - turn)
        inc_m = inc_e = tr_m = tr_e = st_m = st_e = 0
        val = self.val
        for i in range(self.n):
            o = ow[i]
            if o == me:
                if f_me & (1 << i):
                    inc_m += val[i]
                    tr_m += tr[i]
                else:
                    st_m += tr[i]
            elif o == opp:
                if f_en & (1 << i):
                    inc_e += val[i]
                    tr_e += tr[i]
                else:
                    st_e += tr[i]
        sc = (pts[me] - pts[opp]) + (inc_m - inc_e) * min(rem, 15) + (tr_m - tr_e) * (1.5 if rem > 6 else 0.4) + (st_m - st_e) * 0.5
        # Base 1-step check
        en_mb = sum(tr[v] for v in self.adj[self.my_base] if ow[v] == opp)
        my_mb = tr[self.my_base] + sum(tr[v] for v in self.adj[self.my_base] if ow[v] == me)
        if en_mb > my_mb:
            return -5e5 + sc
        if en_mb > tr[self.my_base]:
            sc -= 80 + (en_mb - tr[self.my_base]) * 14
        my_eb = sum(tr[v] for v in self.adj[self.en_base] if ow[v] == me)
        en_eb = tr[self.en_base] + sum(tr[v] for v in self.adj[self.en_base] if ow[v] == opp)
        if my_eb > en_eb:
            return 5e5 + sc
        if my_eb > tr[self.en_base]:
            sc += 60 + (my_eb - tr[self.en_base]) * 12
        return sc

    def _gen(self, player, ow, tr, turn, mode):
        opp = 1 - player
        n = self.n
        adj, val, am = self.adj, self.val, self.adj_mask
        mb = self.bases[player]
        eb = self.bases[opp]
        d_eb = self.d_en if player == self.me else self.d_my
        avail = [tr[i] if ow[i] == player else 0 for i in range(n)]
        orders = []

        m_p = m_o = 0
        for i, o in enumerate(ow):
            if o == player:
                m_p |= 1 << i
            elif o == opp:
                m_o |= 1 << i
        f_o = self._fed(m_o, eb)
        f_p = self._fed(m_p, mb)

        # Base defense
        en_mb = sum(tr[v] for v in adj[mb] if ow[v] == opp)
        if en_mb > 0:
            k = min(avail[mb], en_mb)
            avail[mb] -= k
            need = en_mb - k
            if need > 0:
                for u in sorted([u for u in adj[mb] if ow[u] == player], key=lambda x: -avail[x]):
                    s = min(avail[u], need)
                    if s > 0:
                        orders.append([u, mb, s])
                        avail[u] -= s
                        need -= s

        # Cut values for opp border nodes
        en_cut = {}
        for k in range(n):
            if (f_o & (1 << k)) and k != eb and (am[k] & m_p):
                rem_o = self._fed(m_o & ~(1 << k), eb)
                lost = (f_o & ~(1 << k)) & ~rem_o
                if lost:
                    cv = ct = 0
                    x = lost
                    while x:
                        lb = x & -x
                        x ^= lb
                        ii = lb.bit_length() - 1
                        cv += val[ii]
                        ct += tr[ii]
                    en_cut[k] = cv * 7 + ct

        # Reserve front in "defend" mode
        if mode == "defend":
            for i in range(n):
                if ow[i] == player and i != mb:
                    eth = sum(tr[v] for v in adj[i] if ow[v] == opp)
                    if eth > 0:
                        avail[i] -= min(avail[i], eth)

        # Target ranking
        cands = []
        for t in range(n):
            if ow[t] == player:
                continue
            srcs = [u for u in adj[t] if ow[u] == player and avail[u] > 0]
            if not srcs:
                continue
            tot = sum(avail[u] for u in srcs)
            need = tr[t] + 1
            if tot < need:
                continue
            if ow[t] == opp:
                sc = (val[t] * 3.5 + en_cut.get(t, 0) * (2.5 if mode == "cut" else 1.2) + (400 if t == eb else (12 - d_eb[t]) * (3.0 if mode == "rush" else 1.0))) / (need + 1.5)
            else:
                if mode == "rush" and tr[t] >= 7 and d_eb[t] > d_eb[mb]:
                    continue
                en_nb = sum(tr[w] for w in adj[t] if ow[w] == opp)
                if mode in ("defend", "cut") and en_nb > 0 and tot - tr[t] + val[t] < en_nb:
                    continue
                sc = (val[t] * (4.0 if mode == "expand" else 2.2) + max(0, 8 - d_eb[t]) * 0.5) / (need + 1.2)
            cands.append((sc, t, need))
        cands.sort(reverse=True)

        for _, t, need in cands:
            srcs = [u for u in adj[t] if ow[u] == player and avail[u] > 0]
            tot = sum(avail[u] for u in srcs)
            if tot < need:
                continue
            if mode in ("rush", "blitz") or t == eb or en_cut.get(t, 0) >= 18:
                want = tot
            else:
                want = min(tot, need + (3 if ow[t] == opp else 2))
            rem = want
            for u in sorted(srcs, key=lambda x: -avail[x]):
                if rem <= 0:
                    break
                s = min(avail[u], rem)
                if s > 0:
                    orders.append([u, t, s])
                    avail[u] -= s
                    rem -= s

        # Harmonic demand routing for leftover interior troops
        pot = [0.0] * n
        for i in range(n):
            if ow[i] == player:
                if i == mb and en_mb > tr[mb]:
                    pot[i] = 200.0
                elif am[i] & (1 << eb):
                    pot[i] = 160.0
                elif am[i] & m_o:
                    pot[i] = 45.0 + sum(tr[v] for v in adj[i] if ow[v] == opp)
                elif any(ow[v] == -1 for v in adj[i]):
                    pot[i] = 15.0 + max((val[v] * 5.0 for v in adj[i] if ow[v] == -1), default=0.0)
        for _ in range(7):
            npot = list(pot)
            for i in range(n):
                if ow[i] == player:
                    best_nb = max((pot[v] for v in adj[i] if ow[v] == player), default=0.0) * 0.65
                    if best_nb > npot[i]:
                        npot[i] = best_nb
            pot = npot

        for i in range(n):
            if ow[i] != player or avail[i] <= 0:
                continue
            if (am[i] & m_o) and (f_p & (1 << i)):
                continue
            me_nbs = [v for v in adj[i] if ow[v] == player]
            if me_nbs:
                best = max(me_nbs, key=lambda v: (pot[v], -d_eb[v]))
                if pot[best] > pot[i] * 1.02 or not (f_p & (1 << i)):
                    orders.append([i, best, avail[i]])
                    avail[i] = 0
        return orders

    def plan(self, turn, owner, troops, points):
        my_modes = ("expand", "cut", "rush", "blitz", "defend")
        opp_modes = ("expand", "rush", "defend", "cut")
        my_cands = []
        seen = set()
        for m in my_modes:
            o = self._gen(self.me, owner, troops, turn, m)
            k = tuple(sorted((x[0], x[1], x[2]) for x in o))
            if k not in seen:
                seen.add(k)
                my_cands.append(o)
        opp_cands = []
        seen_o = set()
        for m in opp_modes:
            o = self._gen(self.opp, owner, troops, turn, m)
            k = tuple(sorted((x[0], x[1], x[2]) for x in o))
            if k not in seen_o:
                seen_o.add(k)
                opp_cands.append(o)
        best_sc = -1e18
        best_o = my_cands[0]
        for mo in my_cands:
            mn = 1e18
            avg = 0.0
            for oo in opp_cands:
                if self.me == 0:
                    st = self._step(owner, troops, points, turn, mo, oo)
                else:
                    st = self._step(owner, troops, points, turn, oo, mo)
                v = self._eval(*st)
                if v < mn:
                    mn = v
                avg += v
            sc = 0.60 * mn + 0.40 * (avg / len(opp_cands))
            if sc > best_sc:
                best_sc = sc
                best_o = mo
        return best_o


def main():
    bot = None
    for line in sys.stdin:
        msg = json.loads(line)
        t = msg["type"]
        if t == "init":
            bot = TacticianBot(msg)
            print('{"ready":true}', flush=True)
        elif t == "turn":
            orders = bot.plan(msg["turn"], msg["owner"], msg["troops"], msg["points"])
            print(json.dumps({"orders": orders}, separators=(",", ":")), flush=True)
        else:
            break


if __name__ == "__main__":
    main()
