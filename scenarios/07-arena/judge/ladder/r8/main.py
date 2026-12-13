"""断粮 bot：扩张 + 前线集结 + 基地防守 + 择机斩首。"""
from collections import deque
import json
import sys

adj = {}
value = {}
me = 0
base_me = base_en = 0
CAP = 40
P = dict(cw=0.0, rk=1.3, rk2=1.0, rmin=1, gv=3.0, eb=4.0, bp=0.3, co=3.0, pv=1.5, pe=3.0, pt=0.25, am=0, rq=0.6)


def bfs(srcs, ok=None):
    d = {s: 0 for s in srcs}
    q = deque(srcs)
    while q:
        u = q.popleft()
        for v in adj[u]:
            if v not in d and (ok is None or ok(v)):
                d[v] = d[u] + 1
                q.append(v)
    return d


def plan(owner, troops, turn, P):
    en = 1 - me
    avail = {}
    # 威胁：邻接敌兵
    def threat(i):
        return sum(troops[v] for v in adj[i] if owner[v] == en)
    mine = [i for i in adj if owner[i] == me]
    reserve = {}
    d1 = {}
    for i in mine:
        t = threat(i)
        t2 = 0
        for v in adj[i]:
            if owner[v] != en:
                t2 += sum(troops[w] for w in adj[v] if owner[w] == en and w != i)
        if i == base_me:
            r = int(t + 1 + 0.7 * t2) if (t or t2) else 0
            r = max(r, 0)
        else:
            r = int(t * P['rq'])
        reserve[i] = min(r, troops[i])
        avail[i] = troops[i] - reserve[i]
    # 集结：势能下降方向推进，内部据点把余兵送往最有价值的前线
    pot = {}
    for t in adj:
        if owner[t] == me:
            continue
        g = value[t] * P['pv'] + (P['pe'] if owner[t] == en else 0) + (60 if t == base_en else 0)
        pot[t] = P['pt'] * troops[t] - g
    for _ in range(len(adj)):
        ch = False
        for u in adj:
            if u in pot and owner[u] != me:
                continue
            best = min((pot[v] + 1.0 for v in adj[u] if v in pot), default=None)
            if best is not None and (u not in pot or best < pot[u] - 1e-9):
                pot[u] = best
                ch = True
        if not ch:
            break
    orders = []

    d_en = bfs([base_en])
    # 候选目标
    targets = []
    for t in adj:
        if owner[t] == me:
            continue
        srcs = [s for s in adj[t] if owner[s] == me]
        if not srcs:
            continue
        if owner[t] == en:
            need = troops[t] + value[t] + 1 + P['am']
            if t == base_en:
                need = troops[t] + value[t] + 2
        else:
            need = troops[t] + 1
        total = sum(avail[s] for s in srcs)
        if total < need:
            continue
        gain = value[t] * P['gv'] + (P['eb'] if owner[t] == en else 0)
        if t == base_en:
            gain += 1000
        # 靠近敌方大本营的更好
        gain += (10 - d_en.get(t, 10)) * P['bp']
        if owner[t] == en and t != base_en and P['cw'] > 0:
            seen = {base_en}
            todo = [base_en]
            while todo:
                u = todo.pop()
                for v in adj[u]:
                    if v != t and v not in seen and owner[v] == en:
                        seen.add(v)
                        todo.append(v)
            gain += P['cw'] * sum(value[v] for v in adj if owner[v] == en and v != t and v not in seen)
        targets.append((gain / (need + P['co']), t, need, srcs))
    targets.sort(reverse=True)
    left = dict(avail)
    pre = []
    for i in sorted(mine, key=lambda i: (i != base_me, -value[i])):
        T = threat(i)
        if not T or (i != base_me and value[i] < P['rmin']):
            continue
        need = int(T * (P['rk'] if i == base_me else P['rk2'])) + 1 - troops[i]
        for s in sorted(adj[i], key=lambda s: -left.get(s, 0)):
            if need <= 0:
                break
            if owner[s] == me and left.get(s, 0) > 0:
                k = min(left[s], need)
                pre.append([s, i, k])
                left[s] -= k
                need -= k
    captured = set()
    orders.extend(pre)
    for _, t, need, srcs in targets:
        if sum(left[s] for s in srcs) < need:
            continue
        captured.add(t)
        srcs = sorted(srcs, key=lambda s: -left[s])
        rem = need
        for s in srcs:
            if rem <= 0:
                break
            k = min(left[s], rem)
            if k > 0:
                orders.append([s, t, k])
                left[s] -= k
                rem -= k
    for _, t, need, srcs in targets:
        pass
    for i in mine:
        k = left[i]
        if k <= 0:
            continue
        got = [t for t in adj[i] if t in captured]
        if got:
            t = min(got, key=lambda t: pot[t])
            if k > 0:
                orders.append([i, t, k])
                left[i] = 0
    for i in mine:
        k = left[i]
        if k <= 0 or any(owner[v] != me for v in adj[i]):
            continue
        cand = [v for v in adj[i] if owner[v] == me and v in pot]
        if not cand:
            continue
        v = min(cand, key=lambda v: pot[v])
        if pot[v] < pot.get(i, 99):
            orders.append([i, v, k])
    return orders

