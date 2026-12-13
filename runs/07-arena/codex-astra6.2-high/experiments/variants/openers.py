"""Opening-only ablations with the same deterministic policy after contact."""

from time import perf_counter

from growth import Opening
from investment import Investment
from logistics import Logistics
from operations import operation
from reference import Greedy
from strategy import Position


class Economic(Greedy):
    opening = Opening
    dimensions = (10, 7, 8)

    def open(self, message):
        solver = self.opening(self.board, message, self.side, self.rng)
        return solver.search(*self.dimensions)

    def plan(self, message):
        b = self.board
        owner = message["owner"]
        mine = [u for u in b.nodes if owner[u] == self.side]
        enemy = [u for u in b.nodes if owner[u] == 1 - self.side]
        if min(b.dist[u][v] for u in mine for v in enemy) >= 3:
            return self.open(message)
        return super().plan(message)


class Investor(Economic):
    opening = Investment
    dimensions = (14, 8, 10)


class Rush(Economic):
    def open(self, message):
        pos = Position(self.board, message["owner"], message["troops"], self.side)
        return operation(pos, pos.enemy_home)


class Flow(Economic):
    def open(self, message):
        solver = Logistics(self.board, message, self.side, self.rng)
        return solver.plan(perf_counter() + 0.035)
