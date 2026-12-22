"""用自对弈样本按时间段拟合逻辑回归评估函数。python fit_eval.py 样本文件 输出文件"""
import sys, numpy as np
D = np.loadtxt(sys.argv[1]); turn, y, X = D[:, 0], D[:, 1], D[:, 2:]
NB, n = 10, X.shape[1]
W = np.zeros((NB, n)); tot = []
# 镜像增广：换边后特征取负、结果取反，保证无偏置
for b in range(NB):
    m = np.minimum(NB - 1, (turn * NB // 100)) == b
    x, t = X[m], y[m]
    if len(x) < 200: continue
    x = np.vstack([x, -x]); t = np.concatenate([t, 1 - t])
    sd = x.std(0) + 1e-9; z = x / sd; w = np.zeros(n); lam = 3.0
    for _ in range(50):
        p = 1 / (1 + np.exp(-z @ w)); g = z.T @ (p - t) + lam * w; H = (z.T * (p * (1 - p))) @ z + lam * np.eye(n)
        d = np.linalg.solve(H, g); w -= d
        if np.abs(d).max() < 1e-7: break
    p = 1 / (1 + np.exp(-z @ w)); ll = -(t * np.log(p + 1e-12) + (1 - t) * np.log(1 - p + 1e-12)).mean(); acc = ((p > .5) == (t > .5)).mean()
    W[b] = w / sd; tot.append(ll); print(b, len(x) // 2, f"logloss {ll:.4f} acc {acc:.3f}", " ".join(f"{v:+.4f}" for v in W[b]))
np.savetxt(sys.argv[2], W, fmt="%.6g"); print("mean logloss", np.mean(tot))
