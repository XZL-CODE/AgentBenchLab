"""Compare candidate actions over several turns of opponent-policy rollouts."""

from random import Random
from time import perf_counter

from combat import Deployment
from logistics import Logistics
from march import march
from search import Tactics
from strategy import Board, Position


def policy(pos, name, rng):
    if name == "stage":
        return march(pos)
    if name == "rush":
        return march(pos, 1.65)
    if name == "hold":
        return []
    if name == "careful":
        return pos.allocate(rng, 0.18)
    return pos.allocate(rng)


MODELS = ("balance", "stage", "rush", "careful", "hold")


class Opponent:
    def __init__(self):
        self.error = {name: 0.35 for name in MODELS}
        self.predictions = {}

    def observe(self, message):
        for name, (owners, troops) in self.predictions.items():
            error = sum(
                abs(t - actual) if p == observed else t + actual + 4
                for p, t, observed, actual in zip(
                    owners, troops, message["owner"], message["troops"]
                )
            )
            scale = 10 + sum(message["troops"])
            self.error[name] = 0.68 * self.error[name] + 0.32 * error / scale

    def ranked(self):
        return sorted(MODELS, key=self.error.get)


class Horizon(Tactics):
    def __init__(self, board, message, side, rng, deadline, opponent):
        super().__init__(board, message, side, rng, deadline)
        self.opponent = opponent
        enemy = self.pos[1 - side]
        self.predicted = {
            name: Deployment(enemy, policy(enemy, name, rng)) for name in MODELS
        }
        self.models = opponent.ranked()

    def step(self, ours, theirs, owner, troops, points, turns_left):
        if self.side:
            ours, theirs = theirs, ours
        return self.ref.transition(ours, theirs, owner, troops, points, turns_left)

    def forecast(self, ours, theirs, enemy_policy, our_policy, depth):
        ref = self.ref
        owner, troops, points = ref.owner, ref.troops, ref.points
        sign = 1 - 2 * self.side
        accumulated = 0.0
        for ply in range(depth):
            before = points
            owner, troops, points, fed, terminal = self.step(
                ours, theirs, owner, troops, points, ref.turns_left - ply
            )
            if terminal is not None:
                # Later terminal outcomes depend on the rollout policies.
                if ply == 0:
                    return sign * terminal
                return accumulated / ply + sign * terminal * 0.018 / ply
            income = points[0] - before[0] - points[1] + before[1]
            estimate = ref.estimate(owner, troops, fed, income)
            accumulated += sign * estimate
            if ply + 1 < depth:
                friendly = Position(ref.board, owner, troops, self.side)
                enemy = Position(ref.board, owner, troops, 1 - self.side)
                ours = Deployment(friendly, policy(friendly, our_policy, self.rng))
                theirs = Deployment(enemy, policy(enemy, enemy_policy, self.rng))
        return 0.55 * accumulated / depth + 0.45 * sign * estimate

    def remember(self, chosen):
        ref = self.ref
        self.opponent.predictions = {}
        for name, rival in self.predicted.items():
            owner, troops, _, _, _ = self.step(
                chosen, rival, ref.owner, ref.troops, ref.points, ref.turns_left
            )
            self.opponent.predictions[name] = (owner, troops)

    def select(self):
        start = perf_counter()
        span = self.deadline - start
        p = self.side
        pos = self.pos[p]
        theirs = self.candidates(1 - p)
        predicted = self.predicted[self.models[0]]
        theirs = [predicted] + [x for x in theirs if x.key != predicted.key]
        ours = self.candidates(p)
        for moves in (march(pos), march(pos, 1.65)):
            item = Deployment(pos, moves)
            if item.key not in self.seen[p]:
                self.seen[p].add(item.key)
                ours.append(item)
        ours.sort(key=lambda item: self.utility(item, theirs, p), reverse=True)
        counter = max(theirs, key=lambda item: self.utility(item, ours[:2], 1 - p))
        counter = self.improve(counter, ours[:2], 1 - p, start + 0.16 * span)
        if all(item.key != counter.key for item in theirs):
            theirs.append(counter)
        ours.sort(key=lambda item: self.utility(item, theirs, p), reverse=True)
        improved = self.improve(ours[0], theirs, p, start + 0.42 * span)
        if improved.key not in self.seen[p]:
            ours.insert(0, improved)
        # Keep plans with different commitments even if their first-turn
        # material scores are close. A full turn of staging can open a front.
        cases = [(predicted, self.models[0]), (counter, "stage")]
        candidates = ours[:6]
        second = self.predicted[self.models[1]]
        if second.key != predicted.key and second.key != counter.key:
            cases[1] = (second, self.models[1])
        best = candidates[0]
        top = float("-inf")
        for item in candidates:
            if top != float("-inf") and perf_counter() > self.deadline:
                break
            now = self.utility(item, theirs, p)
            later = [
                self.forecast(item, reply, model, own_model, 4)
                for (reply, model), own_model in zip(cases, ("stage", "balance"))
            ]
            score = 0.38 * now + 0.37 * later[0] + 0.25 * later[1]
            if score > top:
                top = score
                best = item
        return best

    def choose(self):
        best = self.select()
        self.remember(best)
        return best.moves


class Planner:
    battle_class = Horizon

    def __init__(self, message):
        self.board = Board(message)
        self.side = message["you"]
        self.rng = Random(2718)
        self.cap = message["cap"]
        self.turns = message["turns"]
        self.opponent = Opponent()

    def open(self, message):
        opening = Logistics(self.board, message, self.side, self.rng)
        return opening.plan(perf_counter() + 0.035)

    def plan(self, message):
        start = perf_counter()
        self.opponent.observe(message)
        self.opponent.predictions = {}
        b = self.board
        p = self.side
        owner = message["owner"]
        message["cap"] = self.cap
        mine = [v for v in b.nodes if owner[v] == p]
        enemy = [v for v in b.nodes if owner[v] == 1 - p]
        separation = min(b.dist[u][v] for u in mine for v in enemy)
        remaining = self.turns - message["turn"]
        budget = (message["clock"] - 0.13) / remaining
        if budget < 0.003:
            return Position(b, owner, message["troops"], p).allocate(self.rng)
        if separation >= 3:
            return self.open(message)
        deadline = start + min(0.045, budget * 1.12)
        return self.battle_class(
            b, message, p, self.rng, deadline, self.opponent
        ).choose()
