"""阶梯第 4 档「断粮手」：在「稳扎」的基础上守住自己的咽喉，优先打能切断对方补给的据点，收官阶段抢分。"""
from collections import deque
import json
import sys

adj = {}
value = {}
me = 0
base = 0
enemy_base = 0
turns = 100


def reach(owner, player, start, skip=None):
    """从 start 出发只经过 player 的据点能到的集合，skip 视为不可通过。"""
    if owner[start] != player or start == skip:
        return set()
    seen, todo = {start}, [start]
    while todo:
        u = todo.pop()
        for v in adj[u]:
            if v not in seen and v != skip and owner[v] == player:
                seen.add(v)
                todo.append(v)
    return seen


def plan(turn, owner, troops):
    foe = 1 - me
    mine = [i for i in adj if owner[i] == me]
    fed = reach(owner, me, base)
    foe_fed = reach(owner, foe, enemy_base)
    late = turns - turn <= 6

    # 丢掉某个据点会断掉多少产能：自己的用来决定守多少，对方的用来决定先打谁
    def cut(player, home, node, supplied):
        rest = reach(owner, player, home, skip=node)
        return sum(value[i] for i in supplied if i not in rest)

    keep = {}
    for i in mine:
        threat = sum(troops[v] for v in adj[i] if owner[v] == foe)
        biggest = max((troops[v] for v in adj[i] if owner[v] == foe), default=0)
        if i == base:
            want = threat + 2 if threat else 0
        elif i in fed and threat and cut(me, base, i, fed) > value[i]:
            want = threat + 1          # 咽喉：按相邻敌军总和来守
        else:
            want = biggest             # 普通据点：按最大的一股来守
        keep[i] = min(troops[i], 0 if late and i != base else want)
    spare = {i: troops[i] - keep[i] for i in mine}
    orders = []
    targets = {v for i in mine for v in adj[i] if owner[v] != me}

    def cost(v):
        if owner[v] < 0:
            return troops[v] + 1
        back = max((troops[u] for u in adj[v] if owner[u] == foe), default=0)
        return troops[v] + 2 + (0 if late else min(back, troops[v]) // 2)

    def gain(v):
        if owner[v] < 0:
            return value[v]
        if v == enemy_base:
            return 50
        return 2 * value[v] + (2 * cut(foe, enemy_base, v, foe_fed) if v in foe_fed else 0)

    for v in sorted(targets, key=lambda v: -gain(v) / (cost(v) + 1)):
        sources = sorted((i for i in adj[v] if owner[i] == me and spare[i] > 0), key=lambda i: -spare[i])
        need = cost(v)
        if sum(spare[i] for i in sources) < need:
            continue
        for i in sources:
            send = min(spare[i], need)
            orders.append([i, v, send])
            spare[i] -= send
            need -= send
            if need <= 0:
                break
    # 后方的兵往前线送：优先送到挨着敌人的前线
    steps = {i: (0 if owner[i] == foe else 2) for i in adj if owner[i] != me}
    todo = deque(sorted(steps, key=steps.get))
    while todo:
        u = todo.popleft()
        for v in adj[u]:
            if v not in steps or steps[v] > steps[u] + 1:
                steps[v] = steps[u] + 1
                todo.append(v)
    for i in mine:
        if spare[i] > 0 and all(owner[v] == me for v in adj[i]):
            v = min(adj[i], key=lambda v: steps.get(v, 99))
            orders.append([i, v, spare[i]])
    return orders


for line in sys.stdin:
    msg = json.loads(line)
    if msg["type"] == "init":
        me = msg["you"]
        base, enemy_base = msg["bases"][me], msg["bases"][1 - me]
        turns = msg["turns"]
        adj = {node["id"]: [] for node in msg["nodes"]}
        value = {node["id"]: node["value"] for node in msg["nodes"]}
        for a, b in msg["edges"]:
            adj[a].append(b)
            adj[b].append(a)
        print(json.dumps({"ready": True}), flush=True)
    elif msg["type"] == "turn":
        print(json.dumps({"orders": plan(msg["turn"], msg["owner"], msg["troops"])}), flush=True)
    else:
        break
