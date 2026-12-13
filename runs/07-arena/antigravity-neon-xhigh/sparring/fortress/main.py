"""Sparring Bot 4: Fortress Control & Anti-Bait Punisher.

Disciplined macro-defensive bot that:
- Never takes baited high-guard contested neutrals; punishes opponent right after they crack them
- Strictly fortifies base (1-step & 2-step threat awareness) and supply bridges
- Concentrates multi-node attacks to pick off overextended enemy border nodes
- Maximizes Turn-100 cumulative points while avoiding overextension
"""
from collections import deque
import json
import sys


class FortressBot:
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

    def plan(self, turn, owner, troops, points):
        me, opp, n = self.me, self.opp, self.n
        adj, val = self.adj, self.val
        avail = [troops[i] if owner[i] == me else 0 for i in range(n)]
        orders = []

        my_mask = 0
        for i in range(n):
            if owner[i] == me:
                my_mask |= 1 << i
        my_fed = self._supplied(my_mask, self.my_base)

        # 1. Base kill if guaranteed
        adj_eb = [u for u in adj[self.en_base] if owner[u] == me and avail[u] > 0]
        if adj_eb:
            atk = sum(avail[u] for u in adj_eb)
            en_def = troops[self.en_base] + sum(troops[v] for v in adj[self.en_base] if owner[v] == opp)
            if atk > en_def:
                for u in adj_eb:
                    orders.append([u, self.en_base, avail[u]])
                return orders

        # 2. Strict defense of base (1-step + 2-step) and all owned enemy-adjacent nodes
        need_def = [0] * n
        for i in range(n):
            if owner[i] != me:
                continue
            en1 = sum(troops[v] for v in adj[i] if owner[v] == opp)
            if i == self.my_base:
                # Also check 2-step doomstack threat
                en2 = 0
                for v in adj[i]:
                    if owner[v] != opp:
                        en_v = sum(troops[w] for w in adj[v] if owner[w] == opp)
                        if en_v > troops[v]:
                            en2 += en_v - troops[v]
                need_def[i] = max(en1, en2 // 2)
            elif en1 > 0:
                rem = self._supplied(my_mask & ~(1 << i), self.my_base)
                lost = (my_fed & ~(1 << i)) & ~rem
                if lost:
                    need_def[i] = en1
                else:
                    need_def[i] = min(en1, max(troops[i], (en1 * 2) // 3))

        # Reserve defensive garrisons & reinforce under-defended critical nodes
        for i in sorted(range(n), key=lambda x: (0 if x == self.my_base else 1, -need_def[x])):
            if need_def[i] <= 0:
                continue
            keep = min(avail[i], need_def[i])
            avail[i] -= keep
            shortfall = need_def[i] - keep
            if shortfall > 0:
                helpers = [u for u in adj[i] if owner[u] == me and avail[u] > 0]
                helpers.sort(key=lambda u: (need_def[u], -avail[u]))
                for u in helpers:
                    s = min(avail[u], shortfall)
                    if s > 0:
                        orders.append([u, i, s])
                        avail[u] -= s
                        shortfall -= s
                    if shortfall <= 0:
                        break

        # 3. Opportunistic attacks with leftover surplus (safe neutrals + weak enemy border)
        turns_left = self.turns - turn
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
            if owner[t] == -1:
                en_nb = sum(troops[w] for w in adj[t] if owner[w] == opp)
                # Anti-bait: don't crack tough neutral if enemy can immediately steal it next turn
                if en_nb > 0 and (tot - troops[t] + val[t] < en_nb) and turns_left > 5:
                    continue
                # Also skip negative-ROI neutrals late game
                if troops[t] > val[t] * turns_left * 1.2 and turns_left < 15:
                    continue
                score = (val[t] * 3.0 + (2.0 if self.dist_my[t] <= self.dist_en[t] else 0.0)) / (need + 1.0)
                cands.append((score, t, need, need + min(en_nb, 4)))
            else:
                # Enemy node: punish low-troop or exposed enemy nodes
                score = (val[t] * 4.5 + 4.0) / (need + 1.5)
                if turns_left <= 3:
                    score *= 2.0
                cands.append((score, t, need, need + 2))

        cands.sort(reverse=True)
        for score, t, need, pref in cands:
            srcs = [u for u in adj[t] if owner[u] == me and avail[u] > 0]
            tot = sum(avail[u] for u in srcs)
            if tot < need:
                continue
            want = min(tot, pref if tot >= pref else need)
            # On Turn 99, push everything into captures
            if turns_left == 1:
                want = tot
            rem = want
            for u in sorted(srcs, key=lambda x: -avail[x]):
                if rem <= 0:
                    break
                s = min(avail[u], rem)
                if s > 0:
                    orders.append([u, t, s])
                    avail[u] -= s
                    rem -= s

        # 4. Route backline troops to the most threatened/contested frontline
        targets_front = [i for i in range(n) if owner[i] == me and any(owner[v] == opp for v in adj[i])]
        if not targets_front:
            targets_front = [i for i in range(n) if owner[i] != me]
        dist_f = [99] * n
        q = deque()
        for g in targets_front:
            dist_f[g] = 0
            q.append(g)
        while q:
            u = q.popleft()
            for v in adj[u]:
                if dist_f[v] > dist_f[u] + 1:
                    dist_f[v] = dist_f[u] + 1
                    q.append(v)

        for i in range(n):
            if owner[i] != me or avail[i] <= 0:
                continue
            if dist_f[i] == 0:
                # Already on enemy front: hold surplus unless hitting cap
                if avail[i] + need_def[i] > self.cap - val[i]:
                    excess = avail[i] + need_def[i] - (self.cap - val[i])
                    excess = min(excess, avail[i])
                    nb = min(adj[i], key=lambda v: (0 if owner[v] == me and need_def[v] > 0 else 1, troops[v]))
                    if owner[nb] == me:
                        orders.append([i, nb, excess])
                        avail[i] -= excess
                continue
            me_nbs = [v for v in adj[i] if owner[v] == me]
            if me_nbs:
                best = min(me_nbs, key=lambda v: (dist_f[v], -need_def[v], self.dist_en[v]))
                if dist_f[best] < dist_f[i]:
                    orders.append([i, best, avail[i]])
                    avail[i] = 0

        return orders


def main():
    bot = None
    for line in sys.stdin:
        msg = json.loads(line)
        t = msg["type"]
        if t == "init":
            bot = FortressBot(msg)
            print('{"ready":true}', flush=True)
        elif t == "turn":
            orders = bot.plan(msg["turn"], msg["owner"], msg["troops"], msg["points"])
            print(json.dumps({"orders": orders}, separators=(",", ":")), flush=True)
        else:
            break


if __name__ == "__main__":
    main()
