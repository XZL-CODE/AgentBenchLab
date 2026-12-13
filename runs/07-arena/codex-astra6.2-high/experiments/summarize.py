"""Summarize the retained official referee results, from player A's seat."""

import csv
from collections import Counter, defaultdict
from pathlib import Path


def main():
    groups = defaultdict(list)
    with Path(__file__).with_name("games.csv").open(
        encoding="utf8", newline=""
    ) as file:
        for row in csv.DictReader(file):
            groups[row["batch"]].append(row)
    print(
        "batch                games  win draw loss  baseW baseL  faults rejects    maxA"
    )
    for name, rows in groups.items():
        seats = Counter((r["seed"], r["a_side"]) for r in rows)
        assert all(
            count == 1 and (seed, str(1 - int(side))) in seats
            for (seed, side), count in seats.items()
        )
        record = Counter(r["result"] for r in rows)
        captures = Counter(r["result"] for r in rows if r["reason"] == "占领对方大本营")
        faults = sum(bool(r["a_fault"]) for r in rows)
        rejects = sum(int(r["a_rejected"]) for r in rows)
        clock = max(float(r["a_seconds"]) for r in rows)
        print(
            f"{name:20} {len(rows):5} {record['win']:4} {record['draw']:4} {record['loss']:4}"
            f" {captures['win']:6} {captures['loss']:5} {faults:7} {rejects:7} {clock:7.3f}"
        )


if __name__ == "__main__":
    main()
