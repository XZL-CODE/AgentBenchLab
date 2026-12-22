"""真实裁判下每回合实际推演多少步、每步多久。python dbg_steps.py A B 种子 并行数（A、B 须是本项目的 bot 目录）"""
import sys, pathlib, collections
root = pathlib.Path(__file__).resolve().parents[1]; sys.path.insert(0, str(root)); import arena
from concurrent.futures import ProcessPoolExecutor
def instrument(folder):
    """复制一份 bot，让它把每回合步数写到标准错误。"""
    import shutil
    src = pathlib.Path(folder); dst = root / "research/dbg" / src.name; shutil.rmtree(dst, ignore_errors=True); dst.mkdir(parents=True)
    for p in src.glob("*.py"): shutil.copy(p, dst)
    s = (dst / "main.py").read_text(encoding="utf8")
    s = s.replace('            send({"orders": orders})', '            sys.stderr.write(f"{turn} {bot.counter[0] - LAST[0]} {bot.H} {(perf_counter() - start) * 1e3:.2f}\\n"); LAST[0] = bot.counter[0]\n            send({"orders": orders})').replace("def send(obj):", "LAST = [0]\n\n\ndef send(obj):", 1)
    (dst / "main.py").write_text(s, encoding="utf8"); return str(dst)


def run(a):
    A, B, seed, sw = a; out = {}; oc = arena.Player.close
    def close(self):
        if not self.log.closed: self.log.seek(0); out[str(self.folder)] = self.log.read().decode()
        oc(self)
    arena.Player.close = close; r = arena.play(B, A, seed) if sw else arena.play(A, B, seed); arena.Player.close = oc; return r["winner"] == (1 if sw else 0), out[A], out[B]
if __name__ == "__main__":
    A, B, seeds, jobs = sys.argv[1:5]; A, B = instrument(A), instrument(B); todo = [(A, B, s, sw) for s in arena.parse_seeds(seeds) for sw in (False, True)]; W = 0; S = [collections.defaultdict(list), collections.defaultdict(list)]
    with ProcessPoolExecutor(int(jobs)) as ex:
        for w, x, y in ex.map(run, todo):
            W += w
            for k, t in enumerate((x, y)):
                for l in t.splitlines(): a = l.split(); S[k][min(int(a[0]) // 8, 6)].append((int(a[1]), int(a[2]), float(a[3])))
    print("胜", W, "/", len(todo))
    for g in sorted(S[0]):
        f = lambda v: f"{sum(e[0] for e in v)/len(v):5.0f} 步 H{sum(e[1] for e in v)/len(v):.1f} {sum(e[2] for e in v)/len(v):5.1f} 毫秒 {1e3*sum(e[2] for e in v)/max(1,sum(e[0] for e in v)):4.0f} 微秒/步"
        print(f"回合 {g*8:>2}+  A {f(S[0][g])}   B {f(S[1][g]) if S[1][g] else ''}")
