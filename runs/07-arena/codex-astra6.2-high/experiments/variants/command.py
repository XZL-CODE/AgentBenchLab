"""Solve small simultaneous-response matrices around the active front."""

from time import perf_counter

from combat import Deployment
from planner import Horizon as Control
from reference import ControlPlayer
from search import probe
from march import march
from search import concentrate
from strategy import Position
from tracking import Tracker


def bounded(value):
    if value >= 9000:
        return 440
    if value <= -9000:
        return -520
    return value


def frequencies(matrix):
    """Empirical strategies of two players repeatedly answering one another."""
    rows, cols = len(matrix), len(matrix[0])
    row_scores = [0.0] * rows
    col_scores = [0.0] * cols
    weights = [0] * cols
    col = 0
    for _ in range(36):
        weights[col] += 1
        for i, values in enumerate(matrix):
            row_scores[i] += values[col]
        row = max(range(rows), key=row_scores.__getitem__)
        for j, value in enumerate(matrix[row]):
            col_scores[j] += value
        col = min(range(cols), key=col_scores.__getitem__)
    return weights


class Command(Control):
    def __init__(self, board, message, side, rng, deadline, opponent):
        super().__init__(board, message, side, rng, deadline, opponent)
        enemy = self.pos[1 - side]
        repeat = opponent.repeat(enemy, self.predicted["balance"].moves)
        self.predicted["repeat"] = Deployment(enemy, repeat)

    def reply_set(self, pos, with_probe):
        typical = pos.allocate(self.rng)
        plans = [typical, march(pos, 1.42)]
        if with_probe:
            plans.append(probe(pos, typical))
        if pos.sources[pos.enemy_home]:
            plans.append(concentrate(pos, typical, pos.enemy_home))
        if pos.hostile[pos.home]:
            plans.append(concentrate(pos, typical, pos.home))
        targets = [v for v in pos.targets if pos.owner[v] >= 0]
        if targets:
            v = max(
                targets,
                key=lambda v: (
                    pos.worth[v]
                    + 9 / (1 + pos.board.dist[v][pos.enemy_home])
                    + 0.15
                    * (sum(pos.troops[u] for u in pos.sources[v]) - pos.troops[v])
                ),
            )
            plans.append(concentrate(pos, typical, v))
        plans.append([])
        unique = {}
        for plan in plans:
            item = Deployment(pos, plan)
            unique[item.key] = item
        return list(unique.values())

    def second_turn(self, ours, enemy):
        ref = self.ref
        p = self.side
        owner, troops, points, _, terminal = self.step(
            ours, enemy, ref.owner, ref.troops, ref.points, ref.turns_left
        )
        if terminal is not None:
            return bounded(terminal * (1 - 2 * p))
        b = ref.board
        ours = self.reply_set(Position(b, owner, troops, p), True)
        replies = self.reply_set(Position(b, owner, troops, 1 - p), False)
        best = float("-inf")
        for item in ours:
            scores = []
            for reply in replies:
                after, counts, pts, fed, terminal = self.step(
                    item, reply, owner, troops, points, ref.turns_left - 1
                )
                if terminal is None:
                    income = pts[0] - points[0] - pts[1] + points[1]
                    value = ref.estimate(after, counts, fed, income)
                else:
                    value = terminal
                scores.append(bounded(value * (1 - 2 * p)))
            best = max(
                best,
                0.46 * min(scores)
                + 0.34 * sum(scores) / len(scores)
                + 0.20 * scores[0],
            )
        return best

    def remember_all(self, best, enemy_plans):
        self.remember(best)
        enemy = self.pos[1 - self.side]
        self.opponent.record = (enemy, best, self.predicted[self.models[0]])
        return best.moves

    def choose(self):
        p = self.side
        pos = self.pos[p]
        start = perf_counter()
        span = self.deadline - start
        prediction = self.predicted[self.models[0]]
        ours = self.candidates(p)
        theirs = [prediction]
        theirs.extend(x for x in self.candidates(1 - p) if x.key != prediction.key)
        for plan in [march(pos), march(pos, 1.65)]:
            item = Deployment(pos, plan)
            if item.key not in self.seen[p]:
                ours.append(item)
                self.seen[p].add(item.key)
        shortlist = sorted(
            ours, key=lambda item: self.utility(item, theirs, p), reverse=True
        )[:2]
        counter = max(theirs, key=lambda item: self.utility(item, shortlist, 1 - p))
        counter = self.improve(counter, shortlist, 1 - p, start + 0.15 * span)
        if all(item.key != counter.key for item in theirs):
            theirs.append(counter)
        first = max(ours, key=lambda item: self.utility(item, theirs, p))
        refined = self.improve(first, theirs, p, start + 0.36 * span)
        if refined.key not in self.seen[p]:
            ours.insert(0, refined)
        matrix = [
            [bounded(self.score(item, reply)) for reply in theirs] for item in ours
        ]
        weights = frequencies(matrix)

        def prior(row, item):
            raw = [self.score(item, reply) for reply in theirs]
            if min(raw) > 9000:
                return 10000.0
            penalty = 1600 if min(raw) < -9000 else 0
            mixed = sum(v * k for v, k in zip(row, weights)) / sum(weights)
            return 0.47 * mixed + 0.34 * row[0] + 0.19 * min(row) - penalty

        candidates = [(prior(row, item), item) for row, item in zip(matrix, ours)]
        candidates.sort(key=lambda pair: pair[0], reverse=True)
        best = candidates[0][1]
        if candidates[0][0] >= 9000:
            return self.remember_all(best, theirs)
        best_score = float("-inf")
        next_model = self.models[0]
        if next_model == "repeat":
            next_model = "balance"
        threat = theirs[max(range(len(theirs)), key=weights.__getitem__)]
        for initial, item in candidates[:7]:
            if perf_counter() > self.deadline and best_score > float("-inf"):
                break
            if initial < candidates[0][0] - 160:
                break
            vs_actual = self.second_turn(item, prediction)
            vs_best = (
                vs_actual
                if threat.key == prediction.key
                else self.second_turn(item, threat)
            )
            future = self.forecast(item, prediction, next_model, "stage", 5)
            score = (
                0.35 * initial
                + 0.27 * vs_actual
                + 0.20 * vs_best
                + 0.18 * bounded(future)
            )
            if score > best_score:
                best_score = score
                best = item
        return self.remember_all(best, theirs)


class Commander(ControlPlayer):
    battle_class = Command

    def __init__(self, message):
        super().__init__(message)
        self.opponent = Tracker()
