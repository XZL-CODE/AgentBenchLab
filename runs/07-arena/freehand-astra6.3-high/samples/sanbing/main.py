"""示范 bot「散兵」：每个据点随机派兵。主要用来演示收发格式。"""
import json
import random
import sys

rng = random.Random(7)
adj = {}
me = 0

for line in sys.stdin:
    msg = json.loads(line)
    if msg["type"] == "init":
        me = msg["you"]
        adj = {node["id"]: [] for node in msg["nodes"]}
        for a, b in msg["edges"]:
            adj[a].append(b)
            adj[b].append(a)
        print(json.dumps({"ready": True}), flush=True)
    elif msg["type"] == "turn":
        orders = []
        for i, owner in enumerate(msg["owner"]):
            troops = msg["troops"][i]
            if owner == me and troops >= 2 and rng.random() < 0.5:
                orders.append([i, rng.choice(adj[i]), rng.randint(1, troops)])
        print(json.dumps({"orders": orders}), flush=True)
    else:
        break
