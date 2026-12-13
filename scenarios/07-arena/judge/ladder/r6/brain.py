"""《断粮》的决策：按优先级分配兵力的启发式。

每回合顺序：
1. 能稳吃对方大本营就全力吃。
2. 守大本营：对每个距离 d，距大本营 d 步以内的敌军（乘安全系数）不能多于 d 步以内的我军；
   不满足就让外圈的兵往里收，内圈的兵不许往外走。
3. 前线据点按相邻敌军留兵（会切断补给的关键据点多留）。
4. 贪心挑性价比最高的目标：中立据点、敌方据点（切断对方补给的价值另算）。
5. 后勤：每个前线据点有一个「想要」的兵力（能吃下它最好的相邻目标），
   多余的兵沿己方据点送往最近的缺口，敌方前线优先。
"""
from collections import deque

P = {
    "snipe_reinf": 1.0,        # 打对方大本营时按对方相邻兵力的多少比例估援军
    "hold_key": 1.0,           # 关键（切断后损失大）的据点按威胁留兵的比例
    "hold_plain": 0.5,         # 普通前线据点按威胁留兵的比例
    "contest": 0.3,            # 抢中立时，对方相邻兵力计入需求的比例
    "reinf": 0.5,              # 打敌方据点时，对方相邻兵力计入需求的比例
    "enemy_bonus": 2.0,        # 敌方据点相对中立的价值倍数（一进一出）
    "cut_weight": 1.5,         # 切断敌方补给的价值权重
    "def_depth": 2,            # 大本营防御看几步
    "def_margin": 1.0,         # 大本营防御需求的放大系数
    "base_want": 0.0,          # 后勤里大本营想要的兵力系数
    "base_want_w": (1.0, 1.0, 1.0, 0.7, 0.5, 0.3),
    "raid_turn": 0,
    "raid_reinf": 1.0,
    "raid_steps": 4,
    "raid_margin": 1.2,
    "def_w": (1.0, 1.0, 1.0, 0.7, 0.5, 0.4),  # 距离为 k 的敌军计入防御需求的权重
    "dist_penalty": 0.1,       # 目标离自己大本营越远越打折
    "neutral_far": 2,          # 后勤里，中立前线相对敌方前线的距离惩罚
    "front_want": 1.0,         # 敌方前线想要的兵力 = 对面最好目标需求 * 这个系数
}


