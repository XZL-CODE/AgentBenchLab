"""《断粮》bot。单文件，只用标准库。策略说明见仓库根目录的 REPORT.md。

结构：一个启发式策略 plan()（有几种「风格」参数）；每回合把各风格在内置模拟器里
对几种对手模型往后推演若干回合，选推演结果最好的风格，执行它的第一步。
大本营安全、必胜一击是 plan() 里的硬规则。
"""
import json
import math
import sys
import time

# 风格 = (keep, rho, hold, mode, zone, bal)
#   keep: 前线据点出击时，为其他方向的敌军威胁留多少比例的守军
#   rho : 进攻敌方据点时，按对方能增援兵力的多少比例来算所需兵力
#   hold: 抢有争议的中立据点时，按相邻敌军的多少比例多带兵
#   mode: 0 正常；1 回家（所有兵往大本营收）；2 冲锋（所有兵沿最短路扑向对方大本营）
#   zone: 1 执行大本营安全规则；0 不管（只给「全军冲锋」这个对手模型用）
#   bal : 补位半径。相邻敌军比守军多的己方据点，几步以内有富余兵的据点先往它那里送；0 不补位；
#         负数表示连正在给中立据点攒兵的据点也抽
SAFE = (1.0, 1.0, 1.0, 0, 1, -2)
OLD = (1.0, 1.0, 1.0, 0, 1, 0)      # 不补位的老版本，也是对手模型「safe」
MID = (0.5, 0.5, 1.0, 0, 1, 2)
AGGR = (0.0, 0.0, 0.5, 0, 1, 0)
HOME = (1.0, 1.0, 1.0, 1, 1, 0)
RUSH = (0.0, 0.0, 0.0, 2, 1, 0)
ALLIN = (0.0, 0.0, 0.0, 2, 0, 0)
STYLES = [SAFE, OLD, MID, AGGR, HOME, RUSH]

DEFAULT = {
    "zone": 3,          # 大本营安全检查看几步以内的敌军
    "zm": 0.0,          # 大本营安全检查时把敌军兵力多算的比例（给对方后续增援留余量）
    "recall": 1,        # 安全圈里凑不齐兵时，是否从圈外往回调兵
    "noff": 1.0,        # 后方送兵时，中立前线比敌方前线多算的距离
    "depth": 4,         # 推演回合数
    "hmax": 25,         # 推演结束时领地价值往后折算的回合数上限
    "w": 0.6,           # 推演结束时一个兵折合多少分
    "floor": 0.1,       # 每个对手模型的最低权重
    "lam": 0.5,         # 各模型里最差结果的权重（加在加权平均上）
    "tau": 6.0,         # 对手模型预测误差到权重的温度
    "budget": 0.008,    # 单回合搜索的时间上限（秒），还会按剩余时钟收紧
    "styles": None,
}


