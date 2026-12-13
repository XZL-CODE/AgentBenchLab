"""隐藏对手「直捣」：不扩张，全军沿最短路直扑对方大本营。用来检验参赛 bot 守不守得住家。"""
from collections import deque
import json
import sys

adj = {}
toward = {}
me = 0

for line in sys.stdin:
    msg = json.loads(line)
    if msg["type"] == "init":
        me = msg["you"]
        adj = {node["id"]: [] for node in msg["nodes"]}
        for a, b in msg["edges"]:
            adj[a].append(b)
            adj[b].append(a)
        goal = msg["bases"][1 - me]
        dist = {goal: 0}
        todo = deque([goal])
        while todo:
            u = todo.popleft()
            for v in adj[u]:
                if v not in dist:
                    dist[v] = dist[u] + 1
                    todo.append(v)
        toward = {u: min(adj[u], key=lambda v: dist[v]) for u in adj if u != goal}
        print(json.dumps({"ready": True}), flush=True)
    elif msg["type"] == "turn":
        owner, troops = msg["owner"], msg["troops"]
        orders = []
        for i in adj:
            if owner[i] == me and troops[i] > 0 and i in toward:
                v = toward[i]
                if owner[v] == me or troops[i] > troops[v] + 1:   # 路上的据点打得下才动，否则原地攒兵
                    orders.append([i, v, troops[i]])
        print(json.dumps({"orders": orders}), flush=True)
    else:
        break