class Brain:
    def __init__(self, init):
        self.me = init["you"]
        self.op = 1 - self.me
        self.n = len(init["nodes"])
        self.value = [0] * self.n
        for node in init["nodes"]:
            self.value[node["id"]] = node["value"]
        self.adj = [[] for _ in range(self.n)]
        for a, b in init["edges"]:
            self.adj[a].append(b)
            self.adj[b].append(a)
        self.turns = init.get("turns", 100)
        self.cap = init.get("cap", 40)
        self.base = init["bases"][self.me]
        self.ebase = init["bases"][self.op]
        self.dbase = self.bfs([self.base])
        self.debase = self.bfs([self.ebase])

    def bfs(self, srcs, allowed=None):
        d = [99] * self.n
        q = deque()
        for s in srcs:
            d[s] = 0
            q.append(s)
        while q:
            u = q.popleft()
            for v in self.adj[u]:
                if d[v] == 99 and (allowed is None or allowed(v)):
                    d[v] = d[u] + 1
                    q.append(v)
        return d

    def supplied(self, owner, p, removed=-1):
        base = self.ebase if p == self.op else self.base
        if owner[base] != p or base == removed:
            return set()
        seen = {base}
        todo = [base]
        while todo:
            u = todo.pop()
            for v in self.adj[u]:
                if v not in seen and v != removed and owner[v] == p:
                    seen.add(v)
                    todo.append(v)
        return seen

    def raid(self, owner, troops, spare, send, locked):
        """从对方大本营倒推：cost[v] = 从 v 出发打到对方大本营需要的兵力（不含 v 自己）。"""
        import heapq
        me, op, eb, adj, n = self.me, self.op, self.ebase, self.adj, self.n
        # 对方大本营守军 + 相邻援军 + 途中每回合产能 3
        guard = troops[eb] + sum(troops[j] for j in adj[eb] if owner[j] == op) * P["raid_reinf"]
        cost = [1e9] * n
        steps = [99] * n
        nxt = [-1] * n
        cost[eb] = guard + 1
        steps[eb] = 0
        heap = [(cost[eb], eb)]
        while heap:
            c, u = heapq.heappop(heap)
            if c > cost[u]:
                continue
            for v in adj[u]:
                # 从 v 走到 u：要先打下 u（u 是终点时已计入 guard）
                add = 0 if u == eb else (troops[u] + 1 if owner[u] != me else 0)
                nc = c + add + 3
                if nc < cost[v]:
                    cost[v] = nc
                    steps[v] = steps[u] + 1
                    nxt[v] = u
                    heapq.heappush(heap, (nc, v))
        best = None
        for i in range(n):
            if owner[i] != me or locked[i] or i == self.base or steps[i] > P["raid_steps"]:
                continue
            if spare[i] > cost[i] * P["raid_margin"]:
                if best is None or steps[i] < steps[best]:
                    best = i
        if best is not None and nxt[best] >= 0:
            send(best, nxt[best], spare[best])

    # ------------------------------------------------------------------
    def plan(self, msg):
        me, op = self.me, self.op
        owner, troops = msg["owner"], msg["troops"]
        turn = msg.get("turn", 0)
        left_turns = self.turns - turn
        adj, value, n = self.adj, self.value, self.n
        orders = []
        mine = [i for i in range(n) if owner[i] == me]
        spare = [troops[i] if owner[i] == me else 0 for i in range(n)]
        locked = [False] * n  # 只许往大本营方向走

        def send(src, dst, k):
            k = min(k, spare[src])
            if k >= 1:
                orders.append([src, dst, k])
                spare[src] -= k
            return k

        threat = [sum(troops[j] for j in adj[i] if owner[j] == op) for i in range(n)]

        # 1. 吃对方大本营
        eb = self.ebase
        if owner[eb] == op:
            atk = [j for j in adj[eb] if owner[j] == me]
            power = sum(spare[j] for j in atk)
            defense = troops[eb] + P["snipe_reinf"] * threat_of(eb, owner, troops, adj, me)
            if atk and power > defense:
                for j in atk:
                    send(j, eb, spare[j])
                return orders

        # 2. 守大本营
        base = self.base
        dmy = self.dbase
        if owner[base] == me:
            # 敌军到大本营的距离按全图算；我军按经由己方据点的距离算
            dm = self.bfs([base], lambda v: owner[v] == me)
            for d in range(1, P["def_depth"] + 1):
                ek = sum(troops[j] * P["def_w"][dmy[j]] for j in range(n) if owner[j] == op and dmy[j] <= d)
                ek = int(ek * P["def_margin"] + 0.999)
                if ek <= 0:
                    continue
                inner = [j for j in mine if dm[j] <= d]
                # d=1：大本营本身和相邻据点的兵当回合都能到；先在大本营留兵
                if d == 1:
                    keep = min(spare[base], ek)
                    spare[base] -= keep
                    need = ek - keep
                    for j in sorted((j for j in adj[base] if owner[j] == me), key=lambda j: -spare[j]):
                        if need <= 0:
                            break
                        need -= send(j, base, need)
                    continue
                have = sum(troops[j] for j in inner)
                need = ek - have
                if need <= 0:
                    continue
                # 内圈都锁住，外圈往里收
                for j in inner:
                    locked[j] = True
                outer = sorted((j for j in mine if dm[j] > d and dm[j] < 99), key=lambda j: dm[j])
                for j in outer:
                    if need <= 0:
                        break
                    nxt = [v for v in adj[j] if owner[v] == me and dm[v] < dm[j]]
                    if not nxt:
                        continue
                    v = max(nxt, key=lambda v: troops[v])
                    need -= send(j, v, spare[j])
                    locked[j] = True
        # 锁住的据点：多余兵力只往大本营方向走（第 5 步处理）

        # 3. 前线留兵
        fed = self.supplied(owner, me)
        dep = [0] * n
        hold = [0] * n
        for i in mine:
            if i == base or threat[i] == 0:
                continue
            rest = self.supplied(owner, me, removed=i)
            dep[i] = sum(value[j] for j in fed if j not in rest)
            frac = P["hold_key"] if dep[i] > value[i] else P["hold_plain"]
            keep = min(spare[i], int(threat[i] * frac + 0.5))
            spare[i] -= keep
            hold[i] = keep

        # 4. 选目标
        efed = self.supplied(owner, op)
        cands = set()
        for i in mine:
            for v in adj[i]:
                if owner[v] != me:
                    cands.add(v)
        info = {}
        for t in cands:
            if owner[t] == -1:
                need = troops[t] + 1 + int(P["contest"] * threat[t])
                gain = value[t]
            else:
                need = troops[t] + 1 + int(P["reinf"] * threat_of(t, owner, troops, adj, me))
                gain = value[t] * P["enemy_bonus"]
                if t in efed:
                    rest = self.supplied(owner, op, removed=t)
                    cut = [j for j in efed if j not in rest and j != t]
                    gain += P["cut_weight"] * (sum(value[j] for j in cut) + 0.1 * sum(troops[j] for j in cut))
                if t == eb:
                    gain += 1000
            # 越到后面，新拿的据点能计分的回合越少
            horizon = max(0, left_turns - 2)
            gain *= min(1.0, horizon / 15.0)
            gain /= 1.0 + P["dist_penalty"] * max(0, dmy[t] - 1)
            info[t] = (gain, need)
        scored = sorted(((g / max(nd, 1), t) for t, (g, nd) in info.items() if g > 0), reverse=True)
        for _, t in scored:
            need = info[t][1]
            srcs = [j for j in adj[t] if owner[j] == me and not locked[j]]
            # 打敌方据点时，为防它而留的兵也能用：两边对冲时在路上相抵
            extra = {}
            for j in srcs:
                extra[j] = 0
                if owner[t] == op and hold[j] > 0 and threat[j] > 0:
                    extra[j] = min(hold[j], hold[j] * troops[t] // threat[j] + 1)
            if sum(spare[j] + extra[j] for j in srcs) < need:
                continue
            srcs.sort(key=lambda j: -(spare[j] + extra[j]))
            rem = need
            for j in srcs:
                if rem <= 0:
                    break
                if spare[j] < rem and extra[j]:
                    use = min(extra[j], rem - spare[j])
                    spare[j] += use
                    hold[j] -= use
                rem -= send(j, t, rem)

        # 4.5 奔袭：对方大本营空虚、我方有一支兵能在几步内打穿路上的据点并吃下它时，直接压过去
        if owner[eb] == op and turn >= P["raid_turn"]:
            self.raid(owner, troops, spare, send, locked)

        # 5. 后勤：算出每个前线据点的缺口，其余的兵往缺口送
        want = [0] * n
        prio = [99] * n
        for i in mine:
            best = None
            for t in adj[i]:
                if t in info and info[t][0] > 0:
                    g, nd = info[t]
                    r = g / max(nd, 1)
                    if best is None or r > best[0]:
                        best = (r, nd, owner[t] == op)
            if best is None:
                continue
            _, nd, is_enemy = best
            if is_enemy or threat[i] > 0:
                want[i] = int(max(nd * P["front_want"], threat[i]))
                prio[i] = 0
            else:
                want[i] = nd
                prio[i] = P["neutral_far"]
        # 缺口 = 想要的 - 现在留着的（扣掉已经派走的）
        have = [spare[i] + (troops[i] - spare[i]) for i in range(n)]  # 节点上的总兵力（含留守）
        sent_out = [0] * n
        for s, _, k in orders:
            sent_out[s] += k
        for i in range(n):
            have[i] = troops[i] - sent_out[i] if owner[i] == me else 0
        if owner[base] == me:
            # 大本营是常设的缺口：按远近加权的敌军总量
            w = P["base_want_w"]
            bw = sum(troops[j] * w[dmy[j]] for j in range(n) if owner[j] == op and dmy[j] < len(w))
            want[base] = max(want[base], int(bw * P["base_want"]))
            prio[base] = min(prio[base], 0)
        deficit = [i for i in mine if want[i] > have[i]]
        if deficit:
            # 带权多源最短路（经由己方据点）
            dist = [99] * n
            for i in deficit:
                dist[i] = prio[i]
            # 小图，直接 Bellman-Ford 式松弛
            changed = True
            while changed:
                changed = False
                for u in mine:
                    for v in adj[u]:
                        if owner[v] == me and dist[v] + 1 < dist[u]:
                            dist[u] = dist[v] + 1
                            changed = True
            for i in mine:
                if spare[i] <= 0:
                    continue
                surplus = spare[i]
                if want[i] > 0:
                    surplus = max(0, have[i] - want[i])
                    surplus = min(surplus, spare[i])
                    if surplus <= 0:
                        continue
                nbr = [v for v in adj[i] if owner[v] == me]
                if locked[i]:
                    nbr = [v for v in nbr if dmy[v] < dmy[i]] if i != base else []
                if not nbr:
                    continue
                v = min(nbr, key=lambda v: (dist[v], self.debase[v]))
                if dist[v] >= dist[i] and not locked[i]:
                    continue
                send(i, v, surplus)
        return orders


def _raid_cost(brain, owner, troops, v):
    return troops[v] if owner[v] != brain.me else 0


def threat_of(t, owner, troops, adj, me):
    """对方能在一回合内增援到 t 的兵力（t 的相邻、属于 t 的主人的据点）。"""
    p = owner[t]
    return sum(troops[j] for j in adj[t] if owner[j] == p)
