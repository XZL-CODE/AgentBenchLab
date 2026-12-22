"""不靠网络的两样东西：安全层（必胜一击、守住大本营），以及时间不够或出错时顶上的轻量启发式。"""


def guard(brain, owner, troops, orders, me, strike=True, defend=True):
    """按对方最坏的来兵检查一套指令，必要时改写，返回新指令。"""
    op = 1 - me
    adj, home, target = brain.adj, brain.bases[me], brain.bases[op]
    locked = set()
    if strike:
        # 相邻己方兵力超过对方大本营驻军与全部可能增援之和，不管对方怎么走都能攻下
        mine = [j for j in adj[target] if owner[j] == me]
        need = troops[target] + sum(troops[j] for j in adj[target] if owner[j] == op)
        if sum(troops[j] for j in mine) > need:
            locked = set(mine)
            orders = [o for o in orders if o[0] not in locked] + [[j, target, troops[j]] for j in mine if troops[j] > 0]
    foes = [j for j in adj[home] if owner[j] == op]
    if not defend or not foes:
        return orders

    def risk(q):
        """最坏情况下来犯兵力减去守军；大于 0 说明大本营可能失守。"""
        left, out = troops[home], {}
        for s, d, x in q:
            if s == home:
                left -= x
                out[d] = out.get(d, 0) + x
            elif d == home:
                left += x
        return sum(max(0, troops[j] - out.get(j, 0)) for j in foes) - left

    r = risk(orders)
    if r <= 0:
        return orders
    q = [list(o) for o in orders]
    near = [i for i in adj[home] if owner[i] == me and i not in locked]
    for i in near:                                   # 先用相邻据点没动用的兵
        if r > 0:
            x = min(r, troops[i] - sum(o[2] for o in q if o[0] == i))
            if x > 0:
                q.append([i, home, x])
                r = risk(q)
    for to_foe in (False, True):                     # 再收回大本营派出去的兵
        for o in q:
            if r > 0 and o[0] == home and (owner[o[1]] == op) == to_foe:
                o[2] -= o[2] if to_foe else min(o[2], r)
                r = risk(q)
    for o in list(q):                                # 最后改派相邻据点已经下令的兵
        if r > 0 and o[0] in near and o[1] != home and o[2] > 0:
            x = min(o[2], r)
            o[2] -= x
            q.append([o[0], home, x])
            r = risk(q)
    return [o for o in q if o[2] > 0] if r <= 0 else orders


def quick(brain, turn, owner, troops, me):
    """轻量启发式：留够防守，按产能与代价之比攻打，多点协同，后方兵力往前线走。约 0.2 毫秒。"""
    op, n, adj, value = 1 - me, brain.n, brain.adj, brain.value
    rem = 100 - turn
    home, target = brain.bases[me], brain.bases[op]
    dist = brain.dist
    threat = [sum(troops[j] for j in adj[i] if owner[j] == op) for i in range(n)]
    free = [0] * n
    for i in range(n):
        if owner[i] == me:
            keep = threat[i] if i == home else 0 if rem <= 2 else (3 * threat[i] + 4) // 5
            if i != home and keep > troops[i]:
                keep = troops[i] // 2
            free[i] = max(0, troops[i] - keep)
    goals = []
    for j in range(n):
        if owner[j] != me and any(owner[i] == me for i in adj[j]):
            need = max(troops[j], threat[j] // 2) + 1 if owner[j] < 0 else troops[j] + threat[j] // 2 + 1
            gain = value[j] * min(rem, 30) * (1 if owner[j] < 0 else 1.6) + (1000 if j == target else 0)
            goals.append((gain / (need + 3), j, need))
    orders = []
    for _, j, need in sorted(goals, reverse=True):
        src = sorted((i for i in adj[j] if owner[i] == me and free[i] > 0), key=lambda i: -free[i])
        if sum(free[i] for i in src) < need:
            continue
        for i in src:
            x = min(need, free[i])
            orders.append([i, j, x])
            free[i] -= x
            need -= x
            if need <= 0:
                break
    others = [j for j in range(n) if owner[j] != me]
    pot = [min((dist[i][j] + (0 if owner[j] == op else 1.5) + 0.15 * dist[target][j] for j in others), default=99)
           if owner[i] == me else 99 for i in range(n)]
    for i in range(n):
        if owner[i] == me and free[i] > 0 and not threat[i]:
            j = min((j for j in adj[i] if owner[j] == me), key=lambda j: pot[j], default=-1)
            if j >= 0 and pot[j] < pot[i] and (all(owner[k] == me for k in adj[i]) or troops[i] > 15):
                orders.append([i, j, free[i]])
    return orders
