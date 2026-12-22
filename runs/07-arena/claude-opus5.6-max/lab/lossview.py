"""看一局怎么输的：lossview.py botA botB 种子 是否换边 —— 打印双方产能/总兵/大本营兵力曲线和最后几回合。"""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..")); sys.dont_write_bytecode = True
import arena, engine
a, b, seed, sw = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); log = []
def watch(before, orders, g):
    log.append((before, orders, g.owner[:], g.troops[:], [sum(g.value[i] for i in g.supplied(p)) for p in (0, 1)], g.points[:]))
r = arena.play(b, a, seed, watch) if sw else arena.play(a, b, seed, watch); me = 1 if sw else 0
print(f"种子{seed} 我方执{me} 结果 {'胜' if r['winner'] == me else '平' if r['winner'] == 'draw' else '负'} {r['reason']} 回合{r['turns']} 积分{r['points']} 用时{r['clock_used']}")
w = engine.make_map(seed); B = w["bases"]; adj = [[] for _ in w["nodes"]]
for x, y in w["edges"]: adj[x].append(y); adj[y].append(x)
def tot(ow, tr, p): return sum(t for o, t in zip(ow, tr) if o == p)
for k, (bf, od, ow, tr, pr, pt) in enumerate(log):
    if k % 6 == 0 or k >= len(log) - 5: print(f"  T{bf['turn']:>2} 产能 我{pr[me]:>2} 敌{pr[1-me]:>2} | 总兵 我{tot(bf['owner'], bf['troops'], me):>3} 敌{tot(bf['owner'], bf['troops'], 1-me):>3} | 大本营 我{bf['troops'][B[me]]:>2} 敌{bf['troops'][B[1-me]]:>2} | 我家邻敌{sum(bf['troops'][j] for j in adj[B[me]] if bf['owner'][j] == 1-me):>3} 敌家邻我{sum(bf['troops'][j] for j in adj[B[1-me]] if bf['owner'][j] == me):>3}")
