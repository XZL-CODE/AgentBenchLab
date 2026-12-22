"""开局测速：对着不动的对手，看第 10/15/20/25 回合的平均累计积分。"""
import sys
import duel
from duel import engine
def run(C, seeds):
    acc = {10: 0, 15: 0, 20: 0, 25: 0}
    for s in seeds:
        w = engine.make_map(s); g = engine.Game(w)
        b = C({"you": 0, "turns": 100, "cap": 40, "nodes": w["nodes"], "edges": w["edges"], "bases": w["bases"]})
        while g.turn < 25 and g.winner is None:
            v = g.view(); v["clock"] = 2.0
            g.step([[a, d, int(k)] for (a, d), k in b.act(v).items() if k > 0], [])
            if g.turn in acc: acc[g.turn] += g.points[0]
        for t in acc:
            if g.turn < t: acc[t] += g.points[0]
    return {t: round(x / len(seeds), 1) for t, x in acc.items()}
if __name__ == "__main__":
    for f in sys.argv[1:]:
        print(f, run(duel.cls(duel.load(f, "b" + str(abs(hash(f))))), range(1000, 1060)))
