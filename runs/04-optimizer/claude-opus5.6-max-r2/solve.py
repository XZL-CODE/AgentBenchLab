"""星际调度求解器（自包含，仅标准库，单进程单线程，无随机数）。

用法：python solve.py < case.json > routes.json

流程
  1. 贪心加逐船 DP 重排，得到保底解。
  2. 拉格朗日对偶给每个订单定价 pi：逐船解“时刻×站点”动态规划，按供需即时调价。
  3. 在 pi 下为每艘船建精确的后续价值表 V(时刻,站点)，得到全舰队的拉格朗日上界。
  4. 按时间推进的集束搜索：每次让最早空闲的船选下一单或收工，用“已得收益 + 剩余上界”评估，
     并对多船计划争抢、以及有价却无人计划的订单加轻惩罚排序。有余时就换一套近优价格再搜。
  5. 再做一次逐船精确重排收尾；输出前用独立的核算函数校验，不合法则退回保底解。
所有价值以 1/SC 为单位取整，搜索内部是精确整数运算。
"""
import gc
import json
import sys
import time
from operator import itemgetter

START = time.perf_counter() - time.process_time()  # 近似扣除解释器启动与编译时间
BUDGET = 2.2         # 目标总墙钟（秒）；硬上限 3 秒，其余留给调度抖动与退出
SC = 16              # 价格精度 1/16
FAR = 1 << 40        # 已收工船只的“位置”
ROUNDS = 8, 8        # 对偶轮数：粗粒度、单位时间；每轮给每艘船解一次 DP
EXACT = 4            # 其中最后几轮精确处理“路线重复访问同一订单”
GRAIN = 3            # 粗粒度的时间单位
STEP = 0.12, 0.0024  # 调价步长占平均奖励的比例：起、止
DRIFT = 0.3          # 续调时，只有一艘船载得动的订单即使供需平衡也缓慢抬价的力度
LIMIT = 3000         # 单次 DP 的冲突展开上限
EXPAND = 40_000      # 每船每套价格在集束中的冲突展开上限
MAX_CELLS = 400_000  # 时刻×站点×船 的上限（约定规模约 3.6 万），超过则只给贪心解
REFINE = 1.5         # 每层精化候选数 / 宽度
PROBE = 60           # 探路集束宽度
WIDTH = 600          # 主集束平均宽度；机器太慢时按剩余时间缩小
PEN_IDLE, PEN_CLASH, HORIZON = 5, 5, 60  # 排序惩罚：闲置单、争抢单、视野
FIRST = itemgetter(0)


# ---------------------------------------------------------------- 问题与核算
class Case:
    def __init__(self, raw):
        st = raw["stations"]
        self.ships = [(q["start"], q["capacity"], q["cost"]) for q in raw["ships"]]
        self.D = D = [[abs(a[0] - b[0]) + abs(a[1] - b[1]) for b in st] for a in st]
        self.orders = [(o["origin"], o["dest"], o["mass"], o["ready"], o["due"],
                        D[o["origin"]][o["dest"]], o["reward"]) for o in raw["orders"]]
        self.N, self.M, self.S = len(self.orders), len(self.ships), len(st)
        self.horizon = max([o[4] for o in self.orders], default=0)
        self.reach = max([max(r) for r in D], default=0)

    def route_value(self, i, route):
        """独立核算一条路线；不合法返回 None。"""
        pos, cap, cost = self.ships[i]
        t = gain = 0
        for k in route:
            o, d, m, e, due, tr, rw = self.orders[k]
            a = self.D[pos][o]
            t = max(t + a, e) + tr
            if m > cap or t > due:
                return None
            gain += rw - cost * (a + tr)
            pos = d
        return gain

    def value(self, routes):
        """整份方案的净收益；不合法返回 None。"""
        ks = [k for r in routes for k in r]
        if len(routes) != self.M or len(set(ks)) != len(ks):
            return None
        vs = [self.route_value(i, r) for i, r in enumerate(routes)]
        return None if None in vs else sum(vs)

    def greedy(self):
        """按截止时间逐单派给当下净收益最高的船（与题目示范一致），作为保底解。"""
        routes = [[] for _ in self.ships]
        state = [(s, 0) for s, _, _ in self.ships]
        for k in sorted(range(self.N), key=lambda q: self.orders[q][4]):
            o, d, m, e, due, tr, rw = self.orders[k]
            best = None
            for i, (pos, t) in enumerate(state):
                a = self.D[pos][o]
                f = max(t + a, e) + tr
                g = rw - self.ships[i][2] * (a + tr)
                if m <= self.ships[i][1] and f <= due and g > 0 and (best is None or g >= best[0]):
                    best = (g, i, f)
            if best:
                routes[best[1]].append(k)
                state[best[1]] = (d, best[2])
        return routes


