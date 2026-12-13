"""Competition policy and short continuations for repeating, unwinnable fronts."""

from time import perf_counter

from combat import Deployment
from defense import insure
from hybrid import WarEconomy
from planner import Planner, policy
from search import concentrate
from strategy import Position


def signature(owner, troops):
    return tuple(owner), tuple(troops)


def base_cover(pos, moves):
    home = pos.home
    field = Deployment(pos, moves)
    intercepted = sum(
        min(q, pos.troops[v]) for (u, v), q in field.crossings.items() if u == home
    )
    return field.force[home] + intercepted - pos.hostile[home]


class Match(WarEconomy):
    def finish(self, pos):
        home = pos.enemy_home
        attack = sum(pos.troops[u] for u in pos.sources[home])
        defense = pos.troops[home] + pos.hostile[home]
        points = self.ref.points[pos.side] - self.ref.points[1 - pos.side]
        if self.ref.turns_left == 0 and points < -sum(pos.board.value):
            return concentrate(pos, [], home)
        if attack > defense:
            rush = concentrate(pos, [], home)
            if points > 0:
                return rush
            secured = insure(pos, rush)
            if (
                base_cover(pos, secured) >= 0
                and sum(q for _, v, q in secured if v == home) > defense
            ):
                return secured
        return None

    def maneuver(self, pos, goal, stage, ply):
        regular = pos.allocate(self.rng, 0.72, focus=goal)
        if stage is not None and ply < 2:
            return concentrate(pos, regular, stage)
        if pos.owner[goal] != pos.side and pos.sources[goal]:
            return concentrate(pos, regular, goal)
        return regular

    def variation(self, goal, stage):
        ref = self.ref
        side = self.side
        owner, troops, points = ref.owner, ref.troops, ref.points
        saved = []
        merit = 0
        for ply in range(min(7, ref.turns_left + 1)):
            ours = (
                self.pos[side] if not ply else Position(ref.board, owner, troops, side)
            )
            enemy = (
                self.pos[1 - side]
                if not ply
                else Position(ref.board, owner, troops, 1 - side)
            )
            moves = insure(ours, self.maneuver(ours, goal, stage, ply))
            if ply < 3:
                saved.append((signature(owner, troops), moves))
            reply = policy(enemy, self.models[0], self.rng)
            before = points
            owner, troops, points, fed, terminal = self.step(
                Deployment(ours, moves),
                Deployment(enemy, reply),
                owner,
                troops,
                points,
                ref.turns_left - ply,
            )
            if terminal is not None:
                return (1 - 2 * side) * terminal, saved
            income = points[0] - before[0] - points[1] + before[1]
            merit = 0.45 * merit + 0.55 * (
                ref.estimate(owner, troops, fed, income) + income * 4
            )
        return (1 - 2 * side) * merit, saved

    def breakout(self, regular):
        pos = self.pos[self.side]
        goals = sorted(pos.targets, key=lambda v: pos.worth[v], reverse=True)
        best = None
        for goal in goals[:5]:
            donors = pos.sources[goal]
            staging = max(
                donors, key=lambda u: sum(pos.troops[v] for v in pos.sources[u])
            )
            for stage in (None, staging):
                score, path = self.variation(goal, stage)
                if Deployment(pos, path[0][1]).key == regular.key:
                    continue
                if best is None or score > best[0]:
                    best = (score, path)
        if best is None or best[0] < -9000:
            return regular
        self.opponent.continuation = best[1][1:]
        return Deployment(pos, best[1][0][1])

    def choose(self):
        pos = self.pos[self.side]
        forced = self.finish(pos)
        if forced is not None:
            return forced
        move = self.select()
        if self.opponent.break_cycle and perf_counter() < self.deadline:
            move = self.breakout(move)
        maximum = pos.troops[pos.home] + sum(
            pos.troops[u] for u in pos.sources[pos.home]
        )
        if maximum >= pos.hostile[pos.home] and base_cover(pos, move.moves) < 0:
            move = Deployment(pos, insure(pos, move.moves))
        self.remember(move)
        return move.moves


class Tournament(Planner):
    battle_class = Match

    def __init__(self, message):
        super().__init__(message)
        self.history = []
        self.previous_points = [0, 0]
        self.opponent.continuation = []

    def plan(self, message):
        key = signature(message["owner"], message["troops"])
        p = self.side
        margin = message["points"][p] - message["points"][1 - p]
        last = self.previous_points[p] - self.previous_points[1 - p]
        projected = margin + (self.turns - message["turn"]) * (margin - last)
        self.opponent.break_cycle = (
            self.history.count(key) >= 3 and projected <= 0 and message["clock"] > 0.35
        )
        self.previous_points = message["points"]
        self.history = self.history[-9:] + [key]
        line = self.opponent.continuation
        if line and line[0][0] == key:
            _, orders = line.pop(0)
            self.opponent.predictions = {}
            return orders
        line.clear()
        return super().plan(message)


class Entrant:
    """View both seats in the same base-relative numbering on symmetric maps."""

    def __init__(self, message):
        self.reverse = message["you"] == 1
        self.n = len(message["nodes"])
        if self.reverse:
            message = dict(message)
            message["you"] = 0
            message["nodes"] = [
                dict(node, id=self.flip(node["id"]), x=1 - node["x"], y=1 - node["y"])
                for node in reversed(message["nodes"])
            ]
            message["bases"] = [self.flip(v) for v in reversed(message["bases"])]
            message["edges"] = sorted(
                tuple(sorted((self.flip(u), self.flip(v)))) for u, v in message["edges"]
            )
        self.player = Tournament(message)

    def flip(self, v):
        return self.n - 1 - v

    def plan(self, message):
        if not self.reverse:
            return self.player.plan(message)
        canonical = dict(
            message,
            owner=[1 - x if x >= 0 else -1 for x in reversed(message["owner"])],
            troops=message["troops"][::-1],
            points=message["points"][::-1],
        )
        return [
            (self.flip(u), self.flip(v), q) for u, v, q in self.player.plan(canonical)
        ]
