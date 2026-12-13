"""在首次接敌前，搜索占领顺序并排定每批兵的行军时间。"""

from heapq import nlargest
from time import perf_counter


def extend(board, state, target, guard, horizon):
    """从目标反向找兵源。日期是已结算的回合数，日 0 可以下第一道命令。"""
    score, day, taken, spent, border, history = state
    # 同一日占领的新据点，还不能作为中转站。
    routes = [(target,)]
    seen = {target}
    sources = []
    for route in routes:
        for src in board.adj[route[0]]:
            if src in taken and src not in seen:
                seen.add(src)
                path = (src,) + route
                routes.append(path)
                sources.append((len(route), src, path))

    if not sources:
        return
    earliest = max(day, min(taken[s] + d for d, s, _ in sources))
    for finish in range(earliest, horizon + 1):
        need = guard + 1
        allocated = []
        # 先用远处的兵，保留近处的兵以便同日多路扩张。
        for distance, src, path in reversed(sources):
            departure = finish - distance
            if departure < taken[src]:
                continue
            available = 1 + (departure - taken[src] + 1) * board.value[src] - spent[src]
            if available <= 0:
                continue
            if any(taken[node] > departure + i for i, node in enumerate(path[1:-1], 1)):
                continue
            count = min(need, available)
            allocated.append((departure, path, count))
            need -= count
            if need == 0:
                break
        if need:
            continue

        new_spent = spent.copy()
        for _, path, count in allocated:
            new_spent[path[0]] += count
        new_spent[target] = 0
        new_taken = taken.copy()
        new_taken[target] = finish
        new_border = (border | board.neighbors[target]) - new_taken.keys()
        new_border &= board.zone
        gain = (horizon + 3 - finish) * board.value[target] - 0.48 * guard
        gain += board.bonus[target]
        yield (
            score + gain,
            finish,
            new_taken,
            new_spent,
            new_border,
            history + [(target, finish, allocated)],
        )
        return


def plan(board, troops, deadline, width=100):
    home = board.home
    horizon = min(16, 7 + board.dist[home][board.away])
    # 普通据点在占领当日有一名余兵和首批产出。大本营用负消耗抵消差额。
    initial = (
        0,
        0,
        {home: 0},
        {home: 1 + board.value[home] - troops[home]},
        board.neighbors[home] & board.zone,
        [],
    )
    best = initial
    beam = [initial]
    while beam and perf_counter() < deadline:
        candidates = {}
        for state in beam:
            for target in state[4]:
                for child in extend(board, state, target, troops[target], horizon):
                    score, day, taken, spent, _, _ = child
                    if score > best[0]:
                        best = child
                    # 去重时保留每个位置的可用兵量。同日不同占领顺序常常等价。
                    key = (
                        day,
                        frozenset(
                            (s, board.value[s] * taken[s] + spent[s]) for s in taken
                        ),
                    )
                    if key not in candidates or candidates[key][0] < score:
                        candidates[key] = child
        beam = nlargest(width, candidates.values(), key=lambda s: s[0] - 4 * s[1])

    schedule = [{} for _ in range(best[1])]
    for _, _, allocations in best[5]:
        for departure, path, count in allocations:
            for date, edge in enumerate(zip(path, path[1:]), departure):
                moves = schedule[date]
                moves[edge] = moves.get(edge, 0) + count
    deploy_surplus(board, troops, schedule, best[2])
    return [[(u, v, n) for (u, v), n in moves.items()] for moves in schedule]


def deploy_surplus(board, troops, schedule, taken):
    """倒推出各地后续计划的最低留兵，把多余兵力逐步前移。"""
    minimum = [0] * len(board.nodes)
    reserves = []
    for moves in reversed(schedule):
        reserves.append(minimum.copy())
        for i in taken:
            minimum[i] -= board.value[i]
        for (_, v), count in moves.items():
            minimum[v] -= count
        for i in taken:
            minimum[i] = max(0, minimum[i])
        # 当回合到达的兵不能当回合再出发，出兵量需在截断后加回。
        for (u, _), count in moves.items():
            minimum[u] += count
    distance = board.dist[board.away]
    army = troops.copy()
    for day, moves in enumerate(schedule):
        reserve = reserves.pop()
        out = [0] * len(army)
        arriving = [0] * len(army)
        for (u, v), n in moves.items():
            out[u] += n
            arriving[v] += n
        for u, start in taken.items():
            if start > day:
                continue
            free = army[u] - out[u]
            limit = free + arriving[u] + board.value[u] - reserve[u]
            n = min(free, limit)
            if n <= 0:
                continue
            front = [
                v
                for v in board.adj[u]
                if distance[v] < distance[u] and taken.get(v, 99) <= day + 1
            ]
            if front:
                v = max(front, key=lambda j: taken[j])
                moves[u, v] = moves.get((u, v), 0) + n
                arriving[v] += n
                out[u] += n
        for u, start in taken.items():
            if start == day + 1:
                army[u] = -army[u]
            if start <= day + 1:
                army[u] += arriving[u] - out[u]
                if army[u] < board.cap:
                    army[u] = min(board.cap, army[u] + board.value[u])
