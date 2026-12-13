"""Material, access to production, and projected pressure within two moves."""


def features(board, owner, troops, points, remaining, fed=None):
    n = board.n
    values = board.value
    near = [[0] * n, [0] * n]
    extended = [[0.0] * n, [0.0] * n]
    if fed is None:
        fed = [False] * n
        for p, home in enumerate(board.base):
            if owner[home] != p:
                continue
            stack = [home]
            fed[home] = True
            while stack:
                u = stack.pop()
                for v in board.adj[u]:
                    if owner[v] == p and not fed[v]:
                        fed[v] = True
                        stack.append(v)
    for u, p in enumerate(owner):
        if p >= 0:
            q = troops[u]
            for v in board.adj[u]:
                near[p][v] += q
    for u, p in enumerate(owner):
        if p >= 0:
            support = 0.50 * near[p][u] + (2 * values[u] if fed[u] else 0)
            for v in board.adj[u]:
                # An army cannot reinforce itself via a two-step round trip.
                extended[p][v] += support - (0.5 * troops[v] if owner[v] == p else 0)
    side = [[0.0] * 19 for _ in (0, 1)]
    for u, p in enumerate(owner):
        if p < 0:
            a = near[0][u] + extended[0][u]
            z = near[1][u] + extended[1][u]
            guard = troops[u]
            side[0][10] += values[u] * (a - z) / (6 + 2 * guard + a + z)
            side[0][11] += (a - z) / (4 + a + z) / (2 + guard)
            continue
        f = side[p]
        q = troops[u]
        v = values[u]
        other = 1 - p
        danger = near[other][u]
        friendly = q + near[p][u]
        dist = board.dist[u][board.base[other]]
        f[0] += q
        f[1] += v if fed[u] else 0
        f[2] += 1 if fed[u] else 0
        f[3] += q / (1 + dist)
        f[4] += 1 / (1 + dist)
        f[5] += q * danger / (8 + q + danger)
        f[6] += 0 if fed[u] else q
        pressure = danger / (4 + danger + friendly)
        depth = danger + extended[other][u]
        total = 6 + depth + friendly + extended[p][u]
        f[7] += v * pressure
        f[8] += v * depth / total
        f[9] += min(18, board.cut[p][u]) * depth / total
        if u == board.base[p]:
            f[12] = danger / (4 + danger + friendly)
            f[13] = max(0, danger - friendly) / (4 + danger + friendly)
            f[14] = depth / total
            f[15] = max(0, depth - friendly - extended[p][u]) / total
        f[16] += min(1, q / 12) / (1 + dist)
        f[17] += max(0, q - 37)
        f[18] += min(8, board.cut[other][u]) / (1 + dist)
    result = [x - y for x, y in zip(*side)]
    result.append((points[0] - points[1]) / (remaining + 4))
    return result
