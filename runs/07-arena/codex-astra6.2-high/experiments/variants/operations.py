"""Direct the army towards a single objective over consecutive turns."""

from heapq import heappop, heappush


from defense import insure


def objectives(pos):
    b = pos.board
    targets = []
    best_neutral = []
    for v in pos.targets:
        friendly = sum(pos.troops[u] for u in pos.sources[v])
        distance = b.dist[pos.enemy_home][v]
        value = pos.worth[v] + 8 / (1 + distance)
        if pos.owner[v] < 0:
            best_neutral.append((value + 1.2 * pos.depth[v] - 0.35 * pos.troops[v], v))
        else:
            targets.append((value + 0.16 * (friendly - pos.troops[v]), v))
    goals = [pos.enemy_home]
    goals.extend(v for _, v in sorted(targets, reverse=True)[:3])
    goals.extend(v for _, v in sorted(best_neutral, reverse=True)[:2])
    # Holding a border town for one turn can concentrate several smaller
    # armies and unlock an attack which is currently underfunded.
    staging = [v for v in pos.mine if pos.hostile[v] and v != pos.home]
    if staging:
        goals.append(
            max(staging, key=lambda v: pos.worth[v] + min(20, pos.hostile[v]) * 0.22)
        )
    return list(dict.fromkeys(goals))


def operation(pos, goal):
    b = pos.board
    owner = pos.owner
    side = pos.side
    troops = pos.troops
    price = []
    for v in b.nodes:
        if owner[v] == side:
            cost = 1.0
        elif owner[v] < 0:
            cost = 1.0 + troops[v] * 0.105
        else:
            cost = 1.45 + (troops[v] + 0.35 * pos.hostile[v]) * 0.085
        price.append(cost)
    distance = [float("inf")] * b.n
    hop = list(b.nodes)
    distance[goal] = 0
    queue = [(0, goal)]
    while queue:
        d, v = heappop(queue)
        if d > distance[v]:
            continue
        d += price[v]
        for u in b.adj[v]:
            if d < distance[u]:
                distance[u] = d
                hop[u] = v
                heappush(queue, (d, u))
    left = troops.copy()
    moves = []
    is_attack = owner[goal] != side
    # Buy an affordable side town out of the rear, keeping the main wave
    # intact when it is close enough to contest the objective.
    investments = []
    for v in pos.targets:
        if owner[v] < 0 and pos.hostile[v] == 0:
            merit = (b.value[v] + 0.33 * pos.depth[v]) / (troops[v] + 1)
            investments.append((merit, v))
    for merit, v in sorted(investments, reverse=True):
        if merit < 0.135:
            break
        need = troops[v] + 1
        donors = [
            u
            for u in pos.sources[v]
            if not pos.hostile[u] and (hop[u] == v or distance[u] >= 2.5)
        ]
        if sum(left[u] for u in donors) < need:
            continue
        for u in sorted(donors, key=left.__getitem__, reverse=True):
            q = min(left[u], need)
            if q:
                moves.append((u, v, q))
                left[u] -= q
                need -= q
            if not need:
                break
    for u in pos.mine:
        v = hop[u]
        if u == v or not left[u]:
            continue
        threat = pos.hostile[u]
        if owner[v] == 1 - side:
            threat = max(0, threat - troops[v])
        reserve = int(threat * (0.45 if is_attack else 0.70))
        q = left[u] - reserve
        if q > 0:
            moves.append((u, v, q))
    return insure(pos, moves)
