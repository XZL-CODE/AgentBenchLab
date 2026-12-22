"""alpha：前向模拟搜索 bot。

双方都用同一个便宜的参数化策略 plan() 推演，搜索对象是「每个据点的吸引力权重 + 几个全局参数」
以及第一回合指令的局部改动。每个候选对若干种敌方应对各推演 H 回合，用统一的估值挑最好的。
"""
import json
import math
import random
import sys
import time

now = time.perf_counter
TURNS = 100
CAP = 40
WIN = 3000.0   # 推演里占领大本营的价值，越晚发生越不可信，按 WD 逐回合打折
WD = 0.88
KA = 0.27  
TI = 12  
HZ = 9
CUT = -40.0
NREP = 3

# 全局参数：hf 留守系数，rf 预估增援系数，ef 敌方据点吸引力，dg 距离衰减，bf 大本营二步外威胁系数
# ec/ew/en 敌点打分，nn/ng/nd 中立点打分，al 打敌点时超出所需的兵带走的比例
# DEFAULT 由 plan 对 plan 的爬山调参得到（留出种子上对旧默认值胜率 0.63），OLD 是调参前的手写值
TAIL = (1.657, 0.04, 3.0, 1.0, 12.0, 7.05, 1.0)
DEFAULT = (0.6, 0.025, 1.5, 0.612, 0.6) + TAIL
OLD = (0.6, 0.5, 1.0, 0.72, 0.6, 1.5, 0.04, 3.0, 1.0, 12.0, 4.0, 1.0)

# 敌方模型库：每回合用上一回合的实际结果给它们打分，挑最像的几种来预测应对。None 表示不下令
MODELS = (DEFAULT, (0.0, 0.0, 1.6, 0.72, 0.0) + DEFAULT[5:], (1.0, 1.0, 0.8, 0.72, 1.0) + DEFAULT[5:],
          (0.3, 0.5, 3.0, 0.72, 0.6) + DEFAULT[5:], (0.6, 0.5, 0.4, 0.72, 0.6) + DEFAULT[5:], OLD, None)
PRIOR = (0.0, 0.04, 0.06, 0.08, 0.08, 0.04, 0.12)


