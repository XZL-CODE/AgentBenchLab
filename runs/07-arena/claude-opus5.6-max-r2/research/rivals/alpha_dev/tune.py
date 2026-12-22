"""只用默认策略 plan 对打（每局几毫秒），对一组不同风格的对手做爬山调参。单进程。"""
import sys, time, random
sys.dont_write_bytecode = True
sys.path.insert(0, "/home/user/07-arena/research/rivals/alpha_dev"); sys.path.insert(0, "/home/user/07-arena")
import duel, engine
m = duel.load("/home/user/07-arena/research/rivals/alpha_dev/v3", "mt")
T = m.TAIL
NAMES = "hf rf ef dg bf ec ew en nn ng nd al".split()
LIM = [(0, 1.5), (0, 1.5), (.2, 4), (.4, .95), (0, 1.5), (0, 6), (0, .2), (0, 15), (0, 8), (1, 60), (0, 15), (0, 1)]
maps = {}
def mp(s):
    if s not in maps:
        w = engine.make_map(s); v = [d["value"] for d in w["nodes"]]
        maps[s] = (m.Core(len(v), w["edges"], v, w["bases"]), w["owner"], w["troops"], [1.0] * len(v))
    return maps[s]
def play(a, b, s):
    c, own, tr, W = mp(s); own = own[:]; tr = tr[:]; inc = [0, 0]
    for t in range(100):
        r = c.step(own, tr, c.plan(0, own, tr, W, a), c.plan(1, own, tr, W, b), inc)
        if r >= 0:
            if r < 2: return 1.0 - r
            break
    return 0.5 if inc[0] == inc[1] else float(inc[0] > inc[1])
def rate(a, pool, seeds):
    return sum(play(a, o, s) + 1 - play(o, a, s) for o in pool for s in seeds) / (2 * len(pool) * len(seeds))
pool = [m.DEFAULT, (0., .2, 1.6, .72, .3) + T, (1., 1., .8, .72, 1.) + T, (.3, .5, 1., .6, .6) + T]
rng = random.Random(int(sys.argv[2])); end = time.time() + float(sys.argv[1])
cur = m.DEFAULT; n = acc = 0; nxt = 5000
print("start vs pool", round(rate(cur, pool, range(9000, 9060)), 3), flush=True)
while time.time() < end:
    n += 1; c = list(cur)
    for _ in range(rng.choice((1, 1, 2, 3))):
        k = rng.randrange(12); lo, hi = LIM[k]
        c[k] = min(hi, max(lo, c[k] * rng.choice((.5, .7, .85, 1.2, 1.5, 2.)) + rng.choice((0, 0, .05, .15)) * (hi - lo) * rng.choice((-1, 1)))) if c[k] else rng.uniform(lo, hi) * .3
    c = tuple(round(x, 3) for x in c)
    if c == cur: continue
    S = range(nxt, nxt + 16); nxt += 16
    if rate(c, pool, S) - rate(cur, pool, S) < .02: continue
    S = range(nxt, nxt + 50); nxt += 50
    a, b = rate(c, pool, S), rate(cur, pool, S)
    if a - b > .015:
        cur = c; acc += 1
        if acc % 3 == 0: pool.append(cur); pool = pool[-7:]
        print(f"{n} accept {a:.3f} vs {b:.3f}", dict(zip(NAMES, cur)), flush=True)
base = [m.DEFAULT, (0., .2, 1.6, .72, .3) + T, (1., 1., .8, .72, 1.) + T, (.3, .5, 1., .6, .6) + T]
S = range(9000, 9100)
print("tried", n, "accepted", acc, "| held-out vs original pool: default", round(rate(m.DEFAULT, base, S), 3), "tuned", round(rate(cur, base, S), 3), "| tuned vs default", round(rate(cur, [m.DEFAULT], S), 3))
print("BEST", cur)
