"""Deterministic multi-turn opening beam search planner.

Active only during the pure non-contact opening (when minimum hop distance
between our territory and opponent territory is >= 4, guaranteeing zero
possible simultaneous-move collision on the current turn).
"""
import time
from sim import supplied_mask


def min_territory_dist(info, owner):
    """Minimum shortest-path distance between any node owned by me and any by opp."""
    me = info.me
    opp = info.opp
    dist = info.dist
    my_nodes = [i for i, o in enumerate(owner) if o == me]
    en_nodes = [i for i, o in enumerate(owner) if o == opp]
    best = 99
    for u in my_nodes:
        du = dist[u]
        for v in en_nodes:
            d = du[v]
            if d < best:
                best = d
    return best


def _single_step(info, my_mask, troops, pts, orders):
    """Ultra-fast deterministic single-player step (no enemy interaction)."""
    n = info.n
    val = info.val
    cap = info.cap
    adj_mask = info.adj_mask
    my_base = info.my_base
    tr = list(troops)
    arr = [0] * n
    touched = 0

    for s, d, num in orders:
        if num > 0 and (my_mask & (1 << s)) and num <= tr[s]:
            tr[s] -= num
            arr[d] += num
            touched |= 1 << d

    nm = my_mask
    tmask = touched
    while tmask:
        lsb = tmask & -tmask
        tmask ^= lsb
        i = lsb.bit_length() - 1
        a = arr[i]
        if nm & lsb:
            tr[i] += a
        else:
            g = tr[i]
            if a > g:
                tr[i] = a - g
                nm |= lsb
            elif a == g:
                tr[i] = 0
            else:
                tr[i] = g - a

    fed = supplied_mask(nm, my_base, adj_mask)
    m = nm
    while m:
        lsb = m & -m
        m ^= lsb
        i = lsb.bit_length() - 1
        if fed & lsb:
            vi = val[i]
            pts += vi
            ti = tr[i]
            if ti < cap:
                nt = ti + vi
                tr[i] = nt if nt < cap else cap
        else:
            ti = tr[i]
            ti -= (ti + 4) // 5
            if ti <= 0:
                tr[i] = 0
                nm ^= lsb
            else:
                tr[i] = ti
    return nm, tuple(tr), pts


def _route_interior(info, my_mask, avail, forbidden_mask, orders):
    """Push 100% of remaining interior node troops toward best frontier."""
    n = info.n
    adj = info.adj
    adj_mask = info.adj_mask
    dist_en = info.dist_en
    val = info.val

    # Multi-source BFS from valuable uncaptured neutrals (not forbidden)
    d_goal = [99] * n
    frontier = []
    for i in range(n):
        bit = 1 << i
        if not (my_mask & bit) and not (forbidden_mask & bit):
            if adj_mask[i] & my_mask:
                d_goal[i] = 0
                frontier.append(i)
    if not frontier:
        return
    # Simple BFS over owned nodes
    head = 0
    while head < len(frontier):
        u = frontier[head]
        head += 1
        du = d_goal[u] + 1
        for v in adj[u]:
            if (my_mask & (1 << v)) and d_goal[v] > du:
                d_goal[v] = du
                frontier.append(v)

    m = my_mask
    while m:
        lsb = m & -m
        m ^= lsb
        i = lsb.bit_length() - 1
        if avail[i] <= 0:
            continue
        # Only route if interior (no adjacent non-forbidden neutral)
        if adj_mask[i] & ~my_mask & ~forbidden_mask:
            continue
        best = -1
        best_key = (999, 999, 999)
        for v in adj[i]:
            if my_mask & (1 << v):
                k = (d_goal[v], dist_en[v], -val[v])
                if k < best_key:
                    best_key = k
                    best = v
        if best != -1 and d_goal[best] <= d_goal[i]:
            orders.append((i, best, avail[i]))
            avail[i] = 0


