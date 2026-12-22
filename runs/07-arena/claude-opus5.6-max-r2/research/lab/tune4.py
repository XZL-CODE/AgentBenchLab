"""最终结构的搜索内联合调参（CMA-ES，对数尺度）。
python tune4.py 输出前缀 初始theta 初始evaly 秒数上限 每代地图数 搜索规格 对手..."""
import subprocess, sys, math, os, time, numpy as np
out, th0, ev0, lim, cnt, spec = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4]), int(sys.argv[5]), sys.argv[6]; opps = sys.argv[7:]; BIN = os.environ.get("BIN", "./lab6"); YF = 26
names = [l.split()[0] for l in subprocess.run([BIN, "names"], capture_output=True, text=True).stdout.split("\n") if l]
d = {l.split()[0]: float(l.split()[1]) for l in open(th0) if l.strip()}; dflt = {l.split()[0]: float(l.split()[1]) for l in subprocess.run([BIN, "names"], capture_output=True, text=True).stdout.split("\n") if l}
for k in names: d.setdefault(k, dflt[k])
act = ["HOLD_ATT", "HOLD_BASE", "N_B", "N_C", "N_CONT", "E_A", "E_B", "E_F", "E_SUP", "FE", "FE_T", "GAMMA", "E_BASE", "DEM_N", "DEM_E", "DEM_E0", "SAT"]; floor = {"FE_T": 0.01, "E_SUP": 0.05, "SAT": 0.02}
W0 = np.loadtxt(ev0); feats = [i for i in range(YF) if np.abs(W0[:, i]).max() > 0]; b0 = np.array([max(d[a], floor.get(a, 1e-3)) for a in act]); n = len(act) + len(feats); step = np.array([0.35] * len(act) + [0.35] * len(feats))
def dec(x): v = b0 * np.exp(step[:len(act)] * x[:len(act)]); v[act.index("GAMMA")] = min(v[act.index("GAMMA")], 0.9); return v, np.exp(step[len(act):] * x[len(act):])
def line(x): v, e = dec(x); q = dict(d); q.update(zip(act, v)); mul = np.ones(YF); mul[feats] = e; return " ".join(f"{q[k]:.8g}" for k in names) + " " + " ".join(f"{u:.8g}" for u in mul)
def save(x, pre): v, e = dec(x); q = dict(d); q.update(zip(act, v)); open(pre + ".theta", "w").write("".join(f"{k} {u:.6g}\n" for k, u in q.items())); W = W0.copy(); W[:, feats] *= e; np.savetxt(pre + ".evaly", W, fmt="%.6g")
rng = np.random.default_rng(int(os.environ.get("SEED", "1"))); lam = int(os.environ.get("LAM", "20")); mu = lam // 2; w = np.log(mu + 0.5) - np.log(np.arange(1, mu + 1)); w /= w.sum(); mueff = 1 / (w ** 2).sum()
cc = (4 + mueff / n) / (n + 4 + 2 * mueff / n); cs = (mueff + 2) / (n + mueff + 5); c1 = 2 / ((n + 1.3) ** 2 + mueff); cmu = min(1 - c1, 2 * (mueff - 2 + 1 / mueff) / ((n + 2) ** 2 + mueff)); damps = 1 + 2 * max(0, math.sqrt((mueff - 1) / (n + 1)) - 1) + cs
m = np.zeros(n); sig = float(os.environ.get("SIG", "0.7")); C = np.eye(n); pc = np.zeros(n); ps = np.zeros(n); chiN = math.sqrt(n) * (1 - 1 / (4 * n) + 1 / (21 * n * n)); save(m, out)
srv = subprocess.Popen([BIN, "serve4", "data/train.txt", f"s3:{th0}:{ev0}:{spec}", *opps], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True); srv.stdout.readline(); t0 = time.time(); ema = None; g = 0
while time.time() - t0 < lim:
    D2, B = np.linalg.eigh(C); D = np.sqrt(np.maximum(D2, 1e-12)); half = rng.standard_normal((lam // 2, n)); Z = np.vstack([half, -half]); Y = Z * D @ B.T; X = m + sig * Y; lo_map = int(rng.integers(0, 3900))
    srv.stdin.write(f"{lo_map} {cnt} {lam}\n" + "\n".join(line(x) for x in X) + "\n"); srv.stdin.flush(); R = np.array([[float(v) for v in srv.stdout.readline().split()] for _ in X]); f = R.mean(1) - 0.002 * (X ** 2).mean(1)
    idx = np.argsort(-f)[:mu]; ym = w @ Y[idx]; m = m + sig * ym; ps = (1 - cs) * ps + math.sqrt(cs * (2 - cs) * mueff) * (B @ ((B.T @ ym) / D)); hs = np.linalg.norm(ps) / math.sqrt(1 - (1 - cs) ** (2 * (g + 1))) < (1.4 + 2 / (n + 1)) * chiN
    pc = (1 - cc) * pc + hs * math.sqrt(cc * (2 - cc) * mueff) * ym; C = (1 - c1 - cmu) * C + c1 * (np.outer(pc, pc) + (1 - hs) * cc * (2 - cc) * C) + cmu * (Y[idx].T * w) @ Y[idx]; sig = min(1.2, sig * math.exp((cs / damps) * (np.linalg.norm(ps) / chiN - 1)))
    r = R.mean(0); ema = r if ema is None else 0.85 * ema + 0.15 * r; g += 1; print(g, "pop", " ".join(f"{v:.3f}" for v in r), "ema", " ".join(f"{v:.3f}" for v in ema), f"best {f.max():.3f} sig {sig:.3f} t {time.time() - t0:.0f}s", flush=True); save(m, out)
