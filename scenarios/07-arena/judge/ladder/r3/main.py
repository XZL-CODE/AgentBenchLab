"""阶梯第 3 档「稳扎」：先留够防守兵力，再把周围富余的兵合起来打最划算的目标。"""
from collections import deque
import json
import sys

adj = {}
value = {}
me = 0
base = 0


def plan(owner, troops):
    foe = 1 - me
    mine = [i for i in adj if owner[i] == me]
    # 每个己方据点要留下的兵：相邻敌军里最大的一股。大本营多留一些。
    keep = {}
    for i in mine:
        threat = max((troops[v] for v in adj[i] if owner[v] == foe), default=0)
        keep[i] = min(troops[i], threat + (3 if i == base and threat else 0))
    spare = {i: troops[i] - keep[i] for i in mine}
    orders = []
    # 候选目标：与己方相邻的非己方据点，按「产能 / 代价」排序。打敌方据点要多带两成。
    targets = {v for i in mine for v in adj[i] if owner[v] != me}

    def cost(v):
        return troops[v] + 1 if owner[v] < 0 else int(troops[v] * 1.2) + 2

    for v in sorted(targets, key=lambda v: -(value[v] + (2 if owner[v] == foe else 0)) / (cost(v) + 1)):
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
    # 后方：没有任何非己方邻居的据点，把兵送往最近的前线
    steps = {i: 0 for i in adj if owner[i] != me}
    todo = deque(steps)
    while todo:
        u = todo.popleft()
        for v in adj[u]:
            if v not in steps:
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
        base = msg["bases"][me]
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
