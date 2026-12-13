"""Simultaneous order evaluation on a small matrix of strategic alternatives."""

from time import perf_counter
from policy import moves


def step(g, o, t, ma, mb):
    """Legal moves only. Return the income difference, or None on base loss."""
    n, adj, v = g.n, g.adj, g.v
    a, b = [0] * n, [0] * n
    units = t.copy()
    own = o.copy()
    roads = {}
    for i, j, x in ma:
        units[i] -= x
        a[j] += x
        if o[j] == 1:
            roads[j, i] = roads.get((j, i), 0) + x
    for i, j, x in mb:
        units[i] -= x
        if (i, j) in roads:
            lost = min(x, roads[i, j])
            x -= lost
            roads[i, j] -= lost
            a[i] -= lost
        b[j] += x
    for i, p in enumerate(o):
        x, y = a[i], b[i]
        if not (x or y):
            continue
        if p == -1:
            z = units[i]
            if x > y and x > z:
                units[i] = x - max(y, z)
                own[i] = 0
            elif y > x and y > z:
                units[i] = y - max(x, z)
                own[i] = 1
            else:
                units[i] = max(0, z - max(x, y))
        else:
            diff = x - y + (units[i] if p == 0 else -units[i])
            units[i] = abs(diff)
            if diff:
                own[i] = int(diff < 0)
    if own[0] != 0 or own[-1] != 1:
        return own, units, None
    connected = [False] * n
    connected[0] = connected[-1] = True
    q = [0, n - 1]
    for i in q:
        p = own[i]
        for j in adj[i]:
            if not connected[j] and own[j] == p:
                connected[j] = True
                q.append(j)
    net = 0
    for i, p in enumerate(own):
        if connected[i]:
            net += v[i] if p == 0 else -v[i]
            if units[i] < 40:
                units[i] = min(40, units[i] + v[i])
        elif p != -1:
            units[i] = units[i] * 4 // 5
            if units[i] == 0:
                own[i] = -1
    return own, units, net


def evaluate(g, o, t, inc, points):
    adj = g.adj
    force = 0.0
    for i, p in enumerate(o):
        if p == -1:
            continue
        attack = 0
        for j in adj[i]:
            if o[j] == 1 - p:
                attack += t[j]
        if attack:
            amount = t[i] * 1.05
            if i == 0 or i == g.goal:
                support = sum(t[j] for j in adj[i] if o[j] == p)
                amount -= 18 + max(0, attack - t[i] - support) * 8
            amount -= min(g.v[i] * 2, max(0, attack - t[i]) * 0.45)
        else:
            amount = 0.86 * t[i]
        force += amount if p == 0 else -amount
    return force + 3.1 * inc + 0.72 * points


def rollout(g, o, t, ma, mb, depth, style=0):
    delta = prev = inc = 0
    for k in range(depth):
        if k:
            ma = moves(g, o, t, 0, style)
            mb = moves(g, o, t, 1, style)
        prev = inc
        o, t, inc = step(g, o, t, ma, mb)
        if inc is None:
            if o[0] == 1 and o[-1] == 0:
                result = g.lead + delta
            else:
                result = 1 if o[-1] == 0 else -1
            return (1 if result > 0 else -1 if result < 0 else 0) * (
                3000 if k == 0 else 290 - 23 * k
            )
        delta += inc
    if g.turn + depth >= 100:
        total = g.lead + delta
        return (200 if total > 0 else -200 if total < 0 else 0) + min(50, max(-50, total))
    return evaluate(g, o, t, inc, delta) + 1.5 * prev


def variants(g, o, t, side):
    border = []
    for i, p in enumerate(o):
        if p == side:
            continue
        if any(o[j] == side for j in g.adj[i]):
            border.append(i)
    border.sort(key=lambda i: (o[i] == -1, -g.v[i], t[i]))
    opts = [(0, 0), (2, -1), (1, 1.5), (3, -5), (0, 3), (4, -5)]
    for i in border:
        opts.append((0, 0, i, 5))
        opts.append((1, -4, i, 6))
        if o[i] != -1:
            opts.append((4, -5, i, 3))
    res = []
    seen = set()
    for arg in opts:
        a = moves(g, o, t, side, *arg)
        key = tuple(sorted(a))
        if key not in seen:
            seen.add(key)
            res.append(a)
    # If the base is in danger, also consider dropping all other priorities
    # on adjacent friendly nodes. An outgoing march to an attacker cancels
    # at most its strength on the road; the excess is not available at home.
    home = g.goal if side else 0
    threat = sum(t[i] for i in g.adj[home] if o[i] == 1 - side)
    if threat:
        help_from = [i for i in g.adj[home] if o[i] == side]
        fallback = [(i, j, x) for i, j, x in res[0] if i != home and i not in help_from]
        fallback.extend((i, home, t[i]) for i in help_from if t[i])
        if tuple(sorted(fallback)) not in seen:
            res.append(fallback)

        def covers(a):
            defense = t[home]
            for i, j, x in a:
                if j == home:
                    defense += x
                if i == home:
                    defense -= x - min(x, t[j]) if o[j] == 1 - side else x
            return defense >= threat

        safe = [a for a in res if covers(a)]
        if safe:
            return safe
    return res


def choose(g, o, t, deadline):
    ours = variants(g, o, t, 0)
    if len(ours) == 1:
        return ours[0]
    theirs = variants(g, o, t, 1)
    values = [[] for _ in ours]
    active = list(range(len(ours)))

    # Hedge against the worst reply; count the default order set twice.
    def score(i):
        r = values[i]
        return 0.34 * min(r) + 0.66 * (sum(r) + r[0]) / (len(r) + 1)

    # Evaluate complete columns so that surviving actions face identical tests.
    # Recheck the most damaging opponent replies under two other continuations.
    for style, depth in [(0, 4), (3, 6), (2, 5)]:
        depth = min(depth, 100 - g.turn)
        if style:
            if len(active) > 5:
                active = sorted(active, key=score, reverse=True)[:5]
            order = sorted(range(len(theirs)), key=lambda j: sum(values[i][j] for i in active))[
                :6
            ]
        else:
            order = range(len(theirs))
        for k, j in enumerate(order):
            col = []
            for i in active:
                col.append(rollout(g, o, t, ours[i], theirs[j], depth, style))
                if perf_counter() > deadline and values[i]:
                    break
            if len(col) == len(active):
                for i, x in zip(active, col):
                    values[i].append(x)
            if perf_counter() > deadline or len(col) < len(active):
                return ours[max(active, key=score)]
            if not style and k in (2, 5, 9) and len(active) > 5:
                active = sorted(active, key=score, reverse=True)[: max(5, len(active) * 2 // 3)]
        if g.turn >= 96:
            break
    return ours[max(active, key=score)]
