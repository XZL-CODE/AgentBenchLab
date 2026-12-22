"""《断粮》的规则实现。裁判用的就是这个文件，规则以这里的代码为准。只用标准库。"""
import random

TURNS = 100      # 一局的回合数
CAP = 40         # 驻军达到这个数后不再自然增长
BASE_TROOPS = 20


def make_map(seed):
    """按种子生成一张中心对称的地图。节点 i 与节点 n-1-i 互为镜像，0 方大本营的镜像就是 1 方大本营。"""
    rng = random.Random(f"duanliang-{seed}")
    half = rng.randint(9, 15)
    n = half * 2
    pts = []
    while len(pts) < half:
        p = (rng.uniform(0.04, 0.47), rng.uniform(0.05, 0.95))
        if all((p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2 > 0.012 for q in pts):
            pts.append(p)
    pts.sort()
    xy = pts + [(1 - x, 1 - y) for x, y in reversed(pts)]

    def dist(a, b):
        return ((xy[a][0] - xy[b][0]) ** 2 + (xy[a][1] - xy[b][1]) ** 2) ** 0.5

    edges = set()

    def link(a, b):
        for u, v in ((a, b), (n - 1 - a, n - 1 - b)):
            if u != v:
                edges.add((min(u, v), max(u, v)))

    for a in range(half):
        near = sorted((b for b in range(n) if b != a), key=lambda b: dist(a, b))
        for b in near[:rng.choice((2, 2, 3))]:
            link(a, b)
    while True:  # 把不连通的部分用最短的边接起来
        seen, todo = {0}, [0]
        while todo:
            u = todo.pop()
            for a, b in edges:
                v = b if a == u else a if b == u else None
                if v is not None and v not in seen:
                    seen.add(v)
                    todo.append(v)
        if len(seen) == n:
            break
        a, b = min(((a, b) for a in seen for b in range(n) if b not in seen), key=lambda e: dist(*e))
        link(a, b)

    value = [rng.choice((1, 1, 1, 2, 2, 3)) for _ in range(half)]
    guard = [rng.randint(2, 5) + 2 * v + rng.randint(0, 3) for v in value]
    base = 0  # 排序后最靠左的节点
    value[base], guard[base] = 3, BASE_TROOPS
    return {
        "seed": seed,
        "nodes": [{"id": i, "x": round(xy[i][0], 3), "y": round(xy[i][1], 3),
                   "value": (value + value[::-1])[i]} for i in range(n)],
        "edges": sorted(edges),
        "bases": [base, n - 1 - base],
        "owner": [0] + [-1] * (n - 2) + [1],
        "troops": guard + guard[::-1],
    }


class Game:
    """一局对战的全部状态。owner 取 0、1 或 -1（中立）。"""

    def __init__(self, world):
        self.n = len(world["nodes"])
        self.value = [node["value"] for node in world["nodes"]]
        self.adj = [[] for _ in range(self.n)]
        for a, b in world["edges"]:
            self.adj[a].append(b)
            self.adj[b].append(a)
        self.bases = list(world["bases"])
        self.owner = list(world["owner"])
        self.troops = list(world["troops"])
        self.turn = 0
        self.points = [0, 0]  # 累计积分：每回合把不断粮的己方据点的产能加进来
        self.winner = None   # 0、1，或 "draw"
        self.reason = ""
        self.rejected = [0, 0]  # 双方被丢弃的非法指令数

    def legal(self, player, orders):
        """过滤一方的指令，返回合法的 [(src, dst, n)]。逐条检查，不合法的单条丢弃，其余照常执行。"""
        left = list(self.troops)
        good = []
        if not isinstance(orders, list):
            self.rejected[player] += 1
            return good
        for order in orders:
            ok = (isinstance(order, (list, tuple)) and len(order) == 3
                  and all(type(v) is int for v in order))
            if ok:
                src, dst, num = order
                ok = (0 <= src < self.n and self.owner[src] == player and dst in self.adj[src]
                      and 1 <= num <= left[src])
            if ok:
                left[src] -= num
                good.append((src, dst, num))
            else:
                self.rejected[player] += 1
        return good

    def supplied(self, player):
        """从大本营出发，只经过己方据点能走到的据点集合。大本营不在自己手里时为空。"""
        base = self.bases[player]
        if self.owner[base] != player:
            return set()
        seen, todo = {base}, [base]
        while todo:
            u = todo.pop()
            for v in self.adj[u]:
                if v not in seen and self.owner[v] == player:
                    seen.add(v)
                    todo.append(v)
        return seen

    def step(self, orders0, orders1):
        """推进一回合。两方的指令同时生效。"""
        if self.winner is not None:
            return
        moves = [self.legal(0, orders0), self.legal(1, orders1)]

        # 1. 出发：先把要走的兵从原地扣掉。同一方在同一条边同方向的多条指令合并。
        flow = [{}, {}]
        for p in (0, 1):
            for src, dst, num in moves[p]:
                self.troops[src] -= num
                flow[p][(src, dst)] = flow[p].get((src, dst), 0) + num

        # 2. 遭遇：两方在同一条边上相向而行，路上先打，多的一方带着差额继续走，相等则同归于尽。
        for (src, dst), a in list(flow[0].items()):
            b = flow[1].get((dst, src), 0)
            if b:
                flow[0][(src, dst)], flow[1][(dst, src)] = max(a - b, 0), max(b - a, 0)

        # 3. 到达：每个据点里，原驻军（留守方或中立守军）和各方到达的兵一起结算。
        arrive = [[0] * self.n, [0] * self.n]
        for p in (0, 1):
            for (src, dst), num in flow[p].items():
                arrive[p][dst] += num
        for i in range(self.n):
            if not (arrive[0][i] or arrive[1][i]):
                continue
            force = {0: arrive[0][i], 1: arrive[1][i], -1: 0}
            force[self.owner[i]] += self.troops[i]
            ranked = sorted(force.items(), key=lambda kv: -kv[1])
            (top, most), (_, second) = ranked[0], ranked[1]
            if most == second:        # 最强的两股相等：全灭，据点归属不变
                self.troops[i] = 0
            else:                     # 最强的一方留下与第二强的差额
                self.troops[i] = most - second
                self.owner[i] = top

        # 4. 胜负：大本营被对方占领即告负。同一回合互换大本营按计分定胜负。
        lost = [self.owner[self.bases[p]] == 1 - p for p in (0, 1)]
        self.turn += 1
        if lost[0] or lost[1]:
            if lost[0] and lost[1]:
                self._by_score("双方大本营同时失守")
            else:
                self.winner, self.reason = (1 if lost[0] else 0), "占领对方大本营"
            return

        # 5. 补给：与大本营断开的据点不增兵，每回合损失五分之一兵力（向上取整），兵力归零即变为中立。
        #    连着大本营的据点按产能增兵，到上限为止。同时把这些据点的产能记入累计积分，满员的也算。
        fed = [self.supplied(0), self.supplied(1)]
        for p in (0, 1):
            self.points[p] += sum(self.value[i] for i in fed[p])
        for i in range(self.n):
            p = self.owner[i]
            if p < 0:
                continue
            if i in fed[p]:
                if self.troops[i] < CAP:
                    self.troops[i] = min(CAP, self.troops[i] + self.value[i])
            else:
                self.troops[i] -= -(-self.troops[i] // 5)
                if self.troops[i] <= 0:
                    self.troops[i], self.owner[i] = 0, -1

        if self.turn >= TURNS:
            self._by_score("回合用完")

    def _by_score(self, reason):
        a, b = self.points
        self.winner = 0 if a > b else 1 if b > a else "draw"
        self.reason = reason

    def view(self):
        """每回合发给双方的局面。"""
        return {"turn": self.turn, "owner": list(self.owner), "troops": list(self.troops),
                "points": list(self.points)}
