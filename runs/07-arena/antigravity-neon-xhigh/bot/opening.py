"""Deterministic multi-turn opening beam search planner (v2).

Active only during the pure non-contact opening (min_territory_dist >= 4).
Key upgrade over v1:
- Also explores pushing idle border troops forward toward active spearheads
  (eliminates idle base troops when base cannot capture a neighbor this turn).
- Tracks corridor velocity and midline arrival speed to match fast rushers.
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


def _route_leftovers(info, my_mask, avail, forbidden_mask, orders, forward_all=False, target_anchor=-1):
    """Push remaining troops forward.

    When forward_all=False: only interior nodes (no adjacent neutral) push forward.
    When forward_all=True: ANY node with leftover troops pushes toward target_anchor
    or toward the most forward owned node (e.g. base feeding spearhead on Turn 1!).
    """
    n = info.n
    adj = info.adj
    adj_mask = info.adj_mask
    dist_en = info.dist_en
    val = info.val

    d_goal = [99] * n
    frontier = []
    if target_anchor != -1:
        d_goal[target_anchor] = 0
        frontier.append(target_anchor)
    else:
        for i in range(n):
            bit = 1 << i
            if not (my_mask & bit) and not (forbidden_mask & bit):
                if adj_mask[i] & my_mask:
                    d_goal[i] = 0
                    frontier.append(i)
    if not frontier:
        return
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
        if avail[i] <= 0 or i == target_anchor:
            continue
        if not forward_all and (adj_mask[i] & ~my_mask & ~forbidden_mask):
            continue
        best = -1
        best_key = (999, 999, 999)
        for v in adj[i]:
            if my_mask & (1 << v):
                if forward_all:
                    k = (d_goal[v], dist_en[v], -val[v])
                else:
                    k = (d_goal[v], dist_en[v], -val[v])
                if k < best_key:
                    best_key = k
                    best = v
        if best != -1:
            if target_anchor != -1:
                if d_goal[best] < d_goal[i]:
                    orders.append((i, best, avail[i]))
                    avail[i] = 0
            elif forward_all:
                if dist_en[best] < dist_en[i] or d_goal[best] < d_goal[i]:
                    orders.append((i, best, avail[i]))
                    avail[i] = 0
            else:
                if d_goal[best] <= d_goal[i]:
                    orders.append((i, best, avail[i]))
                    avail[i] = 0


def _gen_branches(info, my_mask, troops, forbidden_mask):
    """Generate 8-12 distinct high-leverage single-player opening order sets."""
    n = info.n
    adj = info.adj
    adj_mask = info.adj_mask
    val = info.val
    dist_en = info.dist_en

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

    # 0. When owning only base (Turn 0), enumerate ALL affordable subsets of base neighbors!
    if my_mask == (1 << info.my_base):
        b = info.my_base
        bt = troops[b]
        nbs = [(t, need, fut) for t, need, _, fut in affordable]
        m_nbs = len(nbs)
        for sub in range(1, 1 << m_nbs):
            cost = 0
            chosen = []
            for idx in range(m_nbs):
                if sub & (1 << idx):
                    cost += nbs[idx][1]
                    chosen.append(nbs[idx])
            if cost > bt:
                continue
            rem = bt - cost
            if rem == 0:
                add_branch([(b, t, need) for t, need, _ in chosen])
            else:
                # Try placing leftover troops into each chosen target (pushes forward immediately!)
                for extra_t, _, _ in chosen:
                    add_branch([(b, t, need + (rem if t == extra_t else 0)) for t, need, _ in chosen])
                # Also try keeping leftover at base
                add_branch([(b, t, need) for t, need, _ in chosen])

    # Find forward-most owned node (spearhead anchor) for forwarding idle backline troops
    owned_list = []
    mm = my_mask
    while mm:
        lb = mm & -mm
        mm ^= lb
        owned_list.append(lb.bit_length() - 1)
    fwd_anchor = min(owned_list, key=lambda u: (dist_en[u], -troops[u])) if owned_list else -1

    # 1. Multi-capture greedy under 3 distinct priority weightings
    weightings = [
        lambda t, need, fut: (val[t] * 3.0 + fut * 1.4) / (need + 0.8),
        lambda t, need, fut: (val[t] * 2.4 + fut * 3.4 + max(0, 8 - dist_en[t]) * 0.55 + (1.4 if info.on_corridor[t] else 0.0)) / (need + 1.0),
        lambda t, need, fut: (val[t] * 4.5 + fut * 1.8 - need * 0.25),
    ]

    for wfn in weightings:
        for push_mode in (0, 1, 2):
            # 0 = hold borders, 1 = pour into captured gateway + hold other borders,
            # 2 = pour into captured gateway + forward ALL idle nodes toward spearhead!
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
            if push_mode >= 1 and captured:
                captured.sort(key=lambda x: -(x[1] * 3.0 + max(0, 8 - dist_en[x[0]]) * 0.6 + val[x[0]] * 0.4))
                for t, _ in captured:
                    for u in adj[t]:
                        if (my_mask & (1 << u)) and avail[u] > 0:
                            orders.append((u, t, avail[u]))
                            avail[u] = 0
            anchor = -1
            if push_mode == 2:
                # Forward idle nodes toward the source of the best captured target (or fwd_anchor)
                if captured:
                    best_cap = captured[0][0]
                    cap_srcs = [u for u in adj[best_cap] if my_mask & (1 << u)]
                    anchor = min(cap_srcs, key=lambda u: dist_en[u]) if cap_srcs else fwd_anchor
                else:
                    anchor = fwd_anchor
            _route_leftovers(info, my_mask, avail, forbidden_mask, orders, forward_all=(push_mode == 2), target_anchor=anchor)
            add_branch(orders)

    # 2. Single-target All-In Spearhead for top 3 individual targets (WITH idle forwarding!)
    if affordable:
        spears = sorted(
            affordable,
            key=lambda x: -(x[3] * 3.8 + val[x[0]] * 2.0 + max(0, 8 - dist_en[x[0]]) * 0.7 + (1.8 if info.on_corridor[x[0]] else 0.0) - x[1] * 0.15),
        )[:3]
        for t, need, _, _ in spears:
            avail = [troops[i] if (my_mask & (1 << i)) else 0 for i in range(n)]
            orders = []
            t_srcs = [u for u in adj[t] if (my_mask & (1 << u)) and avail[u] > 0]
            for u in t_srcs:
                orders.append((u, t, avail[u]))
                avail[u] = 0
            anchor = min(t_srcs, key=lambda u: dist_en[u]) if t_srcs else fwd_anchor
            # Forward all remaining idle troops (e.g. base's 3 troops!) directly behind the spearhead!
            _route_leftovers(info, my_mask, avail, forbidden_mask, orders, forward_all=True, target_anchor=anchor)
            add_branch(orders)

    # 3. Pure Staging / Funnel branch (for cracking tough v=2/3 neutrals next turn!)
    unaff_good = [x for x in targets if x[2] < x[1] and (val[x[0]] >= 2 or x[3] >= 0.4 or info.on_corridor[x[0]])]
    if unaff_good or not affordable:
        avail = [troops[i] if (my_mask & (1 << i)) else 0 for i in range(n)]
        orders = []
        if unaff_good:
            goal_t = max(unaff_good, key=lambda x: val[x[0]] * 2.5 + x[3] * 2.2 + (2.0 if info.on_corridor[x[0]] else 0.0) - x[1] * 0.18)[0]
            launch = [u for u in adj[goal_t] if my_mask & (1 << u)]
            anchor = max(launch, key=lambda u: avail[u]) if launch else fwd_anchor
        else:
            anchor = fwd_anchor
        _route_leftovers(info, my_mask, avail, forbidden_mask, orders, forward_all=True, target_anchor=anchor)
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
    min_d_en = 99

    m = my_mask
    while m:
        lsb = m & -m
        m ^= lsb
        i = lsb.bit_length() - 1
        vi = val[i]
        ti = troops[i]
        de = dist_en[i]
        if de < min_d_en:
            min_d_en = de
        inc += vi
        tot_tr += ti
        pos += ti * (0.14 * max(0, 10 - de))
        if info.on_corridor[i]:
            corridor += 1.4 + 0.55 * vi
        if dist_my[i] >= de - 1:
            corridor += 1.8 * vi + 1.2
        if ti > cap - vi:
            cap_pen -= (ti - (cap - vi)) * 0.5

    # Reward reaching closer to the center / enemy base quickly (anti-rusher tempo!)
    advance_bonus = max(0, info.base_dist - min_d_en) * 4.5

    # Check immediate next-turn capture readiness
    ready_bonus = 0.0
    for t in range(info.n):
        if my_mask & (1 << t):
            continue
        if info.adj_mask[t] & my_mask:
            tot_adj = sum(troops[u] for u in adj[t] if my_mask & (1 << u))
            if tot_adj >= troops[t] + 1:
                ready_bonus += val[t] * 1.2 + (0.8 if info.on_corridor[t] else 0.0)

    return pts * 1.0 + inc * 14.5 + tot_tr * 1.50 + pos + corridor + advance_bonus + ready_bonus + cap_pen


def plan_opening(info, turn, owner, troops, points, budget_sec):
    """Run deterministic beam search for pure non-contact opening turns."""
    deadline = time.perf_counter() + budget_sec
    me = info.me
    opp = info.opp
    adj_mask = info.adj_mask

    my_mask = 0
    en_mask = 0
    for i, o in enumerate(owner):
        if o == me:
            my_mask |= 1 << i
        elif o == opp:
            en_mask |= 1 << i

    forbidden = en_mask
    em = en_mask
    while em:
        lsb = em & -em
        em ^= lsb
        forbidden |= adj_mask[lsb.bit_length() - 1]

    depth = 6 if turn == 0 else 4
    beam_w = 22 if turn == 0 else 15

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

    merged = {}
    for s, d, num in best_first:
        if num > 0:
            merged[(s, d)] = merged.get((s, d), 0) + num
    return [[s, d, num] for (s, d), num in merged.items()]
