#!/usr/bin/env python3
"""星际调度求解器：单文件、标准库、单线程，标准输入读实例，标准输出写路线。

思路（细节与实验见 REPORT.md）
  把每艘船的整条航线看成一“列”，调度就是给每艘船选一条列、且每单至多用一次。
  1. 定价   给每个订单一个价格 λ，用标签动态规划求每艘船在价格下的好航线，加入列池。
  2. 主问题 在列池上解“熵平滑”的线性松弛，得到新的 λ 和 船-订单 归属概率 y。
  3. 潜水   反复把 y 最大的订单判给对应的船，再定价、再解，直到没有悬而未决的订单。
  4. 精修   只在松弛认可的 船-订单 对上做短退火。
  5. 多轮   固定“现任解与松弛一致”的部分，重新潜水其余部分；并对见过的航线做精确重组。
轮数由确定性的工作量预算决定，随机种子固定，所以同一输入的输出可复现；墙钟只作慢机器上的保险。
"""
import sys
from time import perf_counter, process_time

BORN = perf_counter() - min(process_time(), 0.5)  # 解释器启动耗时也计入预算

import gc
import json
from bisect import bisect_right
from math import exp, log, sqrt
from operator import itemgetter
from random import Random

INF = 1 << 40
VALUE = itemgetter(1)
TIME_VALUE = itemgetter(0, 1)


class Options:
    """全部可调参数。正式运行使用默认值，消融实验通过修改实例属性完成。"""
    limit = 2.45         # 自进程启动起的墙钟上限（秒），到点立即交出当前最好解
    hurry = 0.6          # 首轮潜水到了时限的这个比例仍未完成，就改为大步固定
    halt = 0.8           # 到了这个比例还没完成就中断潜水，留时间收尾
    reserve = 0.08       # 被时限打断时，留给最后一次重组的秒数
    max_orders = 400     # 订单更多时只考虑单位时间净收益最高的这些（建表是平方复杂度）
    max_relax = 300      # 订单超过此数，或平均每单切片数超过 max_split（时间窗极宽）时，
    max_split = 8        # 首轮潜水多半做不完，时间全部交给退火；标准规则的实例实测最大 6.1
    rounds = 12          # 最多轮数（第一轮为完整潜水）
    least = 3            # 工作量再大也至少做这么多轮
    work = 900           # 工作量预算：定价扫过的弧数（千条）。用它而非时钟决定轮数，结果才可复现
    seed = 2026
    # 定价动态规划
    window_scale = 1     # 装货窗切片宽度 = 载货时长 × 此倍数；1 保证定价图无损
    idle = 25            # 衔接两单时允许的最大必然等待
    detect = True        # 动态识别“关键订单”，在占优判断里严格执行每单一次
    harvest = 8          # 每次定价向列池加入的航线数
    prune = 80.0         # 约化成本剪枝阈值
    fan = 12             # 剪枝后每个节点最多保留的入弧数
    wide_prune = 200.0   # 根阶段结束时完整图也收缩一次，用较松的阈值和入弧数
    wide_fan = 24
    detect_from = 5      # 根阶段从第几次迭代开始识别关键订单（价格太粗时识别没有意义）
    max_labels = 6       # 慢速路径每个节点最多保留的标签数
    refresh = (2, 6)     # 根阶段第几次迭代用完整图刷新剪枝，最后一次顺便收缩完整图
    level_refresh = 8    # 潜水每隔几层刷新一次剪枝
    # 主问题
    root_iters = 8
    root_steps = 20
    level_steps = 12
    tau = 8.0            # 平滑温度，潜水过程中降到 tau_end
    tau_end = 3.0
    step = 0.48
    prox = 0.05          # 近端系数：把价格拴在目前对偶界最好的中心附近
    prox_decay = 0.7
    keep = 60.0          # 约化价值落后超过此值的列被清出列池
    # 潜水与多轮
    certain = 0.85       # y 超过此值的归属一次性固定
    bulk = 8             # 每层最多固定的归属数
    noise = 0.3          # 后续轮次选择归属时的扰动
    agree = (0.4, 0.9)   # 现任归属被保留所需的 y，每轮在区间内随机
    warm = 3             # 后续轮次潜水前的定价次数
    regroup_every = 3    # 每隔几轮对见过的航线做一次精确重组
    regroup_nodes = 20000
    # 退火
    first_anneal = (40000, 25.0, 6.0)
    later_anneal = (10000, 15.0, 6.0)


class TimeUp(Exception):
    pass


