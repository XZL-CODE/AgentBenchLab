"""极端陪练「冲家」：所有兵沿最短路直扑对方大本营，挡路的中立点打得动就打。"""
import json, sys
for line in sys.stdin:
    m = json.loads(line)
    if m["type"] == "init":
        me = m["you"]; adj = [[] for _ in m["nodes"]]
        for a, b in m["edges"]: adj[a].append(b); adj[b].append(a)
        goal = m["bases"][1 - me]; dist = {goal: 0}; q = [goal]
        for u in q:
            for v in adj[u]:
                if v not in dist: dist[v] = dist[u] + 1; q.append(v)
        print(json.dumps({"ready": True}), flush=True)
    elif m["type"] == "turn":
        o, t, out = m["owner"], m["troops"], []
        for i in range(len(o)):
            if o[i] == me and t[i]:
                j = min(adj[i], key=lambda v: (dist[v], 0 if o[v] == me else t[v]))
                if o[j] == me or t[i] > t[j]: out.append([i, j, t[i]])
        print(json.dumps({"orders": out}), flush=True)
    else: break
