"""《断粮》决策核心：快速规则推演 + 启发式推演策略 + 双方交替求最佳应对的搜索。

build(init, 参数) 针对一张地图预计算并返回一个 Brain。所有推演都在闭包里完成，避免属性查找。
指令统一写成 (出发, 目标, 兵数)；"计划"是对启发式策略的一组改动（见 modded）。
"""
from math import exp
from time import perf_counter

TURNS = 100
CAP = 40


def build(nodes, edges, bases, P, W):
    """P：策略参数字典；W：按回合分段的评估权重 [(回合上界, (兵力差, 断粮兵力差, 产能差, 积分差, 兵力比, 产能比, 预计积分, 据点数差))]。"""
    N = len(nodes)
    R = range(N)
    VAL = [d["value"] for d in sorted(nodes, key=lambda d: d["id"])]
    adj = [[] for _ in R]
    for a, b in edges:
        adj[a].append(b)
        adj[b].append(a)
    ADJ = [tuple(x) for x in adj]
    AM = {1 << i: sum(1 << j for j in ADJ[i]) for i in R}
    BIT = [1 << i for i in R]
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
    # HOP[i][x]：i 去 x 的最短路上的下一跳候选
    HOP = [[tuple(j for j in ADJ[i] if DIST[j][x] == DIST[i][x] - 1) for x in R] for i in R]
    gamma = P["GAMMA"]
    pw = [1.0]
    for _ in range(N):
        pw.append(pw[-1] * gamma)
    GD = [[pw[DIST[i][x]] for x in R] for i in R]
    B0, B1 = bases
    BASE = (B0, B1)
    HA, HB = P["HOLD_ATT"], P["HOLD_BASE"]
    NS = [P["N_A"] * VAL[i] + P["N_B"] for i in R]
    N_C, N_CONT = P["N_C"], P["N_CONT"]
    E_F, E_SUP, FE, FE_T = P["E_F"], P["E_SUP"], P["FE"], P["FE_T"]
    GE = [[P["E_A"] * VAL[i] + P["E_B"] + (P["E_BASE"] if i == BASE[1 - p] else 0.0) for i in R] for p in (0, 1)]
    F1 = 1.0 + E_F

    def policy(o, T, mn, en, p, left):
        """推演用的启发式策略。mn/en：每个据点相邻的己方/敌方兵力之和。"""
        out = []
        mb, eb = BASE[p], BASE[1 - p]
        ge = GE[p]
        tg = []
        fl = []
        mine = []
        for t in R:
            w = o[t]
            if w == p:
                if T[t]:
                    mine.append(t)
            elif w < 0:
                tt = T[t]
                b = NS[t] / (tt + N_C)
                if tt >= left * VAL[t]:
                    b *= 0.2
                fl.append((b, t))
                if mn[t]:
                    tg.append((-b, t, tt + 1 + int(N_CONT * en[t]), 0))
            else:
                tt = T[t]
                g = ge[t]
                fl.append((FE * g / (F1 + FE_T * tt), t))
                if mn[t]:
                    if t == eb:
                        tg.append((-(g / (tt + 1 + E_F) + 1000), t, tt + 1, tt))
                    else:
                        need = tt + 1 + int(E_SUP * en[t])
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
        if taken:
            fl = [e for e in fl if not taken & BIT[e[1]]]
        for i in mine:
            r = rem[i]
            if r <= 0:
                continue
            if i == mb and en[i]:
                r += int(-HB * en[i] // 1)
                if r <= 0:
                    continue
            gd = GD[i]
            bv = 0.0
            bx = -1
            for a, x in fl:
                a *= gd[x]
                if a > bv:
                    bv = a
                    bx = x
            if bx < 0 or gd[bx] == gamma:
                continue
            nh = bt = -1
            for j in HOP[i][bx]:
                if o[j] == p:
                    if T[j] >= bt:
                        bt = T[j] + 1
                        nh = j
                elif taken & BIT[j] and bt < 0:
                    bt = 0
                    nh = j
            if nh >= 0:
                out.append((i, nh, r))
        return out

    def sums(o, T):
        s0 = [0] * N
        s1 = [0] * N
        for i in R:
            t = T[i]
            if t:
                if o[i] == 0:
                    for j in ADJ[i]:
                        s0[j] += t
                elif o[i] == 1:
                    for j in ADJ[i]:
                        s1[j] += t
        return s0, s1

    def modded(o, T, mn, en, p, left, force, allin, ban, reinf, noatt):
        """带改动的策略：force 强攻目标、allin 全部可用兵力压上、ban 放弃目标、reinf 邻居全力增援、noatt 不打敌方据点。都是位掩码。"""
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
        for t in R:
            w = o[t]
            if w == p:
                continue
            tt = T[t]
            if w < 0:
                b = NS[t] / (tt + N_C)
                if tt >= left * VAL[t]:
                    b *= 0.2
                fl.append((b, t))
                need = tt + 1 + int(N_CONT * en[t])
                sub = 0
            else:
                g = ge[t]
                fl.append((FE * g / (F1 + FE_T * tt), t))
                need = tt + 1 + (0 if t == eb else int(E_SUP * en[t]))
                b = g / (need + E_F) + (1000 if t == eb else 0)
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
        for i in R:
            r = rem[i]
            if r <= 0:
                continue
            if i == mb and en[i]:
                r += int(-HB * en[i] // 1)
                if r <= 0:
                    continue
            gd = GD[i]
            bv = 0.0
            bx = -1
            for a, x in fl:
                if taken & BIT[x]:
                    continue
                a *= gd[x]
                if a > bv:
                    bv = a
                    bx = x
            if bx < 0 or gd[bx] == gamma:
                continue
            nh = bt = -1
            for j in HOP[i][bx]:
                if o[j] == p:
                    if T[j] >= bt:
                        bt = T[j] + 1
                        nh = j
                elif taken & BIT[j] and bt < 0:
                    bt = 0
                    nh = j
            if nh >= 0:
                out.append((i, nh, r))
        return out

    BB0, BB1 = BIT[B0], BIT[B1]
    counter = [0]

    def sim(o, T, pt0, pt1, turn, A, B, H):
        """从 (o, T) 出发，第一回合双方按 A、B 行动，之后双方都用 policy，共推 H 回合，返回 0 方胜率估计。"""
        o = o[:]
        T = T[:]
        while True:
            counter[0] += 1
            # 出发与遭遇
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
                if o[B1] == 0:
                    k = 0.001 * (TURNS - turn)
                    return 1.0 + k if pt0 > pt1 else -k if pt1 > pt0 else 0.5
                return -0.001 * (TURNS - turn)
            if o[B1] == 0:
                return 1.0 + 0.001 * (TURNS - turn)
            # 补给
            m0 = m1 = 0
            for i in R:
                w = o[i]
                if w == 0:
                    m0 |= BIT[i]
                elif w == 1:
                    m1 |= BIT[i]
            f0 = fr = BB0 & m0
            while fr:
                b = fr & -fr
                n = AM[b] & m0 & ~f0
                f0 |= n
                fr = fr ^ b | n
            f1 = fr = BB1 & m1
            while fr:
                b = fr & -fr
                n = AM[b] & m1 & ~f1
                f1 |= n
                fr = fr ^ b | n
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
                return 1.0 if pt0 > pt1 else 0.0 if pt1 > pt0 else 0.5
            H -= 1
            if H <= 0:
                break
            A = policy(o, T, s0, s1, 0, left)
            B = policy(o, T, s1, s0, 1, left)
        # 评估
        t0 = t1 = u0 = u1 = i0 = i1 = c0 = c1 = 0
        for i in R:
            w = o[i]
            if w == 0:
                c0 += 1
                if f0 & BIT[i]:
                    t0 += T[i]
                    i0 += VAL[i]
                else:
                    u0 += T[i]
            elif w == 1:
                c1 += 1
                if f1 & BIT[i]:
                    t1 += T[i]
                    i1 += VAL[i]
                else:
                    u1 += T[i]
        for hi, w in W:
            if turn < hi:
                break
        dt = t0 - t1
        di = i0 - i1
        dp = pt0 - pt1
        z = (w[0] * dt + w[1] * (u0 - u1) + w[2] * di + w[3] * dp + w[4] * 10.0 * dt / (t0 + t1 + 10) + w[5] * 10.0 * di / (i0 + i1 + 1)
             + w[6] * (dp + di * left) / (10.0 + left) + w[7] * (c0 - c1))
        return 1.0 / (1.0 + exp(-z)) if z > -700 else 0.0

    return Brain(N, ADJ, BASE, VAL, policy, modded, sums, sim, counter)


def _neg(e):
    return -e[0]


class Brain:
    def __init__(self, n, adj, bases, val, policy, modded, sums, sim, counter):
        self.n, self.adj, self.bases, self.val = n, adj, bases, val
        self.policy, self.modded, self.sums, self.sim, self.counter = policy, modded, sums, sim, counter
        self.H = 5

    def improve(self, st, p, plan, foes, limit, deadline, ovs, passes=3, min_ov=3):
        """在 plan 附近做最速上升爬山，目标是对 foes（[(指令集, 权重)]）的加权平均胜率。返回 (计划, 指令, 胜率)。

        计划 = (force, allin, ban, reinf, noatt, 覆盖表)；覆盖表把某据点的指令换成"全送某邻居"或"原地不动"(-1)。
        """
        o, T, pts, turn, s0, s1 = st
        n, adj, sim, modded, counter = self.n, self.adj, self.sim, self.modded, self.counter
        H = min(self.H, TURNS - turn)
        left = TURNS - turn
        mn, en = (s0, s1) if p == 0 else (s1, s0)
        q = 1 - p
        tw = sum(w for _, w in foes)
        nf = len(foes)
        pt0, pt1 = pts

        def orders_of(pl):
            out = modded(o, T, mn, en, p, left, pl[0], pl[1], pl[2], pl[3], pl[4])
            ov = pl[5]
            if ov:
                out = [e for e in out if e[0] not in ov]
                for i in sorted(ov):
                    j = ov[i]
                    if j >= 0:
                        out.append((i, j, T[i]))
            return out

        def key(orders):
            d = {}
            for s, t, c in orders:
                k = s << 5 | t
                d[k] = d.get(k, 0) + c
            return tuple(sorted(d.items()))

        def value(orders, foe):
            if p == 0:
                return sim(o, T, pt0, pt1, turn, orders, foe, H)
            return 1.0 - sim(o, T, pt0, pt1, turn, foe, orders, H)

        cur = plan
        cur_o = orders_of(plan)
        cur_vs = [value(cur_o, f) for f, _ in foes]
        cur_v = sum(v * w for v, (_, w) in zip(cur_vs, foes)) / tw
        seen = {key(cur_o)}
        targets = [t for t in range(n) if o[t] != p and any(o[i] == p for i in adj[t])]
        targets.sort(key=lambda t: -((100 if o[t] == q else 0) + (1000 if t == self.bases[q] else 0) + self.val[t] * 10 - T[t]))
        movers = sorted((i for i in range(n) if o[i] == p and T[i] >= min_ov), key=lambda i: -T[i])
        front = [i for i in range(n) if o[i] == p and any(o[j] == q for j in adj[i])]
        for step in range(passes):
            best = None
            force, allin, ban, reinf, noatt, ov = cur
            cands = []
            hit = {e[1] for e in cur_o}
            for t in targets:
                b = 1 << t
                cands.append((force | b, allin | b, ban & ~b, reinf, noatt, ov))
                if t in hit:
                    cands.append((force & ~b, allin & ~b, ban | b, reinf, noatt, ov))
                cands.append((force | b, allin & ~b, ban & ~b, reinf, noatt, ov))
            for r in front:
                cands.append((force, allin, ban, reinf | 1 << r, noatt, ov))
            if step == 0:
                cands.append((0, 0, 0, 0, True, {}))
            if ovs:
                for i in movers:
                    cands.append((force, allin, ban, reinf, noatt, {**ov, i: -1}))
                    for j in adj[i]:
                        cands.append((force, allin, ban, reinf, noatt, {**ov, i: j}))
            best_v = cur_v
            stop = False
            for pl in cands:
                if counter[0] >= limit or perf_counter() >= deadline:
                    stop = True
                    break
                orders = orders_of(pl)
                k = key(orders)
                if k in seen:
                    continue
                seen.add(k)
                vs = cur_vs[:]
                v = 0.0
                for f in range(nf):
                    vs[f] = value(orders, foes[f][0])
                    v = 0.0
                    for g in range(nf):
                        v += vs[g] * foes[g][1]
                    v /= tw
                    if f + 1 < nf and v < cur_v:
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
        return self.policy(list(owner), list(troops), mn, en, me, TURNS - turn)

    def act(self, me, owner, troops, points, turn, limits=(60, 100), deadlines=(1e18, 1e18)):
        """返回这一回合的指令。limits：替对手搜索和为自己搜索各用多少推演步；deadlines：对应的墙钟截止时刻。"""
        o, T = list(owner), list(troops)
        s0, s1 = self.sums(o, T)
        st = (o, T, tuple(points), turn, s0, s1)
        empty = (0, 0, 0, 0, False, {})
        q = 1 - me
        left = TURNS - turn
        mn, en = (s0, s1) if me == 0 else (s1, s0)
        mine0 = self.modded(o, T, mn, en, me, left, 0, 0, 0, 0, False)
        foe0 = self.modded(o, T, en, mn, q, left, 0, 0, 0, 0, False)
        c = self.counter
        _, foe1, _ = self.improve(st, q, empty, [(mine0, 1.0)], c[0] + limits[0], deadlines[0], False)
        foes = [(foe0, 1.0)]
        if sorted(foe1) != sorted(foe0):
            foes.append((foe1, 1.0))
        else:
            foes = [(foe0, 2.0)]
        _, orders, v = self.improve(st, me, empty, foes, c[0] + limits[1], deadlines[1], True)
        self.value = v
        return orders
