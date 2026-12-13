"""Production scheduling by beam search with deferred routing."""

from time import perf_counter


def schedule(g, o, t, width, horizon, deadline):
    # One bit per soldier. pools[i] = soldiers which *could* reach i now,
    # without committing them to any destination until a capture needs them.
    v, adj, nodes = g.v, g.adj, g.nodes
    owned = tuple(i for i in nodes if o[i] == 0)
    free = [i for i in nodes if o[i] == -1]
    pools = [0] * len(v)
    bit = 1
    mask = income = 0
    for i in owned:
        pools[i] = (bit << t[i]) - bit
        bit <<= t[i]
        mask |= 1 << i
        income += v[i]
    start = pools.copy()
    # Heuristic value of claimed territory. More valuable near the middle,
    # but don't count on taking the opponent's backfield for free.
    d = g.dist
    enemy = [i for i in nodes if o[i] == 1]
    eta = [min(d[i][j] for j in enemy) for i in nodes]
    bonus = [0.0] * len(v)
    for i in free:
        gap = d[-1][i] - d[0][i]
        bonus[i] = (1.3 if abs(gap) <= 1 else 0.0) + 0.18 * len(adj[i]) - 0.48 * t[i]
    beam = [(0, mask, owned, pools, bit, income, 0.0, ())]
    for step in range(1, horizon + 1):
        candidates = []
        left = horizon - step
        weight = 3.6 + 0.37 * left
        for _, mask, owned, pools, bit, inc, score, path in beam:
            avail = [0] * len(v)
            for i in owned:
                a = pools[i]
                avail[i] |= a
                for j in adj[i]:
                    avail[j] |= a
            # Simultaneous captures use disjoint sets of soldiers. Give priority
            # to recent production; earlier soldiers have more routing options.
            ops = []
            for j in free:
                if mask >> j & 1 or avail[j].bit_count() <= t[j]:
                    continue
                if eta[j] < step and d[0][j] - d[-1][j] > 1:
                    continue
                b = bonus[j]
                if eta[j] <= step + 1 and d[0][j] >= d[-1][j]:
                    b -= 0.85 * (1 + step - eta[j])
                ops.append((j, b))
            options = [((), 0, 0, 0, 0.0)]
            for j, b in ops:
                for js, spent, taken, gain, bn in options[:]:
                    if len(js) >= 3:
                        continue
                    a = avail[j] & ~spent
                    if a.bit_count() <= t[j]:
                        continue
                    remain = a
                    for k in range(t[j] + 1):
                        remain ^= 1 << (remain.bit_length() - 1)
                    options.append(
                        (
                            js + ((j, a ^ remain),),
                            spent | (a ^ remain),
                            taken | 1 << j,
                            gain + v[j],
                            bn + b,
                        )
                    )
            for js, spent, taken, gain, bn in options:
                new = owned + tuple(j for j, _ in js)
                prod = inc + gain
                score2 = score + prod + bn
                # An extra soldier survives the battle at each newly taken node.
                nxt = [0] * len(v)
                p = bit
                for i in new:
                    q = p << (v[i] + ((taken >> i) & 1))
                    nxt[i] = (avail[i] & ~spent) | (q - p)
                    p = q
                rank = score2 + weight * prod + 0.35 * len(new)
                candidates.append((rank, mask | taken, new, nxt, p, prod, score2, path + (js,)))
        candidates.sort(key=lambda c: c[0], reverse=True)
        beam = []
        count = {}
        for c in candidates:
            key = c[1]
            cnt = count.get(key, 0)
            if cnt < 3:
                beam.append(c)
                count[key] = cnt + 1
                if len(beam) >= width:
                    break
        if perf_counter() >= deadline:
            break
    # Reconstruct the first hop of each reservation by following the known
    # ownership schedule backwards through time. Unreserved armies are free.
    # A self edge in this list means "reserve but do not move". It will
    # be consumed by the policy and never sent to the judge.
    path = beam[0][-1]
    when = [0 if o[i] == 0 else 999 for i in nodes]
    orders = []
    for step, js in enumerate(path, 1):
        for j, used in js:
            when[j] = step
            slots = (j,)
            for k in range(step - 1, 0, -1):
                poss = set()
                for a in slots:
                    if when[a] <= k:
                        poss.add(a)
                    for b in adj[a]:
                        if when[b] <= k:
                            poss.add(b)
                slots = poss
            for i in nodes:
                n = (start[i] & used).bit_count()
                if n:
                    dest = min(
                        (a for a in (i, *adj[i]) if a in slots),
                        key=lambda a: (d[j][a], a == i, d[-1][a]),
                    )
                    orders.append((i, dest, n))
    return orders
