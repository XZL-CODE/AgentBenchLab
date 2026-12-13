"""Refine allocations at the troop counts which change battle outcomes."""

from time import perf_counter

from combat import Deployment
from planner import Horizon as Control
from reference import ControlPlayer


def balances(pos, incumbent, rival):
    effective = incumbent.force.copy()
    for (u, v), q in incumbent.crossings.items():
        loss = min(q, rival.crossings.get((v, u), 0))
        effective[v] -= loss
        effective[u] += loss
    margins = []
    for v, owner in enumerate(pos.owner):
        required = rival.force[v]
        if owner < 0:
            required = max(required, pos.troops[v])
        if owner != pos.side:
            required += 1
        margins.append(effective[v] - required)
    return margins


class Thresholds(Control):
    def improve(self, best, opposition, p, limit):
        pos = self.pos[p]
        quality = self.utility(best, opposition, p)
        sources = [
            u
            for u in pos.mine
            if pos.troops[u]
            and (
                pos.hostile[u]
                or any(pos.owner[v] != p or pos.hostile[v] for v in pos.board.adj[u])
            )
        ]
        sources.sort(key=lambda u: (pos.hostile[u] > 0, pos.troops[u]), reverse=True)
        for u in sources:
            if perf_counter() >= limit:
                break
            if p == self.side:
                dangerous = sorted(
                    opposition, key=lambda enemy: self.score(best, enemy)
                )
            else:
                dangerous = sorted(
                    opposition, key=lambda enemy: -self.score(enemy, best)
                )
            subset = [opposition[0]]
            for other in dangerous:
                if other.key != subset[0].key:
                    subset.append(other)
                    if len(subset) >= 3:
                        break
            margins = [balances(pos, best, enemy) for enemy in subset]
            fixed = [(src, dst, q) for src, dst, q in best.moves if src != u]
            destinations = [u] + pos.board.adj[u]
            flow = {v: 0 for v in destinations}
            for src, v, q in best.moves:
                if src == u:
                    flow[v] = q
            flow[u] = pos.troops[u] - sum(flow.values())
            proposals = []
            for old, amount in flow.items():
                if not amount:
                    continue
                for dst in destinations:
                    if dst == old:
                        continue
                    amounts = {1, amount, amount // 2}
                    for enemy, surplus in zip(subset, margins):
                        intercept = max(0, enemy.crossings.get((dst, u), 0) - flow[dst])
                        if dst != u:
                            amounts.add(intercept - surplus[dst])
                        if old != u:
                            amounts.add(surplus[old])
                        if old == u:
                            amounts.add(intercept + surplus[u])
                        if dst == u:
                            amounts.add(-surplus[u])
                    for q in amounts:
                        if 0 < q <= amount:
                            flow[old] -= q
                            flow[dst] += q
                            change = [
                                (u, v, n) for v, n in flow.items() if v != u and n
                            ]
                            item = Deployment(pos, fixed + change)
                            proposals.append((self.utility(item, subset, p), item))
                            flow[old] += q
                            flow[dst] -= q
            for _, item in sorted(proposals, key=lambda pair: pair[0], reverse=True)[
                :4
            ]:
                score = self.utility(item, opposition, p)
                if score > quality + 0.001:
                    best, quality = item, score
        return best


class ThresholdPlayer(ControlPlayer):
    battle_class = Thresholds
