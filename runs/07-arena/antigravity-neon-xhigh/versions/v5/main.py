"""Main entry point for Duanliang tournament bot (v5)."""
import json
import sys

from opening import min_territory_dist, plan_opening
from planner import TacticalPlanner
from sim import MapInfo


def main():
    info = None
    planner = None

    for line in sys.stdin:
        msg = json.loads(line)
        mtype = msg["type"]
        if mtype == "init":
            info = MapInfo(msg)
            planner = TacticalPlanner(info)
            sys.stdout.write('{"ready":true}\n')
            sys.stdout.flush()
        elif mtype == "turn":
            turn = msg["turn"]
            owner = msg["owner"]
            troops = msg["troops"]
            points = msg["points"]
            clock = msg.get("clock", 2.0)

            turns_left = max(1, info.turns - turn)
            # Keep 0.35s hard reserve so we NEVER time out even under heavy CPU contention
            usable = max(0.0, clock - 0.35)
            base_share = usable / turns_left

            if turn <= 8 and clock > 0.50 and min_territory_dist(info, owner) >= 4:
                budget = min(0.036 if turn == 0 else 0.016, usable * 0.20)
                orders = plan_opening(info, turn, owner, troops, points, budget)
                planner.prev_state = None
            else:
                budget = min(0.019, max(0.0035, base_share * 1.28))
                orders = planner.plan(turn, owner, troops, points, budget, clock)

            sys.stdout.write(json.dumps({"orders": orders}, separators=(",", ":")) + "\n")
            sys.stdout.flush()
        else:
            break


if __name__ == "__main__":
    main()