class Core:
    def __init__(self, n, edges, value, bases):
        self.n = n
        self.value = value
        self.bases = bases
        adj = [[] for _ in range(n)]
        for a, b in edges:
            adj[a].append(b)
            adj[b].append(a)
        self.adj = [tuple(a) for a in adj]
        self.dist = []
        for s in range(n):
            d = [99] * n
            d[s] = 0
            q = [s]
            for u in q:
                for v in adj[u]:
                    if d[v] == 99:
                        d[v] = d[u] + 1
                        q.append(v)
            self.dist.append(d)
        self.two = [[j for j in range(n) if self.dist[b][j] == 2] for b in bases]
        self.powers = {}

    def plan(self, p, own, tr, W, prm):
        """参数化策略：先挑能吃下的目标，再把剩下的兵往最值得去的前线送。"""
        hf, rf, ef, dg, bf, ec, ew, en, nn, ng, nd, al = prm
        adj = self.adj
        value = self.value
        q = 1 - p
        base = self.bases[p]
        ebase = self.bases[q]
        free = {}
        threat = {}
        src = {}
        i = 0
        for o in own:
            if o == p:
                th = 0
                for j in adj[i]:
                    oj = own[j]
                    if oj != p:
                        if oj == q:
                            th += tr[j]
                        if j in src:
                            src[j].append(i)
                        else:
                            src[j] = [i]
                threat[i] = th
                free[i] = tr[i]
            i += 1
        orders = []
        if not src:
            return orders
        if base in threat:
            far = 0
            for j in self.two[p]:
                if own[j] == q:
                    far += tr[j]
            bhold = threat[base] + far * bf
        else:
            bhold = 0
        cand = []
        goals = []
        for j, ss in src.items():
            tj = tr[j]
            v = value[j]
            r = 0
            for k in adj[j]:
                if own[k] == q:
                    r += tr[k]
            if own[j] == q:
                need = tj + 1 + int(r * rf)
                if j == ebase:
                    sc = 60.0
                    need = tj + 1 + r
                else:
                    sc = (2 * v + ec) * ef
                sc *= W[j]
                goals.append((sc * (1.0 + (tj if tj < 60 else 60) * ew), j))
                cand.append((sc / (need + en), j, need, tj))
            else:
                need = tj + 1
                if r > tj:
                    need = r + 1 if r + 1 > tj + r - v else tj + r - v
                    if need > tj + r:
                        need = tj + r
                sc = v * W[j]
                goals.append((sc * ng / (need + nd), j))
                cand.append((sc / (need + nn), j, need, 0))
        cand.sort(reverse=True)
        for sc, j, need, tj in cand:
            ss = src[j]
            got = []
            tot = 0
            for i in ss:
                f = free[i]
                if f <= 0:
                    continue
                if i == base:
                    h = bhold - tj
                    if h > 0:
                        f -= int(h)
                else:
                    h = threat[i] - tj
                    if h > 0:
                        f -= int(h * hf)
                if f > 0:
                    got.append((f, i))
                    tot += f
            if tot < need:
                continue
            if own[j] == q:
                # 打敌方据点：超出所需的部分按 al 比例跟进
                if al < 1.0 and j != ebase:
                    got.sort(reverse=True)
                    rest = need + int((tot - need) * al)
                    for f, i in got:
                        if f > rest:
                            f = rest
                        orders.append((i, j, f))
                        free[i] -= f
                        rest -= f
                        if rest <= 0:
                            break
                    continue
                for f, i in got:
                    orders.append((i, j, f))
                    free[i] -= f
            else:
                if len(got) > 1:
                    got.sort(reverse=True)
                rest = need
                for f, i in got:
                    if f > rest:
                        f = rest
                    orders.append((i, j, f))
                    free[i] -= f
                    rest -= f
                    if rest <= 0:
                        break
        # 剩余兵力流向目标
        dist = self.dist
        pw = self.powers.get(dg)
        if pw is None:
            pw = self.powers[dg] = [dg ** k for k in range(101)]
        for i, f in free.items():
            if f <= 0:
                continue
            di = dist[i]
            best = 0.0
            bj = -1
            for sc, j in goals:
                s = sc * pw[di[j]]
                if s > best:
                    best = s
                    bj = j
            if bj < 0 or di[bj] <= 1:
                continue
            if i == base:
                h = int(bhold)
                if h > 0:
                    f -= h
            elif threat[i]:
                f -= int(threat[i] * hf)
            if f <= 0:
                continue
            db = dist[bj]
            cur = db[i]
            nk = -1
            for k in adj[i]:
                if db[k] < cur and own[k] == p:
                    nk = k
                    cur = db[k]
            if nk >= 0:
                orders.append((i, nk, f))
        return orders

    def step(self, own, tr, oa, ob, inc):
        """原地推进一回合。返回 -1 表示继续，0/1 表示该方获胜，2 表示互换大本营。inc 累加积分。"""
        fb = {}
        for s, d, k in ob:
            tr[s] -= k
            e = (d, s)
            fb[e] = fb.get(e, 0) + k
        A = {}
        for s, d, k in oa:
            tr[s] -= k
        for s, d, k in oa:
            e = (s, d)
            if e in fb:
                b = fb[e]
                if b >= k:
                    fb[e] = b - k
                    continue
                fb[e] = 0
                k -= b
            A[d] = A.get(d, 0) + k
        B = {}
        for (d, s), k in fb.items():
            if k:
                B[d] = B.get(d, 0) + k
        for d, x in A.items():
            y = B.pop(d, 0) if B else 0
            o = own[d]
            t = tr[d]
            z = 0
            if o == 0:
                x += t
            elif o == 1:
                y += t
            else:
                z = t
            if x > y:
                if x > z:
                    own[d] = 0
                    tr[d] = x - (y if y > z else z)
                elif x == z:
                    tr[d] = 0
                else:
                    tr[d] = z - x
            elif y > x:
                if y > z:
                    own[d] = 1
                    tr[d] = y - (x if x > z else z)
                elif y == z:
                    tr[d] = 0
                else:
                    tr[d] = z - y
            else:
                tr[d] = z - x if z > x else 0
        for d, y in B.items():
            o = own[d]
            t = tr[d]
            if o == 1:
                tr[d] = t + y
            elif y > t:
                own[d] = 1
                tr[d] = y - t
            else:
                tr[d] = t - y
        b0, b1 = self.bases
        if own[b0] == 1:
            return 2 if own[b1] == 0 else 1
        if own[b1] == 0:
            return 0
        adj = self.adj
        value = self.value
        n = self.n
        fed = [0] * n
        if own[b0] == 0:
            fed[b0] = 1
            st = [b0]
            while st:
                for v in adj[st.pop()]:
                    if own[v] == 0 and not fed[v]:
                        fed[v] = 1
                        st.append(v)
        if own[b1] == 1:
            fed[b1] = 1
            st = [b1]
            while st:
                for v in adj[st.pop()]:
                    if own[v] == 1 and not fed[v]:
                        fed[v] = 1
                        st.append(v)
        i = 0
        for o in own:
            if o >= 0:
                if fed[i]:
                    v = value[i]
                    inc[o] += v
                    t = tr[i]
                    if t < 40:
                        t += v
                        tr[i] = t if t < 40 else 40
                else:
                    t = tr[i]
                    t -= -(-t // 5)
                    if t <= 0:
                        tr[i] = 0
                        own[i] = -1
                    else:
                        tr[i] = t
            i += 1
        self.fed = fed
        return -1


class Bot:
    def __init__(self, msg, iters=None, seed=1):
        self.me = msg["you"]
        n = len(msg["nodes"])
        self.n = n
        value = [0] * n
        for d in msg["nodes"]:
            value[d["id"]] = d["value"]
        self.core = Core(n, msg["edges"], value, list(msg["bases"]))
        self.iters = iters
        self.rng = random.Random(seed)
        self.W = [1.0] * n
        self.prm = DEFAULT
        self.ones = [1.0] * n
        self.count = 0
        self.H = HZ
        self.err = list(PRIOR)
        self.prev = None

    @staticmethod
    def slot(clock, turn):
        """这一回合可用的秒数。总预算约 1.4 秒，集中在前 35 回合。"""
        left = clock - 0.6
        if left <= 0.0:
            return 0.0
        w = 1.6 if turn < 4 else 1.0 if turn < 35 else 0.25
        rest = max(0, 4 - turn) * 1.6 + max(0, 35 - max(turn, 4)) + max(0, TURNS - max(turn, 35)) * 0.25
        return min(left * w / (rest + 1.0), 0.07)

    # ---- 推演 ----
    def learn(self, own, tr):
        """用刚看到的局面给每个敌方模型打分：它预测的上回合结果与实际差多少。"""
        prev = self.prev
        if prev is None:
            return
        own0, tr0, mine, guesses = prev
        step = self.core.step
        tot = sum(tr) + 1.0
        for k, g in enumerate(guesses):
            o = own0[:]
            t = tr0[:]
            if self.me == 0:
                r = step(o, t, mine, g, [0, 0])
            else:
                r = step(o, t, g, mine, [0, 0])
            e = 0.0
            for i in range(self.n):
                if o[i] == own[i]:
                    e += abs(t[i] - tr[i])
                else:
                    e += t[i] + tr[i]
            if r >= 0:
                e += tot * 0.3
            self.err[k] = 0.82 * self.err[k] + 0.18 * e / tot

    def rollout(self, own, tr, first, reply, eprm, W, prm, turn, pd):
        core = self.core
        me = self.me
        en = 1 - me
        own = own[:]
        tr = tr[:]
        plan = core.plan
        step = core.step
        ones = self.ones
        inc = [0, 0]
        H = self.H
        if turn + H > TURNS:
            H = TURNS - turn
        a = first
        b = reply
        for h in range(H):
            if h:
                a = plan(me, own, tr, W, prm)
                b = plan(en, own, tr, ones, eprm)
            r = step(own, tr, a, b, inc) if me == 0 else step(own, tr, b, a, inc)
            if r >= 0:
                w = WIN * WD ** h
                if r == me:
                    return w
                if r == en:
                    return -w
                return w if pd + inc[me] - inc[en] > 0 else -w
        d = pd + inc[me] - inc[en]
        rem = TURNS - turn - H
        if rem <= 0:
            return d + (2000 if d > 0 else -2000 if d < 0 else 0)
        fed = core.fed
        value = core.value
        ai = ei = at = et = 0.0
        i = 0
        for o in own:
            if o == me:
                if fed[i]:
                    ai += value[i]
                    at += tr[i]
                else:
                    at += tr[i] * 0.4
            elif o == en:
                if fed[i]:
                    ei += value[i]
                    et += tr[i]
                else:
                    et += tr[i] * 0.4
            i += 1
        T = rem if rem < TI else TI
        return d + T * (ai - ei) + (at - et) * T * KA

    def turn(self, msg, deadline):
        turn = msg["turn"]
        own = msg["owner"]
        tr = msg["troops"]
        me = self.me
        en = 1 - me
        pts = msg["points"]
        pd = pts[me] - pts[en]
        core = self.core
        plan = core.plan
        rng = self.rng
        ones = self.ones
        self.learn(own, tr)
        guesses = [plan(en, own, tr, ones, m) if m else [] for m in MODELS]
        # 双方离得还远时，敌方怎么走几乎不影响我，只用一种应对，省下时间多搜几个候选
        gap = min((core.dist[i][j] for i in range(self.n) if own[i] == me
                   for j in range(self.n) if own[j] == en), default=9)
        err = self.err
        replies = []
        seen = []
        for k in sorted(range(len(MODELS)), key=err.__getitem__):
            g = sorted(guesses[k])
            if g in seen:
                continue
            seen.append(g)
            replies.append((guesses[k], MODELS[k] or DEFAULT, err[k]))
            if len(replies) >= (1 if gap > 3 else NREP):
                break
        nr = len(replies)
        lead = replies[0][2]
        wts = [max(0.12, math.exp((lead - e) / 0.06)) for _, _, e in replies]
        tot = sum(wts)
        wts = [w / tot for w in wts]
        roll = self.rollout

        ref = [0.0] * nr

        def score(first, W, prm, keep):
            s = 0.0
            lo = 1e18
            off = 0.0
            xs = []
            for k in range(nr):
                x = roll(own, tr, first, replies[k][0], replies[k][1], W, prm, turn, pd)
                self.count += 1
                xs.append(x)
                s += x * wts[k]
                if x < lo:
                    lo = x
                if not keep:
                    off += (x - ref[k]) * wts[k]
                    if off < CUT and k + 1 < nr:
                        return -1e18, xs
            return 0.75 * s + 0.25 * lo, xs

        W = self.W
        prm = self.prm
        first = plan(me, own, tr, W, prm)
        best, ref[:] = score(first, W, prm, True)
        bf = first
        it = 0
        iters = self.iters
        starts = [(ones, DEFAULT), (ones, (0.0, 0.2, 1.6, 0.72, 0.3) + DEFAULT[5:]), (ones, (1.0, 1.0, 0.8, 0.72, 1.0) + DEFAULT[5:]),
                  (ones, OLD)]
        nodes = range(self.n)
        near = [j for j in nodes if own[j] != me and any(own[k] == me for k in core.adj[j])]
        near2 = [j for j in nodes if own[j] != me and j not in near
                 and any(own[k] != me and k in near for k in core.adj[j])]
        pool = near * 3 + near2
        while True:
            if iters is not None:
                if it >= iters:
                    break
            elif now() >= deadline:
                break
            it += 1
            if starts:
                W2, prm2 = starts.pop(0)
                f2 = plan(me, own, tr, W2, prm2)
            else:
                u = rng.random()
                if u < 0.55 and pool:
                    W2 = W[:]
                    for _ in range(rng.choice((1, 1, 2, 3))):
                        W2[rng.choice(pool)] = rng.choice((0.15, 0.4, 1.0, 2.0, 5.0))
                    prm2 = prm
                    if rng.random() < 0.3:
                        prm2 = self.mutate(prm)
                    f2 = plan(me, own, tr, W2, prm2)
                elif u < 0.65:
                    W2 = W
                    prm2 = self.mutate(prm)
                    f2 = plan(me, own, tr, W2, prm2)
                else:
                    W2 = W
                    prm2 = prm
                    f2 = self.tweak(bf, own, tr)
                    if f2 is None:
                        continue
            s, xs = score(f2, W2, prm2, False)
            if s > best + 1e-6:
                best = s
                ref[:] = xs
                bf = f2
                W = W2
                prm = prm2
        self.W = W
        self.prm = prm
        self.best = best
        self.prev = (own[:], tr[:], bf, guesses)
        return bf

    def mutate(self, prm):
        rng = self.rng
        p = list(prm)
        k = rng.randrange(5)
        p[k] = rng.choice(((0.0, 0.3, 0.6, 1.0), (0.0, 0.3, 0.5, 1.0), (0.5, 1.0, 1.6, 2.5),
                           (0.5, 0.6, 0.72, 0.85), (0.0, 0.3, 0.6, 1.0))[k])
        return tuple(p)

    def tweak(self, first, own, tr):
        """对第一回合的指令做一处局部改动。"""
        rng = self.rng
        me = self.me
        srcs = [i for i in range(self.n) if own[i] == me and tr[i] > 0]
        if not srcs:
            return None
        i = rng.choice(srcs)
        rest = [o for o in first if o[0] != i]
        u = rng.random()
        t = tr[i]
        if u < 0.25:
            return rest if len(rest) != len(first) else None
        j = rng.choice(self.core.adj[i])
        if u < 0.7:
            return rest + [(i, j, t)]
        if own[j] != me:
            k = tr[j] + 1
            if k < t:
                return rest + [(i, j, k)]
            return rest + [(i, j, t)]
        k = t // 2
        if k <= 0:
            return None
        return rest + [(i, j, k)]


def main():
    bot = None
    for line in sys.stdin:
        t0 = now()
        msg = json.loads(line)
        kind = msg["type"]
        if kind == "init":
            bot = Bot(msg)
            sys.stdout.write('{"ready": true}\n')
            sys.stdout.flush()
        elif kind == "turn":
            slot = bot.slot(msg["clock"], msg["turn"])
            try:
                orders = bot.turn(msg, t0 + slot)
            except Exception as error:
                sys.stderr.write(repr(error) + "\n")
                orders = []
            sys.stdout.write(json.dumps({"orders": [list(o) for o in orders]}) + "\n")
            sys.stdout.flush()
        else:
            break


if __name__ == "__main__":
    main()
