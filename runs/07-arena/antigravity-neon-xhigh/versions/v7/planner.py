"""Tactical plan generator, simultaneous-move matrix solver, opponent-adaptive 2-ply rollout,
priority-tiered monotone Dijkstra logistics, and multi-node Tactical Local Search (v6).

Combines every experimentally verified upgrade:
1. Priority-tiered monotone Dijkstra (`cost = tier + hops`) for backline troop routing:
   strictly decreasing everywhere (never freezes backline), routes cross-lane support to
   crisis / base / cut-point / enemy-base lanes over dead stalemate flanks (+6.8% vs v3).
2. Zero-overhead `sim_step_masks` -> `evaluate(..., masks=...)` skips redundant supply BFS.
3. Phase A Joint Multi-Node Converging Strike & Joint Defense (+8.4% in ablation) +
   Phase B 2-Pass Coordinate Ascent with 2-stage fast scan & apples-to-apples 2-ply check.
4. Opponent-adaptive 2-ply rollout (includes top online-inferred opponent archetype).
5. Comeback `do_or_die` escalation + proven minimax weight calibration.
"""
from collections import deque
import math
import time

from eval import evaluate
from sim import cut_impacts_pairs, cut_impacts_single, expand_adj_mask, sim_step, sim_step_masks, supplied_mask


class Profile:
    __slots__ = (
        "name", "def_base", "def_cut", "def_front", "cut_prio",
        "rush_prio", "expand_prio", "anti_bait", "overcommit",
        "intercept", "stage_mode", "eco_mode", "war_only", "tier_dijk", "all_in_end", "focus_nodes",
    )

    def __init__(
        self,
        name,
        def_base=1.0,
        def_cut=0.95,
        def_front=0.25,
        cut_prio=1.6,
        rush_prio=1.0,
        expand_prio=1.0,
        anti_bait=True,
        overcommit=2,
        intercept=False,
        stage_mode=False,
        eco_mode=False,
        war_only=False,
        tier_dijk=False,
        all_in_end=False,
        focus_nodes=None,
    ):
        self.name = name
        self.def_base = def_base
        self.def_cut = def_cut
        self.def_front = def_front
        self.cut_prio = cut_prio
        self.rush_prio = rush_prio
        self.expand_prio = expand_prio
        self.anti_bait = anti_bait
        self.overcommit = overcommit
        self.intercept = intercept
        self.stage_mode = stage_mode
        self.eco_mode = eco_mode
        self.war_only = war_only
        self.tier_dijk = tier_dijk
        self.all_in_end = all_in_end
        self.focus_nodes = focus_nodes


OPP_PROFILES = [
    Profile("opp_balanced", def_base=1.0, def_cut=0.9, def_front=0.25, cut_prio=1.5, rush_prio=1.0, anti_bait=True, overcommit=2),
    Profile("opp_rusher", def_base=1.0, def_cut=0.2, def_front=0.0, cut_prio=0.8, rush_prio=3.5, expand_prio=0.4, anti_bait=False, overcommit=99, war_only=True),
    Profile("opp_cutter", def_base=1.0, def_cut=0.9, def_front=0.1, cut_prio=4.0, rush_prio=1.0, anti_bait=True, overcommit=6),
    Profile("opp_aggro", def_base=1.0, def_cut=0.4, def_front=0.0, cut_prio=1.5, rush_prio=1.6, anti_bait=False, overcommit=4, intercept=True),
    Profile("opp_reinforce", def_base=1.1, def_cut=1.0, def_front=0.9, cut_prio=1.2, rush_prio=1.4, expand_prio=0.4, anti_bait=True, overcommit=1, stage_mode=True, war_only=True),
    Profile("opp_expander", def_base=1.0, def_cut=0.0, def_front=0.0, cut_prio=0.3, rush_prio=0.6, expand_prio=2.2, anti_bait=False, overcommit=0),
]

FAST_BALANCED = Profile("fast_bal", def_base=1.0, def_cut=0.95, def_front=0.25, cut_prio=1.8, rush_prio=1.1, anti_bait=True, overcommit=2)
FAST_HOLD = Profile("fast_hold", def_base=1.1, def_cut=1.0, def_front=0.8, cut_prio=1.8, rush_prio=1.2, anti_bait=True, overcommit=2, stage_mode=True, war_only=True)
FAST_AGGRO = Profile("fast_agg", def_base=1.0, def_cut=0.5, def_front=0.0, cut_prio=2.2, rush_prio=2.2, anti_bait=False, overcommit=6, intercept=True)


def _sanitize_and_merge(info, player, owner, troops, orders):
    """Merge duplicate (src, dst) edges and enforce 100% legality invariant."""
    if not orders:
        return []
    n = info.n
    adj_mask = info.adj_mask
    merged = {}
    for o in orders:
        s, d, num = o[0], o[1], o[2]
        if num > 0 and 0 <= s < n and owner[s] == player and (adj_mask[s] & (1 << d)):
            key = (s, d)
            merged[key] = merged.get(key, 0) + int(num)
    if not merged:
        return []
    left = list(troops)
    clean = []
    for (s, d), num in merged.items():
        if left[s] <= 0:
            continue
        send = num if num <= left[s] else left[s]
        if send >= 1:
            left[s] -= send
            clean.append([s, d, send])
    return clean


def _canon_key(orders):
    return tuple(sorted((o[0], o[1], o[2]) for o in orders))


def precompute_state(info, owner, troops, masks=None):
    """Compute bitmasks and border-filtered cut tables once for both players."""
    adj_mask = info.adj_mask
    val = info.val
    if masks is not None:
        m0, m1, fed0, fed1 = masks
    else:
        m0 = 0
        m1 = 0
        for i, o in enumerate(owner):
            if o == 0:
                m0 |= 1 << i
            elif o == 1:
                m1 |= 1 << i
        fed0 = supplied_mask(m0, info.bases[0], adj_mask)
        fed1 = supplied_mask(m1, info.bases[1], adj_mask)
    nb0 = expand_adj_mask(m0, adj_mask)
    nb1 = expand_adj_mask(m1, adj_mask)
    near1 = nb1 | expand_adj_mask(nb1 & ~m1, adj_mask)
    near0 = nb0 | expand_adj_mask(nb0 & ~m0, adj_mask)
    cuts0 = cut_impacts_single(m0, fed0, info.bases[0], troops, val, adj_mask, target_mask=fed0 & near1)
    cuts1 = cut_impacts_single(m1, fed1, info.bases[1], troops, val, adj_mask, target_mask=fed1 & near0)
    p0 = (m0, m1, fed0, fed1, cuts0, cuts1)
    p1 = (m1, m0, fed1, fed0, cuts1, cuts0)
    return p0, p1


