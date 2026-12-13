"""Front priorities and a quick simultaneous order generator."""

from heapq import heappop, heappush


# Attack styles: 0=balanced, 1=blitz, 2=build up, 3=attrition, 4=hold except focus.
# growth changes the priority of expansion relative to existing fronts.
def moves(g, o, t, side, style=0, growth=0, focus=-1, bonus=0, reserved=()):
    v, adj, n = g.v, g.adj, g.n
    other = 1 - side
    home, goal = (g.goal, 0) if side else (0, g.goal)
    dh, dg = g.dist[home], g.dist[goal]
    left = t.copy()
    near = [[] for _ in range(n)]
    risk = [0] * n
    incoming = [0] * n
    targets, neutral, rear = [], [], []
    orders = []
    settled = set()
    for i, j, k in reserved:
        left[i] -= k
        if i != j:
            orders.append((i, j, k))
            incoming[j] += k
            if o[j] == -1:
                settled.add(j)
    for i, p in enumerate(o):
        if p != side:
            continue
        hostile = False
        for j in adj[i]:
            if o[j] == side:
                continue
            if not near[j]:
                if o[j] == other:
                    targets.append(j)
                elif j not in settled:
                    neutral.append(j)
            near[j].append(i)
            if o[j] == other:
                risk[i] += t[j]
                hostile = True
        if not hostile:
            rear.append(i)
    # Seed a multi-source shortest path field on friendly roads. Recruitment
    # comes from the rear; avoid routing a frontline garrison away from danger.
    heap = []
    field = [99.0] * n
    to = [-1] * n
    need = [0] * n
    for j in targets:
        for i in near[j]:
            cost = (
                -4.2
                - 0.35 * v[j]
                - min(2.0, 0.12 * (risk[i] - t[i]))
                - (1.6 if dh[i] <= 1 else 0)
                - (3 if j == goal else 0)
            )
            if i == home:
                cost -= 7
            if focus == j or focus == i:
                cost -= bonus
            if cost < field[i]:
                field[i] = cost
                heappush(heap, (cost, i))
    for j in neutral:
        power = sum(t[a] for a in adj[j] if o[a] == other)
        need[j] = power
        cost = 0.23 * t[j] - 1.18 * v[j] - 0.17 * len(adj[j]) - 1.85 - growth
        if power:
            cost = min(cost, -3.3 - growth * 0.35)
        if focus == j:
            cost -= bonus
        for i in near[j]:
            if cost < field[i] and (risk[i] == 0 or focus == j):
                field[i] = cost
                heappush(heap, (cost, i))
                to[i] = j
    while heap:
        dist, i = heappop(heap)
        if dist != field[i]:
            continue
        dist += 1.55
        for a in adj[i]:
            if o[a] == side and dist < field[a]:
                field[a] = dist
                to[a] = i
                heappush(heap, (dist, a))
    # Coordinated settlements; don't buy a neutral just to hand it over.
    if neutral:
        neutral.sort(
            key=lambda j: (j == focus, 1.6 * v[j] - 0.33 * t[j] + 0.16 * len(adj[j])),
            reverse=True,
        )
        for j in neutral:
            if growth <= -5 and j != focus:
                continue
            if targets and growth <= -2 and v[j] < 2 and j != focus:
                continue
            power = need[j]
            group = near[j]
            front_ok = focus == j or growth >= 3
            force = sum(left[i] for i in group if not risk[i] or front_ok)
            if force <= t[j]:
                continue
            if (
                power
                and growth < 2
                and j != focus
                and force - t[j] + v[j] < power * (1.35 if style == 2 else 0.88)
            ):
                continue
            if power and force <= power and style != 1 and focus != j:
                continue
            take = force if power or (j == focus and style == 1) else t[j] + 1
            for i in group:
                if (risk[i] and not front_ok) or not left[i]:
                    continue
                k = min(left[i], take)
                left[i] -= k
                orders.append((i, j, k))
                take -= k
                if not take:
                    break
    for i in rear:
        j = to[i]
        if j >= 0 and o[j] == side and left[i]:
            incoming[j] += left[i]
            orders.append((i, j, left[i]))
            left[i] = 0
    if targets:

        def priority(j):
            return (
                (j == goal) * 100
                + (focus == j) * bonus * 3
                + 2 * v[j]
                - 0.75 * dg[j]
                + 0.45 * (sum(left[i] for i in near[j]) - t[j])
            )

        targets.sort(key=priority, reverse=True)
        for j in targets:
            group = near[j]
            parts = []
            total = 0
            for i in group:
                if not left[i]:
                    continue
                other_risk = risk[i] - t[j] - incoming[i]
                if i != home and (style == 1 or (style == 4 and focus == j)):
                    other_risk = 0
                a = min(left[i], left[i] - other_risk)
                if a > 0:
                    parts.append((i, a))
                    total += a
            if total == 0:
                continue
            if j != goal and style != 1:
                surplus = 0
                for i, k in parts:
                    surplus += max(0, min(k, left[i] + incoming[i] + v[i] - 40))
                if style == 4:
                    threshold = 1000 if j != focus else 0
                elif style == 2:
                    threshold = t[j] + sum(t[a] for a in adj[j] if o[a] == other)
                elif style == 3:
                    threshold = 0
                else:
                    threshold = t[j]
                if total <= threshold and not surplus:
                    continue
                if total <= threshold:
                    total = surplus
            for i, k in parts:
                a = min(total, k)
                left[i] -= a
                orders.append((i, j, a))
                total -= a
                if not total:
                    break
    return orders