# ---------------------------------------------------------------- 单船定价 DP
class Ship:
    """时刻×站点的反向 DP。表项 = 价值<<LB | 标签号，取 max 即同时保留价值和路径。"""

    def __init__(self, case, i, grain=1):
        """grain>1 时以 grain 为时间单位四舍五入，只用于早期定价（路径仅近似可行）。"""
        S, D, orders = case.S, case.D, case.orders
        start, cap, c = case.ships[i]
        self.grain = grain
        h = grain // 2
        E = [[(d + h) // grain for d in r] for r in D]    # 以 grain 计的飞行时间
        ok = [k for k, o in enumerate(orders)
              if o[2] <= cap and max(o[3], 0) + o[5] <= o[4] and o[6] > 0]
        self.S, self.ok = S, ok
        by = [[] for _ in range(S)]
        self.gain0 = [0] * len(orders)
        far = max(map(max, E)) + 1
        T = max([orders[k][4] for k in ok], default=0) // grain + far + 2
        self.off = off = far * S                          # 负时刻落入填充区，省去边界判断
        self.x0 = off + start
        self.size = off + (T + 2) * S
        self.shift = i * ((case.horizon + 2 * case.reach + 8) * S).bit_length()   # 集束中位置编码的位移
        act = [[] for _ in range(T)]
        for k in ok:
            o, d, m, e, due, tr, rw = orders[k]
            self.gain0[k] = (rw - c * tr) * SC
            early, late, tr = (max(e, 0) + h) // grain, (due - tr + h) // grain, E[o][d] or 1
            by[o].append((k, 1 << k, late, early, tr, d))
            for t in range(early, late + 1):
                act[t].append((k, o, off + (t + tr) * S + d))
        while act and not act[-1]:
            act.pop()
        labels = sum([len({a[1] for a in r}) for r in act]) + 2
        self.LB = LB = labels.bit_length()                # 每个时刻每个起点至多一个标签
        self.mask = (1 << LB) - 1
        self.rows = [(off + t * S, act[t]) for t in range(len(act) - 1, -1, -1)]
        self.far = far + T
        self.push = [[(E[s][o] * S - s, c * D[s][o] * SC << LB) for s in range(S)] for o in range(S)]
        # 从站点 s 出发的候选，按起点站分组： (空驶, 空驶成本, [(k, 位, 最晚装货, 最早装货, trip, dest)...], 起点)
        self.near = [[(E[s][o], c * D[s][o] * SC, by[o], o) for o in range(S) if by[o]] for s in range(S)]
        # R[x]：从状态 x 仍来得及装货的订单掩码（与价格无关）
        self.R = R = [0] * self.size
        last = {}
        for s in range(S):
            for dd, _, grp, o in self.near[s]:
                for k, bit, late, *_ in grp:
                    if late >= dd:
                        x = off + (late - dd) * S + s
                        last[x] = last.get(x, 0) | bit
        for x in range(off + (T + 1) * S - 1, off - 1, -1):
            R[x] = R[x + S] | last.get(x, 0)

    def dp(self, pi, exact=True):
        """给定整数价格求表，返回从起点出发的最大约减收益（exact 时必为有效上界）。
        续路若重复本单：exact 时用 detour 求避开它的精确最优，否则只看一层替代（更快、偏低）。"""
        S, LB, mask, push, near, off = self.S, self.LB, self.mask, self.push, self.near, self.off
        self.g = g = [a - b for a, b in zip(self.gain0, pi)]
        G = [a << LB for a in g]
        self.V = V = [0] * self.size
        W = [mask] * S              # 低位全 1：只有价值严格更大才算改进
        Q = [0] * S
        row = [0] * S
        self.LK, self.LN, self.LM = LK, LN, LM = [-1], [0], [0]   # 标签：订单、后继、路径掩码
        self.WV = WV = [None] * (len(self.rows) + self.far)       # 各时刻各起点的最优装货价值
        WQ = WV[:]                                                # 及其标签
        self.ops, self.low, self.slots, self.memo, self.room = {}, {}, {}, {}, EXPAND

        self.DK, self.DN = DK, DN = [], []      # detour 产生的标签单独编号（>mask），不占编码位
        memo, R = {}, self.R
        room = LIMIT if exact else 0            # 展开次数上限，防止病态实例拖垮时间

        def detour(x, F):
            """从状态 x 出发避开 F 的最优 (价值, 标签, 掩码)。"""
            nonlocal room
            key = (x, F & R[x])
            res = memo.get(key)
            if res:
                return res
            v = (x - off) % S
            t = (x - off) // S
            top_v = q_v = m_v = 0
            hard = []
            for dd, cst, grp, p in near[v]:
                r = WV[t + dd]
                if r:
                    a = (r[p] >> LB) - cst
                    if a > top_v:
                        q = WQ[t + dd][p]
                        if LM[q] & F:
                            hard.append((a, dd, cst, grp, q))
                        else:
                            top_v, q_v, m_v = a, q, LM[q]
            if hard:
                hard.sort(key=FIRST, reverse=True)
                if room > 0:
                    room -= 1
                elif exact:                 # 额度用尽：允许重复访问，得到仍然有效的上界
                    a, _, _, _, q = hard[0]
                    if a > top_v:
                        top_v, q_v, m_v = a, q, LM[q]
                    hard = []
                else:                       # 近似模式：只看一层替代，保证路径可行
                    hard = []
                for a, dd, cst, grp, _ in hard:
                    if a <= top_v:
                        break
                    tt = t + dd
                    for k, bit, late, early, tr, d in grp:
                        if tt <= late and not F & bit:
                            y = off + ((tt if tt > early else early) + tr) * S + d
                            c = V[y]
                            a = g[k] - cst + (c >> LB)
                            if a > top_v:
                                c &= mask
                                q = mask - c if c else 0
                                m = LM[q]
                                if m & (F | bit):
                                    a, q, m = detour(y, F | bit)
                                    a += g[k] - cst
                                    if a <= top_v:
                                        continue
                                top_v, q_v, m_v = a, mask + 1 + len(DK), m | bit
                                DK.append(k)
                                DN.append(q)
            memo[key] = res = (top_v, q_v, m_v)
            return res

        t = len(self.rows)
        for b, acts in self.rows:
            t -= 1
            n = b + S
            V[b:n] = row = list(map(max, V[b:n], row))
            new = None
            for k, o, x in acts:
                a = G[k] + V[x]
                if a > W[o]:
                    q = a & mask
                    if q:
                        q = mask - q
                        m = LM[q]
                        if m >> k & 1:
                            a, q, m = detour(x, 1 << k)
                            a = G[k] + (a << LB)
                            if a <= W[o]:
                                continue
                    else:
                        m = 0
                    W[o] = a | mask
                    if new:
                        new[o] = (k, q, m)
                    else:
                        new = {o: (k, q, m)}
            if new:
                for o, (k, q, m) in new.items():
                    # 标签号取降序：价值相同时保留先生成者，避免无谓更新
                    Q[o] = r = len(LK)
                    LK.append(k)
                    LN.append(q)
                    LM.append(m | 1 << k)
                    a = W[o] - r
                    for d, cst in push[o]:
                        c = a - cst
                        if c > V[b - d]:
                            V[b - d] = c
                row = V[b:n]        # 本行可能被原地装货更新
            WV[t] = W[:]
            WQ[t] = Q[:]
        return V[self.x0] >> LB

    def path(self, q=-1):
        """沿标签取路径；默认取整船最优路径。"""
        if q < 0:
            q = self.V[self.x0] & self.mask
            q = self.mask - q if q else 0
        r, hi = [], self.mask + 1
        while q:
            if q < hi:
                r.append(self.LK[q])
                q = self.LN[q]
            else:
                r.append(self.DK[q - hi])
                q = self.DN[q - hi]
        return r

    # ---- 以下为精确模式下的查询，供集束搜索使用
    def slot(self, x):
        """状态槽 (位置, 后续价值, 计划掩码, 可达掩码)。"""
        s = self.slots.get(x)
        if s is None:
            a = self.V[x]
            q = a & self.mask
            s = self.slots[x] = (x, a >> self.LB, self.LM[self.mask - q] if q else 0, self.R[x])
        return s

    def options(self, x, least=None):
        """状态 x 的下一步选择，按价值降序；末尾是收工。
        元素 = (价值, 订单位, 新槽, 订单号, 位置编码增量, 新可达掩码|订单位)。
        比最优差 cut 以上的选项不列出，并在 low[x] 记下它们价值的上限；给定 least 时列到该价值为止。"""
        o = self.ops.get(x)
        if o is None or least is not None:
            S, off, V, LB, g, slots, shift = self.S, self.off, self.V, self.LB, self.g, self.slots, self.shift
            t, s = divmod(x - off, S)
            WV, floor = self.WV, (V[x] >> LB) - self.cut if least is None else least
            self.low.pop(x, None)
            o = []
            for dd, cst, grp, org in self.near[s]:
                w = WV[t + dd]
                if w is None:
                    continue
                if (w[org] >> LB) - cst < floor:
                    self.low[x] = floor
                    continue
                tt = t + dd
                for k, bit, late, early, tr, d in grp:
                    if tt <= late:
                        y = off + ((tt if tt > early else early) + tr) * S + d
                        v = g[k] - cst + (V[y] >> LB)
                        if v >= floor:
                            z = slots.get(y) or self.slot(y)
                            o.append((v, bit, z, k, y - x << shift, z[3] | bit))
                        else:
                            self.low[x] = floor
            if floor <= 0:
                o.append((0, 0, (FAR, 0, 0, 0), -1, -x << shift, 0))
            else:
                self.low[x] = floor
            o.sort(key=FIRST, reverse=True)
            self.ops[x] = o
        return o

    def best(self, x, F):
        """从 x 出发、避开订单集 F 的最优后续（槽）。通常精确；额度用尽或触及余量时为有效上界。"""
        r = self.R[x]
        key = (x, F & r)
        s = self.memo.get(key)
        if s is None:
            self.room -= 1
            if self.room & 255 == 0 and time.perf_counter() > self.stop:
                self.room = 0
            if self.room <= 0:              # 额度或时间用尽：退回不避开 F 的价值，仍是有效上界
                s = self.slot(x)
                return x, s[1], s[2] & ~F, r
            v = m = 0
            for val, bit, sl, *_ in self.ops.get(x) or self.options(x):
                if val <= v:
                    break
                if F & bit:
                    continue
                H = F | bit
                if sl[2] & H:
                    z = self.best(sl[0], H)
                    a = val - sl[1] + z[1]
                    if a > v:
                        v, m = a, z[2] | bit
                else:
                    v, m = val, sl[2] | bit
                    break
            low = self.low.get(x)
            if low is not None and v < low:     # 未列出的选项可能更好：取其上限，保持上界有效
                v = low
            s = self.memo[key] = (x, v, m, r)
        return s


# ---------------------------------------------------------------- 对偶价格
class Prices:
    """拉格朗日对偶：给每单定价 pi，使各船独立选最优路线时每单恰好被要一次。
    采用逐船更新的次梯度：每解完一艘船就按“当前被几条路线选中”调价，步长几何衰减。
    价格为整数（单位 1/SC）；上界对任何非负价格都成立，因此不必等到收敛。"""

    def __init__(self, case):
        self.pi = [0] * case.N
        self.count = [0] * case.N
        self.plan = [[] for _ in case.ships]
        self.scale = SC * sum([o[6] for o in case.orders]) / case.N    # 步长随奖励量级缩放
        self.solo = [sum([cap >= o[2] for _, cap, _ in case.ships]) == 1 for o in case.orders]

    def improve(self, ships, rounds, first, last, deadline, exact=99, drift=0.0):
        """每轮给每艘船解一次 DP；first/last 为起止步长（占平均奖励的比例）；只有最后 exact 轮精确处理重复访问。"""
        count, plan = self.count, self.plan
        steps = rounds * len(ships)
        for u in range(steps):
            if time.perf_counter() > deadline:
                return
            i = u % len(ships)
            ships[i].dp(self.pi, ships[i].grain == 1 and u >= steps - exact * len(ships))
            for k in plan[i]:
                count[k] -= 1
            plan[i] = ships[i].path()
            for k in plan[i]:
                count[k] += 1
            if all(plan) or u >= len(ships) - 1:
                d = int(self.scale * first * (last / first) ** (u / max(1, steps - 1)) + 0.5) or 1
                e = int(d * drift)
                self.pi = [p + d if n > 1 else (p + e if one else p) if n else p - d if p > d else 0
                           for p, n, one in zip(self.pi, count, self.solo)]


# ---------------------------------------------------------------- 集束搜索
class Beam:
    """每层让最早空闲的船决定一步。状态 = (排序分, 上界, 船槽元组, 未接订单掩码, 位置编码, 历史)。
    上界 = 已得收益 + 仍可能成交订单的价格和 + 各船精确后续价值（避开已接订单），
    对任何后续方案都成立，因此低于现有最好解的状态可以安全剪掉。"""

    refine = REFINE
    idle, clash, horizon = PEN_IDLE * SC, PEN_CLASH * SC, HORIZON

    def __init__(self, case, ships, pi):
        self.case, self.ships, self.pi = case, ships, pi
        self.priced = sum([1 << k for k, p in enumerate(pi) if p > 0])
        self.costly = sum([1 << k for k, p in enumerate(pi) if p >= 2 * SC])
        self.sums = {0: 0}
        ends = max([o[4] for o in case.orders], default=0) + 2
        by = sorted(range(case.N), key=lambda k: case.orders[k][3])
        self.soon, m, j = [], 0, 0          # soon[t]：到 t + horizon 为止开始装货的订单
        for t in range(ends):
            while j < len(by) and case.orders[by[j]][3] <= t + self.horizon:
                m |= 1 << by[j]
                j += 1
            self.soon.append(m)

    def total(self, bits):
        """掩码内订单的价格和（带缓存）。"""
        v = self.sums.get(bits)
        if v is None:
            v, b = 0, bits
            while b:
                low = b & -b
                v += self.pi[low.bit_length() - 1]
                b ^= low
            self.sums[bits] = v
        return v

    def root(self):
        """起始状态的船槽与上界。"""
        sl = tuple([sh.slot(sh.x0) for sh in self.ships])
        reach = 0
        for s in sl:
            reach |= s[3]
        return sl, sum([s[1] for s in sl]) + self.total(self.priced & reach)

    def run(self, width, floor):
        """只找严格优于 floor（单位 1/SC）的解。返回 (价值, 历史, 是否穷尽)；没有更优则历史为 None。
        width 为整数，或函数 level -> 宽度（返回 0 表示放弃）。"""
        ships, sums, total, priced, costly, soon = self.ships, self.sums, self.total, self.priced, self.costly, self.soon
        refine, idle, clash = self.refine, self.idle, self.clash
        off, S, M = ships[0].off, self.case.S, len(ships)
        sl, ub = self.root()
        beam = [(ub, ub, sl, (1 << self.case.N) - 1, 0, None)]
        best, hist, whole = floor, None, True
        need = floor + SC                   # 收益为整数：至少多 1
        level, span = 0, 64 * SC
        while beam:
            W = width(level) if callable(width) else width
            if W <= 0:
                return best, hist, False
            level += 1
            # 1) 估计分 = 父状态分 + 选项带来的上界变化。先只收集分数，定出进入精化的门槛；
            #    收集范围用上一层的分差估计，若切过头（数量不足）就放宽重来
            top = int(refine * W) + 8
            while True:
                keys, parents, clipped = [], [], False
                cut = beam[0][0] - span
                for state in beam:
                    g, f, sl, free, _, h = state
                    s = min(sl)
                    x = s[0]
                    if x == FAR:            # 全部收工：f 就是真实收益
                        if f > best:
                            best, hist, need = f, h, f + SC
                        continue
                    i = sl.index(s)
                    base = g - s[1]
                    lim = need - f + s[1]
                    if cut - base > lim:
                        lim = cut - base
                        clipped = True
                    sh = ships[i]
                    ops = sh.ops.get(x) or sh.options(x)
                    if sh.low.get(x, lim - 1) >= lim:   # 未列出的选项也可能更好：补列
                        ops = sh.options(x, lim)
                    parents.append((state, i, s, base, ops))
                    for o in ops:
                        v = o[0]
                        if v < lim:
                            break
                        if free & o[1] or o[3] < 0:
                            keys.append(base + v)
                if not clipped or len(keys) >= top:
                    break
                span *= 2
            if not keys:
                break
            keys.sort(reverse=True)
            if len(keys) > top or clipped:
                whole = False
            gate = keys[min(top, len(keys)) - 1]
            span = max(beam[0][0] - gate, 0) + 2 * SC
            # 2) 逐个精化：处理订单冲突、扣除再也接不到的订单、加排序惩罚
            seen, nxt = {}, []
            for (g, f, sl, free, code, h), i, cur, base, ops in parents:
                lim = gate - base
                pen = f - g
                if need - base - pen > lim:
                    lim = need - base - pen
                if not ops or ops[0][0] < lim:
                    continue
                info = None
                sh = ships[i]
                for val, bit, s2, k, move, keep in ops:
                    if val < lim:
                        break
                    if not free & bit and bit:
                        continue
                    if info is None:        # 首次用到该父状态时汇总其余船的信息
                        head, tail = sl[:i], sl[i + 1:]
                        oth = plan0 = dup0 = 0
                        for _, _, m, r in head + tail:
                            oth |= r
                            dup0 |= plan0 & m
                            plan0 |= m
                        near = soon[(cur[0] - off) // S]
                        risk = cur[3] & priced & free
                        risk ^= risk & oth
                        want = near & costly
                        dup0 &= near
                        info = plan0 & near
                    f = base + pen + val
                    left = free ^ bit
                    m = s2[2]
                    if m & left != m:       # 续路用到已接订单：换成避开它们的精确值
                        z = sh.best(s2[0], ~left)
                        f += z[1] - s2[1]
                        s2 = z
                        m = z[2]
                    if plan0 & bit:         # 别的船也计划接这单：它们改道
                        ns = list(sl)
                        ns[i] = s2
                        plan = dup = 0
                        for j in range(M):
                            if j != i:
                                s = ns[j]
                                if s[2] & bit:
                                    z = ships[j].best(s[0], ~left)
                                    f += z[1] - s[1]
                                    ns[j] = s = z
                                dup |= plan & s[2]
                                plan |= s[2]
                        ns = tuple(ns)
                        dup &= near
                        plan &= near
                    else:
                        ns = head + (s2,) + tail
                        plan, dup = info, dup0
                    if risk:                # 再也没有船赶得上的订单，扣掉其价格
                        r = risk ^ risk & keep
                        if r:
                            f -= sums.get(r) or total(r)
                    if f < need:
                        continue
                    reach = (oth | s2[3]) & left
                    r = want & reach        # 闲置：近期可接、有价、却没有船计划的订单
                    r ^= r & (plan | m)
                    g = f - idle * r.bit_count() - clash * (dup | plan & m).bit_count()
                    sig = (code + move, reach)
                    e = seen.get(sig)
                    if e is None:
                        seen[sig] = len(nxt)
                        nxt.append((g, f, ns, left, sig[0], (i, k, h) if bit else h))
                    else:                   # 位置与可接订单都相同，未来等价：留已得收益更高者
                        p = nxt[e]
                        if f - sum([s[1] for s in ns]) > p[1] - sum([s[1] for s in p[2]]):
                            nxt[e] = (g, f, ns, left, sig[0], (i, k, h) if bit else h)
            nxt.sort(key=FIRST, reverse=True)
            if len(nxt) > W:
                del nxt[W:]
                whole = False
            beam = nxt
        return best, hist, whole

    def routes(self, hist):
        """由历史链还原各船路线。"""
        r = [[] for _ in self.ships]
        while hist:
            i, k, hist = hist
            r[i].append(k)
        return [q[::-1] for q in r]


# ---------------------------------------------------------------- 总控
def polish(case, ships, routes, limit, exact):
    """其他船不变时，逐船用 DP 在剩余订单中重排，直到没有改进或到时。
    exact=False 用近似 DP（快，路径必可行）；精确 DP 额度用尽时路径可能重复访问，此时也改用近似。"""
    routes = list(routes)
    top = SC * (1 + max([o[6] for o in case.orders]))
    i = still = 0
    while still < case.M and time.perf_counter() < limit:
        pi = [0] * case.N
        for j, r in enumerate(routes):
            if j != i:
                for k in r:
                    pi[k] = top
        ships[i].dp(pi, exact)
        r = ships[i].path()
        if len(set(r)) < len(r):
            ships[i].dp(pi, False)
            r = ships[i].path()
        still += 1
        if (case.route_value(i, r) or 0) > case.route_value(i, routes[i]):
            routes[i] = r
            still = 0
        i = (i + 1) % case.M
    return routes


class Pace:
    """集束每层的宽度。w 为平均宽度：前 55% 的层加宽，之后线性收窄——最优解的前缀
    几乎只会在前半程被挤掉。给定 limit 时还看时钟：预计赶不上就逐层收窄，超时则放弃。"""

    def __init__(self, w, levels, limit=None):
        self.limit = limit
        self.shape = [max(8, int(w * min(1.17, max(0.41, 1.17 - 1.69 * (q / levels - 0.55)))))
                      for q in range(levels + 6)]
        self.rest = [0]
        for v in reversed(self.shape):
            self.rest.append(self.rest[-1] + v)
        self.rest.reverse()                 # rest[q]：第 q 层起的总宽度
        self.t0 = time.perf_counter()
        self.spent = 0

    def __call__(self, level):
        w = self.shape[min(level, len(self.shape) - 1)]
        if self.limit is not None and level:
            now = time.perf_counter()
            room = self.limit - now
            if room <= 0:
                return 0
            need = (now - self.t0) / self.spent * max(w, self.rest[min(level, len(self.rest) - 1)])
            if need > room:
                w = max(8, int(w * room / need))
        self.spent += w
        return w


def search(case, limit, plan=None):
    """返回 (路线, 日志)。limit 为截止时刻（perf_counter）。
    plan=None：按时间自适应。探路集束测速后，反复“换一套近优价格 + 宽 WIDTH 的集束”，
               直到时间用完或证明最优。
    plan=[宽度, ...]：忽略时钟、按固定工作量依次搜索，结果与机器快慢无关，用于复现。"""
    routes = case.greedy()
    best = case.value(routes)
    log = [("greedy", best)]
    begin = time.perf_counter()
    fixed = plan is not None
    if fixed:
        limit = float("inf")
    if case.horizon * case.S * case.M > MAX_CELLS:      # 远超约定规模，建表就会超时
        return routes, log
    ships = [Ship(case, i) for i in range(case.M)]
    if not any([sh.ok for sh in ships]):
        return routes, log
    end = limit                             # 留 4% 时间给收尾
    limit -= 0.0 if fixed else 0.04 * (limit - begin)
    for sh in ships:
        sh.stop = limit
    routes = polish(case, ships, routes, begin + 0.35 * (limit - begin), False)
    best = case.value(routes)
    log.append(("start", best))

    # 定价：先粗后精
    first, last = STEP
    middle = first * (last / first) ** (ROUNDS[0] / sum(ROUNDS))
    prices = Prices(case)
    half = limit - 0.5 * (limit - time.perf_counter())
    prices.improve([Ship(case, i, GRAIN) for i in range(case.M)], ROUNDS[0], first, middle, half)
    prices.improve(ships, ROUNDS[1], middle, last, half, EXACT)

    levels = case.N // 2 + case.M
    unit = None                             # 单价：一次集束耗时约为 unit * (宽度 + 40)
    todo = list(plan) if fixed else [PROBE]
    while todo and time.perf_counter() < limit:
        # 当前价格下的精确后续价值表与上界
        t0 = time.perf_counter()
        pi = prices.pi
        bound = sum(pi) + sum([sh.dp(pi) for sh in ships])
        for sh in ships:                    # 每个状态只列出可能进入更优解的选项
            sh.cut = min(bound - best * SC, bound // 20)
        beam = Beam(case, ships, pi)
        t1 = time.perf_counter()
        setup = t1 - t0
        while todo:
            w = todo.pop(0)
            t1 = time.perf_counter()
            value, hist, whole = beam.run(Pace(w, levels, None if fixed else limit), best * SC)
            if hist is not None:
                routes, best = beam.routes(hist), value // SC
                levels = sum(map(len, routes)) + case.M
            log.append((f"beam{w}", best))
            if whole or bound < (best + 1) * SC:        # 穷尽了所有可能更优的状态，或触及上界
                log.append(("optimal", best))
                return routes, log
            now = time.perf_counter()
            spent = (now - t1) / (w + 40)
            if fixed:
                break
            if unit is None:                # 同一套价格接着做主集束；缓存已热，按七五折估时
                unit = 0.75 * spent
                todo.append(max(PROBE, min(WIDTH, int((limit - now) / unit) - 40)))
            else:
                unit = 0.5 * (unit + spent)
        if not fixed:                       # 扣除换价格与重建表的时间，剩余够用就再搜一次
            w = min(WIDTH, int((limit - now - 4.2 * setup) / unit) - 40)
            todo = [w] if w >= 2 * PROBE else []
        if todo:                            # 换一套同样近优的价格，让下一次搜索犯不同的错
            prices.improve(ships, 3, 8 * last, last, limit, 3, DRIFT)
    routes = polish(case, ships, routes, end, True)
    log.append(("polish", case.value(routes)))
    return routes, log


def main():
    gc.disable()
    raw = json.loads(sys.stdin.read().lstrip("\ufeff"))
    routes = [[] for _ in raw["ships"]]
    try:
        case = Case(raw)
        routes = case.greedy()
        found, _ = search(case, START + BUDGET)
        value = case.value(found)
        if value is not None and value >= case.value(routes):
            routes = found
    except Exception as e:                  # 任何意外都退回已有的合法解，原因写到 stderr
        sys.stderr.write(f"solve.py: {type(e).__name__}: {e}\n")
    sys.stdout.write(json.dumps(routes))
    sys.stdout.flush()


if __name__ == "__main__":
    main()
