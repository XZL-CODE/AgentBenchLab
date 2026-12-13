"""Tactical plan generator, simultaneous-move matrix solver, 2-ply rollout, and opponent adapter (v2).

Major upgrades over v1:
1. Fixed emergency base-save legal-order bug (tracks actual `kept[u]` + strict final sanitizer).
2. Computes `en_likely_reinf[t]` (interior enemy troops right behind front node `t`) to stop
   suiciding small stacks into continuously reinforced enemy spearheads (Seeds 3 & 123).
3. True `hold_build` (concentrate & wait) candidate that refuses unguaranteed attacks against
   reinforced fronts and builds breakthrough stacks.
4. Fixed cap-overflow ping-pong: never drains troops off base, enemy-base launchpads, or
   active frontline doomstacks (Seed 4).
5. Midgame `eco_expand` candidate + exact ROI neutral retention breaks stalemates by capturing
   safe backline neutrals instead of feeding a losing/locked meatgrinder forever (Seeds 8 & 110).
6. Added explicit `opp_reinforce` opponent model + sharper online opponent adaptation (`temp=4.5`).
"""
from collections import deque
import math
import time

from eval import evaluate
from sim import cut_impacts_pairs, cut_impacts_single, sim_step, supplied_mask


class Profile:
    __slots__ = (
        "name", "def_base", "def_cut", "def_front", "cut_prio",
        "rush_prio", "expand_prio", "anti_bait", "overcommit",
        "intercept", "stage_mode", "eco_mode", "all_in_end", "focus_nodes",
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
        self.all_in_end = all_in_end
        self.focus_nodes = focus_nodes


# Fixed opponent archetype profiles for simultaneous-move modeling & online tracking
OPP_PROFILES = [
    Profile("opp_balanced", def_base=1.0, def_cut=0.9, def_front=0.25, cut_prio=1.5, rush_prio=1.0, anti_bait=True, overcommit=2),
    Profile("opp_rusher", def_base=1.0, def_cut=0.2, def_front=0.0, cut_prio=0.8, rush_prio=3.5, expand_prio=0.5, anti_bait=False, overcommit=99),
    Profile("opp_cutter", def_base=1.0, def_cut=0.9, def_front=0.1, cut_prio=4.0, rush_prio=1.0, anti_bait=True, overcommit=6),
    Profile("opp_aggro", def_base=1.0, def_cut=0.4, def_front=0.0, cut_prio=1.5, rush_prio=1.6, anti_bait=False, overcommit=4, intercept=True),
    Profile("opp_reinforce", def_base=1.1, def_cut=1.0, def_front=0.9, cut_prio=1.2, rush_prio=1.4, expand_prio=0.5, anti_bait=True, overcommit=1, stage_mode=True),
    Profile("opp_expander", def_base=1.0, def_cut=0.0, def_front=0.0, cut_prio=0.3, rush_prio=0.6, expand_prio=2.2, anti_bait=False, overcommit=0),
]

FAST_BALANCED = Profile("fast_bal", def_base=1.0, def_cut=0.95, def_front=0.25, cut_prio=1.8, rush_prio=1.1, anti_bait=True, overcommit=2)
FAST_HOLD = Profile("fast_hold", def_base=1.1, def_cut=1.0, def_front=0.8, cut_prio=1.8, rush_prio=1.1, anti_bait=True, overcommit=2, stage_mode=True)
FAST_AGGRO = Profile("fast_agg", def_base=1.0, def_cut=0.5, def_front=0.0, cut_prio=2.2, rush_prio=2.2, anti_bait=False, overcommit=6, intercept=True)


def _sanitize_and_merge(info, player, owner, troops, orders):
    """Merge duplicate (src, dst) edges and enforce 100% legality invariant."""
    if not orders:
        return []
    n = info.n
    adj_mask = info.adj_mask
    merged = {}
    for s, d, num in orders:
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
        my_mask = 0
        en_mask = 0
        for i, o in enumerate(owner):
            if o == player:
                my_mask |= 1 << i
            elif o == opp:
                en_mask |= 1 << i
        my_fed = supplied_mask(my_mask, my_base, adj_mask)
        en_fed = supplied_mask(en_mask, en_base, adj_mask)
        my_cuts = cut_impacts_single(my_mask, my_fed, my_base, troops, val, adj_mask)
        en_cuts = cut_impacts_single(en_mask, en_fed, en_base, troops, val, adj_mask)

    # Projected point deficit drives desperation urgency
    my_inc = 0
    en_inc = 0
    for i in range(n):
        bit = 1 << i
        if my_fed & bit:
            my_inc += val[i]
        elif en_fed & bit:
            en_inc += val[i]
    proj_diff = (points[player] - points[opp]) + (my_inc - en_inc) * rem_turns
    desp = 1.0
    if rem_turns <= 45 and proj_diff < -12:
        desp = min(2.8, 1.0 + (-proj_diff) / max(18.0, rem_turns * 1.4))

    # 1. Guaranteed instant enemy base kill check!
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

    # 2. Compute enemy threats to our nodes AND likely enemy reinforcements behind enemy front nodes!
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

    # Estimate likely reinforcement each enemy front node `t` will receive from backline enemy neighbors!
    en_likely_reinf = [0] * n
    for t in range(n):
        if owner[t] != opp or not (adj_mask[t] & my_mask):
            continue
        reinf = 0
        for w in adj[t]:
            if owner[w] == opp:
                # If w is NOT directly adjacent to us (interior/backline enemy node), w very likely funnels into t!
                if not (adj_mask[w] & my_mask):
                    reinf += troops[w]
                else:
                    reinf += troops[w] // 3
        en_likely_reinf[t] = reinf

    # Reserve array (desired) & kept array (ACTUAL reserved troops, prevents illegal over-sending!)
    reserve = [0] * n
    kept = [0] * n

    en1_mb = en_threat[my_base]
    en2_mb = 0
    for v in adj[my_base]:
        if owner[v] != opp:
            e2v = sum(troops[w] for w in adj[v] if owner[w] == opp)
            if e2v > troops[v]:
                en2_mb += e2v - troops[v] + val[v]
    base_req = int(math.ceil(max(en1_mb * prof.def_base, en2_mb * 0.65 * prof.def_base)))
    if en1_mb > 0:
        base_req = max(base_req, en1_mb)
    reserve[my_base] = base_req

    # Critical supply cut-nodes defense
    for k, (cv, ct, cn, kn) in my_cuts.items():
        eth = en_threat[k]
        if eth <= 0:
            continue
        if prof.intercept and en_nbs_cnt[k] == 1 and avail[k] > troops[en_sole_nb[k]]:
            continue
        if cv >= 2 or ct >= 8 or kn >= 1:
            reserve[k] = max(reserve[k], int(math.ceil(eth * prof.def_cut)))

    # Non-cut border defense (especially strong in stage_mode / fortress / opp_reinforce)
    if prof.def_front > 0.0:
        for i in range(n):
            if i == my_base or reserve[i] > 0 or owner[i] != player:
                continue
            eth = en_threat[i]
            if eth > 0:
                if prof.intercept and en_nbs_cnt[i] == 1 and avail[i] > troops[en_sole_nb[i]]:
                    continue
                reserve[i] = int(math.ceil(eth * prof.def_front))

    # Apply defensive reserves FIRST (record actual `kept[i]`), THEN pull reinforcements!
    def_order = [i for i in range(n) if reserve[i] > 0]
    def_order.sort(key=lambda i: (0 if i == my_base else (1 if i in my_cuts else 2), -reserve[i]))
    for i in def_order:
        k_amt = avail[i] if avail[i] < reserve[i] else reserve[i]
        avail[i] -= k_amt
        kept[i] = k_amt

    # Pull reinforcements for under-defended base, cut-points, and (in stage_mode) threatened front nodes!
    for i in def_order:
        shortfall = reserve[i] - kept[i]
        if shortfall <= 0:
            continue
        need_help = (
            i == my_base
            or (i in my_cuts and (my_cuts[i][0] >= 2 or my_cuts[i][1] >= 10))
            or (prof.stage_mode and en_threat[i] > 0)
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
        # Emergency base save: raid actual `kept[u]` (guaranteed <= remaining troops at u!)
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

    # 2.5. Eco-Expand mode: prioritize capturing safe backline positive-ROI neutrals to break stalemates!
    eco_target = -1
    eco_launch = set()
    claimed = set()
    if prof.eco_mode and rem_turns >= 8:
        best_eco_sc = 0.0
        for t in range(n):
            if owner[t] != -1:
                continue
            # Must be adjacent to our territory and NOT adjacent to enemy (safe backline neutral!)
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
                # Save troops on adjacent nodes AND route 1-hop neighbors to build up for eco_target!
                for u in adj[eco_target]:
                    if owner[u] == player:
                        eco_launch.add(u)

    # 3. Active Intercept strikes (strike sole threatening enemy from threatened nodes)
    if prof.intercept:
        intercept_cands = []
        for u in range(n):
            if owner[u] != player or avail[u] <= 0:
                continue
            e = en_sole_nb[u]
            if e != -1 and avail[u] > troops[e]:
                # Avoid suiciding into heavily backline-reinforced enemy unless we beat likely_reinf too!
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

    # 4. Forced Focus Targets (1-node cut, 2-node double-cut, base-gateway, etc.)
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

    cands = []
    for t in range(n):
        if owner[t] == player or t in claimed:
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
            # TRUE Stage & Concentrate discipline: NEVER suicide into a reinforced enemy node!
            if prof.stage_mode and t != en_base and rem_turns > 3:
                if tot <= troops[t] + reinf_est:
                    continue
            # Even in balanced mode, skip blatantly suicidal attacks against heavily backline-fed spearheads!
            if prof.anti_bait and prof.overcommit <= 3 and t != en_base and rem_turns > 4:
                if reinf_est >= 5 and tot <= troops[t] + (reinf_est * 3) // 4 and en_cut_val[t] < 25.0:
                    continue

            cut_s = en_cut_val[t] * prof.cut_prio
            base_prox = max(0, 7 - dist_en[t]) * 1.4 * prof.rush_prio * desp
            if t == en_base:
                base_prox += 500.0 * desp
            elif adj_mask[t] & (1 << en_base):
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
                # If we CAN punch through enemy's likely reinforcement, include enough buffer to actually beat it!
                pref_buf = max(pref_buf, reinf_est + 1)
            elif cut_s >= 18.0 or t == en_base or (adj_mask[t] & (1 << en_base)):
                pref_buf = max(pref_buf, min(reinf_est // 2 + 2, 10))
            cands.append((score, t, need, need + pref_buf, cut_s >= 18.0 or t == en_base))
        else:
            # Neutral target
            en_adj_t = sum(troops[w] for w in adj[t] if owner[w] == opp)
            if prof.anti_bait and en_adj_t > 0 and rem_turns > 4:
                adj_to_eb = bool(adj_mask[t] & (1 << en_base))
                adj_to_cut = any(en_cut_val[w] >= 18.0 for w in adj[t] if owner[w] == opp)
                max_surv = tot - troops[t] + val[t]
                if not adj_to_eb and not adj_to_cut and troops[t] >= 5 and max_surv < en_adj_t:
                    continue
            if rem_turns <= 12 and troops[t] > val[t] * rem_turns * 1.15:
                if not (adj_mask[t] & (1 << en_base)):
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

    # 6. Demand-Weighted Logistics & Unsupplied Rescue & Launchpad Staging
    goal_dist = [99] * n
    q = deque()

    if en2_mb > troops[my_base] + sum(troops[u] for u in adj[my_base] if owner[u] == player) // 2:
        goal_dist[my_base] = 0
        q.append(my_base)

    # In eco_mode when saving for a safe backline neutral, route nearest interior nodes to eco_launch!
    if eco_launch:
        for u in eco_launch:
            if goal_dist[u] > 0:
                goal_dist[u] = 0
                q.append(u)

    high_launch = []
    for i in range(n):
        if owner[i] != player:
            continue
        if adj_mask[i] & (1 << en_base):
            high_launch.append(i)
        elif any(owner[v] == opp and en_cut_val[v] >= 14.0 for v in adj[i]):
            high_launch.append(i)
    for u in high_launch:
        if goal_dist[u] > 0:
            goal_dist[u] = 0
            q.append(u)

    front_seed = 1 if q else 0
    for i in range(n):
        if owner[i] == player and en_threat[i] > 0:
            if goal_dist[i] > front_seed:
                goal_dist[i] = front_seed
                q.append(i)

    if not q or turn < 18:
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

    eb_bit = 1 << en_base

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

        # 6b. If saving for eco_target in eco_mode, hold at eco_launch!
        if i in eco_launch:
            continue

        # 6c. Active enemy front node
        if en_threat[i] > 0:
            if prof.stage_mode and i not in high_launch:
                hl_nbs = [v for v in adj[i] if v in high_launch and owner[v] == player]
                if hl_nbs:
                    best = max(hl_nbs, key=lambda v: troops[v])
                    orders.append((i, best, avail[i]))
                    avail[i] = 0
                    continue
            # NEVER bleed "cap overflow" off base, enemy-base launchpads, or active doomstack fronts!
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

        # 6d. Neutral-border node (exact economic payback check instead of fixed turn < 28!)
        neut_nbs = [v for v in adj[i] if owner[v] == -1 and v not in claimed and not (adj_mask[v] & en_mask)]
        if neut_nbs and rem_turns > 8:
            best_n = max(neut_nbs, key=lambda v: val[v] / (troops[v] + 1.0))
            payback = troops[best_n] / max(0.5, float(val[best_n]))
            if rem_turns > payback + 6.0 and goal_dist[i] >= 2:
                if val[best_n] >= 2 and avail[i] + val[i] * 2 >= troops[best_n] + 1:
                    continue
                if avail[i] + val[i] >= troops[best_n] + 1 and troops[best_n] <= 8:
                    continue

        # 6e. Interior / backline node: route 100% forward along goal_dist gradient!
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
    """Simultaneous-move K x M matrix solver + 2-ply rollout + online opponent adapter."""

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
        temp = 4.5 if self.obs_turns >= 2 else 8.0
        raw = [math.exp(-(e - min_e) / temp) for e in self.opp_err]
        s = sum(raw)
        floor = 0.04
        rem = 1.0 - floor * len(raw)
        return [floor + rem * (r / s) for r in raw]

    def _generate_my_candidates(self, owner, troops, points, turn, precomp, en_pairs, rem_turns, desperate):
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
            Profile("fortress", def_base=1.15, def_cut=1.1, def_front=0.85, cut_prio=1.3, rush_prio=0.7, anti_bait=True, overcommit=2),
            Profile("hold_build", def_base=1.1, def_cut=1.0, def_front=0.85, cut_prio=2.0, rush_prio=1.4, anti_bait=True, overcommit=2, stage_mode=True),
            Profile("spearhead", def_base=1.0, def_cut=0.4, def_front=0.0, cut_prio=1.4, rush_prio=3.2, expand_prio=0.6, anti_bait=False, overcommit=99, intercept=True),
        ]

        # Dynamic eco_expand candidate whenever safe backline positive-ROI neutrals exist!
        if rem_turns >= 8:
            has_safe_neut = any(
                owner[t] == -1 and (adj_mask[t] & my_mask) and not (adj_mask[t] & en_mask)
                and rem_turns > troops[t] / max(0.5, float(info.val[t])) + 5.0
                for t in range(info.n)
            )
            if has_safe_neut:
                profiles.append(
                    Profile("eco_expand", def_base=1.05, def_cut=1.0, def_front=0.65, cut_prio=1.6, rush_prio=0.9, expand_prio=2.4, anti_bait=True, overcommit=2, stage_mode=True, eco_mode=True)
                )

        # Dynamic focus candidate 1: Highest-impact reachable enemy 1-node cut
        best_cut_k = -1
        best_cut_sc = 0.0
        for k, (cv, ct, cn, kn) in en_cuts.items():
            tot = sum(troops[u] for u in adj[k] if owner[u] == me)
            if tot >= troops[k] + 1:
                sc = cv * 7.0 + ct * 1.0 + kn * 4.0
                if sc > best_cut_sc:
                    best_cut_sc = sc
                    best_cut_k = k
        if best_cut_k != -1 and best_cut_sc >= 10.0:
            profiles.append(
                Profile("focus_cut1", def_base=1.0, def_cut=0.7, def_front=0.0, cut_prio=3.5, anti_bait=False, overcommit=4, focus_nodes=[best_cut_k])
            )

        # Dynamic focus candidate 2: Best reachable 2-node double-cut
        if en_pairs:
            _, k1, k2, _, _ = en_pairs[0]
            profiles.append(
                Profile("focus_cut2", def_base=1.0, def_cut=0.6, def_front=0.0, cut_prio=3.0, anti_bait=False, overcommit=2, focus_nodes=[k1, k2])
            )

        # Dynamic focus candidate 3: Direct push on enemy base or enemy base gateway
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

        if rem_turns <= 8 or desperate:
            profiles.append(
                Profile("end_allin", def_base=1.0, def_cut=0.3, def_front=0.0, cut_prio=3.0, rush_prio=2.8, anti_bait=False, overcommit=4, intercept=True, all_in_end=True)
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

        my_mask = 0
        en_mask = 0
        for i, o in enumerate(owner):
            if o == me:
                my_mask |= 1 << i
            elif o == opp:
                en_mask |= 1 << i
        my_fed = supplied_mask(my_mask, info.my_base, adj_mask)
        en_fed = supplied_mask(en_mask, info.en_base, adj_mask)
        my_cuts = cut_impacts_single(my_mask, my_fed, info.my_base, troops, val, adj_mask)
        en_cuts = cut_impacts_single(en_mask, en_fed, info.en_base, troops, val, adj_mask)
        pre_me = (my_mask, en_mask, my_fed, en_fed, my_cuts, en_cuts)
        pre_opp = (en_mask, my_mask, en_fed, my_fed, en_cuts, my_cuts)

        if clock_rem < 0.12:
            ords = build_plan(info, me, owner, troops, points, turn, FAST_BALANCED, precomp=pre_me)
            self.prev_state = None
            return ords

        en_front = [i for i in range(n) if (en_fed & (1 << i)) and (adj_mask[i] & my_mask)]
        en_pairs = cut_impacts_pairs(en_mask, en_fed, info.en_base, en_front, troops, val, adj_mask, en_cuts)

        my_inc = sum(val[i] for i in range(n) if my_fed & (1 << i))
        en_inc = sum(val[i] for i in range(n) if en_fed & (1 << i))
        proj_diff = (points[me] - points[opp]) + (my_inc - en_inc) * rem_turns
        desperate = (rem_turns <= 40 and proj_diff < -15)

        my_cands = self._generate_my_candidates(owner, troops, points, turn, pre_me, en_pairs, rem_turns, desperate)

        opp_plans_raw = []
        opp_unique = []
        opp_key_to_uid = {}
        opp_uid_weights = []
        arch_w = self._opp_weights()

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

        # Explicit worst-case safety probes (base kill, cut my choke)
        extra_probes = []
        en_adj_mb = [v for v in adj[info.my_base] if owner[v] == opp and troops[v] > 0]
        if en_adj_mb:
            p_mb = Profile("probe_mb", def_base=0.0, def_cut=0.0, def_front=0.0, rush_prio=5.0, overcommit=99, focus_nodes=[info.my_base])
            extra_probes.append(build_plan(info, opp, owner, troops, points, turn, p_mb, precomp=pre_opp))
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

        for probe in extra_probes:
            key = _canon_key(probe)
            if key not in opp_key_to_uid:
                opp_key_to_uid[key] = len(opp_unique)
                opp_unique.append(probe)
                opp_uid_weights.append(0.06)

        ws = sum(opp_uid_weights)
        opp_w = [w / ws for w in opp_uid_weights]

        # Evaluate K x M exact simultaneous-move payoff matrix (1-ply)
        k_cnt = len(my_cands)
        m_cnt = len(opp_unique)
        mat = [[0.0] * m_cnt for _ in range(k_cnt)]
        states_1 = [[None] * m_cnt for _ in range(k_cnt)]
        lethal = [False] * k_cnt

        for i in range(k_cnt):
            my_ord = my_cands[i][1]
            for j in range(m_cnt):
                opp_ord = opp_unique[j]
                if me == 0:
                    st = sim_step(info, owner, troops, points, turn, my_ord, opp_ord)
                else:
                    st = sim_step(info, owner, troops, points, turn, opp_ord, my_ord)
                states_1[i][j] = st
                if st[4] == opp:
                    lethal[i] = True
                mat[i][j] = evaluate(info, st[0], st[1], st[2], st[3], st[4])

        alpha = 0.38 if desperate else (0.58 if proj_diff > 20 else 0.50)
        scores_1 = []
        worst_j = [0] * k_cnt
        best_w_j = max(range(m_cnt), key=lambda j: opp_w[j])

        for i in range(k_cnt):
            row = mat[i]
            wj = 0
            mn = row[0]
            exp_v = 0.0
            for j in range(m_cnt):
                v = row[j]
                if v < mn:
                    mn = v
                    wj = j
                exp_v += opp_w[j] * v
            worst_j[i] = wj
            sc = alpha * mn + (1.0 - alpha) * exp_v
            if lethal[i]:
                sc -= 2_000_000.0
            scores_1.append((sc, i))

        scores_1.sort(reverse=True)
        best_idx = scores_1[0][1]

        # 2-Ply Continuation Rollout for Top-5 Candidates (includes hold/eco/aggressive followups!)
        if rem_turns > 1 and clock_rem > 0.30 and time.perf_counter() < deadline:
            top_k = [idx for _, idx in scores_1[:5]]
            if min(mat[best_idx]) < 500_000.0:
                best_final = -1e18
                for idx in top_k:
                    if time.perf_counter() > deadline:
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

                    v2_list = []
                    for j in eval_js:
                        st1 = states_1[idx][j]
                        ow1, tr1, pts1, t1, w1 = st1
                        if w1 is not None:
                            v2_list.append((j, mat[idx][j]))
                            continue
                        opp2_list = [
                            build_plan(info, opp, ow1, tr1, pts1, t1, FAST_BALANCED),
                            build_plan(info, opp, ow1, tr1, pts1, t1, FAST_AGGRO),
                        ]
                        my2_profs = (FAST_BALANCED, FAST_HOLD, FAST_AGGRO)
                        best_my2 = -1e18
                        seen_my2 = set()
                        for mp in my2_profs:
                            if time.perf_counter() > deadline and best_my2 > -1e17:
                                break
                            my2 = build_plan(info, me, ow1, tr1, pts1, t1, mp)
                            mk = _canon_key(my2)
                            if mk in seen_my2:
                                continue
                            seen_my2.add(mk)
                            vals_o = []
                            for o2 in opp2_list:
                                if me == 0:
                                    s2 = sim_step(info, ow1, tr1, pts1, t1, my2, o2)
                                else:
                                    s2 = sim_step(info, ow1, tr1, pts1, t1, o2, my2)
                                vals_o.append(evaluate(info, s2[0], s2[1], s2[2], s2[3], s2[4]))
                            v_m = 0.58 * min(vals_o) + 0.42 * max(vals_o)
                            if v_m > best_my2:
                                best_my2 = v_m
                        v2_list.append((j, best_my2))

                    s1_val = next(s for s, k_i in scores_1 if k_i == idx)
                    if v2_list:
                        mn2 = min(v for _, v in v2_list)
                        avg2 = sum(v for _, v in v2_list) / len(v2_list)
                        s2_val = alpha * mn2 + (1.0 - alpha) * avg2
                        if lethal[idx]:
                            s2_val -= 2_000_000.0
                        comb = 0.32 * s1_val + 0.68 * s2_val
                    else:
                        comb = s1_val

                    if comb > best_final:
                        best_final = comb
                        best_idx = idx

        chosen_orders = my_cands[best_idx][1]
        self.prev_state = (list(owner), list(troops), list(points), turn, chosen_orders, opp_plans_raw)
        return chosen_orders
