"""在搜索循环里用 CMA-ES 联合调策略参数与评估权重。
python tune3.py 输出前缀 初始theta 初始evalx 代数 每代地图数 b1 b2 对手..."""
import subprocess, sys, math, os, time, numpy as np
out, th0, ev0, gens, cnt, b1, b2 = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5]), sys.argv[6], sys.argv[7]; opps = sys.argv[8:]
FI = [0, 1, 2, 3, 4, 5, 7, 14]
names = [l.split()[0] for l in subprocess.run(["./lab", "names"], capture_output=True, text=True).stdout.split("\n") if l]
d = {l.split()[0]: float(l.split()[1]) for l in open(th0) if l.strip()}
act = ["HOLD_ATT", "HOLD_BASE", "N_B", "N_C", "N_CONT", "E_A", "E_B", "E_F", "E_SUP", "FE", "FE_T", "GAMMA", "E_BASE"]
W0 = np.loadtxt(ev0); C0 = np.loadtxt(sys.argv[2].replace(".theta", ".ec")) if os.path.exists(sys.argv[2].replace(".theta", ".ec")) else W0[2:6][:, FI].mean(0)
x0 = np.array([d[a] for a in act] + list(C0)); n = len(x0)
sc = np.array([max(0.3 * abs(d[a]), 0.12) for a in act] + [0.02, 0.04, 0.04, 0.03, 0.15, 0.15, 0.05, 0.08])
lo = np.array([0.0] * len(act) + [0.0, -0.5, -0.5, -0.1, -5, -5, -1, -1]); hi = np.array([5, 3, 5, 10, 3, 50, 20, 20, 2, 20, 3, 0.95, 50] + [1, 1, 1, 1, 5, 5, 1, 1])
def dec(z): return np.clip(x0 + z * sc, lo, hi)
def full(x): e = dict(d); e.update(zip(act, x[:len(act)])); return [e.get(k, 0.0) for k in names] + list(x[len(act):])
def save(x, pre):
    e = dict(d); e.update(zip(act, x[:len(act)])); open(pre + ".theta", "w").write("".join(f"{k} {v:.5g}\n" for k, v in e.items()))
    W = W0.copy(); W[:7, :] = 0; W[:7, FI] = x[len(act):]; np.savetxt(pre + ".evalx", W, fmt="%.6g"); np.savetxt(pre + ".ec", x[len(act):])
rng = np.random.default_rng(int(os.environ.get("SEED", "1"))); lam = int(os.environ.get("LAM", "16")); mu = lam // 2
w = np.log(mu + 0.5) - np.log(np.arange(1, mu + 1)); w /= w.sum(); mueff = 1 / (w ** 2).sum()
cc = (4 + mueff / n) / (n + 4 + 2 * mueff / n); cs = (mueff + 2) / (n + mueff + 5); c1 = 2 / ((n + 1.3) ** 2 + mueff); cmu = min(1 - c1, 2 * (mueff - 2 + 1 / mueff) / ((n + 2) ** 2 + mueff)); damps = 1 + 2 * max(0, math.sqrt((mueff - 1) / (n + 1)) - 1) + cs
m = np.zeros(n); sig = float(os.environ.get("SIG", "0.6")); C = np.eye(n); pc = np.zeros(n); ps = np.zeros(n); chiN = math.sqrt(n) * (1 - 1 / (4 * n) + 1 / (21 * n * n))
save(dec(m), out)
srv = subprocess.Popen(["./lab", "serve3", "data/train.txt", b1, b2, th0, ev0, *opps], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True); srv.stdout.readline()
t0 = time.time(); ema = None
for g in range(gens):
    D2, B = np.linalg.eigh(C); D = np.sqrt(np.maximum(D2, 1e-12)); half = rng.standard_normal((lam // 2, n)); Z = np.vstack([half, -half]); Y = Z * D @ B.T; X = m + sig * Y
    P = [dec(x) for x in X]; lo_map = int(rng.integers(0, 3900))
    srv.stdin.write(f"{lo_map} {cnt} {lam}\n" + "\n".join(" ".join(f"{v:.8g}" for v in full(p)) for p in P) + "\n"); srv.stdin.flush()
    f = np.array([float(srv.stdout.readline()) for _ in P]); idx = np.argsort(-f)[:mu]; ym = w @ Y[idx]; m = m + sig * ym
    m = (np.clip(x0 + m * sc, lo, hi) - x0) / sc
    ps = (1 - cs) * ps + math.sqrt(cs * (2 - cs) * mueff) * (B @ ((B.T @ ym) / D)); hs = np.linalg.norm(ps) / math.sqrt(1 - (1 - cs) ** (2 * (g + 1))) < (1.4 + 2 / (n + 1)) * chiN
    pc = (1 - cc) * pc + hs * math.sqrt(cc * (2 - cc) * mueff) * ym; C = (1 - c1 - cmu) * C + c1 * (np.outer(pc, pc) + (1 - hs) * cc * (2 - cc) * C) + cmu * (Y[idx].T * w) @ Y[idx]
    sig = min(1.0, sig * math.exp((cs / damps) * (np.linalg.norm(ps) / chiN - 1))); ema = f.mean() if ema is None else 0.8 * ema + 0.2 * f.mean()
    print(g, f"pop mean {f.mean():.3f} ema {ema:.3f} best {f.max():.3f} sig {sig:.3f} t {time.time()-t0:.0f}s", flush=True); save(dec(m), out)
