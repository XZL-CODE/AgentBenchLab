"""Concentrate the rear army and stage at defended crossings."""

from collections import deque


def march(pos, pressure=1.0):
    b = pos.board
    side = pos.side
    owner = pos.owner
    troops = pos.troops
    home = pos.home
    enemy_home = pos.enemy_home
    left = troops.copy()
    gain = [0] * b.n
    moves = []
    reserve = [0] * b.n
    for u in pos.mine:
        if u == home:
            reserve[u] = min(left[u], pos.hostile[u])
        else:
            reserve[u] = min(left[u], int(pos.hostile[u] * 0.52))
    merit = [0.0] * b.n
    fronts = []
    for v in pos.targets:
        sources = pos.sources[v]
        capacity = sum(troops[u] for u in sources)
        defenders = troops[v] + 0.46 * pos.hostile[v]
        preference = pos.worth[v] + 1.4 * pos.depth[v]
        if owner[v] >= 0:
            preference = pressure * (
                pos.worth[v] + 6 + 20 / max(1, b.dist[v][enemy_home])
            )
        if v == enemy_home:
            preference += 16
            if capacity > defenders:
                preference += 70
        merit[v] = preference / (5 + defenders**0.66)
        advantage = (4 + capacity) / (4 + defenders)
        fronts.append((merit[v] * min(1.35, advantage), v))
    fronts.sort(reverse=True)
    for _, v in fronts:
        neutral = owner[v] < 0
        sources = pos.sources[v]
        donors = []
        for u in sources:
            keep = reserve[u]
            if not neutral:
                keep = max(0, keep - troops[v])
            if left[u] > keep:
                donors.append((left[u] - keep, u))
        capacity = sum(q for q, _ in donors)
        need = troops[v] + 1
        if not neutral:
            need += int(pos.hostile[v] * (0.52 / pressure))
        if capacity < need:
            continue
        if not neutral or pos.hostile[v]:
            need = capacity
        for q, u in sorted(donors, reverse=True):
            send = min(q, need)
            moves.append((u, v, send))
            left[u] -= send
            gain[v] += send
            need -= send
            if not need:
                break
    # The front being assembled can be worth reinforcing even while it is
    # still too small to attack. The field crosses friendly roads only.
    queue = deque()
    field = [0.0] * b.n
    hop = list(b.nodes)
    for _, v in fronts:
        weight = merit[v]
        if owner[v] < 0 and gain[v] > troops[v]:
            weight *= 0.25 + 0.16 * min(3, pos.depth[v])
        for u in pos.sources[v]:
            if field[u] < weight:
                field[u] = weight
                hop[u] = v
                queue.append(u)
    for u in pos.mine:
        nearby = pos.hostile[u]
        if not nearby:
            continue
        risk = (1.1 + 0.10 * pos.worth[u]) * min(2, nearby / (3 + left[u]))
        if u == home:
            risk *= 3.0
        if risk > field[u]:
            hop[u] = u
            field[u] = risk
            queue.append(u)
    while queue:
        v = queue.popleft()
        score = 0.81 * field[v]
        for u in pos.sources[v]:
            if score > field[u]:
                field[u] = score
                hop[u] = v
                queue.append(u)
    for u in pos.mine:
        v = hop[u]
        if u == v:
            continue
        send = left[u] - reserve[u]
        if owner[v] == 1 - side:
            send = left[u] - max(0, reserve[u] - troops[v])
            if gain[v] + send <= troops[v] + pos.hostile[v] * 0.5 and left[u] < 38:
                continue
        if send > 0:
            moves.append((u, v, send))
    return moves
