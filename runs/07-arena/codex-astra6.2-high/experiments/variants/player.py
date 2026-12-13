"""Combine a feasible economic opening with simultaneous tactical search."""

from time import perf_counter

from development import Development
from thresholds import ThresholdPlayer


class Player(ThresholdPlayer):
    def __init__(self, message):
        super().__init__(message)
        self.priorities = ()

    def open(self, message):
        deadline = perf_counter() + 0.035
        solver = Development(self.board, message, self.side, self.rng, self.priorities)
        orders = solver.plan(deadline)
        self.priorities = solver.best_route
        return orders
