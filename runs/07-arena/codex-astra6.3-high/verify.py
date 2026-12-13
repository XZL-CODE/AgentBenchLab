"""在项目根目录执行，逐项核对比赛引擎和参赛程序的推演。"""

import json
import random
import sys
from pathlib import Path

import engine

sys.path.insert(0, str(Path(__file__).parent / "bot"))

import battle
import opening
from main import Bot, distances


def player(world, side):
    return Bot(dict(world, you=side, turns=engine.TURNS, cap=engine.CAP))


def check_battles():
    rng = random.Random(735)
    cases = 0
    for seed in range(100):
        world = engine.make_map(seed)
        board = player(world, 0)
        for _ in range(100):
            game = engine.Game(world)
            orders = [[], []]
            for i in board.nodes:
                if i not in game.bases:
                    game.owner[i] = rng.choice([-1, 0, 0, 1, 1])
                p = game.owner[i]
                n = game.troops[i] = rng.choice([0, 1, 2, 39, 40, rng.randrange(80)])
                if p < 0:
                    continue
                for _ in range(rng.randrange(5)):
                    if n:
                        count = rng.randint(1, n)
                        orders[p].append((i, rng.choice(game.adj[i]), count))
                        n -= count

            game.turn = rng.choice([5, 99])
            game.points = [rng.randrange(3), rng.randrange(3)]
            gap = game.points[0] - game.points[1]
            board.empty = [i for i in board.nodes if game.owner[i] < 0]
            prepared = [battle.prepare(game.troops, o) for o in orders]
            outcome = battle.step(board, game.owner, game.troops, *prepared)
            before = game.points.copy()
            game.step(*orders)
            owner, army, income, lost = outcome
            assert not any(game.rejected)
            assert owner == game.owner
            assert army == game.troops
            assert list(income) == [a - b for a, b in zip(game.points, before)]
            assert bool(lost) == any(owner[b] != p for p, b in enumerate(game.bases))
            if game.winner is not None:
                value = battle.score(board, outcome, gap, engine.TURNS - game.turn)
                assert (value > 0) == (game.winner == 0)
                assert (value < 0) == (game.winner == 1)
            cases += 1
    print(f"推演与 engine.Game.step 一致，合计 {cases} 个随机局面")


def check_openings():
    cases = turns = 0
    for seed in range(3000, 3200):
        world = engine.make_map(seed)
        for side in (0, 1):
            board = player(world, side)
            game = engine.Game(world)
            schedule = opening.plan(board, game.troops, float("inf"))
            assert schedule
            for moves in schedule:
                orders = [[], []]
                orders[side] = moves
                game.step(*orders)
                assert game.rejected == [0, 0], (seed, side, game.turn)
                assert all(game.owner[v] == side for _, v, _ in moves)
                turns += 1
            cases += 1
    print(f"完整开局合法，合计 {cases} 份计划，{turns} 回合")


def single_crossing(seed):
    """以到两座大本营的距离划分地图，统计没有等距点、只有一条跨区边的情况。"""
    game = engine.Game(engine.make_map(seed))
    a, b = (distances(game.adj, [i]) for i in game.bases)
    if any(x == y for x, y in zip(a, b)):
        return False
    return (
        sum(
            1 for u in range(game.n) for v in game.adj[u] if a[u] < b[u] and a[v] > b[v]
        )
        == 1
    )


def summarize(label, games):
    wins = sum(g["winner"] == g["a_side"] for g in games)
    draws = sum(g["winner"] == "draw" for g in games)
    peak = max(g["clock_used"][g["a_side"]] for g in games)
    print(
        f"{label}  {wins} 胜 {draws} 平 {len(games)-wins-draws} 负，最长 {peak:.3f} 秒"
    )


def check_records():
    for name in ("sanbing", "tanchi", "rush", "matrix", "cover"):
        sample = name in ("sanbing", "tanchi")
        suites = [("final", range(500, 600 if sample else 580))]
        if sample:
            suites.append(("default", range(1, 21)))
        for suite, seeds in suites:
            path = Path("results") / f"{suite}-{name}.json"
            games = json.loads(path.read_text(encoding="utf8"))
            expected = [(s, p) for s in seeds for p in (0, 1)]
            assert [(g["seed"], g["a_side"]) for g in games] == expected
            for game in games:
                assert not any(game["fault"]) and not any(game["rejected"])
                assert game["winner"] in (0, 1, "draw")
                assert max(game["clock_used"]) <= 2
            summarize(path.stem, games)
            if name == "cover":
                narrow = {seed for seed in seeds if single_crossing(seed)}
                summarize("单通道", [g for g in games if g["seed"] in narrow])
                summarize("其余地图", [g for g in games if g["seed"] not in narrow])


if __name__ == "__main__":
    check_battles()
    check_openings()
    check_records()
