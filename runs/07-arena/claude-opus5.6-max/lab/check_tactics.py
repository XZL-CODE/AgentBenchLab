"""随机局面检查安全层与后备策略：指令必须全部合法；守家被触发后最坏情况必须守住；必胜一击必须真能赢。"""
import sys, os, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..")); sys.path.insert(1, os.path.join(HERE, "..", "bot")); sys.dont_write_bytecode = True
import engine, copy
from brain import Brain
from tactics import guard, quick
seed = int(sys.argv[1]); rng = random.Random(seed); strikes = saves = checked = 0
for _ in range(int(sys.argv[2])):
    m = engine.make_map(rng.randrange(10 ** 6)); g = engine.Game(m); n = g.n; me = rng.randrange(2); op = 1 - me
    b = Brain({"you": me, "nodes": m["nodes"], "edges": m["edges"], "bases": m["bases"]}, [])
    for i in range(n):
        if i not in g.bases: g.owner[i] = rng.choice((-1, 0, 1))
        g.troops[i] = rng.randint(0, 25)
    g.turn = rng.randrange(100)
    base = quick(b, g.turn, g.owner, g.troops, me) if rng.random() < .5 else [[i, rng.choice(g.adj[i]), rng.randint(1, g.troops[i])] for i in range(n) if g.owner[i] == me and g.troops[i] and rng.random() < .7]
    before = copy.deepcopy(base); q = guard(b, g.owner, g.troops, base, me); assert base == before
    g.legal(me, base); assert g.rejected[me] == 0, "后备策略非法"; g.legal(me, q); assert g.rejected[me] == 0, ("安全层非法", q); checked += 1
    # 对方随机或全力扑向大本营
    foes = [j for j in g.adj[g.bases[me]] if g.owner[j] == op and g.troops[j]]
    need = g.troops[g.bases[op]] + sum(g.troops[j] for j in g.adj[g.bases[op]] if g.owner[j] == op); have = sum(g.troops[j] for j in g.adj[g.bases[op]] if g.owner[j] == me)
    for t in range(6):
        h = copy.deepcopy(g)
        if t == 0: o = [[j, g.bases[me], g.troops[j]] for j in foes]
        elif t == 1: o = [[j, g.bases[op], g.troops[j]] for j in g.adj[g.bases[op]] if g.owner[j] == op and g.troops[j]]
        else: o = [[i, rng.choice(g.adj[i]), rng.randint(1, g.troops[i])] for i in range(n) if g.owner[i] == op and g.troops[i] and rng.random() < .8]
        h.step(*((q, o) if me == 0 else (o, q)))
        if have > need: strikes += 1; assert h.owner[h.bases[op]] == me, "必胜一击没赢"
        if t == 0 and foes and q != base and have <= need:
            saves += 1; assert h.owner[h.bases[me]] == me, "守家失败"
print(f"检查 {checked} 个局面，必胜一击核对 {strikes} 次，守家改写核对 {saves} 次，全部成立")