class Solver:
    def __init__(self, case, opt=None, clock=None):
        self.opt = opt or Options()
        self.clock = clock or (lambda: perf_counter() - BORN)
        self.deadline = self.opt.limit
        self.rng = Random(self.opt.seed)
        self.best = 0
        self.routes = [[] for _ in case["ships"]]  # 当前最好解，始终合法
        self.trace = []
        self.saved = None
        self.used = 0        # 已用工作量（弧）
        self.read(case)

    def tick(self):
        if self.clock() > self.deadline:
            raise TimeUp

    # ------------------------------------------------------------ 数据准备
    def read(self, case):
        points = case["stations"]
        orders = case["orders"]
        self.ships = ships = case["ships"]
        self.S = len(ships)
        self.D = D = [[abs(a[0] - b[0]) + abs(a[1] - b[1]) for b in points] for a in points]
        caps = [s["capacity"] for s in ships]
        self.ids = []        # 内部编号 -> 原始编号，永远接不了的订单直接剔除
        self.fits = []       # 每个订单可用的船
        for k, o in enumerate(orders):
            last = o["due"] - D[o["origin"]][o["dest"]]
            fit = [s for s in range(self.S) if caps[s] >= o["mass"] and D[ships[s]["start"]][o["origin"]] <= last]
            if fit and last >= o["ready"]:
                self.ids.append(k)
                self.fits.append(fit)
        if len(self.ids) > self.opt.max_orders:
            def worth(x):
                o = orders[self.ids[x]]
                t = D[o["origin"]][o["dest"]]
                return (o["reward"] - t * min(ships[s]["cost"] for s in self.fits[x])) / (t + 8)
            pick = sorted(sorted(range(len(self.ids)), key=worth, reverse=True)[:self.opt.max_orders])
            self.ids = [self.ids[x] for x in pick]
            self.fits = [self.fits[x] for x in pick]
        rows = [orders[k] for k in self.ids]
        self.n = len(rows)
        self.ori = [o["origin"] for o in rows]
        self.dst = [o["dest"] for o in rows]
        self.mass = [o["mass"] for o in rows]
        self.ready = [o["ready"] for o in rows]
        self.reward = [o["reward"] for o in rows]
        self.trip = [D[a][b] for a, b in zip(self.ori, self.dst)]
        self.late = [o["due"] - t for o, t in zip(rows, self.trip)]  # 最晚装货时刻

    def value(self, s, route):
        """航线净收益，按题目规则逐单累加。"""
        D = self.D
        c = self.ships[s]["cost"]
        p = self.ships[s]["start"]
        v = 0
        for k in route:
            v += self.reward[k] - c * (D[p][self.ori[k]] + self.trip[k])
            p = self.dst[k]
        return v

    def legal(self, routes):
        """独立复核：重复、超载、逾期任何一条不满足都返回 False。"""
        D = self.D
        used = set()
        for s, route in enumerate(routes):
            p = self.ships[s]["start"]
            t = 0
            for k in route:
                if k in used or self.mass[k] > self.ships[s]["capacity"]:
                    return False
                used.add(k)
                t = max(t + D[p][self.ori[k]], self.ready[k])
                if t > self.late[k]:
                    return False
                t += self.trip[k]
                p = self.dst[k]
        return len(routes) == self.S

    # ------------------------------------------------------------ 定价图
    def build_graph(self):
        """把每单的装货窗切成片段作为节点，连上所有可行的先后弧。

        片段宽度不超过该单载货时长 L。若先装 j 再装 i，则 i 的装货时刻 >= j 的片段开始 + L > j 的片段结束，
        所以按片段结束时间排序必为拓扑序，不会丢掉任何可行衔接。"""
        opt = self.opt
        n, D, ori, dst, trip, late, ready = self.n, self.D, self.ori, self.dst, self.trip, self.late, self.ready
        nodes = []
        scale = opt.window_scale
        while True:  # 时间尺度异常大时放宽切片，保证节点数可控
            for k in range(n):
                a, b = ready[k], late[k]
                span = int(b - a) + 1
                m = max(1, -(-span // (max(1, int(trip[k])) * scale)))
                for i in range(m):
                    x = a + span * i // m
                    nodes.append((b if i == m - 1 else a + span * (i + 1) // m - 1, x, k))
            if len(nodes) <= 6 * n + 60:
                break
            nodes = []
            scale *= 2
        nodes = [(a, b, k) for b, a, k in sorted(nodes)]
        self.N = len(nodes)
        self.open = [x[0] for x in nodes]
        self.close = [x[1] for x in nodes]
        # 到达该节点前可能已接过、装完后又可能再次赶上的订单（位集）：只有它们会让“每单一次”产生约束
        again = []
        for a, b, k in nodes:
            d = D[dst[k]]
            f = a + trip[k]
            o = ori[k]
            again.append(sum([1 << q for q in range(n)
                              if f + d[ori[q]] <= late[q] and ready[q] + trip[q] + D[dst[q]][o] <= b and q != k]))
        self.again = again
        info = [(j, a + trip[k], b + trip[k], k, D[dst[k]], trip[k]) for j, (a, b, k) in enumerate(nodes)]
        pred = []
        for i, (a, b, k) in enumerate(nodes):
            o = ori[k]
            lo = a - opt.idle
            pred.append([(j, tr + d[o], d[o], q, a - g - d[o]) for j, f, g, q, d, tr in info[:i]
                         if f + d[o] <= b and g + d[o] >= lo and q != k])
        self.full = []   # 完整图
        self.near = []   # 仅短空驶、少等待的弧，供最初几次定价使用
        for ship in self.ships:
            c, cap, d0 = ship["cost"], ship["capacity"], D[ship["start"]]
            ok = [m <= cap for m in self.mass]
            full = []
            near = []
            for i, (a, b, k) in enumerate(nodes):
                if ok[k]:
                    e = d0[ori[k]]
                    head = (i, k, a, b, self.reward[k] - c * trip[k], 1 << k, e, c * e)
                    arcs = [(j, t, c * e, w) for j, t, e, q, w in pred[i] if ok[q]]
                    full.append(head + ([x[:3] for x in arcs],))
                    near.append(head + ([(j, t, ce) for j, t, ce, w in arcs
                                         if ce + 2.5 * (ce / c if c else 0) + (2.5 * w if w > 0 else 0) <= 60],))
            self.full.append(full)
            self.near.append(near)

    def label(self, rows, lam, crit=0):
        """前向标签 DP。标签为 (装货时刻, 累计价值, 已接位集, 前驱标签, 订单)，每个节点内按价值降序。"""
        N = self.N
        labels = [()] * N
        top = [-1e9] * N
        best = {}
        get = best.get
        none = (0, 0.0)
        again = self.again
        most = self.opt.max_labels
        for i, k, a, b, w, bit, e0, c0, arcs in rows:
            w -= lam[k]
            bv = -1e9
            bp = late = None
            if e0 <= a:
                bv = -c0
            elif e0 <= b:
                late = [(e0, c0, None)]
            for j, t, ce in arcs:
                if top[j] - ce > bv:
                    for q in labels[j]:
                        v = q[1] - ce
                        if v <= bv:
                            break
                        x = q[0] + t
                        if x <= a:
                            if q[2] & bit:
                                continue
                            bv = v
                            bp = q
                            break
                        if x <= b and not q[2] & bit:
                            if late is None:
                                late = [(x, -v, q)]
                            else:
                                late.append((x, -v, q))
            m = crit & again[i]
            if m and (bp and bp[2] & m or late is not None and any([q[2][2] & m for q in late if q[2]])):
                # 领先标签已接过以后还可能遇到的关键订单：占优时要求“已接的关键订单”也不更多
                cand = [(c0, e0 if e0 > a else a, None)] if e0 <= b else []
                floor = -c0 - 150.0 if e0 <= a else -1e8  # 与准点到达的最好值相差太多的不必保留
                for j, t, ce in arcs:
                    if top[j] - ce > floor:
                        for q in labels[j]:
                            v = q[1] - ce
                            if v <= floor:
                                break
                            x = q[0] + t
                            if x <= a:
                                if not q[2] & bit:
                                    cand.append((-v, a, q))
                                    if v - 150.0 > floor:
                                        floor = v - 150.0
                            elif x <= b and not q[2] & bit:
                                cand.append((-v, x, q))
                if not cand:
                    continue
                if len(cand) > 1:
                    cand.sort(key=TIME_VALUE)
                L = []
                kept = []
                for v, x, q in cand:
                    h = q[2] & m if q else 0
                    for y, g in kept:
                        if y <= x and not g & ~h:
                            break
                    else:
                        kept.append((x, h))
                        L.append((x, w - v, q[2] | bit if q else bit, q, k))
                        if len(L) >= most:
                            break
                labels[i] = L
                q = L[0]
                top[i] = q[1]
                if q[1] > get(k, none)[1]:
                    best[k] = q
                continue
            if bv > -1e8:
                L = [(a, bv + w, bp[2] | bit if bp else bit, bp, k)]
            elif late is None:
                continue
            else:
                L = []
            if late is not None:  # 晚到但更值钱的标签
                if len(late) > 1:
                    late.sort(key=TIME_VALUE)
                m = -bv - 0.5
                H = []
                for x, v, q in late:
                    if v < m:
                        m = v - 0.5
                        H.append((x, w - v, q[2] | bit if q else bit, q, k))
                H.reverse()
                L = H + L
                if not L:
                    continue
            labels[i] = L
            q = L[0]
            top[i] = q[1]
            if q[1] > get(k, none)[1]:
                best[k] = q
        return best, labels, top

    def critical(self, rows, lam, crit, target):
        """允许重复接单地求一遍；把最好航线里真正被重复的订单并入关键集。"""
        best = self.label([(i, k, a, b, w, bit if bit & crit else 0, e, c, arcs) for i, k, a, b, w, bit, e, c, arcs in rows], lam, crit)[0]
        for q in sorted(best.values(), key=VALUE, reverse=True)[:5]:
            if q[1] <= target + 1.0:
                break
            seen = 0
            while q:
                bit = 1 << q[4]
                if seen & bit:
                    crit |= bit
                seen |= bit
                q = q[3]
        return crit

    def prune(self, rows, labels, top, lam, need, fan):
        """反向再扫一遍，只保留“经过它的最好完整航线价值 >= need”的节点和弧，每个节点至多 fan 条。"""
        N = self.N
        back = [None] * N
        out = []
        first, last = self.open, self.close
        for row in reversed(rows):
            i, k, a, b, w, bit, e0, c0, arcs = row
            L = labels[i]
            if not L:
                continue
            w -= lam[k]
            cand = back[i]
            if cand is None:
                B = [(b, w)]
            else:
                cand.append((b, 0.0))
                cand.sort(reverse=True)
                m = -1e9
                B = []
                for y, v in cand:
                    if v > m + 0.5:
                        m = v
                        B.append((y, v + w))
                B.reverse()  # 最晚装货时刻升序，价值降序
            through = -1e9
            for q in L:
                p = q[0]
                for y, v in B:
                    if y >= p:
                        v += q[1] - w
                        if v > through:
                            through = v
                        break
            if through < need:
                continue
            kept = []
            most = B[0][1]
            for arc in arcs:
                j, t, ce = arc
                if top[j] - ce + most < need:
                    continue
                through = -1e9
                for q in labels[j]:
                    x = q[0] + t
                    if x > b:
                        continue
                    v = q[1] - ce
                    if v + most < need or v + most <= through:
                        break
                    if x < a:
                        x = a
                    for y, u in B:
                        if y >= x:
                            if v + u > through:
                                through = v + u
                            break
                    if x == a:
                        break
                if through >= need:
                    kept.append((-through, arc))
            kept.sort()
            kept = [x[1] for x in kept[:fan]]
            for j, t, ce in kept:
                lo = first[j]
                hi = last[j]
                cj = back[j]
                if cj is None:
                    cj = back[j] = []
                for y, u in B:
                    y -= t
                    if y >= lo:
                        cj.append((y if y < hi else hi, u - ce))
            out.append(row[:8] + (kept,))
        out.reverse()
        return out

    # ------------------------------------------------------------ 列池与主问题
    def price(self, tables, refresh=False, detect=False):
        """对每艘船定价并收集航线，返回各船最优约化价值之和。

        refresh=1 顺便重做剪枝，=2 时连完整图一起收缩；detect 时识别关键订单。"""
        lam = self.lam
        opt = self.opt
        total = 0.0
        for s in range(self.S):
            self.tick()
            arcs = sum([len(r[8]) for r in tables[s]])
            self.used += arcs
            best, labels, top = self.label(tables[s], lam, self.crit[s])
            if detect or refresh and opt.detect:
                head = max([q[1] for q in best.values()] + [0.0])
                rows = tables[s] if detect else self.table[s]
                self.used += sum([len(r[8]) for r in rows])
                crit = self.critical(rows, lam, self.crit[s], head)
                if crit != self.crit[s]:
                    self.crit[s] = crit
                    self.used += arcs
                    best, labels, top = self.label(tables[s], lam, crit)
            ends = sorted(best.values(), key=VALUE, reverse=True)
            pool = self.pool[s]
            head = ends[0][1] if ends else 0.0
            total += max(head, 0.0)
            for q in ends[:opt.harvest]:
                r = []
                while q:
                    r.append(q[4])
                    q = q[3]
                r = tuple(reversed(r))
                if r not in pool:
                    pool[r] = self.value(s, r)
            if refresh:
                src = tables[s]
                if refresh == 2:
                    src = self.wide[s] = self.prune(src, labels, top, lam, head - opt.wide_prune, opt.wide_fan)
                self.table[s] = self.prune(src, labels, top, lam, head - opt.prune, opt.fan)
        return total

    def compile(self):
        """把列池摊平成并行数组。已有归属的订单价格恒为 0，从求和中略去。"""
        n = self.n
        owner = self.owner
        self.cols = []
        for pool in self.pool:
            free = [[k for k in r if owner[k] < 0] for r in pool]
            self.cols.append((list(pool.values()), [itemgetter(n, n, *f) for f in free], free, list(pool)))

    def optimise(self, tau, steps, trim=True, prox=0.0, center=None):
        """加速投影梯度，极小化平滑对偶  Σλ + τ Σ_船 log Σ_列 exp((价值-Σλ)/τ)，λ>=0。"""
        self.compile()
        n = self.n
        step = self.opt.step * tau
        x = self.lam
        z = list(x)
        t = 1.0
        prev = 1e18
        inv = 1.0 / tau
        for _ in range(steps):
            load = [0.0] * (n + 1)
            dual = sum(z)
            for values, getters, free, _r in self.cols:
                if not values:
                    continue
                red = [v - sum(g(z)) for v, g in zip(values, getters)]
                m = max(red)
                if m < 0.0:
                    m = 0.0
                cut = m - 8 * tau
                act = [(exp((v - m) * inv), r) for v, r in zip(red, free) if v > cut]
                Z = exp(-m * inv) + sum([a[0] for a in act])
                dual += m + tau * log(Z)
                Z = 1.0 / Z
                for p, r in act:
                    p *= Z
                    for k in r:
                        load[k] += p
            if prox:
                dual += 0.5 * prox * sum([(a - c) ** 2 for a, c in zip(z, center)])
            if dual > prev + 1e-9:  # 目标回升：放弃动量重新开始
                t = 1.0
                z = list(x)
                prev = 1e18
                continue
            prev = dual
            old = x
            if prox:
                ps = prox * step
                x = [a + step * (l - 1.0) + ps * (c - a) for a, l, c in zip(z, load, center)]
            else:
                x = [a + step * (l - 1.0) for a, l in zip(z, load)]
            x[n] = 0.0
            x = [a if a > 0.0 else 0.0 for a in x]
            nt = (1.0 + sqrt(1.0 + 4.0 * t * t)) / 2.0
            b = (t - 1.0) / nt
            t = nt
            z = [a + b * (a - c) for a, c in zip(x, old)]
            z = [a if a > 0.0 else 0.0 for a in z]
        self.lam = x
        self.Y = self.marginals(tau, trim)

    def marginals(self, tau, trim):
        """在当前价格下计算 y[船][订单]，顺便归档并清理列池。"""
        lam = self.lam
        inv = 1.0 / tau
        Y = []
        for s, (values, getters, free, routes) in enumerate(self.cols):
            y = {}
            if values:
                red = [v - sum(g(lam)) for v, g in zip(values, getters)]
                m = max(0.0, max(red))
                cut = m - 8 * tau
                act = [(exp((v - m) * inv), r) for v, r in zip(red, free) if v > cut]
                Z = exp(-m * inv) + sum([a[0] for a in act])
                for p, r in act:
                    p /= Z
                    for k in r:
                        y[k] = y.get(k, 0.0) + p
                pool = self.pool[s]
                self.archive[s].update(pool)
                if trim:
                    cut = m - self.opt.keep
                    for v, r in zip(red, routes):
                        if v < cut:
                            del pool[r]
            Y.append(y)
        return Y

    def assign(self, pairs):
        """固定归属：别的船不再考虑这些订单，含有它们的列改成去掉这些单的版本（去单总是合法）。"""
        if not pairs:
            return
        for s, k in pairs:
            self.owner[k] = s
            self.lam[k] = 0.0
        for s in range(self.S):
            gone = {k for q, k in pairs if q != s}
            if not gone:
                continue
            self.table[s] = [r for r in self.table[s] if r[1] not in gone]
            self.wide[s] = [r for r in self.wide[s] if r[1] not in gone]
            pool = self.pool[s]
            for r in [r for r in pool if not gone.isdisjoint(r)]:
                del pool[r]
                r = tuple([k for k in r if k not in gone])
                if r and r not in pool:
                    pool[r] = self.value(s, r)

    # ------------------------------------------------------------ 根节点、潜水
    def start_prices(self):
        """价格初值：奖励减去里程的机会成本，再按窗口宽松度、可用船数修正（系数由独立种子回归得到）。

        只影响收敛速度，不影响合法性；只有一艘船能接的订单不存在竞争，价格恒为 0。"""
        end = max(self.ready) - 14
        lam = []
        for r, t, m, a, b, f in zip(self.reward, self.trip, self.mass, self.ready, self.late, self.fits):
            p = 0.693 * r - 4.376 * t + 0.63 * (b - a) - 2.977 * m + 1.213 * max(0.0, (a + b) / 2 - end) + 9.093 * len(f) - 56.0
            lam.append(p if p > 0 and len(f) > 1 else 0.0)
        return lam + [0.0]

    def root(self):
        opt = self.opt
        self.lam = self.start_prices()
        self.home = [f[0] if len(f) == 1 else -1 for f in self.fits]
        self.owner = list(self.home)
        self.pool = [{} for _ in range(self.S)]
        self.archive = [{} for _ in range(self.S)]
        self.table = list(self.near)
        self.crit = [0] * self.S
        self.wide = list(self.full)
        center = self.lam
        bound = 1e18
        prox = opt.prox
        for it in range(opt.root_iters):
            lam = self.lam
            full = it in opt.refresh
            ub = sum(lam) + self.price(self.wide if full else self.table, (2 if it == opt.refresh[-1] else 1) if full else 0,
                                       opt.detect and it >= opt.detect_from)
            if ub < bound:
                bound = ub
                center = lam
            self.optimise(opt.tau, opt.root_steps, it >= 4, prox, center)
            prox = prox * opt.prox_decay if prox * opt.prox_decay > 0.002 else 0.0
        self.snapshot()

    def snapshot(self):
        """记下根状态，后续轮次都从这里出发。rootY 用更高温度，保留更多备选。"""
        self.compile()
        self.rootY = self.marginals(2 * self.opt.tau, False)
        self.allowed = [[s for s in f if self.rootY[s].get(k, 0.0) > 0.001] if len(f) > 1 else list(f)
                        for k, f in enumerate(self.fits)]
        self.saved = (list(self.lam), [dict(p) for p in self.pool], list(self.table), list(self.wide), self.Y)

    def restore(self):
        lam, pool, table, wide, self.Y = self.saved
        self.lam = list(lam)
        self.pool = [dict(p) for p in pool]
        self.table = list(table)
        self.wide = list(wide)
        self.owner = list(self.home)

    def dive(self, noise):
        opt = self.opt
        rnd = self.rng.random
        certain, bulk = opt.certain, opt.bulk
        level = 0
        while True:
            if self.clock() > self.rush:
                certain, bulk = 0.5, self.n
            owner = self.owner
            open_ = []
            for s, y in enumerate(self.Y):
                for k, p in y.items():
                    if owner[k] < 0 and p > 0.02:
                        if noise and p < certain:
                            p += noise * (2.0 * rnd() - 1.0)
                        open_.append((p, s, k))
            if not open_:
                break
            open_.sort(reverse=True)
            pairs = []
            seen = set()
            for p, s, k in open_:
                if p < certain and pairs or len(pairs) >= bulk:
                    break
                if k not in seen:
                    seen.add(k)
                    pairs.append((s, k))
            self.assign(pairs)
            level += 1
            full = level % opt.level_refresh == 0
            self.price(self.wide if full else self.table, full)
            self.optimise(opt.tau + (opt.tau_end - opt.tau) * min(1.0, level / 20.0), opt.level_steps)
        return self.extract()

    def extract(self):
        """归属确定后，逐船用零价格求最优航线；仍无主的订单先到先得。"""
        zero = [0.0] * (self.n + 1)
        used = set()
        routes = []
        for s in range(self.S):
            rows = [r for r in self.full[s] if r[1] not in used and self.owner[r[1]] in (-1, s)]
            crit = self.critical(rows, zero, self.crit[s], 0.0) if self.opt.detect else 0
            best = self.label(rows, zero, crit)[0]
            r = []
            if best:
                q = max(best.values(), key=VALUE)
                while q:
                    r.append(q[4])
                    q = q[3]
                r.reverse()
            used.update(r)
            routes.append(r)
        return routes

    # ------------------------------------------------------------ 退火
    def build_moves(self):
        """退火用的查表：TI/TO 为时间增量，GI/GO 为收益增量，END 是虚拟终点。"""
        n, S, D = self.n, self.S, self.D
        ori, dst, trip, reward = self.ori, self.dst, self.trip, self.reward
        self.END = n + S
        at = [D[d] for d in dst] + [D[s["start"]] for s in self.ships]
        load = trip + [0] * S
        pad = [0] * (S + 1)
        self.TI = [[t + d[o] for t, d in zip(load, at)] for o in ori]
        self.TO = [[t + D[d][o] for o in ori] + pad for t, d in zip(trip, dst)]
        gi = {}
        go = {}
        for c in {s["cost"] for s in self.ships}:
            gi[c] = [[r - c * (t + d[o]) for d in at] for r, t, o in zip(reward, trip, ori)]
            go[c] = [[r - c * (t + D[d][o]) for r, t, o in zip(reward, trip, ori)] + pad for d in dst]
        self.GI = [gi[s["cost"]] for s in self.ships]
        self.GO = [go[s["cost"]] for s in self.ships]

    def anneal(self, routes, allowed, plan):
        """把一单插入某船（必要时挤掉冲突的订单），O(1) 判断时间可行与收益变化。"""
        iters, T, T1 = plan
        n, S, END = self.n, self.S, self.END
        TI, TO, GIs, GOs, late, ready = self.TI, self.TO, self.GI, self.GO, self.late, self.ready
        ship = [-1] * n

        def build(s, orders):  # P 最早装货、Q 最晚装货、C 累计收益
            a = n + s
            R = [a] + orders + [END]
            P = [0]
            C = [0]
            p = c = 0
            gi = GIs[s]
            for j in orders:
                p += TI[j][a]
                if p < ready[j]:
                    p = ready[j]
                P.append(p)
                c += gi[j][a]
                C.append(c)
                ship[j] = s
                a = j
            C.append(c)
            q = INF
            Q = [q]
            b = END
            for j in reversed(orders):
                q -= TO[j][b]
                if q > late[j]:
                    q = late[j]
                Q.append(q)
                b = j
            Q.append(0)
            Q.reverse()
            return R, P, Q, C

        state = [build(s, list(routes[s])) for s in range(S)]
        allowed = [list(a) for a in allowed]
        for s in range(S):
            for k in routes[s]:
                if s not in allowed[k]:
                    allowed[k].append(s)
        moves = [(k, late[k], ready[k], TI[k], TO[k], [[s, GIs[s][k], GOs[s][k], -1, 0, 0, 0] for s in allowed[k]])
                 for k in range(n) if allowed[k]]
        version = [0] * S  # 航线改动计数：没变过的船直接复用上次的插入评估
        cur = sum([x[3][-1] for x in state])
        best = cur
        best_routes = [x[0][1:-1] for x in state]
        if not moves:
            return best, best_routes
        rnd = self.rng.random
        orders = []  # 预先打乱若干遍历次序，省去逐次抽签
        for _ in range(16):
            keys = [rnd() for _ in moves]
            orders.append([moves[i] for i in sorted(range(len(moves)), key=keys.__getitem__)])
        sweeps = max(1, iters // len(moves))
        cool = (T1 / T) ** (1.0 / sweeps)
        clock = self.clock
        for _ in range(sweeps):
            if clock() > self.deadline:
                break
            T *= cool
            floor = -9.0 * T  # 低于此值的接受概率不足万分之二，直接放弃
            for j, Lj, rj, tin, tout, options in orders[int(rnd() * 16)]:
                home = ship[j]
                gain = -INF
                for option in options:
                    s, gin, gout, seen, d, i, k = option
                    if s == home:
                        continue
                    if seen == version[s]:
                        if d > gain:
                            gain = d
                            to = s
                            bi = i
                            bk = k
                        continue
                    R, P, Q, C = state[s]
                    top = -INF
                    i = bisect_right(P, Lj) - 1
                    x = P[i] + tin[R[i]]
                    while x > Lj:
                        i -= 1
                        if i < 0:
                            break
                        x = P[i] + tin[R[i]]
                    while i >= 0:  # 前驱逐个前移，直到能在 ready 时刻装货
                        y = x if x > rj else rj
                        k = i + 1
                        while y + tout[R[k]] > Q[k]:
                            k += 1
                        d = gin[R[i]] + gout[R[k]] - C[k] + C[i]
                        if d > top:
                            top = d
                            ti = i
                            tk = k
                        if x <= rj or i == 0:
                            break
                        i -= 1
                        x = P[i] + tin[R[i]]
                    option[3] = version[s]
                    option[4] = top
                    if top > -INF:
                        option[5] = ti
                        option[6] = tk
                        if top > gain:
                            gain = top
                            to = s
                            bi = ti
                            bk = tk
                if gain < floor:
                    continue
                if home >= 0:
                    R, P, Q, C = state[home]
                    x = R.index(j)
                    b = R[x + 1]
                    gain += C[x - 1] - C[x + 1]
                    if b != END:
                        gain += GIs[home][b][R[x - 1]]
                    if gain < floor:
                        continue
                if gain >= 0 or rnd() < exp(gain / T):
                    if home >= 0:
                        state[home] = build(home, R[1:x] + R[x + 1:-1])
                        version[home] += 1
                    R = state[to][0]
                    for q in R[bi + 1:bk]:
                        ship[q] = -1
                    state[to] = build(to, R[1:bi + 1] + [j] + R[bk:-1])
                    version[to] += 1
                    cur += gain
                    if cur > best:
                        best = cur
                        best_routes = [x[0][1:-1] for x in state]
        return best, best_routes

    # ------------------------------------------------------------ 航线重组
    def recombine(self, best, limit):
        """从见过的全部航线里精确挑选互不冲突的组合；用根价格的约化成本剪枝，位集判断冲突。"""
        S, n = self.S, self.n
        lam = self.saved[0]
        cols = []
        tops = []
        for s in range(S):
            red = [(v - sum([lam[k] for k in r]), v, r) for r, v in self.archive[s].items()] + [(0.0, 0, ())]
            tops.append(max(red)[0])
            cols.append(red)
        gap = sum(lam) + sum(tops) - best
        for s in range(S):
            m = tops[s]
            cols[s] = sorted([(m - a, v, r) for a, v, r in cols[s] if m - a < gap], key=itemgetter(0))
            if not cols[s]:
                return best, None
        has = []
        for cs in cols:
            h = [0] * n
            for i, c in enumerate(cs):
                for k in c[2]:
                    h[k] |= 1 << i
            has.append(h)
        loss = [[c[0] for c in cs] for cs in cols]
        pick = [()] * S
        found = None
        nodes = 0

        def search(left, cand, spent, value):
            nonlocal best, gap, found, nodes
            if not left:
                if value > best:
                    gap -= value - best
                    best = value
                    found = [list(p) for p in pick]
                return
            low = {s: loss[s][(cand[s] & -cand[s]).bit_length() - 1] for s in left}
            total = spent + sum(low.values())
            if total >= gap:
                return
            s = min(left, key=lambda q: bin(cand[q]).count("1"))
            rest = [q for q in left if q != s]
            other = total - low[s]
            c = cand[s]
            while c:
                bit = c & -c
                c ^= bit
                i = bit.bit_length() - 1
                if other + loss[s][i] >= gap or nodes > limit:
                    return
                nodes += 1
                _, v, r = cols[s][i]
                sub = {}
                for q in rest:
                    h = has[q]
                    m = 0
                    for k in r:
                        m |= h[k]
                    m = cand[q] & ~m
                    if not m:
                        break
                    sub[q] = m
                else:
                    pick[s] = r
                    search(rest, sub, spent + loss[s][i], value + v)

        search(list(range(S)), {s: (1 << len(cols[s])) - 1 for s in range(S)}, 0.0, 0)
        return best, found

    # ------------------------------------------------------------ 主流程
    def run(self):
        opt = self.opt
        if not self.n:
            return self.routes
        self.build_moves()
        # 几十毫秒内先得到一份像样的合法解，慢机器上也不会空手而归
        begin = self.clock()
        self.offer(*self.anneal(self.routes, self.fits, (4000, 60.0, 10.0)))
        self.deadline = opt.limit - opt.reserve
        slices = sum([max(1, -(-(int(b - a) + 1) // max(1, int(t)))) for a, b, t in zip(self.ready, self.late, self.trip)])
        if self.n > opt.max_relax or slices > opt.max_split * self.n:
            speed = 4000 / max(1e-3, self.clock() - begin)
            steps = int(speed * max(0.1, self.deadline - self.clock()))
            self.offer(*self.anneal([[] for _ in self.ships], self.fits, (steps, 60.0, 8.0)))
            return self.routes
        self.rush = INF
        try:
            self.build_graph()
            self.first_round()
            r = 1
            while self.saved and r < opt.rounds and (r < opt.least or self.used < 1000 * opt.work):
                r += 1
                self.next_round()
                if r % opt.regroup_every == 0:
                    self.regroup(opt.regroup_nodes)
            if self.saved and r > 1 and r % opt.regroup_every:
                self.regroup(opt.regroup_nodes)
        except TimeUp:
            if self.saved and self.clock() < opt.limit - 0.5 * opt.reserve:
                self.regroup(2000)
        return self.routes

    def offer(self, value, routes):
        if value > self.best and self.legal(routes):
            self.best = value
            self.routes = [list(r) for r in routes]
        self.trace.append((self.clock(), self.best, self.used))
        return value

    def first_round(self):
        final = self.deadline
        self.deadline = self.opt.halt * final
        self.rush = self.opt.hurry * final
        try:
            self.root()
            routes = self.dive(0.0)
        except TimeUp:
            self.deadline = final
            if self.clock() > 0.9 * final:
                raise
            routes = self.extract()
            self.allowed = self.fits
        self.deadline = final
        self.rush = INF
        self.offer(*self.anneal(routes, self.allowed, self.opt.first_anneal))
        self.current = self.routes

    def next_round(self):
        opt = self.opt
        self.restore()
        for s, route in enumerate(self.current):
            if route:
                self.pool[s][tuple(route)] = self.value(s, route)
        self.price(self.table)  # 根对偶每轮再往前推一步
        self.optimise(opt.tau, opt.root_steps)
        self.snapshot()
        lo, hi = opt.agree
        need = lo + (hi - lo) * self.rng.random()
        self.assign([(s, k) for s in range(self.S) for k in self.routes[s]
                     if self.owner[k] < 0 and self.rootY[s].get(k, 0.0) >= need])
        for q in range(opt.warm):
            full = q == opt.warm - 1
            self.price(self.wide if full else self.table, full)
            self.optimise(opt.tau, opt.root_steps)
        value, routes = self.anneal(self.dive(opt.noise), self.allowed, opt.later_anneal)
        self.offer(value, routes)
        self.current = routes
        for s, route in enumerate(routes):
            if route:
                self.archive[s][tuple(route)] = self.value(s, route)

    def regroup(self, nodes):
        value, routes = self.recombine(self.best, nodes)
        if routes:
            self.offer(value, routes)


def greedy(case):
    """按截止时间逐单派给收益最高的船。只作保底：任何输入都不会比它差。"""
    P = case["stations"]
    state = [(s["start"], 0) for s in case["ships"]]
    routes = [[] for _ in state]
    total = 0
    for k, o in sorted(enumerate(case["orders"]), key=lambda x: x[1]["due"]):
        a, b = P[o["origin"]], P[o["dest"]]
        trip = abs(a[0] - b[0]) + abs(a[1] - b[1])
        pick = None
        for i, s in enumerate(case["ships"]):
            if o["mass"] <= s["capacity"]:
                p, t = state[i]
                e = abs(a[0] - P[p][0]) + abs(a[1] - P[p][1])
                f = max(t + e, o["ready"]) + trip
                v = o["reward"] - s["cost"] * (e + trip)
                if f <= o["due"] and v > 0 and (pick is None or v >= pick[0]):
                    pick = v, i, f
        if pick:
            total += pick[0]
            state[pick[1]] = o["dest"], pick[2]
            routes[pick[1]].append(k)
    return total, routes


def solve(case, opt=None, clock=None):
    floor, routes = greedy(case)
    solver = Solver(case, opt, clock)
    try:
        solver.run()
    except Exception:  # 不应发生；万一发生，交出已复核过的当前最好解
        if opt is not None:
            raise      # 研发时不掩盖错误
    if solver.best >= floor:
        routes = [[solver.ids[k] for k in r] for r in solver.routes]
    return routes


def main():
    gc.disable()  # 数据结构无环，省去回收扫描
    routes = solve(json.load(sys.stdin))
    sys.stdout.write(json.dumps(routes, separators=(",", ":")) + "\n")
    sys.stdout.flush()


if __name__ == "__main__":
    main()