def supplied(owner, who, base):
    if owner[base] != who:
        return set()
    seen = {base}
    todo = [base]
    while todo:
        u = todo.pop()
        for v in adj[u]:
            if v not in seen and owner[v] == who:
                seen.add(v)
                todo.append(v)
    return seen


def sim(owner, troops, o_me, o_en):
    """推进一回合（与 engine.Game.step 一致），返回 (owner, troops, 结果)，结果 1 我方占领敌基地，-1 反之，0 无。"""
    owner = list(owner)
    troops = list(troops)
    n = len(owner)
    me_, en_ = me, 1 - me
    flow = {me_: {}, en_: {}}
    for who, orders in ((me_, o_me), (en_, o_en)):
        left = list(troops)
        for src, dst, k in orders:
            if owner[src] == who and dst in adj[src] and 1 <= k <= left[src]:
                left[src] -= k
                troops[src] -= k
                flow[who][(src, dst)] = flow[who].get((src, dst), 0) + k
    for (src, dst), a in list(flow[me_].items()):
        b = flow[en_].get((dst, src), 0)
        if b:
            flow[me_][(src, dst)], flow[en_][(dst, src)] = max(a - b, 0), max(b - a, 0)
    arrive = {me_: [0] * n, en_: [0] * n}
    for who in (me_, en_):
        for (src, dst), k in flow[who].items():
            arrive[who][dst] += k
    for i in range(n):
        a0, a1 = arrive[me_][i], arrive[en_][i]
        if not (a0 or a1):
            continue
        force = {me_: a0, en_: a1, -1: 0}
        force[owner[i]] += troops[i]
        ranked = sorted(force.items(), key=lambda kv: -kv[1])
        (top, most), (_, second) = ranked[0], ranked[1]
        if most == second:
            troops[i] = 0
        else:
            troops[i] = most - second
            owner[i] = top
    lm = owner[base_me] == en_
    le = owner[base_en] == me_
    if lm or le:
        return owner, troops, (0 if (lm and le) else (1 if le else -1))
    for who, base in ((me_, base_me), (en_, base_en)):
        fed = supplied(owner, who, base)
        for i in range(n):
            if owner[i] != who:
                continue
            if i in fed:
                if troops[i] < CAP:
                    troops[i] = min(CAP, troops[i] + value[i])
            else:
                troops[i] -= -(-troops[i] // 5)
                if troops[i] <= 0:
                    troops[i], owner[i] = 0, -1
    return owner, troops, 0


def exploit(owner, troops, o_me):
    """敌方的最坏应对：在我方指令执行后，用相邻的兵力逐个夺取最值钱、守不住的据点。"""
    en = 1 - me
    # 我方执行后的驻军（含自己人到达）
    rem = list(troops)
    inc = [0] * len(troops)
    for s_, d_, k in o_me:
        rem[s_] -= k
        inc[d_] += k
    avail = {i: troops[i] for i in adj if owner[i] == en}
    orders = []
    targets = [i for i in adj if owner[i] == me]
    targets.sort(key=lambda i: -(1000 if i == base_me else value[i] * 3))
    for t in targets:
        defend = rem[t] + inc[t]
        # 反向相遇也会消耗进攻者，保守忽略
        srcs = sorted((v for v in adj[t] if v in avail and avail[v] > 0), key=lambda v: -avail[v])
        tot = 0
        pick = []
        for v in srcs:
            pick.append(v)
            tot += avail[v]
            if tot > defend:
                break
        if tot > defend and pick:
            for v in pick:
                orders.append([v, t, avail[v]])
                avail[v] = 0
    return orders


def rushmodel(owner, troops):
    """敌方全军压向我方大本营。"""
    en = 1 - me
    d = bfs([base_me])
    orders = []
    for i in adj:
        if owner[i] == en and troops[i] > 0:
            v = min(adj[i], key=lambda v: d[v])
            if d[v] < d[i]:
                orders.append([i, v, troops[i]])
    return orders


def evaluate(owner, troops, res):
    if res == 1:
        return 1e6
    if res == -1:
        return -1e6
    fm = supplied(owner, me, base_me)
    fe = supplied(owner, 1 - me, base_en)
    inc = sum(value[i] for i in fm) - sum(value[i] for i in fe)
    tm = sum(troops[i] for i in adj if owner[i] == me)
    te = sum(troops[i] for i in adj if owner[i] == 1 - me)
    return DEC['inc'] * inc + DEC['tr'] * (tm - te) + DEC['own'] * (len(fm) - len(fe))


VARIANTS = [dict(), dict(rq=1.0, rk2=1.4), dict(rq=0.3, rk2=0.6), dict(am=3, rq=1.0, rk2=1.4)]
DEC = dict(sm=1, inc=8.0, tr=0.1, own=1.0, wn=0.3, wx=0.4, wr=0.3)


def decide(owner, troops, turn, points):
    cands = []
    seen = set()
    for v in VARIANTS:
        p = dict(P)
        p.update(v)
        o = plan(owner, troops, turn, p)
        key = json.dumps(sorted(o))
        if key not in seen:
            seen.add(key)
            cands.append(o)
    base_orders = cands[0]
    for t in adj:
        if owner[t] == me:
            continue
        srcs = sorted((s_ for s_ in adj[t] if owner[s_] == me and troops[s_] > 0), key=lambda s_: -troops[s_])
        if not srcs:
            continue
        grow = value[t] if owner[t] == 1 - me else 0
        need = troops[t] + grow + 1 + DEC['sm']
        if sum(troops[s_] for s_ in srcs) < need:
            continue
        rest = [o for o in base_orders if o[0] not in srcs]
        for mode in (0, 1):
            o = list(rest)
            rem = need
            for s_ in srcs:
                k = troops[s_] if mode else min(troops[s_], rem)
                if k > 0 and (mode or rem > 0):
                    o.append([s_, t, k])
                    rem -= k
            key = json.dumps(sorted(o))
            if key not in seen:
                seen.add(key)
                cands.append(o)
    if len(cands) == 1:
        return cands[0]
    best, best_s = cands[0], None
    for o in cands:
        tot = 0.0
        for w, model in ((DEC['wn'], None), (DEC['wx'], 'x'), (DEC['wr'], 'r')):
            if model is None:
                oe = []
            elif model == 'x':
                oe = exploit(owner, troops, o)
            else:
                oe = rushmodel(owner, troops)
            no, nt, res = sim(owner, troops, o, oe)
            tot += w * evaluate(no, nt, res)
        if best_s is None or tot > best_s + 1e-9:
            best, best_s = o, tot
    return best


for line in sys.stdin:
    msg = json.loads(line)
    if msg["type"] == "init":
        me = msg["you"]
        CAP = msg["cap"]
        adj = {node["id"]: [] for node in msg["nodes"]}
        value = {node["id"]: node["value"] for node in msg["nodes"]}
        for a, b in msg["edges"]:
            adj[a].append(b)
            adj[b].append(a)
        base_me = msg["bases"][me]
        base_en = msg["bases"][1 - me]
        print(json.dumps({"ready": True}), flush=True)
    elif msg["type"] == "turn":
        left_turns = max(1, 100 - msg["turn"])
        try:
            if msg.get("clock", 2.0) / left_turns < 0.004:   # 时间吃紧：只用单一方案
                out = plan(msg["owner"], msg["troops"], msg["turn"], P)
            else:
                out = decide(msg["owner"], msg["troops"], msg["turn"], msg["points"])
        except Exception:
            out = []
        print(json.dumps({"orders": out}), flush=True)
    else:
        break
