"""按回合分段拟合扩展评估。python fit_evalx.py 输出文件 正则 样本文件..."""
import sys, numpy as np
XT = [5, 8, 11, 15, 20, 27, 38, 60, 1000]
out, lam = sys.argv[1], float(sys.argv[2]); D = np.vstack([np.loadtxt(f) for f in sys.argv[3:]])
drop = [int(v) for v in __import__("os").environ.get("DROP", "").split(",") if v]
turn, y, X = D[:, 0], D[:, 1], D[:, 2:].copy(); X[:, drop] = 0; n = X.shape[1]; W = np.zeros((len(XT), n)); lo = 0
def fit(x, t):
    x = np.vstack([x, -x]); t = np.concatenate([t, 1 - t]); sd = x.std(0) + 1e-9; z = x / sd; w = np.zeros(n)
    for _ in range(60):
        p = 1 / (1 + np.exp(-z @ w)); g = z.T @ (p - t) + lam * w; H = (z.T * (p * (1 - p))) @ z + lam * np.eye(n); d = np.linalg.solve(H, g); w -= d
        if np.abs(d).max() < 1e-7: break
    return w / sd
def ll(x, t, w): p = np.clip(1 / (1 + np.exp(-x @ w)), 1e-9, 1 - 1e-9); return -(t * np.log(p) + (1 - t) * np.log(1 - p)).mean(), ((p > .5) == (t > .5)).mean()
for b, hi in enumerate(XT):
    m = (turn >= lo) & (turn < hi); x, t = X[m], y[m]; k = len(x) * 4 // 5
    if len(x) > 300:
        a, c = ll(x[k:], t[k:], fit(x[:k], t[:k])); base = [0, 2, 3, 4, 5]; xb = np.zeros_like(x); xb[:, base] = x[:, base]; a0, _ = ll(xb[k:], t[k:], fit(xb[:k], t[:k]))
        W[b] = fit(x, t); print(f"turn {lo:>2}-{hi-1:<3} n {len(x):>6} heldout ll {a:.4f} (basic {a0:.4f}) acc {c:.3f}", " ".join(f"{v:+.3f}" for v in W[b]))
    lo = hi
np.savetxt(out, W, fmt="%.6g")
