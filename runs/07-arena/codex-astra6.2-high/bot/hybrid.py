"""Keep investing behind a contested front while guarding immediate base tactics."""

from time import perf_counter

from combat import Deployment
from defense import insure
from logistics import Logistics
from planner import Horizon


class WarEconomy(Horizon):
    def __init__(self, board, message, side, rng, deadline, opponent):
        super().__init__(board, message, side, rng, deadline, opponent)
        self.economic = []
        pos = self.pos[side]
        enemy = self.pos[1 - side]
        distance = [min(board.dist[i][v] for v in enemy.mine) for i in board.nodes]
        safe = [v for v in pos.targets if pos.owner[v] < 0 and distance[v] >= 2]
        if (
            safe
            and message["turn"] < 16
            and len(safe) + sum(board.value[v] for v in safe) >= 4
            and message["clock"] > 0.65
        ):
            begin = perf_counter()
            solver = Logistics(board, message, side, rng)
            solver.blocked.update(
                v for v in board.nodes if pos.owner[v] < 0 and distance[v] == 1
            )
            solver.available = [v for v in board.nodes if v not in solver.blocked]
            solver.start = tuple(
                0 if pos.owner[v] == side and distance[v] == 1 else q
                for v, q in enumerate(solver.start)
            )
            moves = solver.plan(begin + 0.012)
            typical = pos.allocate(rng)
            active = {u for u, v, q in moves if v in safe}
            rear = {u for u in pos.mine if distance[u] >= 3} | active
            for donors in (active, rear):
                if donors:
                    combined = [order for order in typical if order[0] not in donors]
                    combined.extend(order for order in moves if order[0] in donors)
                    self.economic.append(combined)
            self.deadline += perf_counter() - begin

    def candidates(self, p):
        result = super().candidates(p)
        pos = self.pos[p]
        plans = self.economic.copy() if p == self.side else []
        if pos.hostile[pos.home]:
            plans.extend(insure(pos, item.moves) for item in result[:3])
        for plan in plans:
            item = Deployment(pos, plan)
            if item.key not in self.seen[p]:
                result.append(item)
                self.seen[p].add(item.key)
        return result