def _gen_branches(info, my_mask, troops, forbidden_mask):
    """Generate 5-8 distinct high-leverage single-player opening order sets."""
    n = info.n
    adj = info.adj
    adj_mask = info.adj_mask
    val = info.val
    dist_en = info.dist_en

    # Find adjacent neutral targets (excluding enemy-zone forbidden nodes)
    targets = []
    for t in range(n):
        bit = 1 << t
        if (my_mask & bit) or (forbidden_mask & bit):
            continue
        smask = adj_mask[t] & my_mask
        if not smask:
            continue
        tot = 0
        x = smask
        while x:
            lb = x & -x
            x ^= lb
            tot += troops[lb.bit_length() - 1]
        need = troops[t] + 1
        # Future neighbor potential
        fut = 0.0
        for w in adj[t]:
            wb = 1 << w
            if not (my_mask & wb) and not (forbidden_mask & wb):
                fut += val[w] / (troops[w] + 3.0)
        targets.append((t, need, tot, fut))

    branches = []
    seen_keys = set()

    def add_branch(orders):
        key = tuple(sorted(orders))
        if key not in seen_keys:
            seen_keys.add(key)
            branches.append(orders)

    affordable = [x for x in targets if x[2] >= x[1]]

    # 1. Multi-capture greedy under 3 distinct priority weightings (with & without oversend)
    weightings = [
        # Pure ROI (val / cost)
        lambda t, need, fut: (val[t] * 3.0 + fut * 1.4) / (need + 0.8),
        # Gateway + Center push
        lambda t, need, fut: (val[t] * 2.5 + fut * 3.2 + max(0, 8 - dist_en[t]) * 0.45 + (1.2 if info.on_corridor[t] else 0.0)) / (need + 1.0),
        # High value priority
        lambda t, need, fut: (val[t] * 4.5 + fut * 1.5 - need * 0.25),
    ]

    for mode_idx, wfn in enumerate(weightings):
        for push_extra in (False, True):
            avail = [troops[i] if (my_mask & (1 << i)) else 0 for i in range(n)]
            orders = []
            ranked = sorted(affordable, key=lambda x: -wfn(x[0], x[1], x[3]))
            captured = []
            for t, need, _, fut in ranked:
                srcs = [u for u in adj[t] if (my_mask & (1 << u)) and avail[u] > 0]
                tot = sum(avail[u] for u in srcs)
                if tot < need:
                    continue
                srcs.sort(key=lambda u: -avail[u])
                rem = need
                for u in srcs:
                    if rem <= 0:
                        break
                    s = avail[u] if avail[u] < rem else rem
                    orders.append((u, t, s))
                    avail[u] -= s
                    rem -= s
                captured.append((t, fut))
            # If push_extra: pour remaining troops from sources into best captured gateway!
            if push_extra and captured:
                captured.sort(key=lambda x: -(x[1] * 3.0 + max(0, 8 - dist_en[x[0]]) * 0.5 + val[x[0]] * 0.4))
                for t, _ in captured:
                    for u in adj[t]:
                        if (my_mask & (1 << u)) and avail[u] > 0:
                            orders.append((u, t, avail[u]))
                            avail[u] = 0
            _route_interior(info, my_mask, avail, forbidden_mask, orders)
            add_branch(orders)

    # 2. Single-target All-In Spearhead for top 3 individual targets (unlocks Turn-1 v=3 jumps!)
    if affordable:
        spears = sorted(
            affordable,
            key=lambda x: -(x[3] * 4.0 + val[x[0]] * 2.0 + (1.5 if info.on_corridor[x[0]] else 0.0) - x[1] * 0.15),
        )[:3]
        for t, need, _, _ in spears:
            avail = [troops[i] if (my_mask & (1 << i)) else 0 for i in range(n)]
            orders = []
            for u in adj[t]:
                if (my_mask & (1 << u)) and avail[u] > 0:
                    orders.append((u, t, avail[u]))
                    avail[u] = 0
            # Secondary cheap captures with untouched nodes
            for t2, need2, _, _ in sorted(affordable, key=lambda x: -val[x[0]] / (x[1] + 0.5)):
                if t2 == t:
                    continue
                srcs = [u for u in adj[t2] if (my_mask & (1 << u)) and avail[u] > 0]
                if sum(avail[u] for u in srcs) >= need2:
                    rem = need2
                    for u in srcs:
                        s = avail[u] if avail[u] < rem else rem
                        if s > 0:
                            orders.append((u, t2, s))
                            avail[u] -= s
                            rem -= s
            _route_interior(info, my_mask, avail, forbidden_mask, orders)
            add_branch(orders)

    # 3. Staging / Hold branch (funnel backline to best launchpad for a tough v=2/3 neutral!)
    unaff_good = [x for x in targets if x[2] < x[1] and (val[x[0]] >= 2 or x[3] >= 0.4)]
    if unaff_good or not affordable:
        avail = [troops[i] if (my_mask & (1 << i)) else 0 for i in range(n)]
        orders = []
        _route_interior(info, my_mask, avail, forbidden_mask, orders)
        # Also shift troops from weak border toward launchpad of best unaffordable v=3 neutral
        if unaff_good:
            goal_t = max(unaff_good, key=lambda x: val[x[0]] * 2.5 + x[3] * 2.0 - x[1] * 0.2)[0]
            launch = [u for u in adj[goal_t] if my_mask & (1 << u)]
            if launch:
                best_l = max(launch, key=lambda u: avail[u])
                for u in adj[best_l]:
                    if (my_mask & (1 << u)) and avail[u] > 0 and u != best_l:
                        # Only shift if u isn't launching at goal_t itself
                        if not (adj_mask[u] & (1 << goal_t)):
                            orders.append((u, best_l, avail[u]))
                            avail[u] = 0
        add_branch(orders)

    return branches