class Bot:
    def __init__(self, init, params=None):
        self.p = dict(DEFAULT)
        if params:
            self.p.update(params)
        self.styles = self.p["styles"] or STYLES
        self.me = init["you"]
        self.op = 1 - self.me
        self.T = init.get("turns", 100)
        self.cap = init.get("cap", 40)
        nodes = init["nodes"]
        self.n = n = len(nodes)
        self.value = [1] * n
        for nd in nodes:
            self.value[nd["id"]] = nd["value"]
        self.adj = [[] for _ in range(n)]
        for a, b in init["edges"]:
            self.adj[a].append(b)
            self.adj[b].append(a)
        self.bases = list(init["bases"])
        self.base = self.bases[self.me]
        self.ebase = self.bases[self.op]
        self.dist = [self._bfs(i) for i in range(n)]
        self.byd = [sorted(range(n), key=lambda i: self.dist[b][i]) for b in self.bases]
        # 对手模型：名字 -> 误差的滑动平均
        self.models = ["safe", "aggr", "rush"]
        self.err = {m: 0.0 for m in self.models}
        self.prev = None        # (owner, troops, 我的指令, {模型: 指令})
        self.threat_turn = -9   # 上一次「兵临城下但不是必胜」出现在哪一回合
        self.struck = False
        self.defender = 0       # 对手守住过几次非必胜的突击
        self.debug = None       # 研发用：设成列表就会记下每回合各候选的推演分数

    def _bfs(self, s):
        d = [99] * self.n
        d[s] = 0
        q = [s]
        for u in q:
            for v in self.adj[u]:
                if d[v] == 99:
                    d[v] = d[u] + 1
                    q.append(v)
        return d

    def _fed(self, owner, player, base, skip=-1):
        """player 从 base 出发经己方据点能到的集合（skip 视为不属于他）。"""
        if owner[base] != player or base == skip:
            return set()
        seen = {base}
        todo = [base]
        adj = self.adj
        while todo:
            u = todo.pop()
            for v in adj[u]:
                if v not in seen and owner[v] == player and v != skip:
                    seen.add(v)
                    todo.append(v)
        return seen

    # ------------------------------------------------------------------ 模拟
    def _sim(self, owner, troops, om, oo):
        """按 engine.py 的规则推进一回合。om 是我方指令、oo 是对方指令，{(src,dst): 兵数}，都必须合法。
        返回 (owner, troops, 状态, 我方有补给集合, 敌方有补给集合)；状态 1 我胜、-1 我负、2 同时失守。"""
        me = self.me
        op = self.op
        own = owner[:]
        tr = troops[:]
        am = {}
        ao = {}
        for k, x in om.items():
            tr[k[0]] -= x
            y = oo.get((k[1], k[0]))
            if y:
                x -= y
            if x > 0:
                d = k[1]
                am[d] = am.get(d, 0) + x
        for k, x in oo.items():
            tr[k[0]] -= x
            y = om.get((k[1], k[0]))
            if y:
                x -= y
            if x > 0:
                d = k[1]
                ao[d] = ao.get(d, 0) + x
        for i, a in am.items():
            b = ao.pop(i, 0)
            o = own[i]
            c = 0
            if o == me:
                a += tr[i]
            elif o == op:
                b += tr[i]
            else:
                c = tr[i]
            if a > b:
                if a > c:
                    own[i] = me
                    tr[i] = a - (b if b > c else c)
                elif a == c:
                    tr[i] = 0
                else:
                    tr[i] = c - a
            elif b > a:
                if b > c:
                    own[i] = op
                    tr[i] = b - (a if a > c else c)
                elif b == c:
                    tr[i] = 0
                else:
                    tr[i] = c - b
            else:
                tr[i] = c - a if c > a else 0
        for i, b in ao.items():
            g = tr[i]
            if own[i] == op:
                tr[i] = g + b
            elif b > g:
                own[i] = op
                tr[i] = b - g
            else:
                tr[i] = g - b
        base = self.base
        ebase = self.ebase
        lm = own[base] == op
        lo = own[ebase] == me
        if lm or lo:
            return own, tr, (2 if lm and lo else -1 if lm else 1), None, None
        fm = self._fed(own, me, base)
        fo = self._fed(own, op, ebase)
        value = self.value
        cap = self.cap
        for i in range(self.n):
            o = own[i]
            if o < 0:
                continue
            t = tr[i]
            if i in (fm if o == me else fo):
                if t < cap:
                    t += value[i]
                    tr[i] = cap if t > cap else t
            else:
                t -= -(-t // 5)
                if t <= 0:
                    tr[i] = 0
                    own[i] = -1
                else:
                    tr[i] = t
        return own, tr, 0, fm, fo

    # ------------------------------------------------------------------ 启发式策略
    def plan(self, owner, troops, rem, who, S):
        """who 这一方按风格 S 下的一回合指令，{(src,dst): 兵数}。"""
        keep_f, rho, hold, mode, zone, bal = S
        P = self.p
        op = 1 - who
        n = self.n
        adj = self.adj
        value = self.value
        base = self.bases[who]
        ebase = self.bases[op]
        dB = self.dist[base]
        dE = self.dist[ebase]
        byd = self.byd[who]
        late = rem <= 3
        left = troops[:]
        orders = {}

        ethr = [0] * n   # 相邻敌方据点的兵力和：敌人这一回合最多能送到这里的兵
        mthr = [0] * n
        for i in range(n):
            t = troops[i]
            if t:
                o = owner[i]
                if o == op:
                    for j in adj[i]:
                        ethr[j] += t
                elif o == who:
                    for j in adj[i]:
                        mthr[j] += t

        # ---- 0. 必胜一击：相邻兵力超过对方大本营守军加上它能得到的全部增援
        killing = False
        if mthr[ebase] > troops[ebase] + ethr[ebase]:
            killing = True
            for a in adj[ebase]:
                if owner[a] == who and left[a] > 0:
                    orders[(a, ebase)] = left[a]
                    left[a] = 0

        # ---- 1. 大本营安全：d 步内的敌军，要有离大本营更近一圈的己方兵力顶住
        reserve = [0] * n
        ncost = None
        short = 0        # 安全圈里凑不齐的兵数，后面从更远的地方往回调
        for d in range(1, P["zone"] * zone + 1):
            E = 0
            for i in byd:
                if dB[i] > d:
                    break
                if owner[i] == op:
                    E += troops[i]
            if not E:
                continue
            if ncost is None:
                ncost = [0] * n   # 敌军从 i 沿最短路打到大本营要啃掉的中立守军
                for i in byd[1:]:
                    di = dB[i]
                    if di > P["zone"]:
                        break
                    best = 10 ** 6
                    for j in adj[i]:
                        if dB[j] == di - 1:
                            c = ncost[j] + (troops[j] if owner[j] == -1 else 0)
                            if c < best:
                                best = c
                    ncost[i] = best
            mc = 10 ** 6
            for i in byd:
                if dB[i] > d:
                    break
                if owner[i] == op and troops[i] and ncost[i] < mc:
                    mc = ncost[i]
            req = E + int(E * P["zm"]) - mc + 1 - 3 * (d - 1)
            if req <= 0:
                continue
            got = 0
            for i in byd:
                if dB[i] > d - 1:
                    break
                if owner[i] != who:
                    continue
                r = left[i] if left[i] < req - got else req - got
                if r > reserve[i]:
                    reserve[i] = r
                got += r
                if got >= req:
                    break
            if got < req:
                deficit = req - got
                ring = [i for i in range(n) if owner[i] == who and dB[i] == d and left[i] > 0]
                ring.sort(key=lambda i: -left[i])
                for i in ring:
                    if deficit <= 0:
                        break
                    for j in adj[i]:
                        if dB[j] == d - 1 and owner[j] == who:
                            x = left[i] if left[i] < deficit else deficit
                            left[i] -= x
                            orders[(i, j)] = orders.get((i, j), 0) + x
                            deficit -= x
                            break
                if deficit > short:
                    short = deficit
        if killing:
            return orders

        if mode == 1:
            # 回家：除了顶住相邻敌军所需的守军，其余的兵一步步收回大本营
            for i in range(n):
                if owner[i] != who or i == base:
                    continue
                x = left[i]
                if ethr[i] > 0:
                    x -= ethr[i] + 1
                if x <= 0:
                    continue
                di = dB[i]
                for j in adj[i]:
                    if dB[j] < di and owner[j] == who:
                        orders[(i, j)] = orders.get((i, j), 0) + x
                        break
            return orders
        if mode == 2:
            # 冲锋：每个据点的兵往离对方大本营更近的邻居走，挡路的据点兵够就打
            want = {}
            for i in range(n):
                if owner[i] != who:
                    continue
                x = left[i] - reserve[i]
                if x <= 0:
                    continue
                di = dE[i]
                bj = -1
                bk = None
                for j in adj[i]:
                    if dE[j] < di:
                        k = (0, -troops[j]) if owner[j] == who else (1, troops[j])
                        if bk is None or k < bk:
                            bk = k
                            bj = j
                if bj < 0:
                    continue
                if owner[bj] == who:
                    orders[(i, bj)] = orders.get((i, bj), 0) + x
                elif bj in want:
                    want[bj].append((x, i))
                else:
                    want[bj] = [(x, i)]
            for t, lst in want.items():
                tot = 0
                for x, i in lst:
                    tot += x
                if tot > troops[t]:
                    for x, i in lst:
                        orders[(i, t)] = orders.get((i, t), 0) + x
            return orders

        # ---- 2. 目标：中立据点和敌方据点，按 收益/所需兵力 排序，够兵就打
        efed = None
        cands = []
        for t in range(n):
            o = owner[t]
            if o == who or not mthr[t]:
                continue
            g = troops[t]
            if o == -1:
                need = g + 1 + (0 if late else int(hold * ethr[t] + 0.999))
                gain = value[t]
            else:
                need = g + 1 + (0 if late else int(rho * ethr[t] + 0.999))
                if efed is None:
                    efed = self._fed(owner, op, ebase)
                if t in efed:
                    gain = 2 * value[t]
                    if len(efed) > 2:
                        rest = self._fed(owner, op, ebase, t)
                        if len(rest) < len(efed) - 1:
                            for k in efed:
                                if k != t and k not in rest:
                                    gain += 2 * value[k]
                else:
                    gain = value[t]
                if t == ebase:
                    gain += 1000
            if need > mthr[t]:
                continue
            cands.append((-gain / need, need, t))
        planned = set()
        if cands:
            cands.sort()
            for _, need, t in cands:
                av = []
                tot = 0
                tt = troops[t] if owner[t] == op else 0
                for a in adj[t]:
                    if owner[a] != who:
                        continue
                    if late:
                        k = 0
                    else:
                        other = ethr[a] - tt
                        k = int(keep_f * other + 0.999) + 1 if other > 0 else 0
                    # 打的就是相邻的敌军时，它的兵要么在路上撞上我出击的兵，要么留在原地挨打，
                    # 所以为它预留的守军可以拿去打它（大本营旁的敌军大兵团就是这样被反推的）
                    r = reserve[a] - tt
                    x = left[a] - (r if r > k else k)
                    if x > 0:
                        av.append((x, a))
                        tot += x
                if tot < need:
                    continue
                if len(av) > 1:
                    av.sort(reverse=True)
                r = need
                for x, a in av:
                    y = x if x < r else r
                    left[a] -= y
                    orders[(a, t)] = orders.get((a, t), 0) + y
                    r -= y
                    if r <= 0:
                        break
                planned.add(t)

        # ---- 3. 送兵：没有事做的兵沿己方据点往前线走
        INF = 10 ** 6
        steps = [INF] * n
        q = []
        noff = P["noff"]
        for i in range(n):
            if owner[i] == op:
                steps[i] = 0.0
                q.append(i)
        for i in range(n):
            if owner[i] == -1 and i not in planned:
                steps[i] = noff
                q.append(i)
        qi = 0
        while qi < len(q):
            u = q[qi]
            qi += 1
            su = steps[u] + 1
            for v in adj[u]:
                if steps[v] > su and (owner[v] == who or v in planned):
                    steps[v] = su
                    q.append(v)
        # 两档起点只差 noff，队列顺序近似正确；再松弛到稳定
        changed = True
        while changed:
            changed = False
            for u in q:
                if owner[u] == who or u in planned:
                    su = steps[u]
                    for v in adj[u]:
                        if steps[v] + 1 < su:
                            su = steps[v] + 1
                    if su < steps[u]:
                        steps[u] = su
                        changed = True
        if short > 0 and P["recall"]:
            # 大本营安全圈缺兵：圈外有富余兵的据点由近到远往回调，直到补齐
            zr = P["zone"]
            for i in byd:
                if short <= 0:
                    break
                if owner[i] != who or dB[i] <= zr:
                    continue
                x = left[i] - reserve[i] - (ethr[i] + 1 if ethr[i] > 0 else 0)
                if x <= 0:
                    continue
                di = dB[i]
                for j in adj[i]:
                    if dB[j] < di and owner[j] == who:
                        if x > short:
                            x = short
                        left[i] -= x
                        orders[(i, j)] = orders.get((i, j), 0) + x
                        short -= x
                        break
        sdef = None
        bal_all = 0
        if bal < 0:
            bal = -bal
            bal_all = 1
        if bal:
            # 补位：相邻敌军比守军多的己方据点是缺口，附近有富余的兵先往缺口送
            seeds = [i for i in range(n) if owner[i] == who and ethr[i] >= left[i] and ethr[i] > 0]
            if seeds:
                sdef = [99] * n
                for i in seeds:
                    sdef[i] = 0
                for u in seeds:
                    su = sdef[u] + 1
                    if su > bal:
                        break
                    for v in adj[u]:
                        if sdef[v] > su and owner[v] == who:
                            sdef[v] = su
                            seeds.append(v)
        for i in range(n):
            if owner[i] != who:
                continue
            x = left[i] - reserve[i]
            if x <= 0:
                continue
            if sdef is not None and 0 < sdef[i] <= bal:
                y = x - (ethr[i] + 1 if ethr[i] > 0 else 0)
                if y > 0 and bal_all == 0:
                    for j in adj[i]:
                        if owner[j] == -1 and j not in planned:
                            y = 0       # 正在给旁边的中立据点攒兵，不抽
                            break
                if y > 0:
                    best = -1
                    for j in adj[i]:
                        if owner[j] == who and sdef[j] == sdef[i] - 1:
                            if best < 0 or ethr[j] - left[j] > ethr[best] - left[best]:
                                best = j
                    if best >= 0:
                        orders[(i, best)] = orders.get((i, best), 0) + y
                        continue
            best = -1
            bs = steps[i]
            front = False
            for j in adj[i]:
                if owner[j] == who or j in planned:
                    sj = steps[j]
                    if sj < bs or (best >= 0 and sj == bs and
                                   (ethr[j] - left[j], -dE[j]) > (ethr[best] - left[best], -dE[best])):
                        bs = sj
                        best = j
                else:
                    front = True
                    break
            if front:
                continue  # 自己就在前线，原地攒兵
            if best >= 0:
                orders[(i, best)] = orders.get((i, best), 0) + x
        return orders

    def _greedy(self, owner, troops, who):
        """对手模型：「贪吃」式——前线据点用刚好够的兵吃最弱的邻居，后方的兵往前线送。"""
        adj = self.adj
        value = self.value
        n = self.n
        steps = [99] * n
        q = []
        for i in range(n):
            if owner[i] != who:
                steps[i] = 0
                q.append(i)
        for u in q:
            su = steps[u] + 1
            for v in adj[u]:
                if steps[v] > su:
                    steps[v] = su
                    q.append(v)
        out = {}
        for i in range(n):
            t = troops[i]
            if owner[i] != who or t == 0:
                continue
            if steps[i] == 1:
                bv = -1
                bk = None
                for v in adj[i]:
                    if owner[v] != who:
                        k = (troops[v], -value[v])
                        if bk is None or k < bk:
                            bk = k
                            bv = v
                if t > troops[bv] + 1:
                    out[(i, bv)] = troops[bv] + 1
            else:
                bv = min(adj[i], key=lambda v: steps[v])
                out[(i, bv)] = t
        return out

    def _model(self, name, owner, troops, rem):
        """对手模型：都是 plan() 的某个风格，而且都会守大本营。"""
        if name == "safe":
            return self.plan(owner, troops, rem, self.op, OLD)
        if name == "aggr":
            return self.plan(owner, troops, rem, self.op, AGGR)
        if name == "rush":
            return self.plan(owner, troops, rem, self.op, RUSH)
        if name == "allin":
            return self.plan(owner, troops, rem, self.op, ALLIN)
        if name == "greedy":
            return self._greedy(owner, troops, self.op)
        return {}

    # ------------------------------------------------------------------ 推演
    def _rollout(self, owner, troops, om, oo, style, model, depth, rem, lead):
        """从当前局面出发：第一步用 om/oo，之后我方按 style、对方按 model，一共推 depth 回合。
        返回我方视角的分数（推演期间的积分差 + 结束时领地和兵力的折算）。"""
        sim = self._sim
        value = self.value
        me = self.me
        own = owner
        tr = troops
        gain = 0
        d = 0
        fm = fo = ()
        while True:
            own, tr, status, fm, fo = sim(own, tr, om, oo)
            d += 1
            if status:
                if status == 1:
                    return 3000.0 - 100.0 * d
                if status == -1:
                    return -20000.0 + 100.0 * d
                x = lead + gain
                return (3000.0 if x > 0 else -20000.0 if x < 0 else 0.0)
            for i in fm:
                gain += value[i]
            for i in fo:
                gain -= value[i]
            rem -= 1
            if rem <= 0:
                x = lead + gain
                return gain + (2000.0 if x > 0 else -2000.0 if x < 0 else 0.0)
            if d >= depth:
                break
            om = self.plan(own, tr, rem, me, style)
            oo = self._model(model, own, tr, rem)
        P = self.p
        H = float(rem if rem < P["hmax"] else P["hmax"])
        w = P["w"] * (1.0 if rem >= 15 else rem / 15.0)
        s = float(gain)
        op = self.op
        for i in range(self.n):
            o = own[i]
            if o == me:
                if i in fm:
                    s += value[i] * H + w * tr[i]
                else:
                    s += w * 0.4 * tr[i]
            elif o == op:
                if i in fo:
                    s -= value[i] * H + w * tr[i]
                else:
                    s -= w * 0.4 * tr[i]
        return s

    # ------------------------------------------------------------------ 决策
    def act(self, msg):
        t0 = time.perf_counter()
        owner = msg["owner"]
        troops = msg["troops"]
        turn = msg["turn"]
        clock = msg.get("clock", 2.0)
        points = msg.get("points", [0, 0])
        P = self.p
        me = self.me
        op = self.op
        rem = self.T - turn
        lead = points[me] - points[op]
        ebase = self.ebase

        if clock < 0.35:
            # 时钟快用完了：只跑一遍最稳的启发式，别的都不算
            self.prev = None
            self.struck = False
            om = self.plan(owner, troops, rem, me, SAFE)
            return [[s, d, x] for (s, d), x in om.items() if x > 0]

        # 对手模型的在线打分：上一回合各模型预测的局面和实际局面差多少
        if self.prev is not None:
            pown, ptr, pom, pmods = self.prev
            for name, oo in pmods.items():
                own2, tr2, status, _, _ = self._sim(pown, ptr, pom, oo)
                e = 0.0
                if not status:
                    for i in range(self.n):
                        if own2[i] != owner[i]:
                            e += 2.0
                        elif tr2[i] != troops[i]:
                            e += 1.0
                self.err[name] = 0.7 * self.err[name] + e
        if self.struck:
            self.struck = False
            if owner[ebase] == op:
                self.defender += 1

        styles = self.styles
        first = []
        seen = {}
        for S in styles:
            om = self.plan(owner, troops, rem, me, S)
            key = tuple(sorted(om.items()))
            if key in seen:
                continue
            seen[key] = True
            first.append((S, om))

        # 兵临城下但不是必胜：对手上一回合没有回防才动手，而且没被守住过太多次
        S_adj = 0
        for a in self.adj[ebase]:
            if owner[a] == me:
                S_adj += troops[a]
        gamble = None
        if S_adj > troops[ebase]:
            sup = 0
            for a in self.adj[ebase]:
                if owner[a] == op:
                    sup += troops[a]
            if S_adj <= troops[ebase] + sup:
                if self.threat_turn == turn - 1 and self.defender < 2:
                    gamble = dict(first[0][1])
                    for a in self.adj[ebase]:
                        if owner[a] == me and troops[a] > 0:
                            for k in [k for k in gamble if k[0] == a]:
                                del gamble[k]
                            gamble[(a, ebase)] = troops[a]
                self.threat_turn = turn

        mods = {m: self._model(m, owner, troops, rem) for m in self.models}
        choice = first[0][1]
        if gamble is not None:
            choice = gamble
            self.struck = True
        elif len(first) > 1:
            # 时间：单回合上限 budget；剩余时钟少了就按「剩余时钟/剩余回合」收紧，再少就不推演
            budget = min(P["budget"], (clock - 0.5) / (rem + 1) * 0.9)
            deadline = t0 + budget
            # 模型权重
            mn = min(self.err.values())
            wts = {m: max(P["floor"], math.exp(-(self.err[m] - mn) / P["tau"])) for m in self.models}
            order = sorted(self.models, key=lambda m: -wts[m])
            depth = P["depth"]
            K = len(first)
            avg = [0.0] * K
            worst = [1e9] * K
            used = 0.0
            perf = time.perf_counter
            if budget > 0.0008:
                for m in order:
                    res = []
                    for k in range(K):
                        S, om = first[k]
                        res.append(self._rollout(owner, troops, om, mods[m], S, m, depth, rem, lead))
                        if perf() > deadline:
                            break
                    if len(res) < K:
                        if used == 0.0:
                            K = len(res)        # 第一个模型都没算完：只在算过的候选里挑
                        else:
                            break               # 后面的模型没算完：这一批作废
                    for k in range(K):
                        r = res[k]
                        avg[k] += wts[m] * r
                        if r < worst[k]:
                            worst[k] = r
                    used += wts[m]
                    if perf() > deadline:
                        break
            lam = P["lam"]
            best = 0
            if used > 0.0:
                bs = avg[0] / used + lam * worst[0]
                for k in range(1, K):
                    sc = avg[k] / used + lam * worst[k]
                    if sc > bs + 1e-9:
                        bs = sc
                        best = k
            else:
                used = 1.0
            choice = first[best][1]
            if self.debug is not None:
                self.debug.append((turn, dict(self.err), order,
                                   [(first[k][0], round(avg[k] / used, 1), round(worst[k], 1)) for k in range(K)],
                                   best))

        self.prev = (list(owner), list(troops), choice, mods)
        return [[s, d, x] for (s, d), x in choice.items() if x > 0]


def main():
    bot = None
    out = sys.stdout
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
        except ValueError:
            continue
        kind = msg.get("type")
        if kind == "init":
            try:
                bot = Bot(msg)
            except Exception:
                bot = None
            out.write('{"ready": true}\n')
            out.flush()
        elif kind == "turn":
            try:
                orders = bot.act(msg) if bot else []
            except Exception:
                orders = []
            out.write(json.dumps({"orders": orders}) + "\n")
            out.flush()
        else:
            break


if __name__ == "__main__":
    main()
