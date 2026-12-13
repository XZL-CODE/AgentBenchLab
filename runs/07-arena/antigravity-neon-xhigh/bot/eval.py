"""Phase-aware strategic state evaluator for Duanliang (v6).

Accepts optional precomputed (m0, m1, fed0, fed1) bitmasks from `sim_step_masks`
to avoid redundant `supplied_mask` BFS passes (~30% faster).
"""
from sim import cut_impacts_single, expand_adj_mask, supplied_mask


def evaluate(info, owner, troops, points, turn, winner, masks=None):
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

    # 1. Reuse precomputed ownership & supply bitmasks when provided!
    if masks is not None:
        m0, m1, fed0, fed1 = masks
        if me == 0:
            my_mask, en_mask, my_fed, en_fed = m0, m1, fed0, fed1
        else:
            my_mask, en_mask, my_fed, en_fed = m1, m0, fed1, fed0
    else:
        my_mask = 0
        en_mask = 0
        for i, o in enumerate(owner):
            if o == me:
                my_mask |= 1 << i
            elif o == opp:
                en_mask |= 1 << i
        my_fed = supplied_mask(my_mask, my_base, adj_mask)
        en_fed = supplied_mask(en_mask, en_base, adj_mask)

    # 2. Aggregate income, troops, quiet-node cap waste, positional forwardness
    my_inc = 0
    en_inc = 0
    my_fed_tr = 0
    en_fed_tr = 0
    my_starve_tr = 0
    en_starve_tr = 0
    cap_pen = 0.0
    pos_score = 0.0
    my_nodes = my_mask.bit_count()
    en_nodes = en_mask.bit_count()
    eb_bit = 1 << en_base
    mb_bit = 1 << my_base
    en_or_eb = en_mask | eb_bit
    my_or_mb = my_mask | mb_bit

    m = my_mask
    while m:
        bit = m & -m
        m ^= bit
        i = bit.bit_length() - 1
        t = troops[i]
        v = val[i]
        if my_fed & bit:
            my_inc += v
            my_fed_tr += t
            if t > cap - v and i != my_base and not (adj_mask[i] & en_or_eb):
                cap_pen -= min(v, t - (cap - v)) * 0.45
            d = 10 - dist_en[i]
            if d > 0:
                pos_score += t * (0.045 * d)
        else:
            my_starve_tr += t

    m = en_mask
    while m:
        bit = m & -m
        m ^= bit
        i = bit.bit_length() - 1
        t = troops[i]
        v = val[i]
        if en_fed & bit:
            en_inc += v
            en_fed_tr += t
            if t > cap - v and i != en_base and not (adj_mask[i] & my_or_mb):
                cap_pen += min(v, t - (cap - v)) * 0.45
            d = 10 - dist_my[i]
            if d > 0:
                pos_score -= t * (0.045 * d)
        else:
            en_starve_tr += t

    # 3. Dynamic phase weights
    w_inc = min(float(rem), 16.0) + (2.5 if rem > 20 else 0.0)
    if rem <= 1:
        w_tr = 0.25
    elif rem <= 12:
        w_tr = 0.45 + 0.10 * rem
    else:
        w_tr = 1.65
    w_pts = 1.0 if rem > 25 else (1.35 if rem > 10 else 1.85)

    pt_diff = points[me] - points[opp]
    inc_diff = my_inc - en_inc
    proj_diff = pt_diff + inc_diff * rem

    must_kill_base = False
    desp_mult = 1.0
    if rem <= 45 and proj_diff < -15:
        desp_mult = min(3.0, 1.0 + (-proj_diff) / max(20.0, rem * 1.5))
    if rem <= 30 and (pt_diff + info.total_val * rem <= 0 or (rem <= 20 and proj_diff < -max(35, rem * 3.5))):
        must_kill_base = True
        desp_mult = 5.5

    score = (
        pt_diff * (w_pts * (0.35 if must_kill_base else 1.0))
        + inc_diff * w_inc
        + (my_fed_tr - en_fed_tr) * w_tr
        + (my_starve_tr - en_starve_tr) * (w_tr * 0.42)
        + (my_nodes - en_nodes) * (1.2 if rem > 10 else 0.3)
        + cap_pen
        + pos_score * (0.90 if must_kill_base else (0.35 if rem > 8 else 0.15))
    )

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

    if en_adj_mb > 0:
        if en_adj_mb > mb_tr:
            deficit = en_adj_mb - mb_tr
            score -= 55.0 + deficit * 16.0
        else:
            score -= en_adj_mb * 1.2

    if my_adj_eb > 0:
        if my_adj_eb > eb_tr:
            surplus = my_adj_eb - eb_tr
            score += (50.0 + surplus * 14.0) * desp_mult
        else:
            score += my_adj_eb * 1.1 * desp_mult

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

    # 5. Fast Frontier-Filtered 1-node Supply-Cut Vulnerability & Opportunity
    if rem > 1:
        en_nb_mask = expand_adj_mask(en_mask, adj_mask)
        my_nb_mask = expand_adj_mask(my_mask, adj_mask)

        my_border_fed = my_fed & en_nb_mask
        if my_border_fed:
            my_cuts = cut_impacts_single(my_mask, my_fed, my_base, troops, val, adj_mask, target_mask=my_border_fed)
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
                    score -= cut_dmg * 1.15
                elif en_atk > troops[k]:
                    ratio = (en_atk - troops[k]) / max(1.0, float(en_atk))
                    score -= cut_dmg * (0.40 + 0.45 * ratio)

        en_border_fed = en_fed & my_nb_mask
        if en_border_fed:
            en_cuts = cut_impacts_single(en_mask, en_fed, en_base, troops, val, adj_mask, target_mask=en_border_fed)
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

        # 6. Exposed weak border risk (bitmask border loop)
        mb_chk = my_mask & en_nb_mask & ~mb_bit
        while mb_chk:
            lsb = mb_chk & -mb_chk
            mb_chk ^= lsb
            i = lsb.bit_length() - 1
            ti = troops[i]
            if ti <= 6:
                en_atk = 0
                for v in adj[i]:
                    if owner[v] == opp:
                        en_atk += troops[v]
                if en_atk > ti:
                    score -= (val[i] * 1.1 + ti * 0.35) * min(1.0, (en_atk - ti) / 6.0)

        eb_chk = en_mask & my_nb_mask & ~eb_bit
        while eb_chk:
            lsb = eb_chk & -eb_chk
            eb_chk ^= lsb
            i = lsb.bit_length() - 1
            ti = troops[i]
            if ti <= 6:
                my_atk = 0
                for v in adj[i]:
                    if owner[v] == me:
                        my_atk += troops[v]
                if my_atk > ti:
                    score += (val[i] * 0.9 + ti * 0.25) * min(1.0, (my_atk - ti) / 6.0)

    # 7. Early-game strategic control of central/corridor nodes
    if turn < 25:
        early_w = (25 - turn) / 25.0
        on_corr = info.on_corridor
        m = my_mask
        while m:
            bit = m & -m
            m ^= bit
            i = bit.bit_length() - 1
            if on_corr[i]:
                score += (0.7 + 0.4 * val[i]) * early_w
        m = en_mask
        while m:
            bit = m & -m
            m ^= bit
            i = bit.bit_length() - 1
            if on_corr[i]:
                score -= (0.7 + 0.4 * val[i]) * early_w

    return score
