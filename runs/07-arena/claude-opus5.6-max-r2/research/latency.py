"""记录每回合裁判侧实测耗时，找出超预算的回合。python latency.py A B 种子列表 重复次数"""
import sys, pathlib, time
root = pathlib.Path(__file__).resolve().parents[1]; sys.path.insert(0, str(root)); import arena
from concurrent.futures import ProcessPoolExecutor
def run(a):
    A, B, seed, sw = a; log = {}; orig = arena.Player.ask
    def ask(self, message, limit):
        c0 = time.process_time(); r = orig(self, message, limit); log.setdefault(str(self.folder), []).append((r[1], message.get("turn", -1), round(limit, 2))); return r
    arena.Player.ask = ask; r = arena.play(B, A, seed) if sw else arena.play(A, B, seed); arena.Player.ask = orig
    L = [x for x in log[A] if x[1] >= 0]; me = 1 if sw else 0
    return seed, me, r["turns"], r["clock_used"][me], r["fault"][me], sorted(L, reverse=True)[:3], sum(x[0] > 0.1 for x in L)
if __name__ == "__main__":
    A, B, seeds, rep = sys.argv[1:5]; todo = [(A, B, s, sw) for _ in range(int(rep)) for s in arena.parse_seeds(seeds) for sw in (False, True)]; worst = []
    with ProcessPoolExecutor(4) as ex:
        for seed, me, t, used, fault, top, n in ex.map(run, todo): worst += [(x[0], x[1], x[2], seed, me) for x in top]; (fault or n) and print(seed, me, f"终局 {t} 用时 {used} {fault or ''} 最慢的回合(秒,回合,剩余)", [(round(a, 3), b, c) for a, b, c in top], "超过0.1秒的回合数", n)
    worst.sort(reverse=True); print("全部对局里最慢的 8 个回合：", [(round(a, 3), f"回合{b}", f"剩余{c}", s) for a, b, c, s, _ in worst[:8]])
