"""《断粮》决策核心：快速规则推演 + 启发式推演策略 + 带威胁项的局面评估 + 双方交替求最佳应对的搜索。

build(地图, 策略参数, 评估权重) 针对一张地图预计算并返回一个 Brain，推演函数都是闭包，避免属性查找。
指令写成 (出发, 目标, 兵数)。"计划"是对启发式策略的一组改动：
    (force, allin, ban, reinf, noatt, 覆盖表, 目标权重)
前四项是位掩码，只影响本回合；目标权重会贯穿整段推演，并延续到下一回合，表达"集中打哪里"的意图。
"""
from math import exp
from time import perf_counter

TURNS = 100
CAP = 40
HORIZON = 4         # 推演回合数
LAM = 0.8           # 推演路径上估值的逐回合衰减
MARGIN = 0.3        # 推演剪枝：假设后面最多再好这么多，仍赶不上就提前停
def _neg(e):
    return -e[0]


def build(nodes, edges, bases, P, EV):
    """P：策略参数字典；EV：[(回合上界, 12 个评估权重)]，含义见 evaluate。"""
    N = len(nodes)
    R = range(N)
    VAL = [d["value"] for d in sorted(nodes, key=lambda d: d["id"])]
    adj = [[] for _ in R]
    for a, b in edges:
        adj[a].append(b)
        adj[b].append(a)
    ADJ = [tuple(x) for x in adj]
    BIT = [1 << i for i in R]
    AM = {1 << i: sum(1 << j for j in ADJ[i]) for i in R}
    DIST = []
    for s in R:
        d = [99] * N
        d[s] = 0
        todo = [s]
        for u in todo:
            for v in ADJ[u]:
                if d[v] == 99:
                    d[v] = d[u] + 1
                    todo.append(v)
        DIST.append(d)
    # HOP[i][x]：i 去 x 的最短路上的下一跳候选；GD[i][x]：吸引力随距离的衰减
    HOP = [[tuple(j for j in ADJ[i] if DIST[j][x] == DIST[i][x] - 1) for x in R] for i in R]
    gamma = P["GAMMA"]
    pw = [1.0]
    for _ in range(N):
        pw.append(pw[-1] * gamma)
    GD = [[pw[DIST[i][x]] for x in R] for i in R]
    B0, B1 = bases
    BASE = (B0, B1)
    BB0, BB1 = BIT[B0], BIT[B1]
    HA, HB = P["HOLD_ATT"], P["HOLD_BASE"]
    NS = [P["N_A"] * VAL[i] + P["N_B"] for i in R]
    N_C, N_CONT = P["N_C"], P["N_CONT"]
    E_F, E_SUP, FE, FE_T = P["E_F"], P["E_SUP"], P["FE"], P["FE_T"]
    DEM_N, DEM_E, DEM_E0, SAT = P["DEM_N"], P["DEM_E"], P["DEM_E0"], P["SAT"]
    GE = [[P["E_A"] * VAL[i] + P["E_B"] + (P["E_BASE"] if i == BASE[1 - p] else 0.0) for i in R] for p in (0, 1)]
    F1 = 1.0 + E_F
    counter = [0]

    def logistics(o, T, en, p, mb, mine, rem, taken, fl, dem, out):
        """把没派出去的兵往目标送。每个目标只吸引够用的兵力，满足后吸引力打折，剩下的兵转向下一个目标。"""
        if taken:
            fl = [e for e in fl if not taken & BIT[e[1]]]
        if not fl:
            return
        order = []
        for i in mine:
            r = rem[i]
            if r <= 0:
                continue
            if i == mb and en[i]:
                r += int(-HB * en[i] // 1)
                if r <= 0:
                    continue
            gd = GD[i]
            pull = [a * gd[x] for a, x in fl]
            bv = max(pull)
            order.append((-bv, i, fl[pull.index(bv)][1], r))
        order.sort()
        for _, i, x, r in order:
            gd = GD[i]
            if dem[x] <= 0:
                bv = 0.0
                x = -1
                for a, y in fl:
                    a *= gd[y]
                    if dem[y] <= 0:
                        a *= SAT
                    if a > bv:
                        bv = a
                        x = y
                if x < 0:
                    continue
            dem[x] -= r
            if gd[x] == gamma:      # 目标就在隔壁但还打不动：原地攒兵
                continue
            nh = bt = -1
            for j in HOP[i][x]:
                if o[j] == p:
                    if T[j] >= bt:
                        bt = T[j] + 1
                        nh = j
                elif taken & BIT[j] and bt < 0:
                    bt = 0
                    nh = j
            if nh >= 0:
                out.append((i, nh, r))

    def policy(o, T, mn, en, p, left, tw):
        """推演用的启发式策略。mn/en：每个据点相邻的己方/敌方兵力之和；tw：目标权重（可为 None）。"""
        out = []
        mb, eb = BASE[p], BASE[1 - p]
        ge = GE[p]
        tg = []
        fl = []
        mine = []
        dem = [0.0] * N
        for t in R:
            w = o[t]
            tt = T[t]
            if w == p:
                if tt:
                    mine.append(t)
            elif w < 0:
                b = NS[t] / (tt + N_C)
                if tt >= left * VAL[t]:
                    b *= 0.2
                if tw:
                    b *= tw[t]
                fl.append((b, t))
                need = tt + 1 + int(N_CONT * en[t])
                dem[t] = DEM_N * need
                if mn[t]:
                    tg.append((-b, t, need, 0))
            else:
                g = ge[t]
                if tw:
                    g *= tw[t]
                e = en[t]
                fl.append((FE * g / (F1 + FE_T * tt), t))
                dem[t] = DEM_E * (tt + e) + DEM_E0
                if mn[t]:
                    if t == eb:
                        tg.append((-(g / (tt + 1 + E_F) + 1000), t, tt + 1, tt))
                    else:
                        need = tt + 1 + int(E_SUP * e)
                        tg.append((-(g / (need + E_F)), t, need, tt))
        tg.sort()
        rem = T[:]
        taken = 0
        for _, t, need, sub in tg:
            tot = 0
            src = []
            strike = t == eb and T[t] < mn[t]
            for i in ADJ[t]:
                if o[i] == p:
                    a = rem[i]
                    if a > 0:
                        if not strike:
                            e = en[i] - sub
                            if e > 0:
                                a += int(-(HB if i == mb else HA) * e // 1)
                                if a <= 0:
                                    continue
                        src.append((a, i))
                        tot += a
            if tot < need:
                continue
            taken |= BIT[t]
            if len(src) == 1:
                i = src[0][1]
                out.append((i, t, need))
                rem[i] -= need
                continue
            if need < tot:
                src.sort(key=_neg)
            for a, i in src:
                if a >= need:
                    out.append((i, t, need))
                    rem[i] -= need
                    break
                out.append((i, t, a))
                rem[i] -= a
                need -= a
        logistics(o, T, en, p, mb, mine, rem, taken, fl, dem, out)
        return out

    def modded(o, T, mn, en, p, left, plan):
        """执行一个计划：带改动的策略 + 逐据点覆盖。"""
        force, allin, ban, reinf, noatt, ov, tw = plan
        out = []
        q = 1 - p
        mb, eb = BASE[p], BASE[q]
        ge = GE[p]
        rem = [T[i] if o[i] == p else 0 for i in R]
        if reinf:
            for r in R:
                if reinf & BIT[r]:
                    for i in ADJ[r]:
                        a = rem[i]
                        if a > 0:
                            if i == mb:
                                a += int(-HB * en[i] // 1)
                            if a > 0:
                                out.append((i, r, a))
                                rem[i] -= a
        tg = []
        fl = []
        dem = [0.0] * N
        for t in R:
            w = o[t]
            if w == p:
                continue
            tt = T[t]
            if w < 0:
                b = NS[t] / (tt + N_C)
                if tt >= left * VAL[t]:
                    b *= 0.2
                if tw:
                    b *= tw[t]
                fl.append((b, t))
                need = tt + 1 + int(N_CONT * en[t])
                dem[t] = DEM_N * need
                sub = 0
            else:
                g = ge[t]
                if tw:
                    g *= tw[t]
                fl.append((FE * g / (F1 + FE_T * tt), t))
                need = tt + 1 + (0 if t == eb else int(E_SUP * en[t]))
                dem[t] = DEM_E * (tt + en[t]) + DEM_E0
                b = g / (need + E_F)
                if t == eb:
                    b += 1000
                sub = tt
            if not mn[t] or ban & BIT[t] or (noatt and w == q):
                continue
            if force & BIT[t]:
                b += 1e6
            tg.append((-b, t, need, sub))
        tg.sort()
        taken = 0
        for _, t, need, sub in tg:
            tot = 0
            src = []
            bit = BIT[t]
            strike = t == eb and T[t] < mn[t]
            forced = force & bit
            for i in ADJ[t]:
                a = rem[i]
                if a > 0:
                    if not strike:
                        e = en[i] - sub
                        if e > 0:
                            if i == mb:
                                a += int(-HB * e // 1)
                            elif not forced:
                                a += int(-HA * e // 1)
                            if a <= 0:
                                continue
                    src.append((a, i))
                    tot += a
            if allin & bit:
                if tot <= 0:
                    continue
                need = tot
            elif tot < need:
                continue
            taken |= bit
            if need < tot:
                src.sort(key=_neg)
            for a, i in src:
                if a > need:
                    a = need
                out.append((i, t, a))
                rem[i] -= a
                need -= a
                if need <= 0:
                    break
        logistics(o, T, en, p, mb, [i for i in R if rem[i] > 0], rem, taken, fl, dem, out)
        if ov:
            out = [e for e in out if e[0] not in ov]
            for i in sorted(ov):
                if ov[i] >= 0:
                    out.append((i, ov[i], T[i]))
        return out

    def sums(o, T):
        s0 = [0] * N
        s1 = [0] * N
        for i in R:
            t = T[i]
            if t and o[i] >= 0:
                s = s1 if o[i] else s0
                for j in ADJ[i]:
                    s[j] += t
        return s0, s1

    FED = {}        # (己方据点掩码, 大本营掩码) -> 有补给的据点掩码
    CUTS = {}       # 同一个键 -> {据点: 丢掉它之后，除它自己外断粮的产能之和}

    def supply(m, base):
        """从大本营出发经己方据点能走到的范围。结果只取决于归属，推演里重复率很高，所以缓存。"""
        seen = fr = base & m
        while fr:
            b = fr & -fr
            n = AM[b] & m & ~seen
            seen |= n
            fr = fr ^ b | n
        if len(FED) > 60000:
            FED.clear()
            CUTS.clear()
        FED[m, base] = seen
        return seen

    def cut_value(m, base, fed, i):
        """据点 i 丢失后，除它自己外断粮的产能之和。"""
        known = CUTS.get((m, base))
        if known is None:
            known = CUTS[m, base] = {}
        elif i in known:
            return known[i]
        k = m & ~BIT[i]
        seen = fr = base & k
        while fr:
            b = fr & -fr
            n = AM[b] & k & ~seen
            seen |= n
            fr = fr ^ b | n
        lost = fed & ~seen & ~BIT[i]
        c = 0
        while lost:
            b = lost & -lost
            c += VAL[b.bit_length() - 1]
            lost ^= b
        known[i] = c
        return c

    def evaluate(o, T, s0, s1, m0, m1, f0, f1, pt0, pt1, turn):
        """0 方视角的胜率估计。除兵力、产能、积分外，重点看"下一回合守不住的据点"以及它们一丢会断掉多少粮。"""
        t0 = t1 = u0 = u1 = i0 = i1 = x0 = x1 = 0
        lose0 = lose1 = cut0 = cut1 = weak0 = weak1 = free0 = free1 = 0
        for i in R:
            w = o[i]
            t = T[i]
            v = VAL[i]
            if w == 0:
                fed = f0 & BIT[i]
                if fed:
                    t0 += t
                    i0 += v
                else:
                    u0 += t
                    x0 += v
                e = s1[i]
                if e > t:
                    if e > t + s0[i]:       # 连邻居全力来援也守不住
                        lose0 += v
                        if fed and i != B0:
                            cut0 += cut_value(m0, BB0, f0, i)
                    elif fed and i != B0:   # 需要增援才守得住
                        weak0 += cut_value(m0, BB0, f0, i)
            elif w == 1:
                fed = f1 & BIT[i]
                if fed:
                    t1 += t
                    i1 += v
                else:
                    u1 += t
                    x1 += v
                e = s0[i]
                if e > t:
                    if e > t + s1[i]:
                        lose1 += v
                        if fed and i != B1:
                            cut1 += cut_value(m1, BB1, f1, i)
                    elif fed and i != B1:
                        weak1 += cut_value(m1, BB1, f1, i)
            elif s0[i]:
                if not s1[i]:               # 只有一方摸得到的中立据点
                    free0 += v
            elif s1[i]:
                free1 += v
        for hi, w in EV:
            if turn < hi:
                break
        left = TURNS - turn
        dt = t0 - t1
        di = i0 - i1
        dp = pt0 - pt1
        z = (w[0] * dt + w[1] * di + w[2] * dp + w[3] * 10.0 * dt / (t0 + t1 + 10) + w[4] * 10.0 * di / (i0 + i1 + 1) + w[5] * (dp + di * left) / (10.0 + left)
             + w[6] * (u0 - u1) + w[7] * (x0 - x1) + w[8] * (lose0 - lose1) + w[9] * (cut0 - cut1) + w[10] * (weak0 - weak1) + w[11] * (free0 - free1))
        return 1.0 / (1.0 + exp(-z)) if z > -700 else 0.0

    # 沿推演路径逐回合估值再加权平均（第 h 步权重正比于 LAM^(h-1)），比只看末端稳得多
    PATH = [()]
    for h in range(1, 17):
        raw = [LAM ** k for k in range(h)]
        PATH.append(tuple(x / sum(raw) for x in raw))

    def sim(o, T, pt0, pt1, turn, A, B, H, wa, wb, lo=-9.0, hi=9.0):
        """从 (o, T) 出发，第一回合双方按 A、B 行动，之后双方都用 policy（目标权重 wa、wb），共推 H 回合，返回 0 方胜率估计。

        lo/hi：结果注定低于 lo 或高于 hi 时提前返回粗略值，调用方会据此淘汰这个候选。"""
        o = o[:]
        T = T[:]
        path = PATH[H]
        acc = 0.0
        rest = 1.0
        h = 0
        while True:
            counter[0] += 1
            # 出发与遭遇。键 = 0 方视角的 (出发 << 5 | 到达)
            fa = {}
            fb = {}
            for s, d, n in A:
                T[s] -= n
                k = s << 5 | d
                fa[k] = fa[k] + n if k in fa else n
            for s, d, n in B:
                T[s] -= n
                k = d << 5 | s
                fb[k] = fb[k] + n if k in fb else n
            for k in fb:
                if k in fa:
                    a = fa[k]
                    b = fb[k]
                    if a > b:
                        fa[k] = a - b
                        fb[k] = 0
                    else:
                        fa[k] = 0
                        fb[k] = b - a
            # 到达
            ar = {}
            br = {}
            for k, n in fa.items():
                if n:
                    d = k & 31
                    ar[d] = ar[d] + n if d in ar else n
            for k, n in fb.items():
                if n:
                    d = k >> 5
                    br[d] = br[d] + n if d in br else n
            for d, a in ar.items():
                b = br.pop(d, 0)
                w = o[d]
                t = T[d]
                if w == 0:
                    a += t
                    if a >= b:
                        T[d] = a - b
                    else:
                        T[d] = b - a
                        o[d] = 1
                elif w == 1:
                    b += t
                    if a > b:
                        T[d] = a - b
                        o[d] = 0
                    else:
                        T[d] = b - a
                elif t > a and t > b:
                    T[d] = t - (a if a > b else b)
                elif a > b:
                    if a > t:
                        T[d] = a - (b if b > t else t)
                        o[d] = 0
                    else:
                        T[d] = 0
                elif b > a:
                    if b > t:
                        T[d] = b - (a if a > t else t)
                        o[d] = 1
                    else:
                        T[d] = 0
                else:
                    T[d] = 0
            for d, b in br.items():
                w = o[d]
                t = T[d]
                if w == 1:
                    T[d] = t + b
                elif b > t:
                    T[d] = b - t
                    o[d] = 1
                else:
                    T[d] = t - b
            turn += 1
            if o[B0] == 1:
                k = 0.001 * (TURNS - turn)
                if o[B1] == 0:
                    return acc + rest * (1.0 + k if pt0 > pt1 else -k if pt1 > pt0 else 0.5)
                return acc - rest * k
            if o[B1] == 0:
                return acc + rest * (1.0 + 0.001 * (TURNS - turn))
            # 补给
            m0 = m1 = 0
            for i in R:
                w = o[i]
                if w == 0:
                    m0 |= BIT[i]
                elif w == 1:
                    m1 |= BIT[i]
            f0 = FED.get((m0, BB0))
            if f0 is None:
                f0 = supply(m0, BB0)
            f1 = FED.get((m1, BB1))
            if f1 is None:
                f1 = supply(m1, BB1)
            s0 = [0] * N
            s1 = [0] * N
            for i in R:
                w = o[i]
                if w == 0:
                    t = T[i]
                    if f0 & BIT[i]:
                        v = VAL[i]
                        pt0 += v
                        if t < 40:
                            t += v
                            if t > 40:
                                t = 40
                            T[i] = t
                    else:
                        t -= (t + 4) // 5
                        T[i] = t
                        if t <= 0:
                            o[i] = -1
                            m0 ^= BIT[i]
                            continue
                    for j in ADJ[i]:
                        s0[j] += t
                elif w == 1:
                    t = T[i]
                    if f1 & BIT[i]:
                        v = VAL[i]
                        pt1 += v
                        if t < 40:
                            t += v
                            if t > 40:
                                t = 40
                            T[i] = t
                    else:
                        t -= (t + 4) // 5
                        T[i] = t
                        if t <= 0:
                            o[i] = -1
                            m1 ^= BIT[i]
                            continue
                    for j in ADJ[i]:
                        s1[j] += t
            left = TURNS - turn
            if left <= 0:
                return acc + rest * (1.0 if pt0 > pt1 else 0.0 if pt1 > pt0 else 0.5)
            v = evaluate(o, T, s0, s1, m0, m1, f0, f1, pt0, pt1, turn)
            w = path[h]
            h += 1
            if h >= H:
                return acc + rest * v
            acc += w * v
            rest -= w
            if acc + rest * (v + MARGIN if v < 1.0 - MARGIN else 1.0) < lo or acc + rest * (v - MARGIN if v > MARGIN else 0.0) > hi:
                return acc + rest * v
            A = policy(o, T, s0, s1, 0, left, wa)
            B = policy(o, T, s1, s0, 1, left, wb)

    return Brain(N, ADJ, BASE, VAL, DIST, policy, modded, sums, sim, counter)


EMPTY = (0, 0, 0, 0, False, {}, None)


class Brain:
    HI, LO, RADIUS = 5.0, 0.2, 2      # 目标权重每次放大/缩小的倍数，以及考虑多远的目标
    FADE = 0.8                        # 目标权重延续到下一回合时的衰减指数

    def __init__(self, n, adj, bases, val, dist, policy, modded, sums, sim, counter):
        self.n, self.adj, self.bases, self.val, self.dist = n, adj, bases, val, dist
        self.policy, self.modded, self.sums, self.sim, self.counter = policy, modded, sums, sim, counter
        self.H = HORIZON
        self.step_time = 1e-4     # 每推演一回合的耗时（秒），边打边测
        self.last_tw = None

    def value(self, st, p, orders, tw, foes):
        """orders 对每个应对的胜率列表。"""
        o, T, (pt0, pt1), turn, _, _ = st
        H = min(self.H, TURNS - turn)
        if p == 0:
            return [self.sim(o, T, pt0, pt1, turn, orders, f, H, tw, ftw) for f, ftw, _ in foes]
        return [1.0 - self.sim(o, T, pt0, pt1, turn, f, orders, H, ftw, tw) for f, ftw, _ in foes]

    def improve(self, st, p, plan, foes, limit, deadline, ovs, passes=3, min_ov=3):
        """在 plan 附近做最速上升爬山，目标是对 foes（[(指令集, 目标权重, 比重)]）的加权平均胜率。返回 (计划, 指令, 胜率)。"""
        o, T, (pt0, pt1), turn, s0, s1 = st
        n, adj, sim, modded, counter = self.n, self.adj, self.sim, self.modded, self.counter
        left = TURNS - turn
        H = min(self.H, left)
        mn, en = (s0, s1) if p == 0 else (s1, s0)
        q = 1 - p
        nf = len(foes)
        tot = sum(f[2] for f in foes)
        ws = [f[2] / tot for f in foes]

        def key(orders, tw):
            d = {}
            for s, t, c in orders:
                k = s << 5 | t
                d[k] = d.get(k, 0) + c
            return tuple(sorted(d.items())), tw

        cur = plan
        cur_o = modded(o, T, mn, en, p, left, plan)
        cur_vs = self.value(st, p, cur_o, plan[6], foes)
        cur_v = sum(v * w for v, w in zip(cur_vs, ws))
        seen = {key(cur_o, plan[6])}
        own = [i for i in range(n) if o[i] == p]
        targets = [t for t in range(n) if o[t] != p and any(o[i] == p for i in adj[t])]
        targets.sort(key=lambda t: -((100 if o[t] == q else 0) + (1000 if t == self.bases[q] else 0) + self.val[t] * 10 - T[t]))
        movers = sorted((i for i in own if T[i] >= min_ov), key=lambda i: -T[i])
        front = [i for i in own if any(o[j] == q for j in adj[i])]
        wide = [t for t in range(n) if o[t] != p and own and min(self.dist[t][i] for i in own) <= self.RADIUS]
        for step in range(passes):
            best = None
            force, allin, ban, reinf, noatt, ov, tw = cur
            cands = []
            hit = {e[1] for e in cur_o}
            for t in targets:
                b = 1 << t
                cands.append((force | b, allin | b, ban & ~b, reinf, noatt, ov, tw))
                if t in hit:
                    cands.append((force & ~b, allin & ~b, ban | b, reinf, noatt, ov, tw))
                cands.append((force | b, allin & ~b, ban & ~b, reinf, noatt, ov, tw))
            for r in front:
                cands.append((force, allin, ban, reinf | 1 << r, noatt, ov, tw))
            if step == 0:
                cands.append((0, 0, 0, 0, True, {}, None))
            base = tw or (1.0,) * n
            for t in wide:
                cands.append((force, allin, ban, reinf, noatt, ov, base[:t] + (min(50.0, base[t] * self.HI),) + base[t + 1:]))
                cands.append((force, allin, ban, reinf, noatt, ov, base[:t] + (max(0.01, base[t] * self.LO),) + base[t + 1:]))
            if ovs:
                for i in movers:
                    cands.append((force, allin, ban, reinf, noatt, {**ov, i: -1}, tw))
                    for j in adj[i]:
                        cands.append((force, allin, ban, reinf, noatt, {**ov, i: j}, tw))
            best_v = cur_v
            stop = False
            for pl in cands:
                if counter[0] >= limit or perf_counter() >= deadline:
                    stop = True
                    break
                orders = modded(o, T, mn, en, p, left, pl)
                k = key(orders, pl[6])
                if k in seen:
                    continue
                seen.add(k)
                vs = cur_vs[:]
                v = 0.0
                for f in range(nf):
                    foe, ftw, _ = foes[f]
                    need = best_v                  # 对这个应对至少要拿到 need，才可能超过目前最好的候选
                    for g in range(nf):
                        if g != f:
                            need -= vs[g] * ws[g]
                    need /= ws[f]
                    if p == 0:
                        vs[f] = sim(o, T, pt0, pt1, turn, orders, foe, H, pl[6], ftw, need)
                    else:
                        vs[f] = 1.0 - sim(o, T, pt0, pt1, turn, foe, orders, H, ftw, pl[6], -9.0, 1.0 - need)
                    v = 0.0
                    for g in range(nf):
                        v += vs[g] * ws[g]
                    if f + 1 < nf and v < best_v:
                        break
                else:
                    if v > best_v + 1e-9:
                        best_v = v
                        best = (pl, orders, vs)
            if best is None:
                break
            cur, cur_o, cur_vs = best
            cur_v = best_v
            if stop:
                break
        return cur, cur_o, cur_v

    def quick(self, me, owner, troops, turn):
        """时间见底时的退路：直接用启发式策略。"""
        s0, s1 = self.sums(owner, troops)
        mn, en = (s0, s1) if me == 0 else (s1, s0)
        return self.policy(list(owner), list(troops), mn, en, me, TURNS - turn, None)

    def act(self, me, owner, troops, points, turn, limits=(80, 160), deadlines=(1e18, 1e18)):
        """返回这一回合的指令。limits：替对手搜索和为自己搜索各用多少推演步；deadlines：对应的墙钟截止时刻。"""
        began, before = perf_counter(), self.counter[0]
        o, T = list(owner), list(troops)
        s0, s1 = self.sums(o, T)
        st = (o, T, tuple(points), turn, s0, s1)
        q = 1 - me
        left = TURNS - turn
        mn, en = (s0, s1) if me == 0 else (s1, s0)
        mine0 = self.modded(o, T, mn, en, me, left, EMPTY)
        foe0 = self.modded(o, T, en, mn, q, left, EMPTY)
        c = self.counter
        # 先替对手找一手最能打的应对
        fplan, foe1, _ = self.improve(st, q, EMPTY, [(mine0, None, 1.0)], c[0] + limits[0], deadlines[0], False)
        if sorted(foe1) == sorted(foe0) and fplan[6] is None:
            foes = [(foe0, None, 1.0)]
        else:
            foes = [(foe0, None, 1.0), (foe1, fplan[6], 1.0)]
        start = EMPTY
        if self.last_tw:
            tw = tuple(1.0 if o[i] == me else self.last_tw[i] ** self.FADE for i in range(self.n))
            kept = (0, 0, 0, 0, False, {}, tw)
            wt = sum(f[2] for f in foes)
            a = sum(v * f[2] for v, f in zip(self.value(st, me, self.modded(o, T, mn, en, me, left, kept), tw, foes), foes)) / wt
            b = sum(v * f[2] for v, f in zip(self.value(st, me, mine0, None, foes), foes)) / wt
            if a > b:
                start = kept
        plan, orders, self.last_value = self.improve(st, me, start, foes, c[0] + limits[1], deadlines[1], True)
        self.last_tw = plan[6]
        used = self.counter[0] - before
        if used >= 30:
            self.step_time += 0.4 * ((perf_counter() - began) / used - self.step_time)
        return orders
