"""把示范对手「贪吃」的走法照搬成类，供进程内快速对打。"""
from collections import deque
class Tactician:
    def __init__(self, m):
        self.me = m["you"]; self.adj = {nd["id"]: [] for nd in m["nodes"]}; self.value = {nd["id"]: nd["value"] for nd in m["nodes"]}
        for a, b in m["edges"]: self.adj[a].append(b); self.adj[b].append(a)
    def act(self, msg):
        owner, troops, me, adj, value = msg["owner"], msg["troops"], self.me, self.adj, self.value
        out = {}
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
                if troops[i] > troops[v] + 1: out[(i, v)] = troops[v] + 1
            else:
                v = min(adj[i], key=lambda v: steps.get(v, 99)); out[(i, v)] = troops[i]
        return out
