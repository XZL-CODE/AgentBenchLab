"""用自对弈记录拟合：哪些局面特征真正预示胜负。纯标准库逻辑回归（牛顿法），按整局留出验证。"""
import math, sys
rows = [list(map(float, l.split())) for l in open(sys.argv[1] if len(sys.argv) > 1 else "feats.txt")]
names = ["pd", "inc", "arm", "cut", "prs", "grd"]
def solve(A, b):
    n = len(b); M = [r[:] + [b[i]] for i, r in enumerate(A)]
    for c in range(n):
        p = max(range(c, n), key=lambda r: abs(M[r][c])); M[c], M[p] = M[p], M[c]
        for r in range(n):
            if r != c:
                f = M[r][c] / M[c][c]
                for k in range(c, n + 1): M[r][k] -= f * M[c][k]
    return [M[i][n] / M[i][i] for i in range(n)]
def fit(X, y, l2=1.0):
    d = len(X[0]); w = [0.0] * d
    for _ in range(12):
        g = [-l2 * v for v in w]; H = [[l2 * (i == j) for j in range(d)] for i in range(d)]
        for x, t in zip(X, y):
            z = max(-30, min(30, sum(a * b for a, b in zip(w, x)))); p = 1 / (1 + math.exp(-z)); q = p * (1 - p)
            for i in range(d):
                g[i] += (t - p) * x[i]
                for j in range(d): H[i][j] += q * x[i] * x[j]
        w = [a + b for a, b in zip(w, solve(H, g))]
    return w
def loss(w, X, y):
    s = c = 0
    for x, t in zip(X, y):
        z = max(-30, min(30, sum(a * b for a, b in zip(w, x)))); p = 1 / (1 + math.exp(-z))
        s -= math.log(p if t else 1 - p); c += (z > 0) == (t > 0.5)
    return s / len(y), c / len(y)
games = {}
for r in rows: games.setdefault(r[0], []).append(r)
print("rows", len(rows), "seeds", len(games))
sets = {"all": range(6), "pd+inc+arm": [0, 1, 2], "inc+arm": [1, 2], "inc+arm+cut": [1, 2, 3], "inc+arm+prs+grd": [1, 2, 4, 5], "arm only": [2], "inc only": [1]}
for lo, hi in ((3, 10), (10, 18), (18, 35)):
    sel = [r for r in rows if lo <= r[2] < hi]
    tr = [r for r in sel if int(r[0]) % 4]; te = [r for r in sel if int(r[0]) % 4 == 0]
    print(f"turn {lo}-{hi}  train {len(tr)} test {len(te)}")
    for k, c in sets.items():
        X = [[r[3 + i] for i in c] for r in tr]; y = [r[1] for r in tr]
        Xt = [[r[3 + i] for i in c] for r in te]; yt = [r[1] for r in te]
        w = fit(X, y); L, A = loss(w, Xt, yt)
        print(f"   {k:18s} test logloss {L:.3f} acc {A:.2f}  " + " ".join(f"{names[i]}={v:+.3f}" for i, v in zip(c, w)))
