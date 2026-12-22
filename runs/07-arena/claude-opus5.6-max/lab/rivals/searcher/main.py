"""《断粮》bot「推演者」：前向模拟搜索。

每回合：用一份参数化的快速走子策略给双方出招，在精简模拟器里往前推若干回合，
先在「目标偏好」层面挑大方向，再在单条指令层面做爬山微调，对多个对手模型取稳健分。
"""
import json
import random
import sys
from time import perf_counter

BIG = 1000.0      # 占领大本营的分值，和局面分同一量级，便于对多种应对取折中
RESERVE = 0.48    # 裁判时钟的保底余量（秒）
# 评估与搜索参数：hz 产能折算回合数，ws 积分权重，low 最坏应手权重，dep 推演深度倍率，pos 兵力前压权重，cut 断粮兵力折价
PARAM = {"hz": 13, "ws": 0.25, "low": 0.1, "dep": 0.8, "pos": 0.0, "cut": 0.4, "resp": 0.25, "sq": 0.0,
         "nhz": 14, "ncost": 3, "emul": 2, "ecost": 3, "cont": 0.5, "off": 6, "all": 0, "ebias": 4, "lat": 0, "cutw": 1.0, "kb": 0.0, "kd": 0.0, "fw": 3.0}
STYLES = ((0.0, 0.0), (0.5, 0.6), (0.0, 0.6), (1.0, 1.0), (1.0, 0.3))


