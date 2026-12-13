"""Collect board features from self-play and fit a symmetric linear win model."""

import argparse
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "bot"), str(ROOT / "experiments" / "variants"), str(ROOT)]

from campaign import FieldPlayer
from reference import ControlPlayer, Greedy, HorizonPlayer, SearchPlayer
from engine import Game, make_map
from strategy import Board
from value import features


def collect(job):
    seed, heavy = job
    world = make_map(seed)
    game = Game(world)
    world.update(cap=40, turns=100)
    board = Board(world)
    types = (Greedy, SearchPlayer, HorizonPlayer, ControlPlayer, FieldPlayer)
    if heavy:
        pair = (types[1 + seed % 4], types[1 + seed // 4 % 4])
    else:
        pair = (types[seed % 2], types[(seed // 2) % 2])
    players = [cls(dict(world, you=p)) for p, cls in enumerate(pair)]
    observations = []
    while game.winner is None:
        msg = game.view()
        if game.turn % 2 == 1:
            observations.append(
                features(board, game.owner, game.troops, game.points, 100 - game.turn)
            )
        msg["clock"] = (100 - game.turn) * 0.014 + 0.13
        game.step(*(player.plan(msg.copy()) for player in players))
    outcome = 0 if game.winner == "draw" else 1 - 2 * game.winner
    return observations, outcome


def fit(games):
    import numpy as np

    x = []
    y = []
    weight = []
    for observations, outcome in games:
        x.extend(observations)
        y.extend([outcome] * len(observations))
        weight.extend([1 / max(10, len(observations)) ** 0.65] * len(observations))
    x = np.array(x)
    y = np.array(y)
    w = np.array(weight)
    scale = (0.1 + np.average(x**2, axis=0, weights=w)) ** 0.5
    x /= scale
    theta = np.zeros(x.shape[1])
    y = (1 + y) / 2
    for _ in range(12):
        pred = 1 / (1 + np.exp(-np.clip(x @ theta, -25, 25)))
        curvature = w * pred * (1 - pred)
        penalty = 1.8
        hessian = x.T @ (x * curvature[:, None]) + np.eye(x.shape[1]) * penalty
        gradient = x.T @ (w * (pred - y)) + penalty * theta
        theta -= np.linalg.solve(hessian, gradient)
    return (theta / scale).tolist()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--jobs", type=int, default=4)
    parser.add_argument("--games", type=int, default=800)
    parser.add_argument("--start", type=int, default=5000)
    options = parser.parse_args()
    jobs = [
        (i, i % 3 == 0) for i in range(options.start, options.start + options.games)
    ]
    with ProcessPoolExecutor(options.jobs) as pool:
        games = list(pool.map(collect, jobs, chunksize=2))
    weights = fit(games)
    print(len(games), "games,", sum(len(row[0]) for row in games), "positions")
    print([round(x, 5) for x in weights])


if __name__ == "__main__":
    main()
