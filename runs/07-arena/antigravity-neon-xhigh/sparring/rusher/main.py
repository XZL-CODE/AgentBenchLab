"""Sparring Bot 2: Aggressive Base-Rusher & Doomstack Spearhead.

Builds concentrated stacks along the shortest corridor to the enemy base,
captures cheap high-value nodes along the corridor, and tries to smash straight
through enemy lines to capture the enemy base early.
"""
from collections import deque
import json
import sys


class RusherBot:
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
        for a, b in msg["edges"]:
            self.adj[a].append(b)
            self.adj[b].append(a)
        self.my_base = msg["bases"][self.me]
        self.en_base = msg["bases"][self.opp]
        self.dist_my = self._bfs(self.my_base)
        self.dist_en = self._bfs(self.en_base)
        self.base_dist = self.dist_en[self.my_base]
        self.on_corridor = [
            (self.dist_my[i] + self.dist_en[i] <= self.base_dist + 1)
            for i in range(self.n)
        ]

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

    def plan(self, turn, owner, troops, points):
        me, opp, n = self.me, self.opp, self.n
        adj, val = self.adj, self.val
        avail = [troops[i] if owner[i] == me else 0 for i in range(n)]
        orders = []

        # 1. Immediate base kill
        adj_eb = [u for u in adj[self.en_base] if owner[u] == me and avail[u] > 0]
        if adj_eb:
            atk = sum(avail[u] for u in adj_eb)
            if atk > troops[self.en_base]:
                for u in adj_eb:
                    orders.append([u, self.en_base, avail[u]])
                    avail[u] = 0
                return orders

        # 2. Defend own base against immediate death
        en_threat = sum(troops[v] for v in adj[self.my_base] if owner[v] == opp)
        if en_threat > 0:
            keep = min(avail[self.my_base], en_threat)
            avail[self.my_base] -= keep
            need = en_threat - keep
            if need > 0:
                for u in sorted([u for u in adj[self.my_base] if owner[u] == me], key=lambda x: -avail[x]):
                    s = min(avail[u], need)
                    if s > 0:
                        orders.append([u, self.my_base, s])
                        avail[u] -= s
                        need -= s
                    if need <= 0:
                        break

        # 3. Pick spearhead target: closest non-friendly node to enemy base we can crack (or stage for)
        # First check any corridor / enemy target we can crack right now with combined forces
        targets = []
        for t in range(n):
            if owner[t] == me:
                continue
            srcs = [u for u in adj[t] if owner[u] == me and avail[u] > 0]
            if not srcs:
                continue
            tot = sum(avail[u] for u in srcs)
            need = troops[t] + 1
            if tot >= need:
                # Strongly prefer closer to enemy base & on corridor
                prio = (
                    (20 - self.dist_en[t]) * 5.0
                    + (8.0 if self.on_corridor[t] else 0.0)
                    + (6.0 if owner[t] == opp else 0.0)
                    + val[t] * 2.5
                    - need * 0.4
                )
                targets.append((prio, t, need))

        targets.sort(reverse=True)
        spearhead = None
        for prio, t, need in targets:
            srcs = [u for u in adj[t] if owner[u] == me and avail[u] > 0]
            tot = sum(avail[u] for u in srcs)
            if tot < need:
                continue
            # If this is the spearhead pushing toward enemy base, send ALL available from sources!
            if spearhead is None and (self.on_corridor[t] or owner[t] == opp):
                spearhead = t
                # Keep tiny guard only if enemy threatens source's neighbor? No, rusher goes hard!
                for u in srcs:
                    # Leave 0 if interior/safe, or small reserve if other enemy adjacent
                    orders.append([u, t, avail[u]])
                    avail[u] = 0
            else:
                # Secondary expansion: grab cheap high-value neutrals on early turns
                if owner[t] == -1 and (val[t] >= 2 or need <= 7):
                    rem = need
                    for u in sorted(srcs, key=lambda x: -self.dist_en[x]):
                        s = min(avail[u], rem)
                        if s > 0:
                            orders.append([u, t, s])
                            avail[u] -= s
                            rem -= s

        # 4. Funnel EVERYTHING else toward the forward-most owned node closest to enemy base
        owned = [i for i in range(n) if owner[i] == me]
        if owned:
            # Target launchpad: owned node with minimum dist_en that has a non-me neighbor
            front = [i for i in owned if any(owner[v] != me for v in adj[i])]
            if front:
                anchor = min(front, key=lambda i: (self.dist_en[i], -troops[i]))
            else:
                anchor = min(owned, key=lambda i: self.dist_en[i])
            d_anc = self._bfs(anchor)
            for i in owned:
                if avail[i] <= 0 or i == anchor:
                    continue
                # Move along owned nodes toward anchor (or directly toward enemy base)
                me_nbs = [v for v in adj[i] if owner[v] == me]
                if me_nbs:
                    best = min(me_nbs, key=lambda v: (d_anc[v], self.dist_en[v]))
                    if d_anc[best] < d_anc[i] or self.dist_en[best] < self.dist_en[i]:
                        orders.append([i, best, avail[i]])
                        avail[i] = 0

        return orders


def main():
    bot = None
    for line in sys.stdin:
        msg = json.loads(line)
        t = msg["type"]
        if t == "init":
            bot = RusherBot(msg)
            print('{"ready":true}', flush=True)
        elif t == "turn":
            orders = bot.plan(msg["turn"], msg["owner"], msg["troops"], msg["points"])
            print(json.dumps({"orders": orders}, separators=(",", ":")), flush=True)
        else:
            break


if __name__ == "__main__":
    main()
