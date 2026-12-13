"""Blend the hand-scored position with a value estimate fitted on self-play."""

from combat import Influence
from planner import Horizon as Control
from reference import ControlPlayer
from value import features


WEIGHTS = (
    0.07504,
    0.16737,
    0.23422,
    0.18076,
    0.53399,
    0.33645,
    0.04954,
    -0.97984,
    0.24894,
    -0.14025,
    -0.28507,
    0.24139,
    0.38306,
    -0.58909,
    0.18608,
    -0.37347,
    0.70874,
    0.09248,
    -0.02087,
    4.61377,
)


class LearnedValue(Influence):
    def estimate(self, owner, troops, fed, diff):
        base = super().estimate(owner, troops, fed, diff)
        vector = features(self.board, owner, troops, self.points, self.turns_left, fed)
        logit = sum(v * w for v, w in zip(vector, WEIGHTS))
        return 0.67 * base + 7 * logit


class Learned(Control):
    def __init__(self, board, message, side, rng, deadline, opponent):
        super().__init__(board, message, side, rng, deadline, opponent)
        self.ref = LearnedValue(board, message, self.pos)


class LearnedPlayer(ControlPlayer):
    battle_class = Learned
