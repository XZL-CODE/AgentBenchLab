"""Sparring Bot 3: Supply-Cut Assassin ("断粮刺客").

Uses exact bitmask supply-cut computation on every turn to:
- Identify enemy articulation/chokepoint nodes whose capture severs enemy supply
- Concentrate forces to punch through enemy cut-points (even with 2-step staging)
- Protect own articulation/supply-bridge nodes from enemy cut threats
- Expand efficiently in early game toward map chokepoints and high-value hubs
"""
from collections import deque
import json
import sys


class CutterBot:
    def __init__(self, msg):
        self.me = msg["you"]
        self.opp = 1 - self.me
        self.n = len(msg["nodes"])
        self.cap = msg["cap"]
        self.turns = msg["turns"]
        self.val = [0] * self.n
        for nd in msg["nodes"]:
            self.val[nd["id"]] = nd["value"]
        self.adj = [[] for _ in range(self.n)]
        self.adj_mask = [0] * self.n
        for a, b in msg["edges"]:
            self.adj[a].append(b)
            self.adj[b].append(a)
            self.adj_mask[a] |= 1 << b
            self.adj_mask[b] |= 1 << a
        self.my_base = msg["bases"][self.me]
        self.en_base = msg["bases"][self.opp]
        self.dist_my = self._bfs(self.my_base)
        self.dist_en = self._bfs(self.en_base)
        # Precompute global articulation importance
        full = (1 << self.n) - 1
        self.global_cut = [0] * self.n
        for k in range(self.n):
            if k == self.my_base or k == self.en_base:
                continue
            r = self._supplied(full & ~(1 << k), self.en_base)
            lost = full & ~(1 << k) & ~r
            if lost:
                self.global_cut[k] = lost.bit_count()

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

    def _supplied(self, mask, base):
        b = 1 << base
        if not (mask & b):
            return 0
        reached = b
        front = b
        am = self.adj_mask
        while front:
            nxt = 0
            f = front
            while f:
                lsb = f & -f
                f ^= lsb
                nxt |= am[lsb.bit_length() - 1]
            front = (nxt & mask) & ~reached
            reached |= front
        return reached

    def _cut_impact(self, mask, base, fed, troops, k):
        rem = self._supplied(mask & ~(1 << k), base)
        lost = (fed & ~(1 << k)) & ~rem
        if not lost:
            return 0, 0
        cv = 0
        ct = 0
        m = lost
        while m:
            lsb = m & -m
            m ^= lsb
            i = lsb.bit_length() - 1
            cv += self.val[i]
            ct += troops[i]
        return cv, ct

    def plan(self, turn, owner, troops, points):
        me, opp, n = self.me, self.opp, self.n
        adj, val = self.adj, self.val
        avail = [troops[i] if owner[i] == me else 0 for i in range(n)]
        orders = []

        my_mask = 0
        en_mask = 0
        for i in range(n):
            if owner[i] == me:
                my_mask |= 1 << i
            elif owner[i] == opp:
                en_mask |= 1 << i
        my_fed = self._supplied(my_mask, self.my_base)
        en_fed = self._supplied(en_mask, self.en_base)

        # 1. Instant win check
        adj_eb = [u for u in adj[self.en_base] if owner[u] == me and avail[u] > 0]
        if adj_eb:
            atk = sum(avail[u] for u in adj_eb)
            en_def = troops[self.en_base] + sum(troops[v] for v in adj[self.en_base] if owner[v] == opp)
            if atk > en_def:
                for u in adj_eb:
                    orders.append([u, self.en_base, avail[u]])
                return orders

        # 2. Compute my defensive requirements (base + my critical cut-points!)
        reserve = [0] * n
        for i in range(n):
            if owner[i] != me:
                continue
            en_threat = sum(troops[v] for v in adj[i] if owner[v] == opp)
            if en_threat == 0:
                continue
            if i == self.my_base:
                reserve[i] = en_threat
            elif my_fed & (1 << i):
                cv, ct = self._cut_impact(my_mask, self.my_base, my_fed, troops, i)
                if cv >= 3 or ct >= 12:
                    reserve[i] = en_threat
                else:
                    reserve[i] = min(en_threat, troops[i])

        # Fulfill base and critical choke defense first
        def_nodes = sorted(
            [i for i in range(n) if reserve[i] > 0],
            key=lambda i: (0 if i == self.my_base else 1, -reserve[i]),
        )
        for i in def_nodes:
            keep = min(avail[i], reserve[i])
            avail[i] -= keep
            need = reserve[i] - keep
            if need > 0 and (i == self.my_base or reserve[i] >= 8):
                # Pull reinforcements from safe/less-threatened neighbors
                helpers = [u for u in adj[i] if owner[u] == me and avail[u] > 0]
                helpers.sort(key=lambda u: (reserve[u], -avail[u]))
                for u in helpers:
                    s = min(avail[u], need)
                    if s > 0:
                        orders.append([u, i, s])
                        avail[u] -= s
                        need -= s
                    if need <= 0:
                        break

        # 3. Compute exact cut value for EVERY enemy node
        en_cut_score = [0.0] * n
        for k in range(n):
            if owner[k] != opp:
                continue
            if k == self.en_base:
                en_cut_score[k] = 500.0
            elif en_fed & (1 << k):
                cv, ct = self._cut_impact(en_mask, self.en_base, en_fed, troops, k)
                en_cut_score[k] = cv * 7.0 + ct * 1.1

        # 4. Target scoring and execution
        cands = []
        for t in range(n):
            if owner[t] == me:
                continue
            srcs = [u for u in adj[t] if owner[u] == me and avail[u] > 0]
            if not srcs:
                continue
            tot = sum(avail[u] for u in srcs)
            need = troops[t] + 1
            if tot < need:
                continue
            if owner[t] == opp:
                en_reinf = sum(troops[w] for w in adj[t] if owner[w] == opp)
                cut_s = en_cut_score[t]
                # Even if enemy reinforces slightly, a massive cut is worth hammering!
                est_need = need + (min(en_reinf // 2, 6) if cut_s >= 15 else min(en_reinf // 3, 3))
                score = (val[t] * 3.0 + cut_s + 2.5) / (need + 2.5)
                cands.append((score, t, need, est_need, cut_s >= 12))
            else:
                # Neutral: bonus if adjacent to enemy cut node or global chokepoint
                adj_cut = max((en_cut_score[w] for w in adj[t] if owner[w] == opp), default=0.0)
                score = (val[t] * 2.5 + self.global_cut[t] * 0.6 + adj_cut * 0.25) / (need + 1.5)
                en_adj = sum(troops[w] for w in adj[t] if owner[w] == opp)
                if en_adj >= 6 and troops[t] >= 7 and adj_cut < 12:
                    score *= 0.4
                cands.append((score, t, need, need, adj_cut >= 15))

        cands.sort(reverse=True)
        for score, t, need, est_need, is_high_prio in cands:
            srcs = [u for u in adj[t] if owner[u] == me and avail[u] > 0]
            tot = sum(avail[u] for u in srcs)
            req = est_need if tot >= est_need else need
            if tot < req:
                continue
            want = tot if (is_high_prio and owner[t] == opp) else min(tot, req + (3 if turn < 10 else 1))
            srcs.sort(key=lambda u: -avail[u])
            rem = want
            for u in srcs:
                if rem <= 0:
                    break
                s = min(avail[u], rem)
                if s > 0:
                    orders.append([u, t, s])
                    avail[u] -= s
                    rem -= s

        # 5. Route interior troops toward highest-cut enemy targets (or best expansion frontier)
        goals = []
        best_cut_en = [i for i in range(n) if owner[i] == opp and en_cut_score[i] >= 12]
        if best_cut_en:
            best_cut_en.sort(key=lambda i: -en_cut_score[i])
            goals = best_cut_en[:3]
        else:
            goals = [i for i in range(n) if owner[i] == opp]
        if not goals:
            goals = [i for i in range(n) if owner[i] == -1]

        dist_g = [99] * n
        q = deque()
        for g in goals:
            dist_g[g] = 0
            q.append(g)
        while q:
            u = q.popleft()
            for v in adj[u]:
                if dist_g[v] > dist_g[u] + 1:
                    dist_g[v] = dist_g[u] + 1
                    q.append(v)

        for i in range(n):
            if owner[i] != me or avail[i] <= 0:
                continue
            # If directly adjacent to a high-cut enemy node we couldn't crack yet, stage here!
            if any(owner[v] == opp and en_cut_score[v] >= 12 for v in adj[i]):
                continue
            if any(owner[v] == opp for v in adj[i]) and avail[i] <= self.cap - val[i]:
                continue
            me_nbs = [v for v in adj[i] if owner[v] == me]
            if me_nbs:
                best = min(me_nbs, key=lambda v: (dist_g[v], self.dist_en[v]))
                if dist_g[best] < dist_g[i] or (dist_g[best] == dist_g[i] and avail[i] > self.cap - val[i]):
                    orders.append([i, best, avail[i]])
                    avail[i] = 0

        return orders


def main():
    bot = None
    for line in sys.stdin:
        msg = json.loads(line)
        t = msg["type"]
        if t == "init":
            bot = CutterBot(msg)
            print('{"ready":true}', flush=True)
        elif t == "turn":
            orders = bot.plan(msg["turn"], msg["owner"], msg["troops"], msg["points"])
            print(json.dumps({"orders": orders}, separators=(",", ":")), flush=True)
        else:
            break


if __name__ == "__main__":
    main()