class Brain:
    def __init__(self, msg):
        self.me = msg["you"]
        self.turns = msg.get("turns", 100)
        self.cap = msg.get("cap", 40)
        nodes = sorted(msg["nodes"], key=lambda d: d["id"])
        self.n = n = len(nodes)
        self.val = [d["value"] for d in nodes]
        self.base = list(msg["bases"])
        self.es, self.ed = [], []
        self.adj = [[] for _ in range(n)]
        for a, b in msg["edges"]:
            e = len(self.es)
            self.es += [a, b]
            self.ed += [b, a]
            self.adj[a].append((b, e))
            self.adj[b].append((a, e + 1))
        self.nb = [tuple(j for j, _ in x) for x in self.adj]
        self.hop = [self._bfs(i) for i in range(n)]
        self.rng = random.Random(20260731)
        self.w = [1.0] * n
        self.ones = [1.0] * n
        # 对手模型的风格 (alpha: 进攻时考虑敌方增援的比例, beta: 面对威胁时的留守比例)
        self.models = [(0.0, 0.0), (0.5, 0.6), (1.0, 1.0)]
        self.err = [0.8, 0.9, 1.2]
        self.pred = None
        self.style = (0.0, 0.0)
        self._compile()
        self.stat = [0, 0]

    def _bfs(self, s):
        d = [99] * self.n
        d[s] = 0
        todo = [s]
        for u in todo:
            for v in self.nb[u]:
                if d[v] == 99:
                    d[v] = d[u] + 1
                    todo.append(v)
        return d

    # ---- 模拟器与走子策略：全部写成闭包，尽量走局部变量 ----
    def _compile(self):
        N, VAL, ES, ED, ADJ, NB = self.n, self.val, self.es, self.ed, self.adj, self.nb
        BASE, CAP, TURNS, HOP = self.base, self.cap, self.turns, self.hop
        HZ, WS, POS, CUT, SQ = PARAM["hz"], PARAM["ws"], PARAM["pos"], PARAM["cut"], PARAM["sq"]
        H0, H1 = HOP[BASE[0]], HOP[BASE[1]]
        NHZ, NCOST, EMUL, ECOST, CONT, OFF, ALL, EBIAS, LAT, CUTW, KB, KD = (PARAM[k] for k in (
            "nhz", "ncost", "emul", "ecost", "cont", "off", "all", "ebias", "lat", "cutw", "kb", "kd"))
        R = range(N)
        SUP = ({}, {})
        NODES = {}
        GEO = ({}, {})
        self.memos = (SUP[0], SUP[1], NODES, GEO[0], GEO[1])

        def nodes_of(mask):
            r = NODES.get(mask)
            if r is None:
                r = NODES[mask] = tuple(i for i in R if mask >> i & 1)
            return r

        def supply(p, mask):
            r = SUP[p].get(mask)
            if r is None:
                b = BASE[p]
                fed = 0
                if mask >> b & 1:
                    fed = 1 << b
                    todo = [b]
                    while todo:
                        for v in NB[todo.pop()]:
                            x = 1 << v
                            if mask & x and not fed & x:
                                fed |= x
                                todo.append(v)
                f = tuple(i for i in R if fed >> i & 1)
                r = SUP[p][mask] = (f, tuple(i for i in R if (mask & ~fed) >> i & 1), sum(VAL[i] for i in f))
            return r

        def geo(p, own, opp):
            """按归属缓存的几何信息：可打的目标与出兵点、后方据点往前线的下一跳。"""
            key = own << 32 | opp
            r = GEO[p].get(key)
            if r is not None:
                return r
            q = 1 - p
            tg = []
            front = {}
            for j in R:
                if own >> j & 1:
                    continue
                src = tuple((i, e ^ 1) for i, e in ADJ[j] if own >> i & 1)
                if src:
                    foe = opp >> j & 1
                    tg.append((j, foe, src))
                    for i, _ in src:
                        if foe or i not in front:
                            front[i] = (0 if foe else OFF) + KB * HOP[BASE[q]][i] + KD * HOP[BASE[p]][i]
            # 敌方每个据点被拿下后会切断多少产能
            cut = {}
            _, _, prod = supply(q, opp)
            for j, foe, _ in tg:
                if foe:
                    cut[j] = (prod - supply(q, opp & ~(1 << j))[2] - VAL[j]) * CUTW
            dist = dict(front)
            buckets = sorted(dist, key=dist.get)
            todo = [(dist[i], i) for i in buckets]
            k = 0
            nxt = {}
            while k < len(todo):
                todo[k:] = sorted(todo[k:])
                d, u = todo[k]
                k += 1
                if d > dist[u]:
                    continue
                for v, e in ADJ[u]:
                    if own >> v & 1 and d + 1 < dist.get(v, 99):
                        dist[v] = d + 1
                        nxt[v] = e ^ 1
                        todo.append((d + 1, v))
            inner = tuple((i, nxt[i]) for i in nodes_of(own) if i in nxt)
            r = GEO[p][key] = (tuple(tg), inner, tuple(front), cut)
            return r

        def policy(p, owner, troops, own, opp, W, alpha, beta, left):
            q = 1 - p
            thr = [0] * N
            for j in nodes_of(opp):
                t = troops[j]
                if t:
                    for k in NB[j]:
                        thr[k] += t
            tg, inner, front, cut = geo(p, own, opp)
            home = BASE[p]
            goal = BASE[q]
            av = {}
            for i in front:
                t = troops[i]
                th = thr[i]
                if i == home:
                    t -= th + 1 if th else 0
                elif th and beta:
                    k = int(th * beta)
                    if k < t * 1.6:
                        t -= k
                av[i] = t if t > 0 else 0
            out = {}
            cand = []
            hz = left if left < NHZ else NHZ
            for j, foe, src in tg:
                tj = troops[j]
                tot = 0
                for i, _ in src:
                    tot += av[i]
                if foe:
                    if j == goal:
                        tot = 0
                        for i, _ in src:
                            tot += troops[i]
                        if tot > tj + alpha * thr[j]:
                            for i, e in src:
                                if troops[i]:
                                    out[e] = troops[i]
                                    av[i] = 0
                            continue
                        continue
                    need = tj + 1 + int(alpha * thr[j])
                    if tot < need:
                        continue
                    s = ((EMUL * VAL[j] + cut.get(j, 0)) * hz + EBIAS) * W[j] / (tj + ECOST)
                else:
                    need = tj + 1
                    if tot < need:
                        continue
                    g = VAL[j] * hz - tj
                    if g <= 0:
                        continue
                    s = VAL[j] * hz * W[j] / (tj + NCOST)
                    if thr[j] > tot - need:
                        s *= CONT
                cand.append((s, j, foe, need, src))
            if len(cand) > 1:
                cand.sort(reverse=True)
            for s, j, foe, need, src in cand:
                if s < 0.05:
                    break
                if len(src) == 1:
                    i, e = src[0]
                    a = av[i]
                    if a < need:
                        continue
                    if foe and (ALL or thr[i] <= troops[j]):
                        need = a
                    out[e] = need
                    av[i] = a - need
                    continue
                tot = 0
                best = 0
                for i, e in src:
                    a = av[i]
                    tot += a
                    if a > best:
                        best, bi, be = a, i, e
                if tot < need:
                    continue
                if foe:
                    for i, e in src:
                        a = av[i]
                        if a:
                            if not ALL and thr[i] > troops[j]:
                                a = min(a, need)
                            out[e] = a
                            av[i] -= a
                            need -= a
                            if need < 1:
                                need = 1
                elif best >= need:
                    out[be] = need
                    av[bi] = best - need
                else:
                    out[be] = best
                    av[bi] = 0
                    need -= best
                    for i, e in src:
                        a = av[i]
                        if a:
                            if a > need:
                                a = need
                            out[e] = a
                            av[i] -= a
                            need -= a
                            if not need:
                                break
            if LAT:
                for i in front:
                    a = av[i]
                    if a > 1 and thr[i] == 0 and i != home:
                        bt = 0
                        for j, e in ADJ[i]:
                            if owner[j] == p and thr[j] - troops[j] > bt:
                                bt = thr[j] - troops[j]
                                be = e
                        if bt:
                            out[be] = out.get(be, 0) + a
                            av[i] = 0
            for i, e in inner:
                if i in av:
                    t = av[i]
                    if e in out:
                        t += out[e]
                else:
                    t = troops[i]
                    if i == home and thr[i]:
                        t -= thr[i] + 1
                if t > 0:
                    out[e] = t
            return out

        def rollout(owner, troops, m0, m1, s0, s1, turn, f0, f1, W0, st0, W1, st1, depth):
            """从给定局面起推演 depth 回合，返回 0 方视角的评分。"""
            owner = owner[:]
            troops = troops[:]
            a0_, b0_ = st0
            a1_, b1_ = st1
            B0, B1 = BASE
            end = turn + depth
            if end > TURNS:
                end = TURNS
            while True:
                for e, n in f0.items():
                    troops[ES[e]] -= n
                for e, n in f1.items():
                    troops[ES[e]] -= n
                x0 = {}
                x1 = {}
                for e, n in f0.items():
                    m = f1.get(e ^ 1)
                    if m:
                        n -= m
                        if n <= 0:
                            continue
                    d = ED[e]
                    x0[d] = x0.get(d, 0) + n
                for e, n in f1.items():
                    m = f0.get(e ^ 1)
                    if m:
                        n -= m
                        if n <= 0:
                            continue
                    d = ED[e]
                    x1[d] = x1.get(d, 0) + n
                for d, a in x0.items():
                    b = x1.pop(d, 0)
                    o = owner[d]
                    t = troops[d]
                    if o == 0:
                        t += a - b
                        if t < 0:
                            t = -t
                            owner[d] = 1
                            x = 1 << d
                            m0 ^= x
                            m1 ^= x
                        troops[d] = t
                    elif o == 1:
                        t += b - a
                        if t < 0:
                            t = -t
                            owner[d] = 0
                            x = 1 << d
                            m0 ^= x
                            m1 ^= x
                        troops[d] = t
                    elif a > b:
                        if a > t:
                            troops[d] = a - (b if b > t else t)
                            owner[d] = 0
                            m0 |= 1 << d
                        else:
                            troops[d] = t - a
                    elif b > t:
                        if a == b:
                            troops[d] = 0
                        else:
                            troops[d] = b - (a if a > t else t)
                            owner[d] = 1
                            m1 |= 1 << d
                    else:
                        troops[d] = t - b
                for d, b in x1.items():
                    o = owner[d]
                    t = troops[d]
                    if o == 1:
                        troops[d] = t + b
                    elif b > t:
                        troops[d] = b - t
                        owner[d] = 1
                        m1 |= 1 << d
                        if o == 0:
                            m0 ^= 1 << d
                    else:
                        troops[d] = t - b
                turn += 1
                l0 = owner[B0] == 1
                l1 = owner[B1] == 0
                if l0 or l1:
                    if l0 and l1:
                        return BIG * 0.5 if s0 > s1 else -BIG * 0.5
                    return BIG - 2 * turn if l1 else 2 * turn - BIG
                fed0, cut0, p0 = supply(0, m0)
                fed1, cut1, p1 = supply(1, m1)
                s0 += p0
                s1 += p1
                for i in fed0:
                    t = troops[i]
                    if t < CAP:
                        t += VAL[i]
                        troops[i] = t if t < CAP else CAP
                for i in fed1:
                    t = troops[i]
                    if t < CAP:
                        t += VAL[i]
                        troops[i] = t if t < CAP else CAP
                if cut0:
                    for i in cut0:
                        t = troops[i]
                        t += -t // 5
                        if t <= 0:
                            t = 0
                            owner[i] = -1
                            m0 ^= 1 << i
                        troops[i] = t
                if cut1:
                    for i in cut1:
                        t = troops[i]
                        t += -t // 5
                        if t <= 0:
                            t = 0
                            owner[i] = -1
                            m1 ^= 1 << i
                        troops[i] = t
                if turn >= end:
                    break
                f0 = policy(0, owner, troops, m0, m1, W0, a0_, b0_, TURNS - turn)
                f1 = policy(1, owner, troops, m1, m0, W1, a1_, b1_, TURNS - turn)
            # ---- 局面评估 ----
            left = TURNS - turn
            if left <= 0:
                d = s0 - s1
                return (700.0 + d * 0.05 if d > 0 else d * 0.05 - 700.0 if d < 0 else 0.0)
            t0 = t1 = 0
            far = 0
            for i in fed0:
                t = troops[i]
                t0 += t
                far += t * H1[i]
            for i in fed1:
                t = troops[i]
                t1 += t
                far -= t * H0[i]
            for i in cut0:
                t0 += troops[i] * CUT
            for i in cut1:
                t1 += troops[i] * CUT
            p0 = supply(0, m0)[2]
            p1 = supply(1, m1)[2]
            hz = left if left < HZ else HZ
            wt = 1.0 if left > 20 else left / 20.0
            ws = WS if left > 40 else WS + (40 - left) * 0.05
            v = (t0 - t1) * wt + (p0 - p1) * hz * (0.4 + 0.6 * wt) + (s0 - s1 + (p0 - p1) * left) * ws - far * POS
            # 大本营安全
            x = -troops[B0]
            for j in NB[B0]:
                if owner[j] == 1:
                    x += troops[j]
            if x > 0:
                v -= 12 + x
            x = -troops[B1]
            for j in NB[B1]:
                if owner[j] == 0:
                    x += troops[j]
            if x > 0:
                v += 12 + x
            return v * 700.0 / (700.0 + (v if v > 0 else -v))   # 压缩，保证真正的攻占永远优于领先

        self.policy, self.rollout, self.supply = policy, rollout, supply

    # ---- 每回合决策 ----
    def think(self, msg, start):
        owner, troops, turn = msg["owner"], msg["troops"], msg["turn"]
        clock = msg.get("clock", 1.0)
        me, opp, n = self.me, 1 - self.me, self.n
        for memo in self.memos:
            if len(memo) > 6000:
                memo.clear()
        m = [0, 0]
        for i, o in enumerate(owner):
            if o >= 0:
                m[o] |= 1 << i
        left = self.turns - turn
        s0, s1 = msg["points"]
        self._learn(owner, troops)

        # 时间分配：前期权重大，留出保底
        def weight(t):
            return PARAM["fw"] if t < 25 else 1.6 if t < 55 else 0.9 if t < 80 else 0.5
        total = sum(weight(t) for t in range(turn, self.turns))
        budget = max(0.0, (clock - RESERVE)) * weight(turn) / total
        policy, rollout, ones = self.policy, self.rollout, self.ones

        def plan(p, w, st):
            return policy(p, owner, troops, m[p], m[1 - p], w, st[0], st[1], left)

        self.pred = [plan(opp, ones, st) for st in self.models]
        self.last = (owner, troops)
        w, st = self.w, self.style
        best_f = plan(me, w, st)
        if budget <= 0.0004 or not m[me] or not m[opp]:
            return best_f

        mine = [i for i in range(n) if owner[i] == me]
        his = [i for i in range(n) if owner[i] == opp]
        gap = min(self.hop[i][j] for i in mine for j in his)
        depth = min(left, int(PARAM["dep"] * (14 if gap > 4 else 10 if gap > 2 else 7) + 0.5))
        LOW = PARAM["low"]
        self.nroll = 0

        def duel(f, w, st, g, wg, sg):
            """我方出 f、对方出 g 时的推演得分，我方视角。"""
            self.nroll += 1
            if me == 0:
                return rollout(owner, troops, m[0], m[1], s0, s1, turn, f, g, w, st, wg, sg, depth)
            return -rollout(owner, troops, m[0], m[1], s0, s1, turn, g, f, wg, sg, w, st, depth)

        def score(f, w, st, floor=-1e18):
            tot = wsum = 0.0
            low = 1e18
            for g, wg, sg, k in foes:
                v = duel(f, w, st, g, wg, sg)
                tot += v * k
                wsum += k
                if v < low:
                    low = v
                if v < floor - 80:
                    return v
            return (1.0 - LOW) * tot / wsum + LOW * low

        def climb(side, f, value, best, deadline, seen):
            """在单条指令层面爬山。value(f, floor) 越大对 side 越好。"""
            nodes = sorted((i for i in range(n) if owner[i] == side and troops[i] > 0), key=lambda i: -troops[i])
            while True:
                improved = False
                # 合兵：所有邻接据点一起扑向同一个点
                for j in hot:
                    src = [(i, e ^ 1) for i, e in self.adj[j] if owner[i] == side and troops[i] > 0]
                    if len(src) < 2:
                        continue
                    out = {e for i, _ in src for _, e in self.adj[i]}
                    g = {e: x for e, x in f.items() if e not in out}
                    for i, e in src:
                        g[e] = troops[i]
                    key = tuple(sorted(g.items()))
                    if key in seen:
                        continue
                    seen.add(key)
                    if perf_counter() > deadline:
                        return f, best
                    v = value(g, best)
                    if v > best + 1e-6:
                        best, f, improved = v, g, True
                for i in nodes:
                    t = troops[i]
                    cur = {e: f[e] for _, e in self.adj[i] if e in f}
                    alts = [{}] if cur else []
                    for j, e in self.adj[i]:
                        if owner[j] != side:
                            k = troops[j] + 1
                            if k <= t:
                                alts.append({e: k})
                            if k != t:
                                alts.append({e: t})
                        else:
                            alts.append({e: t})
                            if t > 5:
                                alts.append({e: t // 2})
                    for alt in alts:
                        if alt == cur:
                            continue
                        g = {e: x for e, x in f.items() if e not in cur}
                        g.update(alt)
                        key = tuple(sorted(g.items()))
                        if key in seen:
                            continue
                        seen.add(key)
                        if perf_counter() > deadline:
                            return f, best
                        v = value(g, best)
                        if v > best + 1e-6:
                            best, f, cur, improved = v, g, alt, True
                if not improved:
                    return f, best

        order = sorted(range(len(self.models)), key=lambda k: self.err[k])
        foes = [(self.pred[k], ones, self.models[k], 1.0) for k in order[:1 if gap > 4 else 2]]
        # 争夺区：双方兵力都够得着的点，合兵时优先考虑
        hot = [j for j in range(n) if any(owner[i] != owner[j] or owner[j] < 0 for i in self.nb[j])]
        best = score(best_f, w, st)
        best_w, best_st = w, st
        # 第一阶段：风格与目标偏好
        for ww in ((self.w, ones) if self.w is not ones else (ones,)):
            for sty in STYLES:
                if perf_counter() - start > budget * 0.3:
                    break
                f = plan(me, ww, sty)
                v = score(f, ww, sty, best)
                if v > best:
                    best, best_f, best_w, best_st = v, f, ww, sty
        rel = [j for j in range(n) if owner[j] != me and min(self.hop[j][i] for i in mine) <= 3]
        mid = start + budget * (0.65 if gap > 4 else 0.3)
        rng = self.rng
        while rel and perf_counter() < mid:
            ww = best_w[:]
            for _ in range(rng.choice((1, 1, 2, 3))):
                j = rng.choice(rel)
                ww[j] = min(30.0, max(0.02, ww[j] * rng.choice((0.1, 0.35, 3.0, 8.0))))
            f = plan(me, ww, best_st)
            v = score(f, ww, best_st, best)
            if v > best + 1e-9:
                best, best_f, best_w = v, f, ww
        # 第二阶段：逐指令微调 -> 找对手的最佳应手 -> 带着应手再微调
        value = lambda f, floor: score(f, best_w, best_st, floor)
        end = start + budget
        if gap > 4:
            best_f, best = climb(me, best_f, value, best, end, set())
        else:
            best_f, best = climb(me, best_f, value, best, start + budget * 0.55, set())
            pick = None
            for k in range(len(self.models)):
                v = -duel(best_f, best_w, best_st, self.pred[k], ones, self.models[k])
                if pick is None or v > pick[0]:
                    pick = (v, k)
            v, k = pick
            reply = lambda g, floor: -duel(best_f, best_w, best_st, g, ones, self.models[k])
            g, v = climb(opp, self.pred[k], reply, v, start + budget * 0.75, set())
            foes.append((g, ones, self.models[k], PARAM["resp"]))
            best = score(best_f, best_w, best_st)
            best_f, best = climb(me, best_f, value, best, end, set())
        self.w, self.style = best_w, best_st
        self.stat[0] += self.nroll
        self.stat[1] += 1
        return best_f

    def _learn(self, owner, troops):
        """用上一回合的预测对照实际变化，给对手模型打分。只看对手据点的兵力变化。"""
        if self.pred is None:
            return
        o0, t0 = self.last
        opp = 1 - self.me
        for k, f in enumerate(self.pred):
            stay = t0[:]
            for e, x in f.items():
                stay[self.es[e]] -= x
                if o0[self.ed[e]] == opp:
                    stay[self.ed[e]] += x
            bad = tot = 0.0
            for i in range(self.n):
                if o0[i] == opp and owner[i] == opp:
                    bad += min(20, abs(stay[i] + self.val[i] - troops[i]))
                    tot += 1
            if tot:
                self.err[k] = 0.85 * self.err[k] + 0.15 * bad / tot


def main():
    brain = None
    out = sys.stdout
    for line in sys.stdin:
        start = perf_counter()
        line = line.strip()
        if not line:
            continue
        msg = json.loads(line)
        kind = msg.get("type")
        if kind == "init":
            brain = Brain(msg)
            out.write('{"ready":true}\n')
            out.flush()
        elif kind == "turn":
            try:
                f = brain.think(msg, start)
                orders = [[brain.es[e], brain.ed[e], int(x)] for e, x in f.items() if x > 0]
            except Exception as error:  # 兜底：任何意外都不能让整局报废
                sys.stderr.write(repr(error) + "\n")
                orders = []
            out.write(json.dumps({"orders": orders}) + "\n")
            out.flush()
        else:
            break


if __name__ == "__main__":
    main()
