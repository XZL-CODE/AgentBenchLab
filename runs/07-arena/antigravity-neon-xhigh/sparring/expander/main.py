"""Sparring Bot 1: Fast Economic Expander & Frontline Pusher.

Strong baseline that:
- Multi-captures adjacent neutrals on Turn 0 and early turns prioritizing value/(guard+1)
- Supports multi-node converging captures on valuable neutrals/enemies
- Leaves 0 troops on safe interior nodes and routes them smoothly toward active frontier
- Defends base against immediate 1-step threats and kills enemy base when possible
"""
from collections import deque
import json
import sys


class ExpanderBot:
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

        # 1. Immediate enemy base kill check
        adj_eb = [u for u in adj[self.en_base] if owner[u] == me and avail[u] > 0]
        if adj_eb:
            my_atk = sum(avail[u] for u in adj_eb)
            en_def = troops[self.en_base] + sum(troops[v] for v in adj[self.en_base] if owner[v] == opp)
            if my_atk > troops[self.en_base] and (my_atk > en_def or my_atk >= troops[self.en_base] + 4):
                for u in adj_eb:
                    orders.append([u, self.en_base, avail[u]])
                    avail[u] = 0

        # 2. Immediate base defense
        en_threat_base = sum(troops[v] for v in adj[self.my_base] if owner[v] == opp)
        if en_threat_base > 0:
            keep = min(avail[self.my_base], en_threat_base)
            avail[self.my_base] -= keep
            need = en_threat_base - keep
            if need > 0:
                helpers = sorted(
                    [u for u in adj[self.my_base] if owner[u] == me and avail[u] > 0],
                    key=lambda u: avail[u],
                    reverse=True,
                )
                for u in helpers:
                    send = min(avail[u], need)
                    if send > 0:
                        orders.append([u, self.my_base, send])
                        avail[u] -= send
                        need -= send
                    if need <= 0:
                        break

        # 3. Score candidate targets adjacent to my territory
        turns_left = self.turns - turn
        cand = []
        for t in range(n):
            if owner[t] == me:
                continue
            srcs = [u for u in adj[t] if owner[u] == me and avail[u] > 0]
            if not srcs:
                continue
            total_avail = sum(avail[u] for u in srcs)
            need = troops[t] + 1
            if owner[t] == opp:
                # Account slightly for enemy neighbors
                en_nb = sum(troops[w] for w in adj[t] if owner[w] == opp)
                est_need = need + min(en_nb // 3, 4)
            else:
                est_need = need
            if total_avail < need:
                continue
            # Value of target
            if owner[t] == opp:
                score = (val[t] * 2.4 + 2.0) / (est_need + 2.0)
                if t == self.en_base:
                    score += 100.0
            else:
                # Neutral
                # Bonus for high value, gateway to high value, closer to center/enemy
                fut_val = sum(val[w] for w in adj[t] if owner[w] == -1) * 0.12
                center_bonus = max(0, 6 - self.dist_en[t]) * 0.08
                score = (val[t] * min(turns_left, 18) / 10.0 + fut_val + center_bonus) / (need + 1.5)
                # Penalize heavily guarded neutral adjacent to strong enemy
                en_adj = sum(troops[w] for w in adj[t] if owner[w] == opp)
                if en_adj > 0 and troops[t] >= 6:
                    score *= 0.45
            cand.append((score, t, need, est_need))

        cand.sort(reverse=True)
        claimed = set()
        for _, t, need, est_need in cand:
            srcs = [u for u in adj[t] if owner[u] == me and avail[u] > 0]
            total_avail = sum(avail[u] for u in srcs)
            req = est_need if (owner[t] == opp and total_avail >= est_need) else need
            if total_avail < req:
                continue
            # Extra push if neutral is a gateway and early game
            extra = 0
            if owner[t] == -1 and turn < 12:
                extra = min(4, max(0, total_avail - req) // 2)
            want = min(total_avail, req + extra)
            # Prefer spending from nodes farther from enemy or with fewer other targets
            srcs.sort(key=lambda u: (len([w for w in adj[u] if owner[w] != me]), -avail[u]))
            rem = want
            for u in srcs:
                if rem <= 0:
                    break
                s = min(avail[u], rem)
                if s > 0:
                    orders.append([u, t, s])
                    avail[u] -= s
                    rem -= s
            claimed.add(t)

        # 4. Route remaining interior troops toward frontline
        # Distance to nearest enemy node (weighted) or valuable neutral
        dist_f = [99] * n
        q = deque()
        for i in range(n):
            if owner[i] == opp:
                dist_f[i] = 0
                q.append(i)
        if not q:
            for i in range(n):
                if owner[i] != me:
                    dist_f[i] = 0
                    q.append(i)
        else:
            # Also seed high-value neutrals as distance 1
            for i in range(n):
                if owner[i] == -1 and val[i] >= 2 and dist_f[i] > 1:
                    dist_f[i] = 1
                    q.append(i)
        while q:
            u = q.popleft()
            for v in adj[u]:
                if dist_f[v] > dist_f[u] + 1:
                    dist_f[v] = dist_f[u] + 1
                    q.append(v)

        for i in range(n):
            if owner[i] != me or avail[i] <= 0:
                continue
            has_enemy_nb = any(owner[v] == opp for v in adj[i])
            has_neut_nb = any(owner[v] == -1 and v not in claimed for v in adj[i])
            if has_enemy_nb:
                # Hold at enemy front unless overflowing cap
                if avail[i] > self.cap - val[i]:
                    excess = avail[i] - (self.cap - val[i])
                    best = min(adj[i], key=lambda v: (0 if owner[v] == opp else 1, troops[v]))
                    orders.append([i, best, excess])
                    avail[i] -= excess
                continue
            if has_neut_nb and turn < 25:
                # Keep building for neutral unless we have a clearly better front target or cap overflow
                best_n = min((v for v in adj[i] if owner[v] == -1), key=lambda v: troops[v] / (val[v] + 0.3))
                if avail[i] + val[i] * 2 >= troops[best_n] + 1:
                    continue
            # Interior node: push all troops forward!
            best_nb = min(adj[i], key=lambda v: (dist_f[v], 0 if owner[v] == me else 1, self.dist_en[v]))
            if best_nb is not None and (owner[best_nb] == me or avail[i] > troops[best_nb]):
                orders.append([i, best_nb, avail[i]])
                avail[i] = 0

        return orders


def main():
    bot = None
    for line in sys.stdin:
        msg = json.loads(line)
        t = msg["type"]
        if t == "init":
            bot = ExpanderBot(msg)
            print('{"ready":true}', flush=True)
        elif t == "turn":
            orders = bot.plan(msg["turn"], msg["owner"], msg["troops"], msg["points"])
            print(json.dumps({"orders": orders}, separators=(",", ":")), flush=True)
        else:
            break


if __name__ == "__main__":
    main()
