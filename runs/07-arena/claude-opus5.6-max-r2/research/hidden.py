"""检查 bot 有没有被吞掉的异常：收集标准错误，并统计每回合裁判侧耗时。python hidden.py A B 种子列表"""
import sys, pathlib, collections
root = pathlib.Path(__file__).resolve().parents[1]; sys.path.insert(0, str(root)); import arena
from concurrent.futures import ProcessPoolExecutor
def run(a):
    A, B, seed, sw = a; err = {}; tm = collections.defaultdict(list); oc, oa = arena.Player.close, arena.Player.ask
    def close(self): err[str(self.folder)] = self.stderr_tail() if not self.log.closed else err.get(str(self.folder), ""); oc(self)
    def ask(self, m, limit): r = oa(self, m, limit); m.get("type") == "turn" and tm[str(self.folder)].append(r[1]); return r
    arena.Player.close, arena.Player.ask = close, ask; r = arena.play(B, A, seed) if sw else arena.play(A, B, seed); arena.Player.close, arena.Player.ask = oc, oa
    me = 1 if sw else 0; return seed, me, r["winner"] == me, r["turns"], err.get(A, ""), err.get(B, ""), tm[A], tm[B]
if __name__ == "__main__":
    A, B, seeds = sys.argv[1:4]; todo = [(A, B, s, sw) for s in arena.parse_seeds(seeds) for sw in (False, True)]; W = 0; ea = eb = 0; ta = collections.defaultdict(list); tb = collections.defaultdict(list)
    with ProcessPoolExecutor(3) as ex:
        for seed, me, w, t, e1, e2, x, y in ex.map(run, todo):
            W += w; ea += bool(e1); eb += bool(e2); (e1 or e2) and print(seed, me, "A 标准错误:", e1[-300:], "B:", e2[-300:])
            for i, v in enumerate(x): ta[min(i // 8, 6)].append(v)
            for i, v in enumerate(y): tb[min(i // 8, 6)].append(v)
    print("胜", W, "/", len(todo), " 有标准错误输出的局 A", ea, "B", eb)
    for k in sorted(ta): print(f"回合 {k*8}+ 每回合毫秒 A {1e3*sum(ta[k])/len(ta[k]):.1f}  B {1e3*sum(tb[k])/len(tb[k]):.1f}")
