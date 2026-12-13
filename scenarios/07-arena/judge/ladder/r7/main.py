"""《断粮》bot v2：若干启发式方案 + 内置规则模拟的一回合矩阵博弈（我方极大化、敌方极小化的最坏情况）。"""
from collections import deque
import json
import sys

INF = 10 ** 9
CAP = 40
BIG = 10 ** 6

# 启发式方案的参数组合。r：防守预留系数；beta：敌方增援估计权重；margin：进攻时多出的兵
VARIANTS = [
    {"r": 0.0, "beta": 1.0, "margin": 1},
    {"r": 0.0, "beta": 0.0, "margin": 1},
    {"r": 0.5, "beta": 1.0, "margin": 1},
    {"r": 0.0, "beta": 1.0, "margin": 3},
]
VAL_W = 6.0
BASE_W = 1000.0
W_INC = 4.0      # 收入差在局面评估中的权重（每回合的收入差折算成未来积分）
W_MAT = 0.05     # 兵力差的权重
HORIZON = 8      # 收入差向未来折算的回合数

me = 0
enemy = 1
n = 0
adj = []
value = []
bases = [0, 0]
turns = 100


def supplied(owner, player):
    base = bases[player]
    if owner[base] != player:
        return set()
    seen, todo = {base}, [base]
    while todo:
        u = todo.pop()
        for v in adj[u]:
            if v not in seen and owner[v] == player:
                seen.add(v)
                todo.append(v)
    return seen


def plan(owner, troops, turn, who, params):
    """who 一方的一套启发式指令。"""
    opp = 1 - who
    mine = [owner[i] == who for i in range(n)]
    inc = [sum(troops[w] for w in adj[v] if owner[w] == opp) for v in range(n)]

    dfront = [INF] * n
    todo = deque()
    for i in range(n):
        if not mine[i]:
            dfront[i] = 0
            todo.append(i)
    while todo:
        u = todo.popleft()
        for v in adj[u]:
            if dfront[v] == INF:
                dfront[v] = dfront[u] + 1
                todo.append(v)

    free = [0] * n
    for u in range(n):
        if mine[u]:
            reserve = int(params["r"] * inc[u] + 0.999) + 1 if inc[u] > 0 else 0
            free[u] = max(0, troops[u] - reserve)

    orders = []
    targets = []
    for v in range(n):
        if mine[v]:
            continue
        if not any(mine[u] and free[u] > 0 for u in adj[v]):
            continue
        needed = int(troops[v] + params["beta"] * inc[v] + params["margin"] + 0.999)
        if owner[v] == opp and v == bases[opp]:
            gain = BASE_W
        else:
            gain = value[v] * VAL_W
        targets.append((gain / needed, v, needed))
    targets.sort(reverse=True)

    committed = set()
    for _, v, needed in targets:
        if v in committed:
            continue
        srcs = sorted((u for u in adj[v] if mine[u] and free[u] > 0), key=lambda u: -free[u])
        if sum(free[u] for u in srcs) < needed:
            continue
        rem = needed
        for u in srcs:
            if rem <= 0:
                break
            take = min(free[u], rem)
            orders.append([u, v, take])
            free[u] -= take
            rem -= take
        committed.add(v)

    # 后方集结：把剩余可动的兵往前线方向送
    for u in range(n):
        if not mine[u] or free[u] <= 0 or dfront[u] <= 1:
            continue
        best = None
        for w in adj[u]:
            if mine[w] and dfront[w] < dfront[u]:
                if best is None or dfront[w] < dfront[best]:
                    best = w
        if best is not None:
            orders.append([u, best, free[u]])
            free[u] = 0
    return orders


