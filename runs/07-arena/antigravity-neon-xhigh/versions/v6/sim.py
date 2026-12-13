"""Fast exact game engine & bitmask topology analyzer for Duanliang (v6).

Matches engine.py rules bit-for-bit using 30-bit integer bitmasks and flat lists.
v6 optimization: `sim_step_masks` returns post-step (m0, m1, fed0, fed1) bitmasks
so `evaluate()` skips redundant `supplied_mask` BFS passes (~30% speedup).
"""
from collections import deque


class MapInfo:
    """Precomputed static map topology (computed once during init)."""

    __slots__ = (
        "n", "me", "opp", "cap", "turns", "val", "adj", "adj_mask",
        "bases", "my_base", "en_base", "dist", "dist_my", "dist_en",
        "base_dist", "on_corridor", "global_cut", "total_val", "deg",
        "node_val_w",
    )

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
        self.total_val = sum(self.val)
        self.adj = [[] for _ in range(n)]
        self.adj_mask = [0] * n
        for a, b in msg["edges"]:
            self.adj[a].append(b)
            self.adj[b].append(a)
            self.adj_mask[a] |= 1 << b
            self.adj_mask[b] |= 1 << a
        self.deg = [len(self.adj[i]) for i in range(n)]
        self.bases = list(msg["bases"])
        self.my_base = self.bases[self.me]
        self.en_base = self.bases[self.opp]

        self.dist = [self._bfs(i) for i in range(n)]
        self.dist_my = self.dist[self.my_base]
        self.dist_en = self.dist[self.en_base]
        self.base_dist = self.dist_en[self.my_base]
        self.on_corridor = [
            (self.dist_my[i] + self.dist_en[i] <= self.base_dist + 1)
            for i in range(n)
        ]

        full = (1 << n) - 1
        self.global_cut = [0] * n
        for k in range(n):
            if k == self.my_base or k == self.en_base:
                continue
            rem = supplied_mask(full & ~(1 << k), self.en_base, self.adj_mask)
            lost = (full & ~(1 << k)) & ~rem
            if lost:
                self.global_cut[k] = lost.bit_count()

        self.node_val_w = [
            self.val[i] + 0.18 * sum(self.val[v] for v in self.adj[i])
            for i in range(n)
        ]

    def _bfs(self, start):
        n = self.n
        adj = self.adj
        d = [99] * n
        d[start] = 0
        q = deque([start])
        while q:
            u = q.popleft()
            du = d[u] + 1
            for v in adj[u]:
                if d[v] == 99:
                    d[v] = du
                    q.append(v)
        return d


def supplied_mask(owner_mask, base, adj_mask):
    """Bitmask of nodes in owner_mask connected to base."""
    b = 1 << base
    if not (owner_mask & b):
        return 0
    reached = b
    frontier = b
    while frontier:
        nxt = 0
        f = frontier
        while f:
            lsb = f & -f
            f ^= lsb
            nxt |= adj_mask[lsb.bit_length() - 1]
        frontier = (nxt & owner_mask) & ~reached
        reached |= frontier
    return reached


def cut_impacts_single(owner_mask, fed_mask, base, troops, val, adj_mask, target_mask=None):
    """Compute exact single-node cut impacts for non-base nodes in `fed_mask`.

    When `target_mask` is given, only evaluates nodes in `fed_mask & target_mask`.
    Skips leaves in `fed_mask` (degree <= 1 inside `fed_mask`).
    """
    impacts = {}
    b_bit = 1 << base
    m = fed_mask & ~b_bit
    if target_mask is not None:
        m &= target_mask
    while m:
        lsb = m & -m
        m ^= lsb
        k = lsb.bit_length() - 1
        nb_fed = adj_mask[k] & fed_mask
        if not (nb_fed & (nb_fed - 1)):
            continue
        rem = supplied_mask(owner_mask & ~lsb, base, adj_mask)
        lost = (fed_mask & ~lsb) & ~rem
        if lost:
            cv = 0
            ct = 0
            cn = 0
            kn = 0
            x = lost
            while x:
                lb = x & -x
                x ^= lb
                idx = lb.bit_length() - 1
                cv += val[idx]
                t = troops[idx]
                ct += t
                cn += 1
                if t <= 1:
                    kn += 1
            impacts[k] = (cv, ct, cn, kn)
    return impacts


def cut_impacts_pairs(owner_mask, fed_mask, base, frontier_nodes, troops, val, adj_mask, single_impacts):
    """Check 2-node cut sets among frontier_nodes that cut MORE than sum of single cuts."""
    res = []
    nf = len(frontier_nodes)
    if nf < 2:
        return res
    nodes = frontier_nodes[:8]
    nf = len(nodes)
    for i in range(nf):
        k1 = nodes[i]
        if k1 == base:
            continue
        b1 = 1 << k1
        s1 = single_impacts.get(k1, (0, 0, 0, 0))
        for j in range(i + 1, nf):
            k2 = nodes[j]
            if k2 == base:
                continue
            b2 = 1 << k2
            rem = supplied_mask(owner_mask & ~(b1 | b2), base, adj_mask)
            lost = (fed_mask & ~(b1 | b2)) & ~rem
            if not lost:
                continue
            cv = 0
            ct = 0
            x = lost
            while x:
                lb = x & -x
                x ^= lb
                idx = lb.bit_length() - 1
                cv += val[idx]
                ct += troops[idx]
            s2 = single_impacts.get(k2, (0, 0, 0, 0))
            extra_v = cv - s1[0] - s2[0]
            extra_t = ct - s1[1] - s2[1]
            if extra_v >= 2 or extra_t >= 8:
                res.append((extra_v * 6.0 + extra_t * 0.9, k1, k2, cv, ct))
    res.sort(reverse=True)
    return res


