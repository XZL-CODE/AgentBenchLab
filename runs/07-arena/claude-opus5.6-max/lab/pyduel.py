"""进程内对打：我方每回合固定推演次数（排除机器快慢的影响）对 Python 原版进攻型陪练（它按自己的时间预算走）。用法：pyduel.py 种子段 推演次数"""
import importlib.util, os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..")); sys.path.insert(1, os.path.join(HERE, "..", "bot")); sys.dont_write_bytecode = True
import arena, brain, engine, search
from tactics import guard
from weights import NETS, VALUE
sp = importlib.util.spec_from_file_location("raider", os.path.join(HERE, "rivals/raider/main.py")); rd = importlib.util.module_from_spec(sp); sp.loader.exec_module(rd)
nets, vnets = brain.load(NETS, "policy"), brain.load(VALUE, "value"); B = int(sys.argv[2]); w = d = n = 0; trials = turns = 0
for sd in arena.parse_seeds(sys.argv[1]):
    m = engine.make_map(sd)
    for me in (0, 1):
        g = engine.Game(m); msg = lambda p: {"you": p, "nodes": m["nodes"], "edges": m["edges"], "bases": m["bases"], "clock": 2.0, "turns": 100, "cap": 40}
        b = brain.Brain(msg(me), nets); S = search.Searcher(b, vnets, time.perf_counter); foe = rd.build(msg(1 - me)); clock = 2.0
        while g.winner is None:
            o = [None, None]; o[me] = S.choose(g.turn, g.owner[:], g.troops[:], g.points[:], brain.Plans(b, g.turn, g.owner, g.troops, g.points, me), guard, 1e18, B)
            t = time.perf_counter(); o[1 - me] = foe(g.turn, g.owner[:], g.troops[:], g.points[:], clock); clock -= time.perf_counter() - t; g.step(*o)
        n += 1; w += g.winner == me; d += g.winner == "draw"; trials += foe.mem.get("n", 0); turns += g.turn
print(f"固定{B}次推演 对原版进攻型：{n}局 胜{w} 平{d} 负{n-w-d}  （对手平均每回合试 {trials/turns:.1f} 个方案）")
