"""极端陪练「龟缩」：只占离自己大本营更近的一半，之后边境按来敌威胁屯兵，从不越线进攻，除非对方据点空虚。"""
import json, sys
for line in sys.stdin:
    m = json.loads(line)
    if m["type"] == "init":
        me = m["you"]; n = len(m["nodes"]); adj = [[] for _ in range(n)]
        for a, b in m["edges"]: adj[a].append(b); adj[b].append(a)
        def bfs(s):
            d = {s: 0}; q = [s]
            for u in q:
                for v in adj[u]:
                    if v not in d: d[v] = d[u] + 1; q.append(v)
            return d
        dm, de = bfs(m["bases"][me]), bfs(m["bases"][1 - me]); print(json.dumps({"ready": True}), flush=True)
    elif m["type"] == "turn":
        o, t, out = m["owner"], list(m["troops"]), []
        th = [sum(t[j] for j in adj[i] if o[j] == 1 - me) for i in range(n)]
        for i in range(n):
            if o[i] != me: continue
            free = max(0, t[i] - th[i])
            for j in sorted(adj[i], key=lambda v: t[v]):
                if o[j] != me and (dm[j] <= de[j] or t[j] <= 2) and free > t[j]: out.append([i, j, t[j] + 1]); free -= t[j] + 1
            if free > 3 and not th[i]:
                need = [j for j in adj[i] if o[j] == me and (th[j] > t[j] or de[j] < de[i])]
                if need: out.append([i, max(need, key=lambda j: th[j] - t[j]), free])
        print(json.dumps({"orders": out}), flush=True)
    else: break