def simulate(owner, troops, orders0, orders1, points):
    """与 engine.Game.step 同样的一回合结算（指令已合法）。返回 (owner, troops, points, winner)。"""
    owner = list(owner)
    troops = list(troops)
    points = list(points)
    flow = [{}, {}]
    for p, orders in ((0, orders0), (1, orders1)):
        for src, dst, num in orders:
            troops[src] -= num
            flow[p][(src, dst)] = flow[p].get((src, dst), 0) + num
    for (src, dst), a in list(flow[0].items()):
        b = flow[1].get((dst, src), 0)
        if b:
            flow[0][(src, dst)] = max(a - b, 0)
            flow[1][(dst, src)] = max(b - a, 0)
    arrive = [[0] * n, [0] * n]
    for p in (0, 1):
        for (src, dst), num in flow[p].items():
            arrive[p][dst] += num
    for i in range(n):
        if not (arrive[0][i] or arrive[1][i]):
            continue
        force = {0: arrive[0][i], 1: arrive[1][i], -1: 0}
        force[owner[i]] += troops[i]
        ranked = sorted(force.items(), key=lambda kv: -kv[1])
        (top, most), (_, second) = ranked[0], ranked[1]
        if most == second:
            troops[i] = 0
        else:
            troops[i] = most - second
            owner[i] = top
    lost = [owner[bases[p]] == 1 - p for p in (0, 1)]
    if lost[0] or lost[1]:
        if lost[0] and lost[1]:
            a, b = points
            return owner, troops, points, (0 if a > b else 1 if b > a else "draw")
        return owner, troops, points, (1 if lost[0] else 0)
    fed = [supplied(owner, 0), supplied(owner, 1)]
    for p in (0, 1):
        points[p] += sum(value[i] for i in fed[p])
    for i in range(n):
        p = owner[i]
        if p < 0:
            continue
        if i in fed[p]:
            if troops[i] < CAP:
                troops[i] = min(CAP, troops[i] + value[i])
        else:
            troops[i] -= -(-troops[i] // 5)
            if troops[i] <= 0:
                troops[i], owner[i] = 0, -1
    return owner, troops, points, None


def evaluate(owner, troops, points, winner, who, turn):
    """从 who 的角度给局面打分。"""
    opp = 1 - who
    if winner is not None:
        if winner == "draw":
            return 0.0
        return BIG if winner == who else -BIG
    fed_me = supplied(owner, who)
    fed_op = supplied(owner, opp)
    inc_me = sum(value[i] for i in fed_me)
    inc_op = sum(value[i] for i in fed_op)
    tot_me = sum(troops[i] for i in range(n) if owner[i] == who)
    tot_op = sum(troops[i] for i in range(n) if owner[i] == opp)
    left = max(1, min(HORIZON, turns - turn))
    return ((points[who] - points[opp])
            + W_INC * left * (inc_me - inc_op) / HORIZON
            + W_MAT * (tot_me - tot_op))


def decide(msg):
    owner = msg["owner"]
    troops = msg["troops"]
    turn = msg["turn"]
    points = msg["points"]
    mine_plans = [plan(owner, troops, turn, me, p) for p in VARIANTS]
    opp_plans = [plan(owner, troops, turn, enemy, p) for p in VARIANTS]
    best, best_val = None, None
    for i, mp in enumerate(mine_plans):
        worst = None
        for op in opp_plans:
            if me == 0:
                o, t, pts, w = simulate(owner, troops, mp, op, points)
            else:
                o, t, pts, w = simulate(owner, troops, op, mp, points)
            v = evaluate(o, t, pts, w, me, turn)
            worst = v if worst is None else min(worst, v)
        if best_val is None or worst > best_val:
            best, best_val = mp, worst
    return best


def main():
    global me, enemy, n, adj, value, bases, turns
    for line in sys.stdin:
        msg = json.loads(line)
        if msg["type"] == "init":
            turns = msg["turns"]
            me = msg["you"]
            enemy = 1 - me
            n = len(msg["nodes"])
            adj = [[] for _ in range(n)]
            for a, b in msg["edges"]:
                adj[a].append(b)
                adj[b].append(a)
            value = [node["value"] for node in msg["nodes"]]
            bases = list(msg["bases"])
            print(json.dumps({"ready": True}), flush=True)
        elif msg["type"] == "turn":
            print(json.dumps({"orders": decide(msg)}), flush=True)
        else:
            break


if __name__ == "__main__":
    main()
