"""Phase-aware strategic state evaluator for Duanliang.

Evaluates a post-turn state from the perspective of `info.me`, incorporating:
- Terminal victory/loss & guaranteed 1-step base-kill / base-death detection
- Exact scoreboard + horizon-scaled supplied income + win-margin urgency
- Supplied vs unsupplied troops, positional value, cap-overflow waste
- 1-step and 2-step base threat/pressure
- Exact 1-node supply-cut vulnerability & offensive cut staging
- Exposed border risk (anti-bait discipline)
"""
from sim import cut_impacts_single, supplied_mask


def evaluate(info, owner, troops, points, turn, winner):
    me = info.me
    opp = info.opp
    if winner is not None:
        if winner == me:
            return 1_000_000.0 - turn * 100.0
        if winner == opp:
            return -1_000_000.0 + turn * 100.0
        return 0.0

    n = info.n
    val = info.val
    adj = info.adj
    adj_mask = info.adj_mask
    cap = info.cap
    my_base = info.my_base
    en_base = info.en_base
    dist_en = info.dist_en
    dist_my = info.dist_my
    rem = max(0, info.turns - turn)

    # 1. Ownership & supply bitmasks
    my_mask = 0
    en_mask = 0
    for i, o in enumerate(owner):
        if o == me:
            my_mask |= 1 << i
        elif o == opp:
            en_mask |= 1 << i
    my_fed = supplied_mask(my_mask, my_base, adj_mask)
    en_fed = supplied_mask(en_mask, en_base, adj_mask)

    # 2. Aggregate income, troops, cap waste, positional forwardness
    my_inc = 0
    en_inc = 0
    my_fed_tr = 0
    en_fed_tr = 0
    my_starve_tr = 0
    en_starve_tr = 0
    cap_pen = 0.0
    pos_score = 0.0
    my_nodes = 0
    en_nodes = 0

    for i in range(n):
        o = owner[i]
        if o < 0:
            continue
        t = troops[i]
        v = val[i]
        bit = 1 << i
        if o == me:
            my_nodes += 1
            if my_fed & bit:
                my_inc += v
                my_fed_tr += t
                if t > cap - v:
                    # Small waste penalty for capping growth on non-frontline nodes
                    cap_pen -= min(v, t - (cap - v)) * 0.45
                # Forward troop value: troops closer to enemy base / center are more useful
                pos_score += t * (0.045 * max(0, 10 - dist_en[i]))
            else:
                my_starve_tr += t
        else:
            en_nodes += 1
            if en_fed & bit:
                en_inc += v
                en_fed_tr += t
                if t > cap - v:
                    cap_pen += min(v, t - (cap - v)) * 0.45
                pos_score -= t * (0.045 * max(0, 10 - dist_my[i]))
            else:
                en_starve_tr += t

    # 3. Dynamic phase weights
    # Income weight scales smoothly with remaining turns (compounding early, exact late)
    w_inc = min(float(rem), 16.0) + (2.5 if rem > 20 else 0.0)
    # Troop weight is strong early/mid, decays smoothly near turn 100
    if rem <= 1:
        w_tr = 0.25
    elif rem <= 12:
        w_tr = 0.45 + 0.10 * rem
    else:
        w_tr = 1.65
    # Point weight: exact 1.0 early, increases slightly late so scoreboard dominates
    w_pts = 1.0 if rem > 25 else (1.35 if rem > 10 else 1.85)

    pt_diff = points[me] - points[opp]
    inc_diff = my_inc - en_inc
    proj_diff = pt_diff + inc_diff * rem

    score = (
        pt_diff * w_pts
        + inc_diff * w_inc
        + (my_fed_tr - en_fed_tr) * w_tr
        + (my_starve_tr - en_starve_tr) * (w_tr * 0.42)
        + (my_nodes - en_nodes) * (1.2 if rem > 10 else 0.3)
        + cap_pen
        + pos_score * (0.35 if rem > 8 else 0.15)
    )

    # Desperation / protection multiplier based on projected score in mid-late game
    desp_mult = 1.0
    if rem <= 45 and proj_diff < -15:
        desp_mult = min(2.8, 1.0 + (-proj_diff) / max(20.0, rem * 1.5))

    # 4. Exact 1-step & 2-step Base Safety and Kill Potential
    en_adj_mb = 0
    my_adj_mb = 0
    for v in adj[my_base]:
        ov = owner[v]
        if ov == opp:
            en_adj_mb += troops[v]
        elif ov == me:
            my_adj_mb += troops[v]
    mb_tr = troops[my_base]

    my_adj_eb = 0
    en_adj_eb = 0
    for v in adj[en_base]:
        ov = owner[v]
        if ov == me:
            my_adj_eb += troops[v]
        elif ov == opp:
            en_adj_eb += troops[v]
    eb_tr = troops[en_base]

    we_forced_kill = (my_adj_eb > eb_tr + en_adj_eb)
    en_forced_kill = (en_adj_mb > mb_tr + my_adj_mb)

    if en_forced_kill and not we_forced_kill:
        return -450_000.0 + score
    if we_forced_kill and not en_forced_kill:
        return 420_000.0 + score
    if we_forced_kill and en_forced_kill:
        return (200_000.0 if pt_diff > 0 else (-200_000.0 if pt_diff < 0 else 0.0)) + score

    # 1-step base pressure (non-forced)
    if en_adj_mb > 0:
        if en_adj_mb > mb_tr:
            # Enemy can kill our base if we don't pull adjacent defenders back!
            deficit = en_adj_mb - mb_tr
            score -= 55.0 + deficit * 16.0
        else:
            # Enemy is right next to our base; mild danger penalty
            score -= en_adj_mb * 1.2

    if my_adj_eb > 0:
        if my_adj_eb > eb_tr:
            surplus = my_adj_eb - eb_tr
            score += (50.0 + surplus * 14.0) * desp_mult
        else:
            score += my_adj_eb * 1.1 * desp_mult

    # 2-step base threat & pressure
    en_2step_mb = 0
    for v in adj[my_base]:
        if owner[v] == opp:
            continue
        en_to_v = 0
        for w in adj[v]:
            if owner[w] == opp:
                en_to_v += troops[w]
        if en_to_v > troops[v]:
            en_2step_mb += en_to_v - troops[v] + val[v]
    if en_2step_mb > mb_tr + my_adj_mb // 2:
        score -= (en_2step_mb - mb_tr - my_adj_mb // 2) * 3.8

    my_2step_eb = 0
    for v in adj[en_base]:
        if owner[v] == me:
            continue
        my_to_v = 0
        for w in adj[v]:
            if owner[w] == me:
                my_to_v += troops[w]
        if my_to_v > troops[v]:
            my_2step_eb += my_to_v - troops[v] + val[v]
    if my_2step_eb > eb_tr + en_adj_eb // 2:
        score += (my_2step_eb - eb_tr - en_adj_eb // 2) * 3.2 * desp_mult

    # 5. Exact 1-node Supply-Cut Vulnerability & Offensive Cut Potential
    if rem > 1:
        # My vulnerable cut points
        my_cuts = cut_impacts_single(my_mask, my_fed, my_base, troops, val, adj_mask)
        for k, (cv, ct, cn, kn) in my_cuts.items():
            en_atk = 0
            my_help = 0
            for v in adj[k]:
                ov = owner[v]
                if ov == opp:
                    en_atk += troops[v]
                elif ov == me:
                    my_help += troops[v]
            if en_atk == 0:
                continue
            cut_dmg = cv * min(rem, 6) * 0.95 + ct * 0.38 + kn * 2.5
            if en_atk > troops[k] + my_help:
                # Unstoppable cut next turn!
                score -= cut_dmg * 1.15
            elif en_atk > troops[k]:
                # Cuttable unless we reinforce next turn
                ratio = (en_atk - troops[k]) / max(1.0, float(en_atk))
                score -= cut_dmg * (0.40 + 0.45 * ratio)

        # Enemy vulnerable cut points
        en_cuts = cut_impacts_single(en_mask, en_fed, en_base, troops, val, adj_mask)
        for k, (cv, ct, cn, kn) in en_cuts.items():
            my_atk = 0
            en_help = 0
            for v in adj[k]:
                ov = owner[v]
                if ov == me:
                    my_atk += troops[v]
                elif ov == opp:
                    en_help += troops[v]
            if my_atk == 0:
                continue
            cut_dmg = cv * min(rem, 6) * 0.95 + ct * 0.38 + kn * 2.5
            if my_atk > troops[k] + en_help:
                score += cut_dmg * 0.95 * desp_mult
            elif my_atk > troops[k]:
                ratio = (my_atk - troops[k]) / max(1.0, float(my_atk))
                score += cut_dmg * (0.30 + 0.35 * ratio) * desp_mult

        # 6. Exposed weak border risk (discourages getting baited on contested neutrals)
        # Only count small penalty for cheap-recapture vulnerability on non-cut nodes
        for i in range(n):
            o = owner[i]
            if o == me and i != my_base:
                en_atk = 0
                for v in adj[i]:
                    if owner[v] == opp:
                        en_atk += troops[v]
                if en_atk > troops[i] and troops[i] <= 6:
                    # Cheaply recapturable node
                    score -= (val[i] * 1.1 + troops[i] * 0.35) * min(1.0, (en_atk - troops[i]) / 6.0)
            elif o == opp and i != en_base:
                my_atk = 0
                for v in adj[i]:
                    if owner[v] == me:
                        my_atk += troops[v]
                if my_atk > troops[i] and troops[i] <= 6:
                    score += (val[i] * 0.9 + troops[i] * 0.25) * min(1.0, (my_atk - troops[i]) / 6.0)

    # 7. Early-game strategic control of central/high-value/corridor nodes
    if turn < 25:
        early_w = (25 - turn) / 25.0
        for i in range(n):
            o = owner[i]
            if o < 0:
                continue
            # Reward owning nodes near the midline (dist_my ~= dist_en) and corridors
            if info.on_corridor[i]:
                bonus = (0.7 + 0.4 * val[i]) * early_w
                if o == me:
                    score += bonus
                else:
                    score -= bonus

    return score
