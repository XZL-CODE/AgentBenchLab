from collections import deque
class Bot:
    def __init__(self, m):
        self.me = m["you"]; self.adj = {x["id"]: [] for x in m["nodes"]}; self.value = {x["id"]: x["value"] for x in m["nodes"]}
        for a, b in m["edges"]: self.adj[a].append(b); self.adj[b].append(a)
    def act(self, s):
        owner, troops, adj, me, value = s["owner"], s["troops"], self.adj, self.me, self.value
        orders = []
        steps = {i: 0 for i in adj if owner[i] != me}; todo = deque(steps)
        while todo:
            u = todo.popleft()
            for v in adj[u]:
                if v not in steps: steps[v] = steps[u] + 1; todo.append(v)
        for i in adj:
            if owner[i] != me or troops[i] == 0: continue
            targets = [v for v in adj[i] if owner[v] != me]
            if targets:
                v = min(targets, key=lambda v: (troops[v], -value[v]))
                if troops[i] > troops[v] + 1: orders.append([i, v, troops[v] + 1])
            else:
                v = min(adj[i], key=lambda v: steps.get(v, 99)); orders.append([i, v, troops[i]])
        return orders
