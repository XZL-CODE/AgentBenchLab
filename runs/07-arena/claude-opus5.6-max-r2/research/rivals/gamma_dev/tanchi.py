from collections import deque
adj = {}; value = {}; me = 0
def setup(msg):
    global adj, value, me
    me = msg["you"]; adj = {nd["id"]: [] for nd in msg["nodes"]}; value = {nd["id"]: nd["value"] for nd in msg["nodes"]}
    for a, b in msg["edges"]: adj[a].append(b); adj[b].append(a)
def act(m, t):
    owner = m["owner"]; troops = m["troops"]; orders = []
    steps = {i: 0 for i in adj if owner[i] != me}; todo = deque(steps)
    while todo:
        u = todo.popleft()
        for v in adj[u]:
            if v not in steps: steps[v] = steps[u] + 1; todo.append(v)
    for i in adj:
        if owner[i] != me or troops[i] == 0: continue
        tg = [v for v in adj[i] if owner[v] != me]
        if tg:
            v = min(tg, key=lambda v: (troops[v], -value[v]))
            if troops[i] > troops[v] + 1: orders.append([i, v, troops[v] + 1])
        else:
            v = min(adj[i], key=lambda v: steps.get(v, 99)); orders.append([i, v, troops[i]])
    return orders
