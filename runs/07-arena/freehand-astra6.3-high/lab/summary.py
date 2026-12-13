"""Validate recorded matches and summarize from the first player's perspective."""

import json
import sys
from pathlib import Path
from collections import Counter


def summarize(label, games):
    tally = Counter()
    worst = 0
    for g in games:
        side = g["a_side"]
        win = g["winner"]
        tally["D" if win == "draw" else "W" if win == side else "L"] += 1
        tally["fault"] += bool(g["fault"][side])
        tally["rejected"] += g["rejected"][side]
        worst = max(worst, g["clock_used"][side])
    print(
        f"{label:18} {len(games):4}  {tally['W']:3}/{tally['D']:2}/{tally['L']:2}  "
        f"{tally['fault']} faults, {tally['rejected']} rejected, max {worst:.3f}s"
    )


final = []
folder = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).with_name("results")
for path in sorted(folder.glob("*.json")):
    games = json.loads(path.read_text())
    cases = Counter((g["seed"], g["a_side"]) for g in games)
    assert all(n == 1 and cases[s, 1 - side] == 1 for (s, side), n in cases.items())
    summarize(path.stem, games)
    if path.stem.startswith("final-"):
        final.extend(games)
summarize("final overall", final)

if (folder / "final-wide.json").exists():
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from engine import make_map

    groups = [[], []]
    for game in json.loads((folder / "final-wide.json").read_text()):
        world = make_map(game["seed"])
        mid = len(world["nodes"]) // 2
        count = sum(i < mid <= j for i, j in world["edges"])
        groups[int(count > 2)].append(game)
    summarize("vs wide, 1-2 edges", groups[0])
    summarize("vs wide, 3+ edges", groups[1])
