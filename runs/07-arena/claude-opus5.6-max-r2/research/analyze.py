"""逐回合对比双方兵力/产能/积分，定位输在哪一段。python research/analyze.py A B 种子列表 [--jobs n]
每行：种子 A执哪方 胜负 终局回合 | 第 5/10/15/20/25/30/40 回合的 兵力差/产能差（A 减 B）"""
import sys, pathlib, json
from concurrent.futures import ProcessPoolExecutor
root = pathlib.Path(__file__).resolve().parents[1]; sys.path.insert(0, str(root))
import arena, engine
MARK = (4, 8, 12, 16, 20, 25, 30, 40, 60)
def run(a):
    A, B, seed, sw = a; w = engine.make_map(seed); val = [x["value"] for x in w["nodes"]]; ser = {}
    def watch(before, orders, game):
        me = 1 if sw else 0; T = [0, 0]
        for i in range(game.n):
            if game.owner[i] >= 0: T[game.owner[i]] += game.troops[i]
        I = [sum(val[i] for i in game.supplied(p)) for p in (0, 1)]
        ser[game.turn] = (T[me] - T[1 - me], I[me] - I[1 - me], T[me], I[me])
    r = arena.play(B, A, seed, watch) if sw else arena.play(A, B, seed, watch); me = 1 if sw else 0
    res = "平" if r["winner"] == "draw" else "胜" if r["winner"] == me else "负"
    return seed, me, res, r["turns"], ser, r["fault"], r["clock_used"][me]
if __name__ == "__main__":
    A, B = sys.argv[1:3]; jobs = int(sys.argv[sys.argv.index("--jobs") + 1]) if "--jobs" in sys.argv else 2
    todo = [(A, B, s, sw) for s in arena.parse_seeds(sys.argv[3]) for sw in (False, True)]; W = 0
    with ProcessPoolExecutor(jobs) as ex:
        for seed, me, res, t, ser, fault, ck in ex.map(run, todo):
            W += res == "胜"; print(f"{seed:>6} 执{me} {res} t{t:<3} " + " ".join(f"{m}:{ser[m][0]:+d}/{ser[m][1]:+d}" for m in MARK if m in ser), f"用时{ck:.2f}", "" if fault == ["", ""] else fault)
    print("胜", W, "/", len(todo))
