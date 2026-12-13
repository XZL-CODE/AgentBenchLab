"""Generate and refine simultaneous orders against several enemy replies."""

from time import perf_counter

from combat import Deployment, Influence
from strategy import Position


def concentrate(pos, initial, target, fraction=1.0):
    donors = set(pos.sources[target])
    if pos.owner[target] == pos.side:
        donors.add(target)
    moves = [(u, v, q) for u, v, q in initial if u not in donors]
    for u in donors:
        if u != target:
            send = int(pos.troops[u] * fraction)
            if send:
                moves.append((u, target, send))
    return moves


def probe(pos, typical):
    """Divert small detachments towards exposed parts of a moving front."""
    moves = []
    for u in pos.mine:
        targets = [
            v
            for v in pos.board.adj[u]
            if pos.owner[v] == 1 - pos.side and v != pos.enemy_home
        ]
        local = [(v, q) for src, v, q in typical if src == u]
        balance = pos.troops[u]
        for v in targets:
            if not any(dst == v for dst, _ in local) and balance > 2:
                moves.append((u, v, 1))
                balance -= 1
        for v, q in local:
            q = min(q, balance)
            if q:
                moves.append((u, v, q))
                balance -= q
    return moves


class Tactics:
    referee = Influence

    def __init__(self, board, message, side, rng, deadline):
        self.side = side
        self.rng = rng
        self.deadline = deadline
        self.pos = [
            Position(board, message["owner"], message["troops"], p) for p in (0, 1)
        ]
        self.ref = self.referee(board, message, self.pos)
        self.cache = {}
        self.seen = [set(), set()]

    def basic_candidates(self, p):
        pos = self.pos[p]
        typical = pos.allocate(self.rng)
        plans = [typical, pos.allocate(self.rng, 0.88, 0.22)]
        plans.append(pos.allocate(self.rng, 0.13, 0.28))
        interest = []
        for v in pos.targets:
            if pos.owner[v] >= 0 or pos.hostile[v]:
                worth = pos.worth[v] + 12 / (1 + pos.board.dist[v][pos.enemy_home])
                interest.append((worth, v))
        if pos.sources[pos.enemy_home]:
            plans.append(concentrate(pos, typical, pos.enemy_home))
        if pos.hostile[pos.home]:
            plans.append(concentrate(pos, typical, pos.home))
        for _, v in sorted(interest, reverse=True)[:3]:
            plans.append(concentrate(pos, typical, v))
        plans.extend([pos.allocate(self.rng, 0.72, 0.47), []])
        result = []
        for moves in plans:
            item = Deployment(pos, moves)
            if item.key not in self.seen[p]:
                self.seen[p].add(item.key)
                result.append(item)
        return result

    def score(self, us, them):
        key = (us.key, them.key)
        if key not in self.cache:
            if self.side:
                value = -self.ref.evaluate(them, us)
            else:
                value = self.ref.evaluate(us, them)
            self.cache[key] = value
        return self.cache[key]

    def utility(self, item, opposition, p):
        if p == self.side:
            scores = [self.score(item, other) for other in opposition]
        else:
            scores = [-self.score(other, item) for other in opposition]
        return 0.36 * min(scores) + 0.42 * sum(scores) / len(scores) + 0.22 * scores[0]

    def candidates(self, p):
        plans = self.basic_candidates(p)
        item = Deployment(self.pos[p], probe(self.pos[p], plans[0].moves))
        if item.key not in self.seen[p]:
            self.seen[p].add(item.key)
            plans.append(item)
        return plans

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
            total = pos.troops[u]
            fixed = [(src, dst, q) for src, dst, q in best.moves if src != u]
            local = [(q, v) for src, v, q in best.moves if src == u]
            committed = sum(q for q, v in local)
            primary = max(local + [(total - committed, u)])[1]
            options = [[]]
            for v in pos.board.adj[u]:
                amounts = {total}
                if pos.owner[v] != p:
                    amounts.update(
                        (1, pos.troops[v] + 1, total // 2, total - pos.hostile[u])
                    )
                for q in sorted(amounts, reverse=True):
                    if q <= 0 or q > total:
                        continue
                    change = [(u, v, q)]
                    options.append(change)
                    if q < total and primary not in (u, v):
                        options.append(change + [(u, primary, total - q)])
            for change in options:
                item = Deployment(pos, fixed + change)
                value = self.utility(item, opposition, p)
                if value > quality + 0.001:
                    quality = value
                    best = item
        return best
