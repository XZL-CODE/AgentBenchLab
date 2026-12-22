"""拟合战术静态评估。python fit_evaly.py 输出文件 正则 样本文件..."""
import sys, numpy as np
YT = [7, 11, 16, 24, 45, 1000]
out, lam = sys.argv[1], float(sys.argv[2]); D = np.vstack([np.loadtxt(f) for f in sys.argv[3:]]); rng = np.random.default_rng(0)
drop = [int(v) for v in __import__("os").environ.get("DROP", "").split(",") if v]
turn, y, X = D[:, 0], D[:, 1], D[:, 2:].copy(); X[:, drop] = 0; n = X.shape[1]; W = np.zeros((len(YT), n)); lo = 0
def fit(x, t):
    x = np.vstack([x, -x]); t = np.concatenate([t, 1 - t]); sd = x.std(0) + 1e-9; z = x / sd; w = np.zeros(n)
    for _ in range(40):
        p = 1 / (1 + np.exp(-np.clip(z @ w, -30, 30))); g = z.T @ (p - t) + lam * w; H = (z.T * (p * (1 - p))) @ z + lam * np.eye(n); d = np.linalg.solve(H, g); w -= d
        if np.abs(d).max() < 1e-7: break
    return np.where(sd > 1e-6, w / sd, 0)
def ll(x, t, w): p = np.clip(1 / (1 + np.exp(-np.clip(x @ w, -30, 30))), 1e-9, 1 - 1e-9); return -(t * np.log(p) + (1 - t) * np.log(1 - p)).mean(), ((p > .5) == (t > .5)).mean()
for b, hi in enumerate(YT):
    m = (turn >= lo) & (turn < hi); x, t = X[m], y[m]; k = len(x) * 4 // 5   # 样本按对局顺序写出，前后切分避免同局泄漏
    xb = np.zeros_like(x); xb[:, :6] = x[:, :6]; a0, c0 = ll(xb[k:], t[k:], fit(xb[:k], t[:k])); a, c = ll(x[k:], t[k:], fit(x[:k], t[:k])); W[b] = fit(x, t)
    print(f"turn {lo:>2}-{hi-1:<3} n {len(x):>6} heldout ll basic {a0:.4f} acc {c0:.3f} -> full {a:.4f} acc {c:.3f}\n    ", " ".join(f"{i}:{v:+.3f}" for i, v in enumerate(W[b]) if v)); lo = hi
np.savetxt(out, W, fmt="%.6g")
