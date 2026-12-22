"""用大样本（二进制特征）拟合 evaly。DROP=要去掉的特征  python fit_y2.py yc.bin 输出.evaly [正则] [阶段平滑]"""
import sys, os, numpy as np
YT = [7, 11, 16, 24, 45, 1000]; YF = 26; lam = float(sys.argv[3]) if len(sys.argv) > 3 else 5
D = np.fromfile(sys.argv[1], dtype=np.float32).reshape(-1, 3 + YF).astype(np.float64); turn, y, gid, X = D[:, 0], D[:, 1], D[:, 2].astype(np.int64), D[:, 3:]
drop = [int(v) for v in os.environ.get("DROP", "").split(",") if v]; keep = [i for i in range(YF) if i not in drop and X[:, i].std() > 0]; val = gid % 10 == 0; W = np.zeros((len(YT), YF)); lo = 0; tot = []
for b, hi in enumerate(YT):
    m = (turn >= lo) & (turn < hi); x, t = X[m & ~val][:, keep], y[m & ~val]; xv, tv = X[m & val][:, keep], y[m & val]; sd = np.sqrt((x ** 2).mean(0)); z = x / sd; w = np.zeros(len(keep))
    lb = lam * [1, 1, 1, 1, 10, 200][b]
    for _ in range(80):
        p = 1 / (1 + np.exp(-np.clip(z @ w, -30, 30))); g = z.T @ (p - t) + lb * w; d = np.linalg.solve((z.T * (p * (1 - p))) @ z + lb * np.eye(len(keep)), g); d *= min(1, 1.0 / np.abs(d).max()); w -= d
        if np.abs(d).max() < 1e-7: break
    p = np.clip(1 / (1 + np.exp(-np.clip(xv / sd @ w, -30, 30))), 1e-6, 1 - 1e-6); l = -(tv * np.log(p) + (1 - tv) * np.log(1 - p)).mean(); tot.append(l); W[b, keep] = w / sd
    print(f"turn {lo}-{hi - 1} n {len(x)} val ll {l:.4f}", " ".join(f"{i}:{v:+.3f}" for i, v in zip(keep, w / sd))); lo = hi
np.savetxt(sys.argv[2], W, fmt="%.6g"); print("mean", np.mean(tot))
