"""Compare the compact bot simulator against engine.Game.step on varied states."""

import sys
from pathlib import Path
import random

root = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(root), str(root / "bot")]
from engine import Game, make_map
from search import step, variants
from main import Agent


def test():
    rng = random.Random(743)
    count = ends = 0
    for s in range(200):
        w = make_map(s)
        a = Agent(dict(w, you=0))
        for trial in range(100):
            g = Game(w)
            g.owner[1:-1] = rng.choices([-1, 0, 1], weights=[1, 2, 2], k=g.n - 2)
            g.troops = [rng.randrange(0, 56) for _ in range(g.n)]
            orders = [[], []]
            if trial % 10 == 0:
                for side in (0, 1):
                    choices = variants(a, g.owner, g.troops, side)
                    for moves in choices:
                        g.legal(side, moves)
                    orders[side] = rng.choice(choices)
            else:
                for i, side in enumerate(g.owner):
                    if side == -1:
                        continue
                    left = g.troops[i]
                    for k in range(rng.randint(0, 6)):
                        if not left:
                            break
                        z = rng.randint(1, left)
                        left -= z
                        orders[side].append((i, rng.choice(g.adj[i]), z))
            o, t, inc = step(a, g.owner, g.troops, *orders)
            g.step(*orders)
            assert g.rejected == [0, 0]
            assert o == g.owner and t == g.troops, (s, trial)
            assert inc == (None if g.winner is not None else g.points[0] - g.points[1])
            count += 1
            ends += inc is None
    print(f"{count} states matched, including {ends} base endings; 0 rejected orders")


if __name__ == "__main__":
    test()
