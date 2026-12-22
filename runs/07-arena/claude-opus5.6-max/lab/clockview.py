"""看用时：clockview.py bot 对手 种子段 —— 每局回合数、结束原因、双方用时；并逐回合记录我方单回合耗时的分布。"""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..")); sys.dont_write_bytecode = True
import arena
bot, foe = sys.argv[1], sys.argv[2]; real = arena.Player.ask; log = []
def ask(self, message, limit):
    r, used = real(self, message, limit)
    if message["type"] == "turn" and str(self.folder) == bot: log[-1].append(used * 1000)
    return r, used
arena.Player.ask = ask
for s in arena.parse_seeds(sys.argv[3]):
    log.append([]); g = arena.play(bot, foe, s); u = log[-1]; seg = lambda a, b: f"{sum(u[a:b]) / max(1, len(u[a:b])):.1f}"
    print(f"种子{s} {g['turns']}回合 {g['reason']} 胜者{g['winner']} 用时{g['clock_used']} | 平均毫秒 0-19:{seg(0,20)} 20-39:{seg(20,40)} 40-99:{seg(40,100)} 最大{max(u):.0f}（第{u.index(max(u))}回合）")
