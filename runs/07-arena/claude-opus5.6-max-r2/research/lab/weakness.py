"""按地图特征统计胜率。python weakness.py games输出文件..."""
import sys, pathlib, collections
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2])); import engine
def feat(seed):
    w = engine.make_map(seed); n = len(w["nodes"]); adj = [[] for _ in range(n)]
    for a, b in w["edges"]: adj[a].append(b); adj[b].append(a)
    s, t = w["bases"]; d = {s: 0}; q = [s]
    for u in q:
        for v in adj[u]:
            if v not in d: d[v] = d[u] + 1; q.append(v)
    # 两个大本营之间点不相交的通路数（最大流，点容量 1）
    cap = collections.defaultdict(int); g = collections.defaultdict(set)
    def add(x, y, c): cap[x, y] += c; g[x].add(y); g[y].add(x)
    for i in range(n): add((i, 0), (i, 1), 99 if i in (s, t) else 1)
    for a, b in w["edges"]: add((a, 1), (b, 0), 1); add((b, 1), (a, 0), 1)
    f = 0
    while True:
        pre = {(s, 0): None}; q = [(s, 0)]
        for u in q:
            for v in g[u]:
                if v not in pre and cap[u, v] > 0: pre[v] = u; q.append(v)
        if (t, 1) not in pre: break
        x = (t, 1)
        while pre[x] is not None: cap[pre[x], x] -= 1; cap[x, pre[x]] += 1; x = pre[x]
        f += 1
    near = [w["nodes"][v]["value"] / w["troops"][v] for v in adj[s]]
    return {"大本营距离": min(d[t], 10), "据点数": n, "独立通路数": f, "大本营出口数": len(adj[s]), "开局富裕度": "高" if max(near) > 0.25 else "低"}
F = {}
for path in sys.argv[1:]:
    G = [l.split() for l in open(path)]; res = collections.defaultdict(lambda: collections.defaultdict(list)); side = collections.defaultdict(list); T = {"胜": [], "负": []}
    for r in G:
        s = int(r[0]); F.setdefault(s, None); F[s] = F[s] or feat(s); v = float(r[2]); side[int(r[1])].append(v); T["胜" if v == 1 else "负"].append(int(r[3]))
        for k, x in F[s].items(): res[k][x].append(v)
    A = [float(r[2]) for r in G]; print(f"== {path} 总胜率 {sum(A)/len(A):.3f}（{len(A)} 局）", "执 0/1 方", {k: round(sum(v)/len(v), 3) for k, v in side.items()}, "终局回合中位", {k: sorted(v)[len(v)//2] for k, v in T.items() if v})
    for k, d in res.items(): print("  ", k, "  ".join(f"{x}:{sum(v)/len(v):.2f}({len(v)})" for x, v in sorted(d.items(), key=lambda e: str(e[0]).zfill(3))))
    by = collections.defaultdict(list)
    for r in G: by[r[0]].append(float(r[2]))
    print("   同图换边两局全负的比例", round(sum(sum(v) == 0 for v in by.values()) / len(by), 3), " 独立时期望", round((1 - sum(A)/len(A)) ** 2, 3))
