"""Differentially check the bot's simultaneous transition against engine.Game."""

from pathlib import Path
from random import Random
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "bot"), str(ROOT)]

from combat import Deployment, Referee
from defense import insure
from engine import Game, make_map
from strategy import Board, Position


def compare(game, board, moves):
    msg = game.view()
    positions = [Position(board, game.owner, game.troops, p) for p in (0, 1)]
    ref = Referee(board, msg, positions)
    deploy = [Deployment(positions[p], moves[p]) for p in (0, 1)]
    for p, pos in enumerate(positions):
        home = pos.home
        maximal_defense = pos.troops[home] + sum(
            pos.troops[u] for u in pos.sources[home]
        )
        if maximal_defense >= pos.hostile[home]:
            guarded = insure(pos, moves[p])
            assert len(game.legal(p, guarded)) == len(guarded)
            rival = positions[1 - p]
            charge = [
                (u, home, pos.troops[u]) for u in rival.sources[home] if pos.troops[u]
            ]
            defense = Deployment(pos, guarded)
            attack = Deployment(rival, charge)
            a, b = (defense, attack) if p == 0 else (attack, defense)
            result, _ = ref.resolve(a, b, game.owner, game.troops)
            assert result[home] == p
    owner, troops, points, _, terminal = ref.transition(
        *deploy, game.owner, game.troops, game.points, 99 - game.turn
    )
    game.step(*moves)
    assert not any(game.rejected)
    assert (owner, troops, points) == (game.owner, game.troops, game.points)
    outcomes = {0: 10000, 1: -10000, "draw": 0, None: None}
    assert terminal == outcomes[game.winner]


def random_orders(game, rng):
    moves = [[], []]
    for i, p in enumerate(game.owner):
        if p < 0:
            continue
        left = game.troops[i]
        for _ in range(rng.randrange(len(game.adj[i]) + 2)):
            if left:
                q = rng.randint(1, left)
                moves[p].append((i, rng.choice(game.adj[i]), q))
                left -= q
    return moves


def main():
    rng = Random(314159)
    comparisons = 0
    for seed in range(100):
        world = make_map(seed)
        board = Board(world)
        for step in range(30):
            game = Game(world)
            game.owner = [rng.choice((-1, 0, 1)) for _ in game.owner]
            game.owner[board.base[0]] = 0
            game.owner[board.base[1]] = 1
            game.troops = [rng.randrange(85) for _ in game.troops]
            game.turn = 99 if step % 3 == 0 else rng.randrange(99)
            game.points = [rng.randrange(1000), rng.randrange(1000)]
            compare(game, board, random_orders(game, rng))
            comparisons += 1
    world = {
        "nodes": [{"value": 2} for _ in range(5)],
        "edges": [(0, 1), (1, 2), (2, 3), (3, 4), (1, 4), (0, 3)],
        "bases": [0, 4],
        "owner": [0, 0, -1, 1, 1],
        "troops": [3, 12, 4, 12, 3],
    }
    board = Board(world)
    for points in ([7, 1], [1, 7], [5, 5]):
        game = Game(world)
        game.points = list(points)
        compare(game, board, [[(1, 4, 9)], [(3, 0, 9)]])
        assert game.reason == "双方大本营同时失守" and game.points == points
    game = Game(world)
    compare(game, board, [[(1, 2, 6)], [(3, 2, 6)]])
    assert (game.owner[2], game.troops[2]) == (-1, 0)
    print(f"{comparisons} random transitions and 4 directed cases matched engine.Game")
    print("All coverable bases survived the maximal direct attack after order repair")


if __name__ == "__main__":
    main()
