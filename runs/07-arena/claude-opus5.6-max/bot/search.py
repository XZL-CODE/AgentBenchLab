"""浅层推演：若干候选方案 × 几种对手应手，各往前推两回合，用小价值网络给局面打分，挑平均最好的。

推演里双方都用 policy()（按收益与代价之比选目标、分环守家、余兵沿势场推进的启发式），它一次约几十微秒，
足够便宜；真正的判断力来自网络给的候选和价值网络 Value。
"""
from operator import mul
import random

from brain import CAP, SHIFT, TMAX, TURNS, level

PARS = ((0.5, 0.7, 1.0), (0.0, 0.0, 3.0), (1.0, 0.7, 1.0), (0.0, 0.4, 2.0),
        (0.5, 0.0, 1.0), (0.5, 1.0, 0.3), (1.0, 1.0, 0.0), (0.2, 0.3, 0.0))   # (对手增援比例, 留守比例, 直取大本营倾向)
FOES = ((0.5, 0.7, 1.0), (0.0, 0.0, 4.0), (1.0, 1.0, 0.5))                    # 对手应手：常规、冒进、保守
STREAM = "stream"                                                               # 特殊应手：全员沿最短路冲家
WEIGHTS = (0.0, 0.3, 0.6, 1.5, 2.5, 5.0)
FAR = 40