def expand_adj_mask(node_mask, adj_mask):
    """Bitmask of all neighbors of nodes in node_mask."""
    out = 0
    m = node_mask
    while m:
        lsb = m & -m
        m ^= lsb
        out |= adj_mask[lsb.bit_length() - 1]
    return out


def sim_step_masks(info, owner, troops, points, turn, orders0, orders1):
    """Exact replica of engine.Game.step(), returning post-step supply bitmasks too.

    Returns (ow, tr, pts, nturn, winner, m0, m1, fed0, fed1).
    """
    n = info.n
    ow = list(owner)
    tr = list(troops)
    pts0, pts1 = points[0], points[1]
    val = info.val
    cap = info.cap
    adj_mask = info.adj_mask
    b0, b1 = info.bases[0], info.bases[1]

    # 1. Departure
    flow0 = {}
    for o in orders0:
        s, d, num = o[0], o[1], o[2]
        if 0 <= s < n and ow[s] == 0 and (adj_mask[s] & (1 << d)) and 1 <= num <= tr[s]:
            tr[s] -= num
            key = (s << 5) | d
            flow0[key] = flow0.get(key, 0) + num

    flow1 = {}
    for o in orders1:
        s, d, num = o[0], o[1], o[2]
        if 0 <= s < n and ow[s] == 1 and (adj_mask[s] & (1 << d)) and 1 <= num <= tr[s]:
            tr[s] -= num
            key = (s << 5) | d
            flow1[key] = flow1.get(key, 0) + num

    # 2. Road encounter
    if flow0 and flow1:
        for key, a in list(flow0.items()):
            rev = ((key & 31) << 5) | (key >> 5)
            b = flow1.get(rev)
            if b:
                if a > b:
                    flow0[key] = a - b
                    flow1[rev] = 0
                elif b > a:
                    flow0[key] = 0
                    flow1[rev] = b - a
                else:
                    flow0[key] = 0
                    flow1[rev] = 0

    # 3. Arrival combat
    arr0 = [0] * n
    arr1 = [0] * n
    touched = 0
    for key, num in flow0.items():
        if num:
            d = key & 31
            arr0[d] += num
            touched |= 1 << d
    for key, num in flow1.items():
        if num:
            d = key & 31
            arr1[d] += num
            touched |= 1 << d

    tmask = touched
    while tmask:
        lsb = tmask & -tmask
        tmask ^= lsb
        i = lsb.bit_length() - 1
        f0 = arr0[i]
        f1 = arr1[i]
        fn = 0
        oi = ow[i]
        if oi == 0:
            f0 += tr[i]
        elif oi == 1:
            f1 += tr[i]
        else:
            fn += tr[i]

        if f0 >= f1:
            if f0 >= fn:
                most = f0
                top = 0
                second = f1 if f1 >= fn else fn
            else:
                most = fn
                top = -1
                second = f0
        else:
            if f1 >= fn:
                most = f1
                top = 1
                second = f0 if f0 >= fn else fn
            else:
                most = fn
                top = -1
                second = f1

        if most == second:
            tr[i] = 0
        else:
            tr[i] = most - second
            ow[i] = top

    # 4. Base capture victory check
    lost0 = (ow[b0] == 1)
    lost1 = (ow[b1] == 0)
    nturn = turn + 1
    if lost0 or lost1:
        if lost0 and lost1:
            w = 0 if pts0 > pts1 else (1 if pts1 > pts0 else "draw")
        else:
            w = 1 if lost0 else 0
        return ow, tr, [pts0, pts1], nturn, w, 0, 0, 0, 0

    # 5. Supply, points, regen & starvation
    m0 = 0
    m1 = 0
    for i, oi in enumerate(ow):
        if oi == 0:
            m0 |= 1 << i
        elif oi == 1:
            m1 |= 1 << i
    fed0 = supplied_mask(m0, b0, adj_mask)
    fed1 = supplied_mask(m1, b1, adj_mask)

    for i in range(n):
        oi = ow[i]
        if oi < 0:
            continue
        bit = 1 << i
        if oi == 0:
            if fed0 & bit:
                vi = val[i]
                pts0 += vi
                ti = tr[i]
                if ti < cap:
                    nt = ti + vi
                    tr[i] = nt if nt < cap else cap
            else:
                ti = tr[i]
                ti -= (ti + 4) // 5
                if ti <= 0:
                    tr[i] = 0
                    ow[i] = -1
                    m0 ^= bit
                else:
                    tr[i] = ti
        else:
            if fed1 & bit:
                vi = val[i]
                pts1 += vi
                ti = tr[i]
                if ti < cap:
                    nt = ti + vi
                    tr[i] = nt if nt < cap else cap
            else:
                ti = tr[i]
                ti -= (ti + 4) // 5
                if ti <= 0:
                    tr[i] = 0
                    ow[i] = -1
                    m1 ^= bit
                else:
                    tr[i] = ti

    if nturn >= info.turns:
        w = 0 if pts0 > pts1 else (1 if pts1 > pts0 else "draw")
        return ow, tr, [pts0, pts1], nturn, w, m0, m1, fed0, fed1

    return ow, tr, [pts0, pts1], nturn, None, m0, m1, fed0, fed1


def sim_step(info, owner, troops, points, turn, orders0, orders1):
    """Exact replica of engine.Game.step(), returning 5-tuple."""
    ow, tr, pts, nt, w, _, _, _, _ = sim_step_masks(info, owner, troops, points, turn, orders0, orders1)
    return ow, tr, pts, nt, w
