"""Allocate whole capture and defense packages against a projected enemy move."""

from combat import Deployment
from reference import HybridPlayer, OriginalHybrid as WarEconomy


def packages(pos, enemy, fallback, caution):
    b = pos.board
    left = pos.troops.copy()
    assigned = [0] * b.n
    moves = []
    targets = []
    for v in pos.mine + pos.targets:
        owned = pos.owner[v] == pos.side
        need = enemy.force[v]
        if pos.owner[v] < 0:
            need = max(need, pos.troops[v])
        if not owned:
            need += 1
        if caution:
            worst = pos.hostile[v]
            if pos.owner[v] == 1 - pos.side:
                worst += pos.troops[v]
            need += round(caution * max(0, worst - need))
        if not need:
            continue
        gain = pos.worth[v] + (4 if owned else 7)
        if v == pos.home:
            gain += 400
        if v == pos.enemy_home:
            gain += 240
        if not owned:
            gain += 5 / (1 + b.dist[v][pos.enemy_home])
        targets.append((gain / (3 + need**0.65), v, need))
    for _, v, needed in sorted(targets, reverse=True):
        need = needed - assigned[v]
        if need <= 0:
            continue
        donors = []
        sources = pos.sources[v]
        if pos.owner[v] == pos.side:
            sources = [v] + sources
        for u in sources:
            toll = enemy.crossings.get((v, u), 0)
            capacity = left[u] - toll
            if capacity > 0:
                exposed = max(0, enemy.force[u] - assigned[u] - toll) if u != v else 0
                cost = 0.30 * toll + 0.36 * exposed + 0.7 * (u != v) - 0.018 * capacity
                donors.append((cost, u, toll, capacity))
        if sum(d[3] for d in donors) < need:
            continue
        for _, u, toll, capacity in sorted(donors):
            take = min(need, capacity)
            left[u] -= take + toll
            assigned[v] += take
            assigned[u] += toll
            if u != v:
                moves.append((u, v, take + toll))
            need -= take
            if not need:
                break
    # Send free reserves along the existing reinforcement routes.
    for u, v, count in sorted(fallback, key=lambda order: -order[2]):
        q = min(left[u], count)
        if q:
            moves.append((u, v, q))
            left[u] -= q
    return moves


class Coordinated(WarEconomy):
    def candidates(self, p):
        plans = super().candidates(p)
        pos = self.pos[p]
        if p == self.side:
            opponent = self.predicted[self.models[0]]
        else:
            rival = self.pos[1 - p]
            opponent = Deployment(rival, rival.allocate(self.rng))
        for caution in (0.0, 0.35):
            moves = packages(pos, opponent, plans[0].moves, caution)
            item = Deployment(pos, moves)
            if item.key not in self.seen[p]:
                self.seen[p].add(item.key)
                plans.append(item)
        return plans


class CoordinatedPlayer(HybridPlayer):
    battle_class = Coordinated
