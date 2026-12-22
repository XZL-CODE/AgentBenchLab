"""CMA-ES 调策略参数：python tune.py 输出文件 初始文件|def 代数 每代地图数 对手1 [对手2 ...]
对手里写 self 表示当前均值（每 RESELF 代更新一次的自对弈对手）。"""
import subprocess, sys, math, os, numpy as np
out, init, gens, cnt = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); opps = sys.argv[5:]
names, x0 = [], []
BIN = os.environ.get("BIN", "./lab"); ACT = os.environ.get("ACT", "").split(",") if os.environ.get("ACT") else None
for line in subprocess.run([BIN, "names"], capture_output=True, text=True).stdout.split("\n"):
    if line: k, v = line.split(); names.append(k); x0.append(float(v))
if init != "def":
    d = {l.split()[0]: float(l.split()[1]) for l in open(init) if l.strip()}
    x0 = [d.get(k, v) for k, v in zip(names, x0)]
x0 = np.array(x0); n = len(x0)
scale = np.maximum(np.abs(x0) * 0.5, 0.15)
if ACT: scale = np.array([v if k in ACT else 0.0 for k, v in zip(names, scale)])
lo = np.zeros(n)
hi = np.full(n, 1e9)
hi[names.index("GAMMA")] = 0.98
def dec(z): return np.clip(x0 + z * scale, lo, hi)
def start(o): return subprocess.Popen([BIN, "serve", "data/train.txt", *o], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
def write(x, path):
    with open(path, "w") as f:
        for k, v in zip(names, x): f.write(f"{k} {v:.5g}\n")
RESELF = 12
rng = np.random.default_rng(int(os.environ.get("SEED", "1")))
lam = int(os.environ.get("LAM", "24")); mu = lam // 2
w = np.log(mu + 0.5) - np.log(np.arange(1, mu + 1)); w /= w.sum(); mueff = 1 / (w ** 2).sum()
cc = (4 + mueff / n) / (n + 4 + 2 * mueff / n); cs = (mueff + 2) / (n + mueff + 5)
c1 = 2 / ((n + 1.3) ** 2 + mueff); cmu = min(1 - c1, 2 * (mueff - 2 + 1 / mueff) / ((n + 2) ** 2 + mueff)); damps = 1 + 2 * max(0, math.sqrt((mueff - 1) / (n + 1)) - 1) + cs
m = np.zeros(n); sig = 0.35; C = np.eye(n); pc = np.zeros(n); ps = np.zeros(n); chiN = math.sqrt(n) * (1 - 1 / (4 * n) + 1 / (21 * n * n))
write(dec(m), out)
tag = out + ".self"
write(dec(m), tag)
def oplist(): return [("pol:" + tag if o == "self" else o) for o in opps]
srv = start(oplist()); srv.stdout.readline()
for g in range(gens):
    if g and g % RESELF == 0 and "self" in opps:
        write(dec(m), tag); srv.stdin.close(); srv.wait(); srv = start(oplist()); srv.stdout.readline()
    D2, B = np.linalg.eigh(C); D = np.sqrt(np.maximum(D2, 1e-12))
    Z = rng.standard_normal((lam, n)); Y = Z * D @ B.T; X = m + sig * Y
    lo_map = int(rng.integers(0, 4000 - cnt))
    P = np.vstack([dec(x) for x in X] + [dec(m)])
    srv.stdin.write(f"{lo_map} {cnt} {len(P)}\n" + "\n".join(" ".join(f"{v:.8g}" for v in p) for p in P) + "\n"); srv.stdin.flush()
    R = np.array([[float(v) for v in srv.stdout.readline().split()] for _ in P])
    pen = np.array([(np.maximum(0, lo - (x0 + x * scale)) ** 2).sum() for x in X])
    f = R[:-1].mean(1) - 0.02 * pen
    idx = np.argsort(-f)[:mu]
    ym = w @ Y[idx]; m = m + sig * ym
    ps = (1 - cs) * ps + math.sqrt(cs * (2 - cs) * mueff) * (B @ ((B.T @ ym) / D))
    hs = np.linalg.norm(ps) / math.sqrt(1 - (1 - cs) ** (2 * (g + 1))) < (1.4 + 2 / (n + 1)) * chiN
    pc = (1 - cc) * pc + hs * math.sqrt(cc * (2 - cc) * mueff) * ym
    C = (1 - c1 - cmu) * C + c1 * (np.outer(pc, pc) + (1 - hs) * cc * (2 - cc) * C) + cmu * (Y[idx].T * w) @ Y[idx]
    sig *= math.exp((cs / damps) * (np.linalg.norm(ps) / chiN - 1)); sig = min(sig, 1.0)
    if g % 10 == 0 or g == gens - 1:
        print(g, "mean", " ".join(f"{v:.3f}" for v in R[-1]), "best", f"{f.max():.3f}", "sig", f"{sig:.3f}", flush=True); write(dec(m), out)
write(dec(m), out)
