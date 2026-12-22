"""训练查表评估（逻辑回归，Adam，小批量）。python fit_evalz.py cells.bin 输出.evalz [正则] [轮数]"""
import sys, time, numpy as np
ZP, ZG, ZL = 5, 11, 64; ZT = 3*10*10*6 + 3*9*9 + 15 + 100 + 20 + 270
lam = float(sys.argv[3]) if len(sys.argv) > 3 else 1e-4; EP = int(sys.argv[4]) if len(sys.argv) > 4 else 25
raw = np.fromfile(sys.argv[1], dtype=np.int32).reshape(-1, 3 + ZG + ZL)
ph, win, gid = raw[:, 0], raw[:, 1], raw[:, 2]; G = raw[:, 3:3 + ZG].view(np.float32).copy(); idx = raw[:, 3 + ZG:]; y = np.where(win == 0, 1.0, np.where(win == 1, 0.0, 0.5)).astype(np.float32)
val = (gid % 10) == 0; S = np.sign(idx).astype(np.float32); J = np.abs(idx) - 1; J[J < 0] = ZT; print("positions", len(y), "val", val.sum())
rng = np.random.default_rng(0)
# 参数：共享表 + 各阶段增量；全局项按阶段独立
Ws, Wd, Wg = np.zeros(ZT + 1, np.float32), np.zeros((ZP, ZT + 1), np.float32), np.zeros((ZP, ZG), np.float32)
def fwd(b): p = ph[b]; j = J[b]; return ((Ws[j] + Wd[p[:, None], j]) * S[b]).sum(1) + (Wg[p] * G[b]).sum(1)
def report(tag):
    v = np.where(val)[0]; z = np.concatenate([fwd(v[i:i + 50000]) for i in range(0, len(v), 50000)]); p = np.clip(1 / (1 + np.exp(-z)), 1e-6, 1 - 1e-6); l = -(y[v] * np.log(p) + (1 - y[v]) * np.log(1 - p))
    print(tag, "val ll", " ".join(f"{l[ph[v] == q].mean():.4f}" for q in range(ZP)), f"all {l.mean():.4f}", flush=True); return l.mean()
P = [Ws, Wd, Wg]; M = [np.zeros_like(x) for x in P]; V = [np.zeros_like(x) for x in P]; tr = np.where(~val)[0]; B = 8192; step = 0; t0 = time.time(); best = (9, None)
for ep in range(EP):
    rng.shuffle(tr); lr = 0.01 * (0.5 * (1 + np.cos(np.pi * ep / EP))) + 2e-4
    for i in range(0, len(tr) - B + 1, B):
        b = tr[i:i + B]; j = J[b]; s = S[b]; p = ph[b]; r = (1 / (1 + np.exp(-fwd(b))) - y[b]) / B; c = (s * r[:, None]).ravel()
        gs = np.bincount(j.ravel(), c, ZT + 1).astype(np.float32); gd = np.bincount((p[:, None] * (ZT + 1) + j).ravel(), c, ZP * (ZT + 1)).reshape(ZP, ZT + 1).astype(np.float32)
        gg = np.zeros((ZP, ZG), np.float32); np.add.at(gg, p, G[b] * r[:, None]); gs[ZT] = 0; gd[:, ZT] = 0
        step += 1
        for w, g, m, v, l in zip(P, (gs, gd, gg), M, V, (lam, 3 * lam, 0.1 * lam)):
            g = g + l * w; m *= 0.9; m += 0.1 * g; v *= 0.999; v += 0.001 * g * g; w -= lr * (m / (1 - 0.9 ** step)) / (np.sqrt(v / (1 - 0.999 ** step)) + 1e-8)
    if ep % 4 == 3 or ep == EP - 1:
        l = report(f"ep {ep} t {time.time() - t0:.0f}s")
        if l < best[0]: best = (l, [w.copy() for w in P])
Ws, Wd, Wg = best[1]
with open(sys.argv[2], "wb") as f: Wg.astype(np.float32).tofile(f); (Ws[None, :ZT] + Wd[:, :ZT]).astype(np.float32).tofile(f)