def _score_opening_state(info, my_mask, troops, pts, turn_end):
    val = info.val
    dist_en = info.dist_en
    dist_my = info.dist_my
    adj = info.adj
    cap = info.cap
    inc = 0
    tot_tr = 0
    pos = 0.0
    corridor = 0.0
    cap_pen = 0.0
    m = my_mask
    while m:
        lsb = m & -m
        m ^= lsb
        i = lsb.bit_length() - 1
        vi = val[i]
        ti = troops[i]
        inc += vi
        tot_tr += ti
        # Reward troops pushed toward the center / enemy side
        pos += ti * (0.10 * max(0, 10 - dist_en[i]))
        if info.on_corridor[i]:
            corridor += 1.0 + 0.5 * vi
        if dist_my[i] >= dist_en[i] - 1:
            # Contested midline nodes are extra valuable to claim first!
            corridor += 1.2 * vi
        if ti > cap - vi:
            cap_pen -= (ti - (cap - vi)) * 0.5

    # Also check how ready we are to capture adjacent v=2/3 neutrals right after horizon
    ready_bonus = 0.0
    for t in range(info.n):
        if my_mask & (1 << t):
            continue
        if info.adj_mask[t] & my_mask:
            tot_adj = sum(troops[u] for u in adj[t] if my_mask & (1 << u))
            if tot_adj >= troops[t] + 1:
                ready_bonus += val[t] * 1.1

    return pts * 1.0 + inc * 14.5 + tot_tr * 1.45 + pos + corridor + ready_bonus + cap_pen


def plan_opening(info, turn, owner, troops, points, budget_sec):
    """Run deterministic beam search for pure non-contact opening turns."""
    deadline = time.perf_counter() + budget_sec
    me = info.me
    opp = info.opp
    n = info.n
    adj_mask = info.adj_mask

    my_mask = 0
    en_mask = 0
    for i, o in enumerate(owner):
        if o == me:
            my_mask |= 1 << i
        elif o == opp:
            en_mask |= 1 << i

    # Forbid stepping onto enemy nodes or nodes adjacent to enemy during deterministic search
    forbidden = en_mask
    em = en_mask
    while em:
        lsb = em & -em
        em ^= lsb
        forbidden |= adj_mask[lsb.bit_length() - 1]

    depth = 5 if turn == 0 else 4
    beam_w = 16 if turn == 0 else 12

    # Beam entry: (score, my_mask, troops_tuple, pts, first_orders)
    beam = [(0.0, my_mask, tuple(troops), points[me], None)]
    best_first = []

    for d in range(depth):
        if time.perf_counter() > deadline:
            break
        nxt = {}
        for _, bm, btr, bpts, first_ord in beam:
            if time.perf_counter() > deadline:
                break
            branches = _gen_branches(info, bm, btr, forbidden)
            for ords in branches:
                nm, ntr, npts = _single_step(info, bm, btr, bpts, ords)
                f_ord = ords if first_ord is None else first_ord
                key = (nm, ntr)
                prev = nxt.get(key)
                if prev is None or npts > prev[0]:
                    nxt[key] = (npts, f_ord)
        if not nxt:
            break
        scored = []
        for (nm, ntr), (npts, f_ord) in nxt.items():
            sc = _score_opening_state(info, nm, ntr, npts, turn + d + 1)
            scored.append((sc, nm, ntr, npts, f_ord))
        scored.sort(key=lambda x: -x[0])
        beam = scored[:beam_w]
        if beam and beam[0][4] is not None:
            best_first = beam[0][4]

    # Merge any duplicate (src, dst) orders cleanly into [[s, d, num]]
    merged = {}
    for s, d, num in best_first:
        if num > 0:
            merged[(s, d)] = merged.get((s, d), 0) + num
    return [[s, d, num] for (s, d), num in merged.items()]
