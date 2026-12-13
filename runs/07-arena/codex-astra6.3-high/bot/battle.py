"""双方同时下令的短程推演。内部使用 0、1 两方的原始编号。"""


def prepare(troops, orders):
    """预先扣除出兵，合并同向调动，供多个对手方案复用。"""
    flow = {}
    delta = [0] * len(troops)
    for u, v, n in orders:
        flow[u, v] = flow.get((u, v), 0) + n
        delta[u] -= n
        delta[v] += n
    return flow, delta


def step(board, owner, troops, first, second):
    f0, d0 = first
    f1, d1 = second
    forces = [x - y for x, y in zip(d0, d1)]
    # 相向抵消既减少对方的到达量，也减少己方的到达量。
    for (u, v), n in f0.items():
        rev = f1.get((v, u))
        if rev:
            loss = min(rev, n)
            forces[u] += loss
            forces[v] -= loss
    new = owner.copy()
    army = troops.copy()
    for i, p in enumerate(owner):
        if p == -1:
            if not d0[i] and not d1[i]:
                continue
            # 中立点不能出兵，因此没有对应的反向遭遇。
            a, b, guard = d0[i], d1[i], troops[i]
            if a > guard and a > b:
                new[i] = 0
                army[i] = a - max(guard, b)
            elif b > guard and b > a:
                new[i] = 1
                army[i] = b - max(guard, a)
            else:
                army[i] = max(0, guard - max(a, b))
        else:
            net = forces[i] + (troops[i] if p == 0 else -troops[i])
            if net:
                new[i] = int(net < 0)
            army[i] = abs(net)

    lost = [new[base] != p for p, base in enumerate(board.bases)]
    if any(lost):
        return new, army, (0, 0), lost

    supply = [False] * len(new)
    income = [0, 0]
    for p, base in enumerate(board.bases):
        queue = [base]
        supply[base] = True
        for u in queue:
            income[p] += board.value[u]
            if army[u] < board.cap:
                army[u] = min(board.cap, army[u] + board.value[u])
            for v in board.adj[u]:
                if not supply[v] and new[v] == p:
                    supply[v] = True
                    queue.append(v)
    for i, p in enumerate(new):
        if p >= 0 and not supply[i]:
            army[i] = army[i] * 4 // 5
            if army[i] == 0:
                new[i] = -1
    return new, army, income, None


def score(board, outcome, gap, remaining):
    """以 0 方为正。终局按胜负，非终局按战力、产能与下一轮威胁评分。"""
    owner, army, income, lost = outcome
    gap += income[0] - income[1]
    if lost or remaining == 0:
        if lost and lost[0] != lost[1]:
            return 10000 if lost[1] else -10000
        return 10000 if gap > 0 else -10000 if gap < 0 else 0

    advantage = income[0] - income[1]
    pressure = 0.0
    for u in board.empty:
        p = owner[u]
        if p < 0:
            continue
        if all(owner[v] != 1 - p for v in board.adj[u]):
            pressure += (1 - 2 * p) * 6 * board.value[u]
    material = 0
    for u, p in enumerate(owner):
        if p < 0:
            continue
        sign = 1 - p * 2
        material += sign * army[u]
        attack = 0
        defense = army[u]
        for v in board.adj[u]:
            if owner[v] == 1 - p:
                attack += army[v]
            elif owner[v] == p:
                defense += army[v]
        if not attack:
            continue
        if u == board.bases[p]:
            if attack > defense:
                pressure -= sign * 400
            else:
                pressure -= sign * 30 * attack / (defense + 1)
        risk = min(1, attack / (defense + 1))
        pressure -= sign * risk * (board.value[u] + 0.7) * 3.0
        if attack > defense:
            pressure -= sign * (board.value[u] + 0.7) * 2.5
    if remaining < 8:
        forecast = gap + advantage * remaining
        return forecast * 4 + pressure * 0.35 + 0.1 * material
    return 5.5 * advantage + material + pressure