class Sim:
    """一张地图上的快速推演器。局面用 (owner, troops, 0 方据点位集, 1 方据点位集) 表示。"""

    def __init__(self, brain):
        self.b = brain
        self.n = brain.n
        self.adj = brain.adj
        self.bits = [1 << i for i in range(brain.n)]

    def masks(self, own):
        m0 = m1 = 0
        for o, bit in zip(own, self.bits):
            if o == 0:
                m0 |= bit
            elif o == 1:
                m1 |= bit
        return m0, m1

    def step(self, own, tr, o0, o1, pts):
        """推进一回合，返回 (own, tr, m0, m1, 胜者)。胜者 None 未分出、2 表示双方同时失守；pts 原地累加。"""
        own, tr = own[:], tr[:]
        f0, f1 = {}, {}
        for s, d, x in o0:
            tr[s] -= x
            k = s << 5 | d
            f0[k] = f0.get(k, 0) + x
        for s, d, x in o1:
            tr[s] -= x
            k = s << 5 | d
            f1[k] = f1.get(k, 0) + x
        a0, a1 = {}, {}
        for k, a in f0.items():
            s, d = k >> 5, k & 31
            b = f1.get(d << 5 | s)
            if b:
                a -= b
                if a <= 0:
                    if a < 0:
                        a1[s] = a1.get(s, 0) - a
                    continue
            a0[d] = a0.get(d, 0) + a
        for k, a in f1.items():
            d = k & 31
            if d << 5 | k >> 5 not in f0:
                a1[d] = a1.get(d, 0) + a
        for i in a0.keys() | a1.keys():
            x, y, z, o = a0.get(i, 0), a1.get(i, 0), 0, own[i]
            if o == 0:
                x += tr[i]
            elif o == 1:
                y += tr[i]
            else:
                z = tr[i]
            if x > y and x > z:
                own[i], tr[i] = 0, x - (y if y > z else z)
            elif y > x and y > z:
                own[i], tr[i] = 1, y - (x if x > z else z)
            elif z > x and z > y:
                own[i], tr[i] = -1, z - (x if x > y else y)
            else:
                tr[i] = 0
        b0, b1 = self.b.bases
        l0, l1 = own[b0] == 1, own[b1] == 0
        m0, m1 = self.masks(own)
        if l0 or l1:
            return own, tr, m0, m1, 2 if l0 and l1 else 1 if l0 else 0
        flood, value, bits = self.b.flood, self.b.value, self.bits
        fed0, fed1 = flood(bits[b0], m0), flood(bits[b1], m1)
        fed = fed0 | fed1
        p0 = p1 = 0
        for i, o in enumerate(own):
            if o < 0:
                continue
            if fed & bits[i]:
                v = value[i]
                if o:
                    p1 += v
                else:
                    p0 += v
                t = tr[i]
                if t < CAP:
                    t += v
                    tr[i] = t if t < CAP else CAP
            else:
                t = tr[i]
                t -= -(-t // 5)
                if t <= 0:
                    t = 0
                    own[i] = -1
                    m0 &= ~bits[i]
                    m1 &= ~bits[i]
                tr[i] = t
        pts[0] += p0
        pts[1] += p1
        return own, tr, m0, m1, None

    def policy(self, own, tr, mp, mq, p, turn, par, bias=None):
        """推演用的启发式：给出 p 方一回合指令。mp、mq 是己方与对方据点位集；bias 给每个目标的打分乘系数。"""
        rho, holdf, push = par
        br, ADJ, bits = self.b, self.adj, self.bits
        VAL, flood, NB = br.value, br.flood, br.nb
        N, q = self.n, 1 - p
        base, eb = br.bases[p], br.bases[q]
        db, de = br.dist[base], br.dist[eb]
        H = TURNS - turn
        if H > 14:
            H = 14
        th = [0] * N
        mb, fb = [0] * FAR, [0] * FAR
        mine = []
        for i, o in enumerate(own):
            if o == p:
                mine.append(i)
                mb[db[i]] += tr[i]
            elif o == q:
                t = tr[i]
                if t:
                    fb[db[i]] += t
                    for j in ADJ[i]:
                        th[j] += t
        orders = []
        av = tr[:]
        if NB[eb] & mp:                              # 能一步拿下大本营就全上
            src = [i for i in ADJ[eb] if own[i] == p and tr[i]]
            if sum(tr[i] for i in src) > tr[eb] + th[eb]:
                for i in src:
                    orders.append((i, eb, tr[i]))
                    av[i] = 0
        slack = [999] * FAR                          # slack[d]：离家 d 步以内还能往外调的兵
        m, f = 0, fb[0]
        for k in (1, 2, 3, 4):
            m += mb[k - 1]
            f += fb[k]
            if fb[k] or slack[k - 2] < 999:
                slack[k - 1] = m + 3 * (k - 1) - f
        for d in (0, 1, 2, 3):
            lack = -slack[d]
            if lack > 0:
                for i in sorted((i for i in mine if db[i] == d + 1 and av[i] > 0), key=lambda i: -av[i]):
                    a = av[i] if av[i] < lack else lack
                    for j in ADJ[i]:
                        if db[j] == d and own[j] == p:
                            orders.append((i, j, a))
                            av[i] -= a
                            lack -= a
                            break
                    if lack <= 0:
                        break
                slack[d] = 0
        fedq, fedp = flood(bits[eb], mq), flood(bits[base], mp)
        hold, crit = [0] * N, [0] * N
        pool = [0] * N
        total = br.total
        for i in mine:
            t = th[i]
            if t and i != base and fedp & bits[i]:
                c = 0
                if (NB[i] & fedp).bit_count() > 1:
                    c = total(fedp & ~flood(bits[base], mp & ~bits[i])) - VAL[i]
                    crit[i] = c
                w = holdf * (0.4 + 0.2 * VAL[i] + 0.1 * c)
                hold[i] = int(t * (w if w < 1.0 else 1.0))
            a = av[i]
            if a > 0:
                for j in ADJ[i]:
                    pool[j] += a
        score, need, cand = [0.0] * N, [0] * N, []
        for j, o in enumerate(own):
            t = th[j]
            if o == p:
                if t > tr[j] and j != base:
                    score[j] = 1.2 * (VAL[j] + crit[j]) * H / (t + 4)
                continue
            g, v = tr[j], VAL[j]
            if o == q:
                nd = g + int(rho * t) + 1
                if j == eb:
                    sc = 400.0 / (nd + 3)
                else:
                    fed = fedq & bits[j]
                    gain = (2.0 * v * H if fed else v * H) + 6
                    if fed and pool[j] > g and (NB[j] & fedq).bit_count() > 1:
                        cut = fedq & ~flood(bits[eb], mq & ~bits[j]) & ~bits[j]
                        if cut:
                            gain += total(cut) * (H if H < 7 else 7) + 0.35 * sum(tr[i] for i in range(N) if cut & bits[i])
                    sc = gain * (1 + push / (1.0 + de[j])) / (nd + 3)
            else:
                nd = g + 1
                if t:
                    nd += int(rho * (t if t < 12 else 12))
                    sc = (v * H * 1.25 - g) / (nd + 1.0)
                else:
                    sc = (v * H - g) / (nd + 1.0)
            if bias:
                sc *= bias[j]
            if sc > 0:
                need[j] = nd
                score[j] = sc
                if pool[j] > g:
                    cand.append((sc, j))
        cand.sort(reverse=True)
        taken = 0
        for sc, j in cand:
            nd, foe, g, dbj = need[j], own[j] == q, tr[j], db[j]
            srcs, tot = [], 0
            for i in ADJ[j]:
                if own[i] != p or av[i] <= 0:
                    continue
                a = av[i]
                if hold[i]:
                    h = hold[i] - (int(g * holdf) if foe else 0)
                    if h > 0:
                        a -= h
                if dbj > db[i]:
                    s = slack[db[i]] + (g if foe else 0)
                    if a > s:
                        a = s
                if a > 0:
                    srcs.append((a, i))
                    tot += a
            if tot < nd:
                continue
            srcs.sort(reverse=True)
            want = tot if foe else nd
            for a, i in srcs:
                if a > want:
                    a = want
                orders.append((i, j, a))
                av[i] -= a
                want -= a
                if dbj > db[i] and slack[db[i]] < 999:
                    slack[db[i]] -= a - (g if foe else 0)
                if want <= 0:
                    break
            taken |= bits[j]
            mine.append(j)
        pot = score[:]                               # 余兵沿势场往前线走
        k = taken
        while k:
            low = k & -k
            k ^= low
            pot[low.bit_length() - 1] = 0.1
        for _ in range(6):
            ch = False
            for i in mine:
                b = pot[i]
                for j in ADJ[i]:
                    x = pot[j] * 0.82
                    if x > b:
                        b = x
                        ch = True
                pot[i] = b
            if not ch:
                break
        for i in mine:
            if own[i] != p:
                break                                # 后面都是刚拿下的目标
            a = av[i] - hold[i]
            if a <= 0:
                continue
            bj, b = -1, 0.0
            for j in ADJ[i]:
                if pot[j] > b:
                    b = pot[j]
                    bj = j
            if bj < 0 or (own[bj] != p and not taken & bits[bj]) or b * 0.82 <= score[i]:
                continue
            if db[bj] > db[i]:
                s = slack[db[i]]
                if a > s:
                    a = s
                if a <= 0:
                    continue
                if s < 999:
                    slack[db[i]] -= a
            orders.append((i, bj, a))
            av[i] -= a
        return orders


    def stream(self, own, tr, p):
        """冲家流：每个据点把全部兵沿最短路推向对方大本营，挡路的打得动才打。"""
        d, out = self.b.dist[self.b.bases[1 - p]], []
        for i, o in enumerate(own):
            t = tr[i]
            if o == p and t:
                j = min(self.adj[i], key=lambda v: (d[v], 0 if own[v] == p else tr[v]))
                if own[j] == p or t > tr[j]:
                    out.append((i, j, t))
        return out


class Value:
    """小价值网络：输入与策略网络相同的特征，输出一方视角的胜负期望（约 -1 到 1）。为搜索叶子专门展开以提速。"""

    def __init__(self, net, brain, me):
        self.net, self.b, self.me, self.op = net, brain, me, 1 - me
        n, adj, dist = brain.n, brain.adj, brain.dist
        self.n = n
        SX = self.sx = net.sx
        self.mb, self.ob = brain.bases[me], brain.bases[1 - me]
        w = net.win
        db, do = dist[self.mb], dist[self.ob]
        value = brain.value
        self.bits = [1 << i for i in range(n)]
        # 与局面无关的那部分特征，直接折算成打包后的常数
        self.const = [net.bin + net.offD + round(SX * value[i] / 3) * w[7] + (SX * w[8] if value[i] == 3 else 0)
                      + (SX * w[9] if i == self.mb else 0) + (SX * w[10] if i == self.ob else 0)
                      + (db[i] * SX // 8) * w[13] + (do[i] * SX // 8) * w[14] for i in range(n)]
        self.s20 = [round(min(t, TMAX) * SX / 20) for t in range(2 * TMAX)]
        self.w0, self.w1 = SX * w[0], SX * w[1]
        self.w6, self.w11, self.w12 = SX * w[6], SX * w[11], SX * w[12]
        self.nnw = [k * SX // 4 * w[30] for k in range(n)]
        self.dew = [round(k * SX / 6) * w[17] for k in range(FAR)]
        self.dnw = [k * SX // 4 * w[18] for k in range(FAR)]

    def __call__(self, own, tr, m0, m1, pts, turn):
        """局面对 me 的价值。"""
        net, br, me, n = self.net, self.b, self.me, self.n
        adj, near2, nb, value, bits, SX = br.adj, br.near2, br.nb, br.value, self.bits, self.sx
        mine, foe = (m1, m0) if me else (m0, m1)
        mb, ob = self.mb, self.ob
        flood, total = br.flood, br.total
        fm, ff = flood(bits[mb], mine), flood(bits[ob], foe)
        EA, MA, MX, E2 = [0] * n, [0] * n, [0] * n, [0] * n
        tm = tf = 0
        op = 1 - me
        for i, o in enumerate(own):
            if o == me:
                t = tr[i]
                tm += t
                for j in adj[i]:
                    MA[j] += t
            elif o == op:
                t = tr[i]
                tf += t
                for j in adj[i]:
                    EA[j] += t
                    if t > MX[j]:
                        MX[j] = t
                for j in near2[i]:
                    E2[j] += t
        pd = total(fm) - total(ff)
        everything = (1 << n) - 1
        de, dn = br._bfs(foe), br._bfs(everything & ~mine)
        rem = TURNS - turn
        sd = pts[me] - pts[op]
        w = net.win
        x1, x2, x3 = sd / 100, (tm - tf) / 50, (sd + rem * pd) / 200
        x4 = (sd + rem * pd) / (3 + 0.3 * rem)       # 预计终局分差相对剩余不确定性，终局前后要分得清几分之差
        glob = (round(SX * turn / 100) * w[22] + (round(SX * (10 - rem) / 10) * w[23] if rem < 10 else 0)
                + round(SX * (4 if x4 > 4 else -4 if x4 < -4 else x4)) * w[2]
                + round(SX * (2 if x1 > 2 else -2 if x1 < -2 else x1)) * w[24]
                + round(SX * (3 if pd > 30 else -3 if pd < -30 else pd / 10)) * w[25]
                + round(SX * (3 if x2 > 3 else -3 if x2 < -3 else x2)) * w[26]
                + round(SX * (3 if x3 > 3 else -3 if x3 < -3 else x3)) * w[27] + round(SX / rem) * w[28])
        s20, const, nnw, dew, dnw = self.s20, self.const, self.nnw, self.dew, self.dnw
        w3, w4, w5, w15, w16, w19, w20, w21, w29, w31 = w[3], w[4], w[5], w[15], w[16], w[19], w[20], w[21], w[29], w[31]
        lsb, keep = net.lsbD, net.keepD
        other = ~mine
        H = []
        for i, o in enumerate(own):
            t, ea, ma, bit = tr[i], EA[i], MA[i], bits[i]
            y = const[i] + glob + dew[de[i]] + dnw[dn[i]] + nnw[(nb[i] & other).bit_count()]
            if ea:
                y += s20[ea] * w15 + s20[MX[i]] * w29
            if ma:
                y += s20[ma] * w16
            if E2[i]:
                y += round(min(E2[i], TMAX) * SX / 40) * w31
            if o == me:
                y += self.w0 + s20[t] * w3
                if t + value[i] > CAP:
                    y += self.w6
                if fm & bit:
                    if i != mb and (nb[i] & fm).bit_count() > 1:
                        c = fm & ~flood(bits[mb], mine & ~bit) & ~bit
                        if c:
                            y += round(total(c) * SX / 5) * w19
                else:
                    y += self.w11
                d = t - ea
            else:
                if o < 0:
                    y += round(min(t, TMAX) * SX / 10) * w5
                else:
                    y += self.w1 + s20[t] * w4
                    if ff & bit:
                        if i != ob and (nb[i] & ff).bit_count() > 1:
                            c = ff & ~flood(bits[ob], foe & ~bit) & ~bit
                            if c:
                                y += round(total(c) * SX / 5) * w20
                    else:
                        y += self.w12
                d = t - ma
            y += (2 * SX if d > 40 else -2 * SX if d < -40 else round(d * SX / 20)) * w21
            m = (y >> 31) & lsb
            H.append(((y & ((m << 31) - m)) >> SHIFT) & keep)
        return net.value_of(H, adj, mine)


class Searcher:
    """每回合先评网络首选和几种参数的启发式，再不断试新方案（网络采样、变异最好的启发式），直到用完这一回合的时间。

    每个方案要面对几种对手应手，取平均价值；第一种应手下就明显落后的方案直接淘汰，省下时间试别的。
    """

    HEUR = 4            # 固定参数的启发式候选个数
    DEPTH = 2           # 推演回合数
    FINISH = 4          # 最后这么多回合直接推演到终局
    PRIOR = 0.05        # 对网络首选的偏好
    MARGIN = 0.04       # 提前淘汰的门槛
    SAMPLE = 0.5        # 新方案里从网络分布采样的比例，其余由启发式变异

    def __init__(self, brain, vnets, clock):
        self.b, self.now = brain, clock
        self.sim = Sim(brain)
        self.v = [Value(group[0], brain, brain.me) for group in vnets]   # 各档精度
        self.rng = random.Random(brain.n)
        self.pair = 0.0006          # 一次推演的估计耗时（秒），随实测更新
        self.keep = None            # 上一回合最好的启发式方案 (参数, 偏置)
        self.count = 0              # 累计推演次数，供调试
        self.dup = 0                # 连续生成重复方案的次数
        self.last = None            # 上一回合的局面与己方指令，用来检验应手模型
        self.err = [0.0] * (len(FOES) + 1)

    def rollout(self, own, tr, pts, turn, a, b, foe_par):
        """双方第一步走 a、b，之后都用 policy，返回己方视角的价值。最后几回合直接推到终局，用真实分差。"""
        sim, me, depth = self.sim, self.b.me, self.DEPTH
        if TURNS - turn <= self.FINISH:
            depth = TURNS - turn
        pts = pts[:]
        self.count += 1
        for k in range(depth):
            own, tr, m0, m1, w = sim.step(own, tr, b if me else a, a if me else b, pts)
            turn += 1
            if w == 0 or w == 1:
                return 1.0 if w == me else -1.0
            if w == 2 or turn >= TURNS:              # 按积分定胜负：赢多赢少略有区别，留出预测不准的余地
                d = pts[me] - pts[1 - me]
                return 0.7 + 0.3 * min(1.0, d / 12) if d > 0 else -0.7 - 0.3 * min(1.0, -d / 12) if d < 0 else 0.0
            if k + 1 < depth:
                mine, foe = (m1, m0) if me else (m0, m1)
                a = sim.policy(own, tr, mine, foe, me, turn, PARS[0])
                b = sim.stream(own, tr, 1 - me) if foe_par is STREAM else sim.policy(own, tr, foe, mine, 1 - me, turn, foe_par)
        return self.v[level(max(tr))](own, tr, m0, m1, pts, turn)

    def cheap(self, turn, own, tr, guard):
        """时间快用完时的走法：不推演，直接用最近一次最好的启发式参数，约 0.1 毫秒。"""
        me = self.b.me
        m0, m1 = self.sim.masks(own)
        par, bias = self.keep or (PARS[0], None)
        orders = self.sim.policy(own, tr, *((m1, m0) if me else (m0, m1)), me, turn, par, bias)
        return guard(self.b, own, tr, [list(o) for o in orders], me)

    def replies(self, turn, own, tr, mine, foe):
        """对手应手。平时是 FOES 三种；若上几回合的真实结果表明对手在一味冲家，就让冲家流顶替最不准的那种。"""
        sim, me = self.sim, self.b.me
        op, err = 1 - me, self.err
        out = [(sim.policy(own, tr, foe, mine, op, turn, par), par) for par in FOES]
        if self.last and self.last[2] == turn - 1:
            own0, tr0, turn0, mine0, foe0, ours = self.last
            total = 5 + sum(t for o, t in zip(own, tr) if o == op)
            guess = [sim.policy(own0, tr0, foe0, mine0, op, turn0, par) for par in FOES] + [sim.stream(own0, tr0, op)]
            for z, theirs in enumerate(guess):
                o1, t1, *_ = sim.step(own0, tr0, *((theirs, ours) if me else (ours, theirs)), [0, 0])
                e = sum(abs((t if o == op else 0) - (x if q == op else 0)) for o, t, q, x in zip(own, tr, o1, t1))
                err[z] += 0.3 * (min(1.0, e / total) - err[z])
            if turn >= 3 and err[-1] < 0.6 * min(err[:-1]):
                del out[max(range(len(FOES)), key=lambda z: err[z])]
                out.insert(0, (sim.stream(own, tr, op), STREAM))
        return out

    def choose(self, turn, own, tr, pts, net, guard, deadline, limit=None):
        """net 是网络在当前局面的出招分布（Plans）。返回 deadline 之前找到的最好方案；limit 可另外限制推演次数。"""
        b, sim, now, rng = self.b, self.sim, self.now, self.rng
        me, n = b.me, b.n
        m0, m1 = sim.masks(own)
        mine, foe = (m1, m0) if me else (m0, m1)
        replies = self.replies(turn, own, tr, mine, foe)
        last = len(replies) - 1
        best, bar = None, None                       # 最好的方案，以及它面对前几种应手时的平均价值
        seen = set()
        stop = self.count + (limit or 10 ** 9)

        def judge(orders, prior):
            """方案的平均价值；中途淘汰返回很小的数，时间用完返回 None。"""
            nonlocal best, bar
            orders = guard(b, own, tr, [list(o) for o in orders], me)
            key = tuple(sorted(map(tuple, orders)))
            if key in seen:
                self.dup += 1
                return -8.0
            self.dup = 0
            seen.add(key)
            total, line = 0.0, []
            for k, (reply, par) in enumerate(replies):
                t = now()
                if t + self.pair > deadline or self.count >= stop:
                    if best is None:
                        best = orders
                    return None
                total += self.rollout(own, tr, pts, turn, orders, reply, par)
                self.pair += 0.05 * (now() - t - self.pair)
                x = total / (k + 1) + prior
                line.append(x)
                if bar and k < last and x < bar[k] - self.MARGIN:
                    return -4.0
            if bar is None or x > bar[last]:
                best, bar = orders, line
            return x

        if judge(net.orders(), self.PRIOR) is None:
            self.last = (own, tr, turn, mine, foe, best)
            return best
        top, base = -9.0, (PARS[0], None)            # 最好的启发式方案，作为变异起点
        plans = [self.keep] if self.keep else []
        plans += [(par, None) for par in PARS[:self.HEUR]]
        while True:
            if plans:
                par, bias = plans.pop(0)
            else:
                if self.dup > 12:                    # 连着试出来的都是旧方案，省下时间给后面的回合
                    break
                if rng.random() < self.SAMPLE:       # 一半的新方案从网络分布里采样
                    if judge(net.orders(rng), 0.0) is None:
                        break
                    continue
                par, bias = base
                bias = bias[:] if bias else [1.0] * n
                for _ in range(rng.randint(1, 3)):
                    bias[rng.randrange(n)] = rng.choice(WEIGHTS)
                if rng.random() > 0.6:
                    par = rng.choice(PARS)
            x = judge(sim.policy(own, tr, mine, foe, me, turn, par, bias), 0.0)
            if x is None:
                break
            if x > top:
                top, base = x, (par, bias)
        self.keep = base
        self.last = (own, tr, turn, mine, foe, best)
        return best
