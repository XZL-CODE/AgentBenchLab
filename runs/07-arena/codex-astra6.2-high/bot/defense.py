"""Cover the largest possible direct attack on the capital."""


def insure(pos, moves):
    """Cover the largest direct base attack while preserving other orders."""
    home = pos.home
    enemy_force = pos.hostile[home]
    if not enemy_force:
        return moves
    grouped = {}
    for u, v, q in moves:
        grouped[u, v] = grouped.get((u, v), 0) + q
    cover = pos.troops[home]
    for (u, v), q in grouped.items():
        if v == home:
            cover += q
        elif u == home:
            cover -= q
            if pos.owner[v] == 1 - pos.side:
                cover += min(q, pos.troops[v])
    need = enemy_force - cover
    if need <= 0:
        return moves
    for v in pos.board.adj[home]:
        edge = (home, v)
        sent = grouped.get(edge, 0)
        intercept = pos.troops[v] if pos.owner[v] == 1 - pos.side else 0
        restored = min(need, max(0, sent - intercept))
        if restored:
            grouped[edge] -= restored
            need -= restored
    for u in sorted(pos.sources[home], key=pos.troops.__getitem__, reverse=True):
        if not need:
            break
        redirect = min(need, pos.troops[u] - grouped.get((u, home), 0))
        idle = pos.troops[u] - sum(grouped.get((u, v), 0) for v in pos.board.adj[u])
        divert = max(0, redirect - idle)
        for v in pos.board.adj[u]:
            if v != home and divert:
                q = min(divert, grouped.get((u, v), 0))
                if q:
                    grouped[u, v] -= q
                    divert -= q
        grouped[u, home] = grouped.get((u, home), 0) + redirect
        need -= redirect
    return [(u, v, q) for (u, v), q in grouped.items() if q]