def build_plan(info, player, owner, troops, points, turn, prof, precomp=None):
    """Build a complete legal order list for `player` according to `prof`."""
    opp = 1 - player
    n = info.n
    adj = info.adj
    adj_mask = info.adj_mask
    val = info.val
    cap = info.cap
    my_base = info.bases[player]
    en_base = info.bases[opp]
    dist_en = info.dist[en_base]
    dist_my = info.dist[my_base]
    rem_turns = max(1, info.turns - turn)

    avail = [troops[i] if owner[i] == player else 0 for i in range(n)]
    orders = []

    if precomp is not None:
        my_mask, en_mask, my_fed, en_fed, my_cuts, en_cuts = precomp
    else:
        p0, p1 = precompute_state(info, owner, troops)
        my_mask, en_mask, my_fed, en_fed, my_cuts, en_cuts = p0 if player == 0 else p1

    my_inc = 0
    en_inc = 0
    m = my_fed
    while m:
        lb = m & -m
        m ^= lb
        my_inc += val[lb.bit_length() - 1]
    m = en_fed
    while m:
        lb = m & -m
        m ^= lb
        en_inc += val[lb.bit_length() - 1]

    proj_diff = (points[player] - points[opp]) + (my_inc - en_inc) * rem_turns
    desp = 1.0
    if rem_turns <= 45 and proj_diff < -12:
        desp = min(3.2, 1.0 + (-proj_diff) / max(18.0, rem_turns * 1.4))

    # 1. Guaranteed instant enemy base kill check
    adj_eb = [u for u in adj[en_base] if owner[u] == player and avail[u] > 0]
    if adj_eb:
        my_eb_atk = sum(avail[u] for u in adj_eb)
        en_eb_max_def = troops[en_base] + sum(troops[v] for v in adj[en_base] if owner[v] == opp)
        if my_eb_atk > en_eb_max_def:
            en_mb_atk = sum(troops[v] for v in adj[my_base] if owner[v] == opp)
            if en_mb_atk > 0 and points[player] <= points[opp]:
                keep = min(avail[my_base], en_mb_atk)
                avail[my_base] -= keep
                short = en_mb_atk - keep
                if short > 0:
                    for u in sorted([u for u in adj[my_base] if owner[u] == player and u not in adj_eb], key=lambda x: -avail[x]):
                        s = min(avail[u], short)
                        if s > 0:
                            orders.append((u, my_base, s))
                            avail[u] -= s
                            short -= s
            for u in adj_eb:
                if avail[u] > 0:
                    orders.append((u, en_base, avail[u]))
                    avail[u] = 0
            return _sanitize_and_merge(info, player, owner, troops, orders)

    # 2. Enemy immediate threats & likely backline reinforcements behind enemy front
    en_threat = [0] * n
    en_nbs_cnt = [0] * n
    en_sole_nb = [-1] * n
    for i in range(n):
        if owner[i] != player:
            continue
        s = 0
        c = 0
        sole = -1
        for v in adj[i]:
            if owner[v] == opp:
                s += troops[v]
                c += 1
                sole = v
        en_threat[i] = s
        en_nbs_cnt[i] = c
        en_sole_nb[i] = sole if c == 1 else -1

    en_likely_reinf = [0] * n
    for t in range(n):
        if owner[t] != opp or not (adj_mask[t] & my_mask):
            continue
        reinf = 0
        for w in adj[t]:
            if owner[w] == opp:
                if not (adj_mask[w] & my_mask):
                    reinf += troops[w]
                else:
                    reinf += troops[w] // 3
        en_likely_reinf[t] = reinf

    reserve = [0] * n
    kept = [0] * n

    en1_mb = en_threat[my_base]
    en2_mb = 0
    for v in adj[my_base]:
        if owner[v] != opp:
            e2v = 0
            for w in adj[v]:
                if owner[w] == opp:
                    e2v += troops[w]
            if e2v > troops[v]:
                en2_mb += e2v - troops[v] + val[v]
    base_req = int(math.ceil(max(en1_mb * prof.def_base, en2_mb * 0.60 * prof.def_base)))
    if en1_mb > 0:
        base_req = max(base_req, en1_mb)
    reserve[my_base] = base_req

    for k, (cv, ct, cn, kn) in my_cuts.items():
        eth = en_threat[k]
        if eth <= 0:
            continue
        if prof.intercept and en_nbs_cnt[k] == 1 and avail[k] > troops[en_sole_nb[k]]:
            continue
        if cv >= 2 or ct >= 8 or kn >= 1:
            reserve[k] = max(reserve[k], int(math.ceil(eth * prof.def_cut)))

    if prof.def_front > 0.0:
        for i in range(n):
            if i == my_base or reserve[i] > 0 or owner[i] != player:
                continue
            eth = en_threat[i]
            if eth > 0:
                if prof.intercept and en_nbs_cnt[i] == 1 and avail[i] > troops[en_sole_nb[i]]:
                    continue
                reserve[i] = int(math.ceil(eth * prof.def_front))

    def_order = [i for i in range(n) if reserve[i] > 0]
    def_order.sort(key=lambda i: (0 if i == my_base else (1 if i in my_cuts else 2), -reserve[i]))
    for i in def_order:
        k_amt = avail[i] if avail[i] < reserve[i] else reserve[i]
        avail[i] -= k_amt
        kept[i] = k_amt

    for i in def_order:
        shortfall = reserve[i] - kept[i]
        if shortfall <= 0:
            continue
        need_help = (
            i == my_base
            or (i in my_cuts and (my_cuts[i][0] >= 2 or my_cuts[i][1] >= 10))
            or ((prof.stage_mode or prof.war_only) and en_threat[i] > 0)
        )
        if not need_help:
            continue
        helpers = [u for u in adj[i] if owner[u] == player and avail[u] > 0]
        helpers.sort(key=lambda u: (0 if en_threat[u] == 0 else 1, 1 if u in my_cuts else 0, -avail[u]))
        for u in helpers:
            s = avail[u] if avail[u] < shortfall else shortfall
            if s > 0:
                orders.append((u, i, s))
                avail[u] -= s
                shortfall -= s
            if shortfall <= 0:
                break
        if shortfall > 0 and i == my_base and en1_mb > 0:
            for u in adj[my_base]:
                if owner[u] == player and kept[u] > 0:
                    extra_can = kept[u] if kept[u] < shortfall else shortfall
                    if extra_can > 0:
                        orders.append((u, my_base, extra_can))
                        kept[u] -= extra_can
                        shortfall -= extra_can
                    if shortfall <= 0:
                        break

    # 2.5. Eco-Expand mode: capture safe backline positive-ROI neutrals
    eco_target = -1
    eco_launch = set()
    claimed = set()
    if prof.eco_mode and rem_turns >= 8:
        best_eco_sc = 0.0
        for t in range(n):
            if owner[t] != -1:
                continue
            if not (adj_mask[t] & my_mask) or (adj_mask[t] & en_mask):
                continue
            payback = troops[t] / max(0.5, float(val[t]))
            if rem_turns <= payback + 5.0:
                continue
            sc = (val[t] * min(rem_turns, 25)) / (troops[t] + 1.5)
            if sc > best_eco_sc:
                best_eco_sc = sc
                eco_target = t
        if eco_target != -1:
            srcs = [u for u in adj[eco_target] if owner[u] == player and avail[u] > 0]
            need = troops[eco_target] + 1
            if sum(avail[u] for u in srcs) >= need:
                rem = need
                for u in sorted(srcs, key=lambda x: -avail[x]):
                    if rem <= 0:
                        break
                    s = avail[u] if avail[u] < rem else rem
                    orders.append((u, eco_target, s))
                    avail[u] -= s
                    rem -= s
                claimed.add(eco_target)
            else:
                for u in adj[eco_target]:
                    if owner[u] == player:
                        eco_launch.add(u)

    # 3. Active Intercept strikes
    if prof.intercept:
        intercept_cands = []
        for u in range(n):
            if owner[u] != player or avail[u] <= 0:
                continue
            e = en_sole_nb[u]
            if e != -1 and avail[u] > troops[e]:
                if avail[u] <= troops[e] + en_likely_reinf[e] and prof.overcommit < 50:
                    continue
                cv = en_cuts[e][0] if e in en_cuts else 0
                intercept_cands.append((val[e] * 3.0 + cv * 6.0 - troops[e] * 0.2, u, e))
        intercept_cands.sort(reverse=True)
        for _, u, e in intercept_cands:
            if avail[u] > troops[e]:
                want = avail[u] if prof.overcommit >= 6 else min(avail[u], troops[e] + 1 + prof.overcommit)
                orders.append((u, e, want))
                avail[u] -= want

    # 4. Forced Focus Targets
    if prof.focus_nodes:
        f_nodes = list(prof.focus_nodes)
        if len(f_nodes) == 2:
            k1, k2 = f_nodes
            need1 = troops[k1] + 1
            need2 = troops[k2] + 1
            s1 = [u for u in adj[k1] if owner[u] == player and avail[u] > 0]
            s2 = [u for u in adj[k2] if owner[u] == player and avail[u] > 0]
            only1 = sum(avail[u] for u in s1 if u not in s2)
            only2 = sum(avail[u] for u in s2 if u not in s1)
            both = sum(avail[u] for u in s1 if u in s2)
            if only1 + both >= need1 and only2 + both >= need2 and only1 + only2 + both >= need1 + need2:
                for tgt, need, dedicated, shared in (
                    (k1, need1, [u for u in s1 if u not in s2], [u for u in s1 if u in s2]),
                    (k2, need2, [u for u in s2 if u not in s1], [u for u in s2 if u in s1]),
                ):
                    want = need + (2 if owner[tgt] == opp else 0)
                    rem = want
                    for u in dedicated + shared:
                        if rem <= 0:
                            break
                        s = avail[u] if avail[u] < rem else rem
                        if s > 0:
                            orders.append((u, tgt, s))
                            avail[u] -= s
                            rem -= s
                    claimed.add(tgt)
        else:
            for tgt in f_nodes:
                srcs = [u for u in adj[tgt] if owner[u] == player and avail[u] > 0]
                tot = sum(avail[u] for u in srcs)
                need = troops[tgt] + 1
                if tot >= need:
                    for u in srcs:
                        orders.append((u, tgt, avail[u]))
                        avail[u] = 0
                    claimed.add(tgt)

    # 5. General multi-node target scoring & execution
    en_cut_val = [0.0] * n
    for k, (cv, ct, cn, kn) in en_cuts.items():
        en_cut_val[k] = cv * min(rem_turns, 8) * 1.1 + ct * 0.9 + kn * 4.0

    eb_bit = 1 << en_base
    cands = []
    for t in range(n):
        if owner[t] == player or t in claimed:
            continue
        if prof.war_only and owner[t] == -1:
            if not (adj_mask[t] & (en_mask | eb_bit)) and troops[t] >= 5:
                continue
        srcs = [u for u in adj[t] if owner[u] == player and avail[u] > 0 and u not in eco_launch]
        if not srcs:
            continue
        tot = sum(avail[u] for u in srcs)
        need = troops[t] + 1
        if tot < need:
            continue

        if owner[t] == opp:
            reinf_est = en_likely_reinf[t]
            if prof.stage_mode and t != en_base and rem_turns > 3:
                if tot <= troops[t] + reinf_est:
                    continue
            if prof.anti_bait and prof.overcommit <= 3 and t != en_base and rem_turns > 4:
                if reinf_est >= 5 and tot <= troops[t] + (reinf_est * 3) // 4 and en_cut_val[t] < 25.0:
                    continue

            cut_s = en_cut_val[t] * prof.cut_prio
            base_prox = max(0, 7 - dist_en[t]) * 1.4 * prof.rush_prio * desp
            if t == en_base:
                base_prox += 500.0 * desp
            elif adj_mask[t] & eb_bit:
                base_prox += 24.0 * prof.rush_prio * desp
            swing_v = val[t] * (min(rem_turns, 14) * 0.45 + 2.0)
            if not (en_fed & (1 << t)):
                swing_v *= 0.45
            est_cost = need + reinf_est * 0.65
            score = (swing_v + cut_s + base_prox + 2.5) / (est_cost + 2.0)
            if prof.all_in_end and rem_turns <= 3:
                score *= 2.0
            pref_buf = prof.overcommit
            if reinf_est > 0 and tot > troops[t] + reinf_est:
                pref_buf = max(pref_buf, reinf_est + 1)
            elif cut_s >= 18.0 or t == en_base or (adj_mask[t] & eb_bit):
                pref_buf = max(pref_buf, min(reinf_est // 2 + 2, 10))
            cands.append((score, t, need, need + pref_buf, cut_s >= 18.0 or t == en_base))
        else:
            en_adj_t = 0
            for w in adj[t]:
                if owner[w] == opp:
                    en_adj_t += troops[w]
            if prof.anti_bait and en_adj_t > 0 and rem_turns > 4:
                adj_to_eb = bool(adj_mask[t] & eb_bit)
                adj_to_cut = any(en_cut_val[w] >= 18.0 for w in adj[t] if owner[w] == opp)
                max_surv = tot - troops[t] + val[t]
                if not adj_to_eb and not adj_to_cut and troops[t] >= 5 and max_surv < en_adj_t:
                    continue
            if rem_turns <= 12 and troops[t] > val[t] * rem_turns * 1.15:
                if not (adj_mask[t] & eb_bit):
                    continue

            gw = 0.0
            for w in adj[t]:
                if owner[w] == opp:
                    gw += 0.25 * en_cut_val[w] + (12.0 if w == en_base else 0.0)
                elif owner[w] == -1:
                    gw += val[w] * 0.35
            red_bonus = 0.0
            my_nbs_of_t = [u for u in adj[t] if owner[u] == player]
            if len(my_nbs_of_t) >= 2 and any(u in my_cuts for u in my_nbs_of_t):
                red_bonus = 4.5
            corr_bonus = (2.2 if info.on_corridor[t] else 0.0) * prof.rush_prio
            mid_bonus = 1.8 * val[t] if dist_my[t] >= dist_en[t] - 1 else 0.0
            val_term = val[t] * min(rem_turns, 16) * 0.28 * prof.expand_prio
            score = (val_term + gw + red_bonus + corr_bonus + mid_bonus) / (need + 1.5)
            if en_adj_t > 0 and troops[t] >= 6 and gw < 8.0:
                score *= 0.65
            pref_extra = min(en_adj_t, 5) if en_adj_t > 0 else (3 if turn < 12 else 1)
            cands.append((score, t, need, need + pref_extra, gw >= 10.0))

    cands.sort(key=lambda x: -x[0])
    for score, t, need, pref, is_spear in cands:
        srcs = [u for u in adj[t] if owner[u] == player and avail[u] > 0 and u not in eco_launch]
        tot = sum(avail[u] for u in srcs)
        if tot < need:
            continue
        if prof.overcommit >= 50 and (owner[t] == opp or is_spear):
            want = tot
        elif rem_turns == 1:
            want = tot
        elif is_spear and owner[t] == opp:
            want = tot if tot <= need + 16 else min(tot, pref + 6)
        else:
            want = min(tot, pref) if tot >= pref else need
            if owner[t] == -1 and len(srcs) == 1:
                u0 = srcs[0]
                other_unowned = any(owner[w] != player and w != t for w in adj[u0])
                if not other_unowned and en_threat[u0] == 0:
                    want = min(avail[u0], max(want, troops[t] + cap - val[t]))

        srcs.sort(key=lambda u: (
            0 if en_threat[u] == 0 else 1,
            -max(0, avail[u] - (cap - val[u])),
            -avail[u],
        ))
        rem = want
        for u in srcs:
            if rem <= 0:
                break
            s = avail[u] if avail[u] < rem else rem
            if s > 0:
                orders.append((u, t, s))
                avail[u] -= s
                rem -= s
        claimed.add(t)

    # 6. Dual Logistics: Priority-Tiered Monotone Dijkstra for crisis/defensive profiles,
    #    fast demand-weighted BFS for offensive/snowball profiles (matrix selects optimal!).
    goal_dist = [99] * n
    high_launch = set()
    for i in range(n):
        if owner[i] != player:
            continue
        if adj_mask[i] & eb_bit:
            high_launch.add(i)
        elif any(owner[v] == opp and en_cut_val[v] >= 14.0 for v in adj[i]):
            high_launch.add(i)

    my_mb_sup = sum(troops[u] for u in adj[my_base] if owner[u] == player)
    if prof.tier_dijk:
        buckets = [[], [], [], []]

        def seed_node(u, tier):
            if goal_dist[u] > tier:
                goal_dist[u] = tier
                buckets[tier].append(u)

        if en1_mb > troops[my_base] or en2_mb > troops[my_base] + my_mb_sup // 2:
            seed_node(my_base, 0)
        if eco_launch:
            for u in eco_launch:
                seed_node(u, 0)
        for u in high_launch:
            seed_node(u, 0)
        for i in range(n):
            if owner[i] == player and i in my_cuts and en_threat[i] > troops[i]:
                seed_node(i, 0)
        for i in range(n):
            if owner[i] == player and en_threat[i] >= 10 and en_threat[i] > troops[i]:
                seed_node(i, 0 if (prof.war_only or dist_my[i] <= 3) else 1)
        for i in range(n):
            if owner[i] == player and en_threat[i] > 0:
                tier = 2 if (troops[i] >= en_threat[i] + 10 and i not in high_launch) else 1
                seed_node(i, tier)
        has_front = bool(buckets[0] or buckets[1] or buckets[2])
        if not prof.war_only and (not has_front or turn < 18):
            ntier = 1 if not has_front else 2
            for i in range(n):
                if owner[i] == player and any(owner[v] == -1 and val[v] >= 2 for v in adj[i]):
                    seed_node(i, ntier)
        if not (buckets[0] or buckets[1] or buckets[2] or buckets[3]):
            for i in range(n):
                if owner[i] != player:
                    seed_node(i, 0)
        q = deque()
        for t_idx in range(4):
            q.extend(buckets[t_idx])
    else:
        q = deque()
        if en2_mb > troops[my_base] + my_mb_sup // 2:
            goal_dist[my_base] = 0
            q.append(my_base)
        if eco_launch:
            for u in eco_launch:
                if goal_dist[u] > 0:
                    goal_dist[u] = 0
                    q.append(u)
        for u in high_launch:
            if goal_dist[u] > 0:
                goal_dist[u] = 0
                q.append(u)
        if prof.war_only:
            heavy_front = [i for i in range(n) if owner[i] == player and en_threat[i] >= 10]
            if heavy_front:
                top_hf = max(heavy_front, key=lambda i: (en_threat[i] - troops[i], -dist_my[i]))
                if goal_dist[top_hf] > 0:
                    goal_dist[top_hf] = 0
                    q.append(top_hf)
        front_seed = 1 if q else 0
        for i in range(n):
            if owner[i] == player and en_threat[i] > 0:
                if goal_dist[i] > front_seed:
                    goal_dist[i] = front_seed
                    q.append(i)
        if not prof.war_only and (not q or turn < 18):
            neut_seed = 1 if not q else 2
            for i in range(n):
                if owner[i] == player and any(owner[v] == -1 and val[v] >= 2 for v in adj[i]):
                    if goal_dist[i] > neut_seed:
                        goal_dist[i] = neut_seed
                        q.append(i)
        if not q:
            for i in range(n):
                if owner[i] != player:
                    goal_dist[i] = 0
                    q.append(i)

    while q:
        u = q.popleft()
        du = goal_dist[u] + 1
        for v in adj[u]:
            if goal_dist[v] > du:
                goal_dist[v] = du
                q.append(v)

    for i in range(n):
        if owner[i] != player or avail[i] <= 0:
            continue
        bit = 1 << i

        # 6a. Unsupplied rescue
        if not (my_fed & bit):
            sup_nbs = [v for v in adj[i] if my_fed & (1 << v)]
            if sup_nbs:
                best = min(sup_nbs, key=lambda v: goal_dist[v])
                orders.append((i, best, avail[i]))
                avail[i] = 0
                continue
            best = min(adj[i], key=lambda v: (0 if owner[v] == player else (1 if troops[v] < avail[i] else 2), dist_my[v], troops[v]))
            if owner[best] == player or avail[i] > troops[best]:
                orders.append((i, best, avail[i]))
                avail[i] = 0
                continue

        if i in eco_launch:
            continue

        # 6b. Active enemy front node
        if en_threat[i] > 0:
            if prof.stage_mode and i not in high_launch:
                hl_nbs = [v for v in adj[i] if v in high_launch and owner[v] == player]
                if hl_nbs:
                    best = max(hl_nbs, key=lambda v: troops[v])
                    orders.append((i, best, avail[i]))
                    avail[i] = 0
                    continue
            is_doomstack = (
                i == my_base
                or bool(adj_mask[i] & eb_bit)
                or en_threat[i] >= 12
                or i in high_launch
            )
            if not is_doomstack:
                total_at_i = avail[i] + kept[i]
                if total_at_i > cap - val[i]:
                    excess = min(avail[i], total_at_i - (cap - val[i]))
                    me_nbs = [v for v in adj[i] if owner[v] == player]
                    if me_nbs:
                        best = min(me_nbs, key=lambda v: (goal_dist[v], troops[v], dist_en[v]))
                        orders.append((i, best, excess))
                        avail[i] -= excess
            continue

        # 6c. Quiet neutral-border node: save for positive-ROI local neutral when not urgently needed
        if not prof.war_only:
            neut_nbs = [v for v in adj[i] if owner[v] == -1 and v not in claimed and not (adj_mask[v] & en_mask)]
            if neut_nbs and rem_turns > 8:
                best_n = max(neut_nbs, key=lambda v: val[v] / (troops[v] + 1.0))
                payback = troops[best_n] / max(0.5, float(val[best_n]))
                if rem_turns > payback + 6.0 and goal_dist[i] >= 2:
                    if val[best_n] >= 2 and avail[i] + val[i] * 2 >= troops[best_n] + 1:
                        continue
                    if avail[i] + val[i] >= troops[best_n] + 1 and troops[best_n] <= 8:
                        continue

        # 6d. Interior / backline node: route 100% forward along priority-tiered Dijkstra gradient
        me_nbs = [v for v in adj[i] if owner[v] == player]
        if me_nbs:
            best = min(
                me_nbs,
                key=lambda v: (
                    goal_dist[v],
                    1 if (troops[v] >= cap - val[v] and en_threat[v] == 0 and v != my_base) else 0,
                    dist_en[v],
                    troops[v],
                ),
            )
            if goal_dist[best] < goal_dist[i] or (goal_dist[best] == goal_dist[i] and (dist_en[best] < dist_en[i] or (avail[i] > cap - val[i] and i != my_base))):
                orders.append((i, best, avail[i]))
                avail[i] = 0

    return _sanitize_and_merge(info, player, owner, troops, orders)


class TacticalPlanner:
    """Simultaneous-move K x M matrix solver + opponent-adaptive 2-ply + multi-node local search."""

    def __init__(self, info):
        self.info = info
        self.num_opp = len(OPP_PROFILES)
        self.opp_err = [10.0] * self.num_opp
        self.obs_turns = 0
        self.prev_state = None

    def _update_opponent_model(self, curr_owner, curr_troops):
        if self.prev_state is None:
            return
        p_ow, p_tr, p_pts, p_turn, my_ord, opp_plans = self.prev_state
        info = self.info
        me = info.me
        n = info.n
        for idx, opp_ord in enumerate(opp_plans):
            if me == 0:
                sim_ow, sim_tr, _, _, _ = sim_step(info, p_ow, p_tr, p_pts, p_turn, my_ord, opp_ord)
            else:
                sim_ow, sim_tr, _, _, _ = sim_step(info, p_ow, p_tr, p_pts, p_turn, opp_ord, my_ord)
            err = 0.0
            for i in range(n):
                if sim_ow[i] != curr_owner[i]:
                    err += 9.0
                err += abs(sim_tr[i] - curr_troops[i]) * 0.65
            self.opp_err[idx] = 0.68 * self.opp_err[idx] + 0.32 * err
        self.obs_turns += 1

    def _opp_weights(self):
        min_e = min(self.opp_err)
        temp = 4.2 if self.obs_turns >= 2 else 8.0
        raw = [math.exp(-(e - min_e) / temp) for e in self.opp_err]
        s = sum(raw)
        floor = 0.04
        rem = 1.0 - floor * len(raw)
        return [floor + rem * (r / s) for r in raw]

    def _generate_my_candidates(self, owner, troops, points, turn, precomp, en_pairs, rem_turns, desperate, must_kill):
        info = self.info
        me = info.me
        opp = info.opp
        adj = info.adj
        adj_mask = info.adj_mask
        my_mask, en_mask, my_fed, en_fed, my_cuts, en_cuts = precomp

        profiles = [
            Profile("balanced", def_base=1.0, def_cut=0.95, def_front=0.25, cut_prio=1.8, rush_prio=1.1, anti_bait=True, overcommit=2),
            Profile("blitz", def_base=1.0, def_cut=0.55, def_front=0.0, cut_prio=2.2, rush_prio=1.5, anti_bait=False, overcommit=6),
            Profile("surgical", def_base=1.0, def_cut=0.85, def_front=0.15, cut_prio=1.6, rush_prio=0.9, expand_prio=1.6, anti_bait=True, overcommit=0),
            Profile("intercept", def_base=1.0, def_cut=0.85, def_front=0.2, cut_prio=2.0, rush_prio=1.3, anti_bait=True, overcommit=3, intercept=True),
            Profile("fortress", def_base=1.15, def_cut=1.1, def_front=0.85, cut_prio=1.3, rush_prio=0.7, anti_bait=True, overcommit=2, tier_dijk=True),
            Profile("hold_build", def_base=1.1, def_cut=1.0, def_front=0.85, cut_prio=2.0, rush_prio=1.4, anti_bait=True, overcommit=2, stage_mode=True, tier_dijk=True),
            Profile("spearhead", def_base=1.0, def_cut=0.4, def_front=0.0, cut_prio=1.4, rush_prio=3.2, expand_prio=0.5, anti_bait=False, overcommit=99, intercept=True, war_only=True),
        ]

        max_en_front = 0
        for i in range(info.n):
            if owner[i] == opp and (adj_mask[i] & my_mask):
                if troops[i] > max_en_front:
                    max_en_front = troops[i]
        en_near_base = any(owner[i] == opp and info.dist_my[i] <= 3 for i in range(info.n))
        if max_en_front >= 9 or en_near_base:
            profiles.append(
                Profile("war_mobilize", def_base=1.1, def_cut=1.0, def_front=0.75, cut_prio=2.2, rush_prio=1.8, expand_prio=0.1, anti_bait=True, overcommit=3, stage_mode=True, war_only=True, tier_dijk=True)
            )
            profiles.append(
                Profile("war_counter", def_base=1.05, def_cut=0.85, def_front=0.2, cut_prio=2.5, rush_prio=2.0, expand_prio=0.1, anti_bait=False, overcommit=5, intercept=True, war_only=True)
            )

        if rem_turns >= 8 and not must_kill:
            has_safe_neut = any(
                owner[t] == -1 and (adj_mask[t] & my_mask) and not (adj_mask[t] & en_mask)
                and rem_turns > troops[t] / max(0.5, float(info.val[t])) + 5.0
                for t in range(info.n)
            )
            if has_safe_neut:
                profiles.append(
                    Profile("eco_expand", def_base=1.05, def_cut=1.0, def_front=0.65, cut_prio=1.6, rush_prio=0.9, expand_prio=2.4, anti_bait=True, overcommit=2, stage_mode=True, eco_mode=True)
                )

        best_cut_k = -1
        best_cut_sc = 0.0
        for k, (cv, ct, cn, kn) in en_cuts.items():
            tot = sum(troops[u] for u in adj[k] if owner[u] == me)
            if tot >= troops[k] + 1:
                sc = (cv * 7.0 + ct * 1.2 + kn * 4.0) / (troops[k] * 0.15 + 1.0)
                if sc > best_cut_sc:
                    best_cut_sc = sc
                    best_cut_k = k
        if best_cut_k != -1 and best_cut_sc >= 6.0:
            profiles.append(
                Profile("focus_cut1", def_base=1.0, def_cut=0.7, def_front=0.0, cut_prio=3.5, anti_bait=False, overcommit=4, focus_nodes=[best_cut_k])
            )

        if en_pairs:
            _, k1, k2, _, _ = en_pairs[0]
            profiles.append(
                Profile("focus_cut2", def_base=1.0, def_cut=0.6, def_front=0.0, cut_prio=3.0, anti_bait=False, overcommit=2, focus_nodes=[k1, k2])
            )

        eb = info.en_base
        if any(owner[u] == me for u in adj[eb]):
            profiles.append(
                Profile("focus_eb", def_base=1.0, def_cut=0.0, def_front=0.0, rush_prio=5.0, anti_bait=False, overcommit=99, focus_nodes=[eb])
            )
        else:
            eb_gws = [v for v in adj[eb] if owner[v] != me and sum(troops[u] for u in adj[v] if owner[u] == me) >= troops[v] + 1]
            if eb_gws:
                gw = min(eb_gws, key=lambda v: troops[v])
                profiles.append(
                    Profile("focus_eb_gw", def_base=1.0, def_cut=0.4, def_front=0.0, rush_prio=4.0, anti_bait=False, overcommit=99, focus_nodes=[gw])
                )

        if rem_turns <= 8 or desperate or must_kill:
            profiles.append(
                Profile("do_or_die", def_base=1.0, def_cut=0.1, def_front=0.0, cut_prio=3.5, rush_prio=5.5, expand_prio=0.2, anti_bait=False, overcommit=99, intercept=True, war_only=True, all_in_end=True)
            )

        cands = []
        seen = set()
        for prof in profiles:
            ords = build_plan(info, me, owner, troops, points, turn, prof, precomp=precomp)
            key = _canon_key(ords)
            if key not in seen:
                seen.add(key)
                cands.append((prof.name, ords))
        return cands

    def _eval_plan_1ply(self, owner, troops, points, turn, my_ord, opp_unique, opp_w, alpha):
        info = self.info
        me = info.me
        opp = info.opp
        mn = 1e18
        wj = 0
        exp_v = 0.0
        lethal = False
        row = []
        sts = []
        for j, opp_ord in enumerate(opp_unique):
            if me == 0:
                st = sim_step_masks(info, owner, troops, points, turn, my_ord, opp_ord)
            else:
                st = sim_step_masks(info, owner, troops, points, turn, opp_ord, my_ord)
            if st[4] == opp:
                lethal = True
            v = evaluate(info, st[0], st[1], st[2], st[3], st[4], masks=(st[5], st[6], st[7], st[8]))
            row.append(v)
            sts.append(st)
            if v < mn:
                mn = v
                wj = j
            exp_v += opp_w[j] * v
        sc = alpha * mn + (1.0 - alpha) * exp_v
        if lethal:
            sc -= 2_000_000.0
        return sc, row, sts, wj, lethal

    def _eval_plan_subset(self, owner, troops, points, turn, my_ord, opp_unique, scan_js, scan_w, alpha):
        """Fast 1-ply scan on 2-3 critical opponent responses for local search inner loop."""
        info = self.info
        me = info.me
        opp = info.opp
        mn = 1e18
        exp_v = 0.0
        for idx_s, j in enumerate(scan_js):
            opp_ord = opp_unique[j]
            if me == 0:
                st = sim_step_masks(info, owner, troops, points, turn, my_ord, opp_ord)
            else:
                st = sim_step_masks(info, owner, troops, points, turn, opp_ord, my_ord)
            if st[4] == opp:
                return -3_000_000.0
            v = evaluate(info, st[0], st[1], st[2], st[3], st[4], masks=(st[5], st[6], st[7], st[8]))
            if v < mn:
                mn = v
            exp_v += scan_w[idx_s] * v
        return alpha * mn + (1.0 - alpha) * exp_v

    def _eval_plan_2ply(self, row, sts, eval_js, alpha, lethal, s1_val, opp_adapt_prof, deadline):
        """Opponent-adaptive 2-ply rollout (reuses post-step supply bitmasks)."""
        info = self.info
        me = info.me
        opp = info.opp
        v2_list = []
        opp2_profs = (opp_adapt_prof, FAST_BALANCED, FAST_AGGRO) if opp_adapt_prof is not None else (FAST_BALANCED, FAST_AGGRO)
        my2_profs = (FAST_BALANCED, FAST_HOLD, FAST_AGGRO)

        for j in eval_js:
            st1 = sts[j]
            ow1, tr1, pts1, t1, w1 = st1[0], st1[1], st1[2], st1[3], st1[4]
            if w1 is not None:
                v2_list.append(row[j])
                continue
            p0, p1 = precompute_state(info, ow1, tr1, masks=(st1[5], st1[6], st1[7], st1[8]))
            pre_m = p0 if me == 0 else p1
            pre_o = p1 if me == 0 else p0

            opp2_list = []
            seen_o2 = set()
            for op in opp2_profs:
                o2 = build_plan(info, opp, ow1, tr1, pts1, t1, op, precomp=pre_o)
                ok = _canon_key(o2)
                if ok not in seen_o2:
                    seen_o2.add(ok)
                    opp2_list.append(o2)

            best_my2 = -1e18
            seen_my2 = set()
            for mp in my2_profs:
                if time.perf_counter() > deadline and best_my2 > -1e17:
                    break
                my2 = build_plan(info, me, ow1, tr1, pts1, t1, mp, precomp=pre_m)
                mk = _canon_key(my2)
                if mk in seen_my2:
                    continue
                seen_my2.add(mk)
                vals_o = []
                for o2 in opp2_list:
                    if me == 0:
                        s2 = sim_step_masks(info, ow1, tr1, pts1, t1, my2, o2)
                    else:
                        s2 = sim_step_masks(info, ow1, tr1, pts1, t1, o2, my2)
                    vals_o.append(evaluate(info, s2[0], s2[1], s2[2], s2[3], s2[4], masks=(s2[5], s2[6], s2[7], s2[8])))
                if len(vals_o) == 1:
                    v_m = vals_o[0]
                else:
                    mn_o = min(vals_o)
                    avg_o = sum(vals_o) / len(vals_o)
                    v_m = 0.52 * mn_o + 0.48 * avg_o
                if v_m > best_my2:
                    best_my2 = v_m
            v2_list.append(best_my2)

        if not v2_list:
            return s1_val
        mn2 = min(v2_list)
        avg2 = sum(v2_list) / len(v2_list)
        s2_val = alpha * mn2 + (1.0 - alpha) * avg2
        if lethal:
            s2_val -= 2_000_000.0
        return 0.32 * s1_val + 0.68 * s2_val

    def _refine_plan(
        self, owner, troops, points, turn, pre_me,
        base_ord, base_s1, base_row, base_sts, base_wj, base_lethal, base_comb,
        eval_js_ref, opp_unique, opp_w, alpha, rem_turns, opp_adapt_prof, deadline,
    ):
        """Two-stage multi-node + 2-pass coordinate-ascent Tactical Local Search."""
        info = self.info
        me = info.me
        opp = info.opp
        n = info.n
        adj = info.adj
        adj_mask = info.adj_mask
        my_mask, en_mask, my_fed, en_fed, my_cuts, en_cuts = pre_me

        en_nb = expand_adj_mask(en_mask, adj_mask)
        if not (my_mask & (en_nb | expand_adj_mask(en_nb, adj_mask))):
            return base_ord

        scan_js = list(eval_js_ref[:2])
        if base_wj not in scan_js:
            scan_js.append(base_wj)
        if adj_mask[info.my_base] & en_mask:
            mb_j = len(opp_unique) - 1
            if mb_j not in scan_js and len(scan_js) < 3:
                scan_js.append(mb_j)
        sw_raw = [opp_w[j] for j in scan_js]
        sw_sum = sum(sw_raw) or 1.0
        scan_w = [w / sw_sum for w in sw_raw]

        best_ord = list(base_ord)
        best_s1 = base_s1
        best_wj = base_wj
        cur_comb = base_comb
        best_scan = self._eval_plan_subset(owner, troops, points, turn, best_ord, opp_unique, scan_js, scan_w, alpha)
        improved_any = False
        n_eval_js = len(eval_js_ref)

        def try_accept(cand_ord):
            nonlocal best_ord, best_s1, best_wj, cur_comb, best_scan, improved_any
            s1, row, sts, wj, leth = self._eval_plan_1ply(
                owner, troops, points, turn, cand_ord, opp_unique, opp_w, alpha
            )
            if leth or s1 <= best_s1 + 0.35:
                return False
            if rem_turns > 1 and time.perf_counter() < deadline:
                ejs = [wj]
                for jx in eval_js_ref:
                    if jx not in ejs:
                        ejs.append(jx)
                ejs = ejs[:n_eval_js]
                cand_comb = self._eval_plan_2ply(row, sts, ejs, alpha, leth, s1, opp_adapt_prof, deadline)
                if cand_comb <= cur_comb + 0.45:
                    return False
                cur_comb = cand_comb
            else:
                cur_comb = s1
            best_ord = cand_ord
            best_s1 = s1
            best_wj = wj
            best_scan = self._eval_plan_subset(owner, troops, points, turn, best_ord, opp_unique, scan_js, scan_w, alpha)
            improved_any = True
            return True

        en_reinf = [0] * n
        for t in range(n):
            if owner[t] == opp and (adj_mask[t] & my_mask):
                r = 0
                for w in adj[t]:
                    if owner[w] == opp:
                        r += troops[w] if not (adj_mask[w] & my_mask) else (troops[w] // 3)
                en_reinf[t] = r

        # --- PHASE A: Target-Centric Joint Multi-Node Mutations ---
        joint_targets = []
        for t in range(n):
            if owner[t] == me:
                continue
            srcs = [u for u in adj[t] if owner[u] == me and troops[u] > 0]
            if len(srcs) < 2:
                continue
            tot = sum(troops[u] for u in srcs)
            if tot < troops[t] + 1:
                continue
            prio = info.val[t] * 3.0 + (20.0 if t == info.en_base else 0.0)
            if t in en_cuts:
                prio += en_cuts[t][0] * 8.0 + en_cuts[t][1] * 1.0
            if owner[t] == opp:
                prio += 8.0
            joint_targets.append((prio, t, srcs, tot))
        joint_targets.sort(reverse=True)

        for _, t, srcs, tot in joint_targets[:3]:
            if time.perf_counter() > deadline:
                break
            src_set = set(srcs)
            other = [o for o in best_ord if o[0] not in src_set]
            cand_all = other + [[u, t, troops[u]] for u in srcs]
            sc_a = self._eval_plan_subset(owner, troops, points, turn, cand_all, opp_unique, scan_js, scan_w, alpha)
            best_j_cand = None
            best_j_sc = best_scan + 0.4
            if sc_a > best_j_sc:
                best_j_sc = sc_a
                best_j_cand = cand_all
            want = troops[t] + 1 + (en_reinf[t] + 1 if owner[t] == opp else 2)
            if want < tot:
                rem = want
                strike = []
                for u in sorted(srcs, key=lambda x: -troops[x]):
                    if rem <= 0:
                        break
                    s = troops[u] if troops[u] < rem else rem
                    strike.append([u, t, s])
                    rem -= s
                cand_ex = other + strike
                sc_e = self._eval_plan_subset(owner, troops, points, turn, cand_ex, opp_unique, scan_js, scan_w, alpha)
                if sc_e > best_j_sc:
                    best_j_sc = sc_e
                    best_j_cand = cand_ex
            if best_j_cand is not None:
                try_accept(best_j_cand)

        def_targets = []
        for d in range(n):
            if owner[d] != me:
                continue
            eatk = sum(troops[v] for v in adj[d] if owner[v] == opp)
            if eatk <= 0 or eatk <= troops[d]:
                continue
            helpers = [u for u in adj[d] if owner[u] == me and troops[u] > 0]
            if not helpers:
                continue
            prio = (500.0 if d == info.my_base else 0.0) + (my_cuts[d][0] * 10.0 if d in my_cuts else 0.0) + eatk
            def_targets.append((prio, d, helpers))
        def_targets.sort(reverse=True)

        for _, d, helpers in def_targets[:2]:
            if time.perf_counter() > deadline:
                break
            touch = set(helpers) | {d}
            other = [o for o in best_ord if o[0] not in touch]
            cand_def = other + [[u, d, troops[u]] for u in helpers]
            sc_d = self._eval_plan_subset(owner, troops, points, turn, cand_def, opp_unique, scan_js, scan_w, alpha)
            if sc_d > best_scan + 0.4:
                try_accept(cand_def)

        # --- PHASE B: Iterated Single-Node Coordinate Ascent (up to 2 passes) ---
        by_src = {}
        for o in best_ord:
            by_src.setdefault(o[0], []).append(o)

        active = []
        for u in range(n):
            if owner[u] != me or troops[u] <= 0:
                continue
            prio = 0
            if adj_mask[u] & en_mask:
                prio += 120 + troops[u]
            if adj_mask[u] & (1 << info.en_base):
                prio += 240
            if u == info.my_base or (adj_mask[u] & (1 << info.my_base)):
                prio += 90
            if u in my_cuts:
                prio += 80
            u_ords = by_src.get(u, [])
            if any(owner[o[1]] == -1 and o[2] >= 4 for o in u_ords):
                prio += 65 + troops[u]
            elif adj_mask[u] & en_nb:
                prio += 40 + troops[u]
            if prio > 0:
                active.append((prio, u))
        active.sort(reverse=True)
        active_nodes = [u for _, u in active[:7]]

        for _pass in range(2):
            if time.perf_counter() > deadline:
                break
            pass_improved = False
            for u in active_nodes:
                if time.perf_counter() > deadline:
                    break
                tu = troops[u]
                cur_u = [o for o in best_ord if o[0] == u]
                other_ords = [o for o in best_ord if o[0] != u]
                cur_u_key = _canon_key(cur_u)

                muts = []
                seen_m = {cur_u_key}

                def add_mut(u_list):
                    k = _canon_key(u_list)
                    if k not in seen_m:
                        seen_m.add(k)
                        muts.append(u_list)

                add_mut([])

                if len(cur_u) == 1 and cur_u[0][2] >= 4:
                    add_mut([[u, cur_u[0][1], cur_u[0][2] // 2]])

                nbs = sorted(
                    adj[u],
                    key=lambda v: (
                        0 if v == info.en_base else (1 if owner[v] == opp else (2 if owner[v] == me else 3)),
                        info.dist_en[v],
                        troops[v],
                    ),
                )[:4]
                non_me_aff = []
                for v in nbs:
                    add_mut([[u, v, tu]])
                    if owner[v] != me and tu >= troops[v] + 1:
                        non_me_aff.append(v)
                        if tu > troops[v] + 1:
                            add_mut([[u, v, troops[v] + 1]])
                        if owner[v] == opp:
                            brk = troops[v] + en_reinf[v] + 1
                            if troops[v] + 1 < brk < tu:
                                add_mut([[u, v, brk]])
                            elif tu > troops[v] + 5:
                                add_mut([[u, v, troops[v] + 4]])

                if len(non_me_aff) >= 2:
                    v1, v2 = non_me_aff[0], non_me_aff[1]
                    c1, c2 = troops[v1] + 1, troops[v2] + 1
                    if c1 + c2 <= tu:
                        add_mut([[u, v1, c1], [u, v2, tu - c1]])
                        if c1 + c2 < tu:
                            add_mut([[u, v1, tu - c2], [u, v2, c2]])

                best_mut = None
                best_mut_sc = best_scan + 0.4
                for m_u in muts:
                    if time.perf_counter() > deadline:
                        break
                    cand_ord = other_ords + m_u
                    sc = self._eval_plan_subset(owner, troops, points, turn, cand_ord, opp_unique, scan_js, scan_w, alpha)
                    if sc > best_mut_sc:
                        best_mut_sc = sc
                        best_mut = cand_ord

                if best_mut is not None:
                    if try_accept(best_mut):
                        pass_improved = True

            if not pass_improved:
                break

        return best_ord if improved_any else base_ord

    def plan(self, turn, owner, troops, points, budget_sec, clock_rem):
        t_start = time.perf_counter()
        deadline = t_start + budget_sec
        info = self.info
        me = info.me
        opp = info.opp
        n = info.n
        adj = info.adj
        adj_mask = info.adj_mask
        val = info.val
        rem_turns = max(1, info.turns - turn)

        if clock_rem > 0.25:
            self._update_opponent_model(owner, troops)

        p0, p1 = precompute_state(info, owner, troops)
        pre_me = p0 if me == 0 else p1
        pre_opp = p1 if me == 0 else p0
        my_mask, en_mask, my_fed, en_fed, my_cuts, en_cuts = pre_me

        if clock_rem < 0.14:
            ords = build_plan(info, me, owner, troops, points, turn, FAST_BALANCED, precomp=pre_me)
            self.prev_state = None
            return ords

        en_front = [i for i in range(n) if (en_fed & (1 << i)) and (adj_mask[i] & my_mask)]
        en_pairs = cut_impacts_pairs(en_mask, en_fed, info.en_base, en_front, troops, val, adj_mask, en_cuts)

        my_inc = sum(val[i] for i in range(n) if my_fed & (1 << i))
        en_inc = sum(val[i] for i in range(n) if en_fed & (1 << i))
        pt_diff = points[me] - points[opp]
        proj_diff = pt_diff + (my_inc - en_inc) * rem_turns
        desperate = (rem_turns <= 40 and proj_diff < -15)
        must_kill = (rem_turns <= 30 and (pt_diff + info.total_val * rem_turns <= 0 or (rem_turns <= 20 and proj_diff < -max(35, rem_turns * 3.5))))

        my_cands = self._generate_my_candidates(owner, troops, points, turn, pre_me, en_pairs, rem_turns, desperate, must_kill)

        opp_plans_raw = []
        opp_unique = []
        opp_key_to_uid = {}
        opp_uid_weights = []
        arch_w = self._opp_weights()

        best_arch_idx = min(range(self.num_opp), key=lambda k: self.opp_err[k])
        opp_adapt_prof = OPP_PROFILES[best_arch_idx] if self.obs_turns >= 2 else None

        for idx, oprof in enumerate(OPP_PROFILES):
            ords = build_plan(info, opp, owner, troops, points, turn, oprof, precomp=pre_opp)
            opp_plans_raw.append(ords)
            key = _canon_key(ords)
            uid = opp_key_to_uid.get(key)
            if uid is None:
                uid = len(opp_unique)
                opp_key_to_uid[key] = uid
                opp_unique.append(ords)
                opp_uid_weights.append(arch_w[idx])
            else:
                opp_uid_weights[uid] += arch_w[idx]

        # Explicit worst-case safety probes (base-kill probe last)
        extra_probes = []
        best_my_k = -1
        best_my_sc = 0.0
        for k, (cv, ct, cn, kn) in my_cuts.items():
            tot = sum(troops[u] for u in adj[k] if owner[u] == opp)
            if tot >= troops[k] + 1:
                sc = cv * 7.0 + ct * 1.0
                if sc > best_my_sc:
                    best_my_sc = sc
                    best_my_k = k
        if best_my_k != -1 and best_my_sc >= 10.0:
            p_mc = Profile("probe_mc", def_base=1.0, def_cut=0.3, def_front=0.0, cut_prio=4.0, overcommit=99, focus_nodes=[best_my_k])
            extra_probes.append(build_plan(info, opp, owner, troops, points, turn, p_mc, precomp=pre_opp))

        smash_t = -1
        smash_sc = 0.0
        for i in range(n):
            if owner[i] != me or i == info.my_base:
                continue
            eatk = sum(troops[v] for v in adj[i] if owner[v] == opp)
            if eatk >= 10 and eatk > troops[i]:
                sc = (eatk - troops[i]) + max(0, 6 - info.dist_my[i]) * 4.0 + val[i] * 2.0
                if sc > smash_sc:
                    smash_sc = sc
                    smash_t = i
        if smash_t != -1 and smash_t != best_my_k:
            p_sm = Profile("probe_sm", def_base=1.0, def_cut=0.3, def_front=0.0, rush_prio=3.0, overcommit=99, war_only=True, focus_nodes=[smash_t])
            extra_probes.append(build_plan(info, opp, owner, troops, points, turn, p_sm, precomp=pre_opp))

        if any(owner[v] == opp and troops[v] > 0 for v in adj[info.my_base]):
            p_mb = Profile("probe_mb", def_base=0.0, def_cut=0.0, def_front=0.0, rush_prio=5.0, overcommit=99, focus_nodes=[info.my_base])
            extra_probes.append(build_plan(info, opp, owner, troops, points, turn, p_mb, precomp=pre_opp))

        for probe in extra_probes:
            key = _canon_key(probe)
            if key not in opp_key_to_uid:
                opp_key_to_uid[key] = len(opp_unique)
                opp_unique.append(probe)
                opp_uid_weights.append(0.06)

        ws = sum(opp_uid_weights)
        opp_w = [w / ws for w in opp_uid_weights]

        if must_kill:
            alpha = 0.30
        elif desperate:
            alpha = 0.38
        elif proj_diff > 20:
            alpha = 0.58
        else:
            alpha = 0.50

        k_cnt = len(my_cands)
        m_cnt = len(opp_unique)
        mat = []
        states_1 = []
        lethal = []
        worst_j = []
        scores_1 = []
        best_w_j = max(range(m_cnt), key=lambda j: opp_w[j])

        for i in range(k_cnt):
            sc, row, sts, wj, leth = self._eval_plan_1ply(
                owner, troops, points, turn, my_cands[i][1], opp_unique, opp_w, alpha
            )
            mat.append(row)
            states_1.append(sts)
            lethal.append(leth)
            worst_j.append(wj)
            scores_1.append((sc, i))

        scores_1.sort(reverse=True)
        best_idx = scores_1[0][1]
        best_comb = scores_1[0][0]
        best_eval_js = [worst_j[best_idx]] if worst_j[best_idx] == best_w_j else [worst_j[best_idx], best_w_j]

        now = time.perf_counter()
        rem_b = max(0.0, deadline - now)
        ply2_deadline = now + rem_b * 0.55

        if rem_turns > 1 and clock_rem > 0.32 and now < deadline and min(mat[best_idx]) < 500_000.0:
            top_k = [idx for _, idx in scores_1[:5]]
            s1_map = {idx: sc for sc, idx in scores_1}
            best_final = -1e18
            for idx in top_k:
                if time.perf_counter() > ply2_deadline:
                    break
                eval_js = []
                for jcand in (worst_j[idx], best_w_j):
                    if jcand not in eval_js:
                        eval_js.append(jcand)
                if len(eval_js) < 3 and m_cnt >= 3:
                    sorted_js = sorted(range(m_cnt), key=lambda j: mat[idx][j])
                    for jcand in sorted_js:
                        if jcand not in eval_js:
                            eval_js.append(jcand)
                            break
                comb = self._eval_plan_2ply(
                    mat[idx], states_1[idx], eval_js, alpha, lethal[idx], s1_map[idx], opp_adapt_prof, ply2_deadline
                )
                if comb > best_final:
                    best_final = comb
                    best_idx = idx
                    best_comb = comb
                    best_eval_js = eval_js

        chosen_orders = my_cands[best_idx][1]

        if clock_rem > 0.38 and time.perf_counter() < deadline and min(mat[best_idx]) < 500_000.0:
            s1_best = next(sc for sc, i in scores_1 if i == best_idx)
            chosen_orders = self._refine_plan(
                owner, troops, points, turn, pre_me,
                chosen_orders, s1_best, mat[best_idx], states_1[best_idx], worst_j[best_idx], lethal[best_idx], best_comb,
                best_eval_js, opp_unique, opp_w, alpha, rem_turns, opp_adapt_prof, deadline,
            )

        self.prev_state = (list(owner), list(troops), list(points), turn, chosen_orders, opp_plans_raw)
        return chosen_orders
