"""Earlier policies used for the paired experiments in REPORT.md."""

from random import Random
from time import perf_counter

from combat import Deployment, Referee
from defense import insure
from growth import Opening
from hybrid import WarEconomy
from opening_race import Race
from planner import Horizon, Planner
from search import Tactics, concentrate
from strategy import Board, Position


class Greedy:
    def __init__(self, message):
        self.board = Board(message)
        self.side = message["you"]
        self.rng = Random(2718)

    def plan(self, message):
        pos = Position(self.board, message["owner"], message["troops"], self.side)
        return pos.allocate(self.rng)


class SimpleTactics(Tactics):
    referee = Referee
    candidates = Tactics.basic_candidates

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
            if perf_counter() > limit:
                break
            neighbors = pos.board.adj[u]
            total = pos.troops[u]
            fixed = [(src, dst, q) for src, dst, q in best.moves if src != u]
            options = [[]]
            for v in neighbors:
                amounts = {total}
                if pos.owner[v] != p:
                    amounts.update(
                        (pos.troops[v] + 1, total // 2, total - pos.hostile[u])
                    )
                for q in amounts:
                    if 0 < q <= total:
                        options.append([(u, v, q)])
            for change in options:
                item = Deployment(pos, fixed + change)
                value = self.utility(item, opposition, p)
                if value > quality + 0.001:
                    quality = value
                    best = item
        return best

    def choose(self):
        start = perf_counter()
        p = self.side
        ours = self.candidates(p)
        theirs = self.candidates(1 - p)
        ours.sort(key=lambda item: self.utility(item, theirs, p), reverse=True)
        # Add an adversarial reply to the promising actions. This covers
        # counterattacks which none of the scripted opponents would consider.
        shortlist = ours[:2]
        counter = max(theirs, key=lambda item: self.utility(item, shortlist, 1 - p))
        counter = self.improve(
            counter, shortlist, 1 - p, start + 0.33 * (self.deadline - start)
        )
        if counter.key not in self.seen[1 - p]:
            theirs.append(counter)
        best = max(ours, key=lambda item: self.utility(item, theirs, p))
        return self.improve(best, theirs, p, self.deadline).moves


class SearchPlayer:
    def __init__(self, message):
        self.board = Board(message)
        self.side = message["you"]
        self.rng = Random(2718)
        self.cap = message["cap"]
        self.turns = message["turns"]

    def plan(self, message):
        start = perf_counter()
        message["cap"] = self.cap
        remaining = self.turns - message["turn"]
        budget = max(0, (message["clock"] - 0.12) / remaining)
        b = self.board
        owner = message["owner"]
        p = self.side
        mine = [v for v in b.nodes if owner[v] == p]
        theirs = [v for v in b.nodes if owner[v] == 1 - p]
        separation = min(b.dist[u][v] for u in mine for v in theirs)
        if budget < 0.0025:
            return Position(b, owner, message["troops"], p).allocate(self.rng)
        if separation >= 3:
            opening = Opening(b, message, p, self.rng)
            return opening.search(7, 6, 7)
        deadline = start + min(0.032, 0.80 * budget)
        return SimpleTactics(b, message, p, self.rng, deadline).choose()


class ShallowHorizon(Horizon):
    referee = Referee
    candidates = Tactics.basic_candidates
    improve = SimpleTactics.improve


class EconomicPlayer(Planner):
    def open(self, message):
        opening = Opening(self.board, message, self.side, self.rng)
        return opening.search(10, 7, 8)


class HorizonPlayer(EconomicPlayer):
    battle_class = ShallowHorizon


class ControlPlayer(EconomicPlayer):
    battle_class = Horizon


class FlowControl(Planner):
    battle_class = Horizon


class OriginalHybrid(WarEconomy):
    def choose(self):
        pos = self.pos[self.side]
        cap = pos.enemy_home
        attack = sum(pos.troops[u] for u in pos.sources[cap])
        defense = pos.troops[cap] + pos.hostile[cap]
        if attack > defense:
            all_in = concentrate(pos, [], cap)
            secured = insure(pos, all_in)
            if sum(q for _, v, q in secured if v == cap) > defense:
                return secured
            if self.ref.points[self.side] > self.ref.points[1 - self.side]:
                return all_in
        moves = super().choose()
        return insure(pos, moves)


class HybridPlayer(Planner):
    battle_class = OriginalHybrid


class RacePlayer(ControlPlayer):
    def open(self, message):
        race = Race(self.board, message, self.side, self.rng)
        return race.search(7, 6, 8)
