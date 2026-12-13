"""Main entry point for Duanliang tournament bot."""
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
            # Keep 0.28s hard reserve so we NEVER time out even under CPU load
            usable = max(0.0, clock - 0.28)
            base_share = usable / turns_left

            # Check if pure non-contact opening beam search applies
            if turn <= 8 and clock > 0.45 and min_territory_dist(info, owner) >= 4:
                budget = min(0.040 if turn == 0 else 0.018, usable * 0.22)
                orders = plan_opening(info, turn, owner, troops, points, budget)
                planner.prev_state = None
            else:
                # Tactical simultaneous-move matrix + 2-ply rollout
                # Give slightly higher budget to active contact midgame turns
                budget = min(0.024, max(0.004, base_share * 1.45))
                orders = planner.plan(turn, owner, troops, points, budget, clock)

            sys.stdout.write(json.dumps({"orders": orders}, separators=(",", ":")) + "\n")
            sys.stdout.flush()
        else:
            break


if __name__ == "__main__":
    main()
