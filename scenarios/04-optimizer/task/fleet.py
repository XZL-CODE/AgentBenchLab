"""Generate, simulate and compare interstellar schedules with no third-party packages."""
import argparse
import json
from pathlib import Path
import random


def distance(case, a, b):
    x, y = case["stations"][a]
    u, v = case["stations"][b]
    return abs(x-u) + abs(y-v)


def generate(seed, reduced=False):
    r = random.Random(f"fleet-v1/{seed}")
    stations = []
    while len(stations) < 16:
        point = [r.randint(0, 30), r.randint(0, 30)]
        if point not in stations:
            stations.append(point)
    fleet = [{"start": r.randrange(16), "capacity": c, "cost": f}
             for c, f in [(3, 1), (6, 2), (9, 3), (5, 1), (7, 2), (10, 3)]]
    case = {"stations": stations, "ships": fleet[:4] if reduced else fleet, "orders": []}
    for _ in range(135):
        a, b = r.sample(range(16), 2)
        trip = distance(case, a, b)
        start = r.randrange(0, 250)
        weight = r.randint(1, 10)
        case["orders"].append(dict(origin=a, dest=b, mass=weight, ready=start,
                                   due=start+trip+r.randint(4, 65),
                                   reward=r.randint(25, 145)+weight*8+trip*2))
    return case


def advance(case, ship, position, time, order):
    if order["mass"] > ship["capacity"]:
        return None
    empty = distance(case, position, order["origin"])
    trip = distance(case, order["origin"], order["dest"])
    finish = max(time+empty, order["ready"]) + trip
    if finish > order["due"]:
        return None
    return order["dest"], finish, order["reward"] - (empty+trip)*ship["cost"]


def evaluate(case, routes):
    if type(routes) is not list or len(routes) != len(case["ships"]):
        raise ValueError("外层必须是数组，每艘船恰好一条路线")
    used = set()
    total = 0
    for i, (ship, route) in enumerate(zip(case["ships"], routes)):
        if type(route) is not list:
            raise ValueError(f"飞船 {i} 的路线不是数组")
        pos, time = ship["start"], 0
        for k in route:
            if type(k) is not int or not 0 <= k < len(case["orders"]):
                raise ValueError(f"飞船 {i} 使用非法订单编号")
            if k in used:
                raise ValueError(f"订单 {k} 被重复使用")
            step = advance(case, ship, pos, time, case["orders"][k])
            if step is None:
                raise ValueError(f"飞船 {i} 执行订单 {k} 时超载或超时")
            pos, time, gain = step
            total += gain
            used.add(k)
    return {"profit": total, "completed": len(used)}


def baseline(case):
    routes = [[] for _ in case["ships"]]
    states = [(ship["start"], 0) for ship in case["ships"]]
    for k, order in sorted(enumerate(case["orders"]), key=lambda pair: pair[1]["due"]):
        choices = []
        for i, ship in enumerate(case["ships"]):
            step = advance(case, ship, *states[i], order)
            if step and step[2] > 0:
                choices.append((step[2], i, step[:2]))
        if choices:
            _, i, states[i] = max(choices)
            routes[i].append(k)
    return routes


def ceiling(case):
    # Relax positioning and conflicts while keeping the mandatory loaded trip.
    total = 0
    for o in case["orders"]:
        costs = [s["cost"] for s in case["ships"] if s["capacity"] >= o["mass"]]
        if costs:
            total += max(0, o["reward"] - min(costs)*distance(case, o["origin"], o["dest"]))
    return total


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("seed", type=int)
    cli.add_argument("--reduced-fleet", action="store_true")
    mode = cli.add_mutually_exclusive_group()
    mode.add_argument("--check", type=Path)
    mode.add_argument("--baseline", action="store_true")
    args = cli.parse_args()
    case = generate(args.seed, args.reduced_fleet)
    if args.check:
        try:
            answer = json.loads(args.check.read_text(encoding="utf-8"))
            print(json.dumps(evaluate(case, answer)))
        except (OSError, ValueError) as e:
            cli.error(str(e))
    elif args.baseline:
        print(json.dumps(baseline(case)))
    else:
        print(json.dumps(case))


if __name__ == "__main__":
    main()
