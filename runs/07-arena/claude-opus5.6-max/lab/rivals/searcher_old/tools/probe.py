import sys, time
sys.path.insert(0, "/home/user/07-arena/lab/rivals/searcher"); sys.path.insert(0, "/home/user/07-arena")
sys.dont_write_bytecode = True
import engine, main
w = engine.make_map(3)
b = main.Brain({"you": 0, "turns": 100, "cap": 40, "nodes": w["nodes"], "edges": w["edges"], "bases": w["bases"]})
s = "0A3 1B1 2B3 3A1 4B2 5B14 6B1 7A6 8A5 9B3 10A161 11A14 12B95 13A19 14A5 15B5 16B6 17A1 18A3 19A2 20B1 21A1 22A1 23B3"
import re
own, tr = [], []
for x in s.split():
    m = re.match(r"\d+([AB.])(\d+)", x); own.append("AB".find(m[1])); tr.append(int(m[2]))
msg = {"turn": 30, "owner": own, "troops": tr, "points": [497, 414], "clock": 1.2}
m = [sum(1 << i for i in range(b.n) if own[i] == p) for p in (0, 1)]
f = b.think(msg, time.perf_counter()); print("chosen", {(b.es[e], b.ed[e]): x for e, x in f.items()}, "roll", b.nroll, "style", b.style)
E = {(b.es[e], b.ed[e]): e for e in range(len(b.es))}
hold = b.policy(0, own, tr, m[0], m[1], b.ones, 0.0, 0.0, 70); print("policy", {(b.es[e], b.ed[e]): x for e, x in hold.items()})
opp = b.policy(1, own, tr, m[1], m[0], b.ones, 0.0, 0.0, 70); print("opp", {(b.es[e], b.ed[e]): x for e, x in opp.items()})
def ev(f, d): return round(b.rollout(own, tr, m[0], m[1], 497, 414, 30, f, opp, b.ones, (0.0, 0.0), b.ones, (0.0, 0.0), d), 1)
base = {e: x for e, x in hold.items() if b.es[e] != 10}
for name, g in {"policy": hold, "hold10": base, "all12": {**base, E[10, 12]: 161}, "all5": {**base, E[10, 5]: 161}, "12+5": {**base, E[10, 12]: 110, E[10, 5]: 40}, "chosen": f}.items():
    print(name, [ev(g, d) for d in (1, 2, 3, 4, 5, 6, 7, 8, 10, 14)])
print("---- models")
for st in b.models:
    op = b.policy(1, own, tr, m[1], m[0], b.ones, *st, 70)
    print(st, {(b.es[e], b.ed[e]): x for e, x in op.items()})
    for mine in ((0.0, 0.0), (1.0, 0.3)):
        for name, g in {"hold10": base, "all12": {**base, E[10, 12]: 161}, "all12b": {**f, E[10, 12]: 161}}.items():
            print("  ", mine, name, [round(b.rollout(own, tr, m[0], m[1], 497, 414, 30, g, op, b.ones, mine, b.ones, st, d), 1) for d in (1, 2, 3, 4, 5, 7, 10)])
