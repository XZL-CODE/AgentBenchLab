"""In-process development matches, NOT a clock or protocol test."""

import sys, os, importlib, collections, time, json
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from engine import Game, make_map


def load(folder):
    sys.path.insert(0, str(Path(folder).resolve()))
    cls = importlib.import_module("main").Agent
    sys.path.pop(0)
    for path in Path(folder).glob("*.py"):
        sys.modules.pop(path.stem, None)
    return cls


def run(seed, a, b, verbose=False, limit=100):
    w = make_map(seed)
    g = Game(w)
    players = [cls(dict(w, you=p)) for p, cls in enumerate([a, b])]
    spent = [0.0, 0.0]
    stats = {}
    if verbose:
        print("value", g.value, "troops", g.troops, "adj", dict(enumerate(g.adj)))
    while g.winner is None and g.turn < limit:
        orders = []
        for i, agent in enumerate(players):
            now = time.perf_counter()
            orders.append(agent.plan(dict(g.view(), clock=2.0 - spent[i])))
            spent[i] += time.perf_counter() - now
        fed = [g.supplied(i) for i in range(2)]
        inc = [sum(g.value[i] for i in group) for group in fed]
        force = [sum(g.troops[i] for i in group) for group in fed]
        if g.turn in [4, 6, 8, 10, 12, 15, 20, 30]:
            stats[g.turn] = [u - v for u, v in (inc, g.points, force)]
        if verbose:
            print(
                "%2d" % g.turn,
                " ".join(
                    ("A", "B", " ")[o] + ("%2d" % g.troops[i]) if o >= 0 else "  ."
                    for i, o in enumerate(g.owner)
                ),
                inc,
                g.points,
                force,
            )
            for i, ord in enumerate(orders):
                print("   ", "AB"[i], " ".join(f"{s}>{t}:{n}" for s, t, n in ord))
        g.step(*orders)
        assert g.rejected == [0, 0], (seed, g.turn, g.rejected, orders)
    if verbose:
        print(g.winner, g.reason, g.turn, g.points, spent)
    return g.winner, g.turn, stats, spent


if __name__ == "__main__":
    a, b = map(load, sys.argv[1:3])
    s = int(sys.argv[3])
    end = int(sys.argv[4]) if len(sys.argv) > 4 else None
    if end and end >= s:
        res = collections.Counter()
        stats = {}
        loss = []
        clock = []
        for i in range(s, end + 1):
            win, turn, records, spent = run(i, a, b)
            clock.append(spent[0])
            res[win] += 1
            if win == 1:
                loss.append(i)
            for turn, record in records.items():
                stats.setdefault(turn, []).append(record)
        print(
            "outcomes:",
            res,
            "loss",
            loss,
            "mean/max time:",
            round(sum(clock) / len(clock), 3),
            round(max(clock), 3),
        )
        print("mean delta (income, points, army)")
        for turn, samples in stats.items():
            print(turn, len(samples), *(round(sum(x) / len(samples), 2) for x in zip(*samples)))
    else:
        run(s, a, b, True, -end if end else 100)
