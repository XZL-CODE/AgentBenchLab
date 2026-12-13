"""Evaluate multi-turn concentration and flank plans alongside tactical replies."""

from time import perf_counter

from combat import Deployment
from planner import Horizon as Control
from reference import ControlPlayer
from march import march
from operations import insure, objectives, operation
from planner import policy
from search import concentrate
from strategy import Position


class Campaign(Control):
    def follow(self, pos, model, goal, stage):
        if goal is not None and (pos.owner[goal] != pos.side or stage):
            moves = operation(pos, goal)
        elif model == "assault":
            moves = operation(pos, pos.enemy_home)
        else:
            moves = policy(pos, model, self.rng)
        capital = pos.enemy_home
        force = sum(pos.troops[u] for u in pos.sources[capital])
        if force > pos.troops[capital] + pos.hostile[capital]:
            return concentrate(pos, moves, capital)
        return insure(pos, moves)

    def projection(self, ours, theirs, model, goal, depth):
        ref = self.ref
        side = self.side
        sign = 1 - 2 * side
        owner, troops, points = ref.owner, ref.troops, ref.points
        start_friendly = goal is not None and owner[goal] == side
        total = 0.0
        for ply in range(depth):
            before = points
            owner, troops, points, fed, terminal = self.step(
                ours, theirs, owner, troops, points, ref.turns_left - ply
            )
            if terminal is not None:
                if ply == 0:
                    return 360 * sign * terminal / 10000
                return total / ply + 200 * sign * terminal / (10000 * (1 + 0.28 * ply))
            income = points[0] - before[0] - points[1] + before[1]
            score = sign * ref.estimate(owner, troops, fed, income)
            total += score
            if ply + 1 < depth:
                mine = Position(ref.board, owner, troops, side)
                rival = Position(ref.board, owner, troops, 1 - side)
                ours = Deployment(
                    mine, self.follow(mine, "stage", goal, start_friendly and ply == 0)
                )
                theirs = Deployment(rival, self.follow(rival, model, None, False))
        return 0.48 * total / depth + 0.52 * score

    def choose(self):
        start = perf_counter()
        span = self.deadline - start
        p = self.side
        pos = self.pos[p]
        enemy = self.pos[1 - p]
        self.predicted["assault"] = Deployment(
            enemy, operation(enemy, enemy.enemy_home)
        )
        self.models = sorted(self.predicted, key=self.opponent.error.get)
        model = self.models[0]
        predicted = self.predicted[model]
        theirs = [predicted] + [
            x for x in self.candidates(1 - p) if x.key != predicted.key
        ]
        for item in (self.predicted["assault"], self.predicted["stage"]):
            if all(other.key != item.key for other in theirs):
                theirs.append(item)
        initial = self.candidates(p) + [Deployment(pos, march(pos))]
        tactical = {}
        for item in initial:
            covered = Deployment(pos, insure(pos, item.moves))
            tactical[covered.key] = covered
        goals = objectives(pos)
        operations = [(Deployment(pos, operation(pos, goal)), goal) for goal in goals]
        combined = list(tactical.values()) + [x for x, _ in operations]
        top = sorted(combined, key=lambda x: self.utility(x, theirs, p), reverse=True)[
            :2
        ]
        counter = max(theirs, key=lambda x: self.utility(x, top, 1 - p))
        counter = self.improve(counter, top, 1 - p, start + span * 0.15)
        if all(counter.key != other.key for other in theirs):
            theirs.append(counter)
        first = max(combined, key=lambda x: self.utility(x, theirs, p))
        refined = self.improve(first, theirs, p, start + span * 0.33)
        tactical[refined.key] = refined

        def prior(item):
            raw = [self.score(item, rival) for rival in theirs]
            if min(raw) >= 9000:
                return 10000
            values = [max(-460, min(360, x)) for x in raw]
            return (
                0.37 * min(values)
                + 0.28 * sum(values) / len(values)
                + 0.35 * values[0]
                - (900 if min(raw) <= -9000 else 0)
            )

        ranked = sorted(tactical.values(), key=prior, reverse=True)
        choices = [(prior(x), x, None) for x in ranked[:4]]
        choices.extend((prior(x), x, goal) for x, goal in operations)
        choices.sort(key=lambda option: option[0], reverse=True)
        best = choices[0][1]
        best_score = float("-inf")
        for value, item, goal in choices:
            if value >= 9000:
                best = item
                break
            if value < choices[0][0] - 230:
                break
            if perf_counter() > self.deadline and best_score > float("-inf"):
                break
            expected = self.projection(item, predicted, model, goal, 6)
            alternative = self.projection(item, counter, "assault", goal, 4)
            score = 0.37 * value + 0.40 * expected + 0.23 * alternative
            if score > best_score:
                best_score = score
                best = item
        self.remember(best)
        return best.moves


class FieldPlayer(ControlPlayer):
    battle_class = Campaign

    def __init__(self, message):
        super().__init__(message)
        self.opponent.error["assault"] = 0.35
