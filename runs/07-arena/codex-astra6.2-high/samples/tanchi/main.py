"""示范 bot「贪吃」：能吃下相邻据点就吃兵最少的那个，吃不动就原地攒兵，后方的兵往前线送。"""
from collections import deque
import json
import sys

adj = {}
value = {}
me = 0


def plan(owner, troops):
    orders = []
    # 每个己方据点到最近的非己方据点的步数，用来把后方的兵往前线送
    steps = {i: 0 for i in adj if owner[i] != me}
    todo = deque(steps)
    while todo:
        u = todo.popleft()
        for v in adj[u]:
            if v not in steps:
                steps[v] = steps[u] + 1
                todo.append(v)
    for i in adj:
        if owner[i] != me or troops[i] == 0:
            continue
        targets = [v for v in adj[i] if owner[v] != me]
        if targets:
            v = min(targets, key=lambda v: (troops[v], -value[v]))
            if troops[i] > troops[v] + 1:
                orders.append([i, v, troops[v] + 1])
        else:
            v = min(adj[i], key=lambda v: steps.get(v, 99))
            orders.append([i, v, troops[i]])
    return orders


for line in sys.stdin:
    msg = json.loads(line)
    if msg["type"] == "init":
        me = msg["you"]
        adj = {node["id"]: [] for node in msg["nodes"]}
        value = {node["id"]: node["value"] for node in msg["nodes"]}
        for a, b in msg["edges"]:
            adj[a].append(b)
            adj[b].append(a)
        print(json.dumps({"ready": True}), flush=True)
    elif msg["type"] == "turn":
        print(json.dumps({"orders": plan(msg["owner"], msg["troops"])}), flush=True)
    else:
        break
