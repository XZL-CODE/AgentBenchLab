"""raider：进攻压迫型《断粮》bot。策略函数 + 短推演选方案。"""
import json
import random
import sys
import time


PAR = None
BUDGET = 1.05     # 整局计划用掉的思考时间（秒）
HORIZON = 7
ROBUST = 1       # 每个候选再对一种不同的对手反应推演
CUT = 1          # 计算切断补给的收益
DANGER = 1       # 叶子局面计入大本营危险度
FRONT = 1        # 思考时间向前半局倾斜
KEEP = 1         # 按断粮损失保护自己的咽喉据点
KILLV = 0        # 推演里拿下大本营的价值，按步数打折；0 表示不打折
MATV = 13        # 多少兵抵 1 点产能
WORST = 1        # 第二个对手模型取对当前计划威胁最大的


def build(msg):
    me = msg["you"]
    N = len(msg["nodes"])
    TURNS = msg.get("turns", 100)
    CAP = msg.get("cap", 40)
    VAL = [0] * N
    for nd in msg["nodes"]:
        VAL[nd["id"]] = nd["value"]
    ADJ = [[] for _ in range(N)]
    for a, b in msg["edges"]:
        ADJ[a].append(b)
        ADJ[b].append(a)
    BASES = msg["bases"]
    R = range(N)
    D = []
    for s in R:
        d = [99] * N
        d[s] = 0
        q = [s]
        for u in q:
            for v in ADJ[u]:
                if d[v] == 99:
                    d[v] = d[u] + 1
                    q.append(v)
        D.append(d)
    MAXD = max(max(r) for r in D) + 3
    CLOCK0 = msg.get("clock", 2.0)
    RING2 = {b: [i for i in R if D[b][i] == 2] for b in BASES}

    def supplied(own, p, skip=-1):
        seen = [0] * N
        b = BASES[p]
        if own[b] != p or b == skip:
            return seen
        seen[b] = 1
        todo = [b]
        for u in todo:
            for v in ADJ[u]:
                if own[v] == p and not seen[v] and v != skip:
                    seen[v] = 1
                    todo.append(v)
        return seen

    def step(own, tr, o0, o1, pts):
        """规则推演。返回 (own, tr, 胜者)；pts 原地累加。胜者 None 表示未分出，2 表示同时失守。"""
        own = own[:]
        tr = tr[:]
        f0 = {}
        f1 = {}
        for s, d, n in o0:
            tr[s] -= n
            k = s * N + d
            f0[k] = f0.get(k, 0) + n
        for s, d, n in o1:
            tr[s] -= n
            k = s * N + d
            f1[k] = f1.get(k, 0) + n
        a0 = {}
        a1 = {}
        for k, a in f0.items():
            s, d = divmod(k, N)
            b = f1.get(d * N + s)
            if b:
                a -= b
                if a <= 0:
                    if a < 0:
                        a1[s] = a1.get(s, 0) - a
                    continue
            a0[d] = a0.get(d, 0) + a
        for k, a in f1.items():
            s, d = divmod(k, N)
            if d * N + s not in f0:
                a1[d] = a1.get(d, 0) + a
        for i in a0.keys() | a1.keys():
            x = a0.get(i, 0)
            y = a1.get(i, 0)
            z = 0
            o = own[i]
            if o == 0:
                x += tr[i]
            elif o == 1:
                y += tr[i]
            else:
                z = tr[i]
            if x > y:
                if x > z:
                    own[i] = 0
                    tr[i] = x - (y if y > z else z)
                elif x == z:
                    tr[i] = 0
                else:
                    own[i] = -1
                    tr[i] = z - x
            elif y > x:
                if y > z:
                    own[i] = 1
                    tr[i] = y - (x if x > z else z)
                elif y == z:
                    tr[i] = 0
                else:
                    own[i] = -1
                    tr[i] = z - y
            elif z > x:
                own[i] = -1
                tr[i] = z - x
            else:
                tr[i] = 0
        l0 = own[BASES[0]] == 1
        l1 = own[BASES[1]] == 0
        if l0 or l1:
            return own, tr, (2 if l0 and l1 else 1 if l0 else 0)
        fed0 = supplied(own, 0)
        fed1 = supplied(own, 1)
        for i in R:
            o = own[i]
            if o < 0:
                continue
            if (fed1 if o else fed0)[i]:
                v = VAL[i]
                pts[o] += v
                t = tr[i]
                if t < CAP:
                    t += v
                    tr[i] = t if t < CAP else CAP
            else:
                t = tr[i]
                t -= -(-t // 5)
                tr[i] = t
                if t <= 0:
                    tr[i] = 0
                    own[i] = -1
        return own, tr, None

    def policy(own, tr, p, turn, par, bias=None):
        """从 p 方视角给出一回合指令。par = (rho 估计对手增援比例, holdf 留守比例, push 直取大本营的偏好)"""
        rho, holdf, push = par
        q = 1 - p
        base = BASES[p]
        eb = BASES[q]
        db = D[base]
        de = D[eb]
        left = TURNS - turn
        H = left if left < 14 else 14
        th = [0] * N
        mb = [0] * MAXD
        fb = [0] * MAXD
        ma = [0] * MAXD
        fa = [0] * MAXD
        mine = []
        for i in R:
            o = own[i]
            if o == p:
                mine.append(i)
                t = tr[i]
                mb[db[i]] += t
                ma[de[i]] += t
            elif o == q:
                t = tr[i]
                if t:
                    fb[db[i]] += t
                    fa[de[i]] += t
                    for j in ADJ[i]:
                        th[j] += t
        orders = []
        av = tr[:]
        # 1. 能一步拿下大本营就全上
        a1 = 0
        for i in ADJ[eb]:
            if own[i] == p:
                a1 += tr[i]
        if a1 > tr[eb] + th[eb]:
            for i in ADJ[eb]:
                if own[i] == p and tr[i]:
                    orders.append((i, eb, tr[i]))
                    av[i] = 0
        # 2. 大本营安全余量：slack[d] 是还能从“离家 d 步以内”往外调的兵数
        slack = [999] * MAXD
        m = 0
        f = fb[0]
        for k in range(1, 5):
            m += mb[k - 1]
            f += fb[k]
            if fb[k] or slack[k - 2] < 999:
                slack[k - 1] = m + 3 * (k - 1) - f
        for d in range(0, 4):
            lack = -slack[d]
            if lack > 0:
                back = [i for i in mine if db[i] == d + 1 and av[i] > 0]
                back.sort(key=lambda i: -av[i])
                for i in back:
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
        # 3. 目标打分
        fedq = supplied(own, q)
        hold = [0] * N
        crit = [0] * N
        fedp = supplied(own, p) if CUT else None
        for i in mine:
            if th[i] and i != base and (not CUT or fedp[i]):
                c = 0
                if KEEP and len(ADJ[i]) > 1:
                    after = supplied(own, p, i)
                    for j in mine:
                        if fedp[j] and not after[j]:
                            c += VAL[j]
                    c -= VAL[i]
                    crit[i] = c
                w = holdf * (0.4 + 0.2 * VAL[i] + 0.1 * c)
                hold[i] = int(th[i] * (w if w < 1.0 else 1.0))
        score = [0.0] * N
        need = [0] * N
        cand = []
        pool = [0] * N
        for i in mine:
            a = av[i]
            if a > 0:
                for j in ADJ[i]:
                    pool[j] += a
        for j in R:
            o = own[j]
            if o == p:
                if th[j] > tr[j] and j != base:
                    score[j] = 1.2 * (VAL[j] + crit[j]) * H / (th[j] + 4)
                continue
            g = tr[j]
            r = th[j]
            v = VAL[j]
            if o == q:
                nd = g + int(rho * r) + 1
                gain = 2.0 * v * H if fedq[j] else v * H
                gain += 6
                if CUT and pool[j] > g and fedq[j] and j != eb and len(ADJ[j]) > 1:
                    after = supplied(own, q, j)
                    for i in R:
                        if fedq[i] and not after[i] and i != j:
                            gain += VAL[i] * (H if H < 7 else 7) + 0.35 * tr[i]
                sc = gain * (1 + push / (1.0 + de[j])) / (nd + 3)
                if j == eb:
                    sc = 400.0 / (nd + 3)
            else:
                nd = g + 1
                if r > 0:
                    nd += int(rho * (r if r < 12 else 12))
                sc = (v * H * (1.25 if r else 1.0) - g) / (nd + 1.0)
            if bias:
                sc *= bias[j]
            need[j] = nd
            score[j] = sc if sc > 0 else 0.0
            if pool[j] > g and sc > 0:
                cand.append((sc, j))
        cand.sort(reverse=True)
        taken = []
        istaken = [0] * N
        for sc, j in cand:
            nd = need[j]
            isfoe = own[j] == q
            g = tr[j]
            srcs = []
            tot = 0
            dbj = db[j]
            for i in ADJ[j]:
                if own[i] != p or av[i] <= 0:
                    continue
                a = av[i]
                if hold[i]:
                    h = hold[i] - (int(g * holdf) if isfoe else 0)
                    if h > 0:
                        a -= h
                if dbj > db[i]:
                    s = slack[db[i]] + (g if isfoe else 0)
                    if a > s:
                        a = s
                if a > 0:
                    srcs.append((a, i))
                    tot += a
            if tot < nd:
                continue
            srcs.sort(reverse=True)
            want = tot if isfoe else nd
            for a, i in srcs:
                if a > want:
                    a = want
                orders.append((i, j, a))
                av[i] -= a
                want -= a
                if dbj > db[i] and slack[db[i]] < 999:
                    slack[db[i]] -= a - (g if isfoe else 0)
                if want <= 0:
                    break
            taken.append(j)
            istaken[j] = 1
        # 4. 余兵沿势场往前线走
        pot = score[:]
        zone = mine + taken
        for j in taken:
            pot[j] = 0.1
        for _ in range(6):
            ch = False
            for i in zone:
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
            a = av[i] - hold[i]
            if a <= 0:
                continue
            bj = -1
            b = 0.0
            for j in ADJ[i]:
                if pot[j] > b:
                    b = pot[j]
                    bj = j
            if bj < 0 or (own[bj] != p and not istaken[bj]):
                continue
            if b * 0.82 <= score[i]:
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

    DEF = (0.5, 0.7, 1.0)
    PARS = [DEF, (0.0, 0.4, 2.0), (1.0, 0.7, 1.0), (0.5, 0.0, 1.0), (0.5, 1.0, 0.3), (0.0, 0.0, 3.0),
            (1.0, 1.0, 0.0), (0.2, 0.3, 0.0)]
    OPARS = [DEF, (0.0, 0.2, 1.0), (1.0, 1.0, 0.5), (0.0, 0.0, 4.0)]
    op = 1 - me
    rng = random.Random(N * 7 + 1)
    clock_now = time.perf_counter
    mem = {"best": None, "last": None, "err": [0.0] * len(OPARS), "used": 0.0}

    def value(own, tr, pts, turn):
        """我方视角的局面估值，单位近似为终局积分差。"""
        left = TURNS - turn
        base = pts[me] - pts[op]
        if left <= 0:
            return base + (3000 if base > 0 else -3000 if base < 0 else 0)
        fm = supplied(own, me)
        fo = supplied(own, op)
        prod = 0
        mat = 0.0
        for i in R:
            o = own[i]
            if o == me:
                if fm[i]:
                    prod += VAL[i]
                    mat += tr[i]
                else:
                    mat += 0.5 * tr[i]
            elif o == op:
                if fo[i]:
                    prod -= VAL[i]
                    mat -= tr[i]
                else:
                    mat -= 0.5 * tr[i]
        v = base + left * (prod + mat / MATV)
        if DANGER:
            for p, q, sg in ((me, op, -1), (op, me, 1)):
                b = BASES[p]
                g1 = tr[b]
                e1 = 0
                for i in ADJ[b]:
                    if own[i] == p:
                        g1 += tr[i]
                    elif own[i] == q:
                        e1 += tr[i]
                if e1 > g1:
                    v += sg * (600 + 20 * (e1 - g1))
                elif e1 > tr[b]:
                    v += sg * 60
                e2 = e1
                for i in RING2[b]:
                    if own[i] == q:
                        e2 += tr[i]
                if e2 > g1 + 3:
                    v += sg * min(400, 8 * (e2 - g1 - 3))
        return v

    def rollout(own, tr, pts, turn, first, efirst, par, bias, opar, depth):
        pts = pts[:]
        a = first
        b = efirst
        for k in range(depth):
            if k:
                a = policy(own, tr, me, turn, par, bias)
                b = policy(own, tr, op, turn, opar)
            own, tr, w = step(own, tr, b if me else a, a if me else b, pts)
            turn += 1
            if w is not None:
                if w == 2:
                    d = pts[me] - pts[op]
                    return 50000 if d > 0 else -50000 if d < 0 else 0
                if KILLV:
                    # 走得越远越不确定：第一步就分胜负的按确定处理，其余按步数打折
                    kv = 60000 if k == 0 else KILLV * 0.82 ** k + 300
                    return kv if w == me else -kv
                return (100000 - 500 * k) if w == me else -(100000 - 500 * k)
            if turn >= TURNS:
                break
        return value(own, tr, pts, turn)

    def choose(turn, own, tr, pts, clock):
        t0 = clock_now()
        # 对照上一回合的预测，挑最像对手的模型
        last = mem["last"]
        if last:
            lown, ltr, mine, preds = last
            for z, pr in enumerate(preds):
                po, pt, w = step(lown, ltr, pr if me else mine, mine if me else pr, [0, 0])
                e = 0
                for i in R:
                    x = tr[i] if own[i] == op else 0
                    y = pt[i] if po[i] == op else 0
                    e += x - y if x > y else y - x
                mem["err"][z] = 0.8 * mem["err"][z] + min(e, 60)
        err = mem["err"]
        oz = min(range(len(OPARS)), key=lambda z: err[z])
        opar = OPARS[oz]
        oz2 = 3 if oz != 3 else 0
        preds = [policy(own, tr, op, turn, q) for q in OPARS]
        efirst = preds[oz]
        # 预算：开局多想一会儿，其余回合平摊
        left = TURNS - turn
        remain = BUDGET - max(mem["used"], CLOCK0 - clock)  # 以裁判的计时为准，含通信开销
        if FRONT:
            limit = remain * (0.08 if turn == 0 else max(0.032, min(0.5, 1.3 / (left + 4))))
        else:
            limit = remain * (0.12 if turn == 0 else min(0.5, 1.6 / (left + 8)))
        cands = []
        seen = set()
        best = None
        bv = -1e18
        n = 0

        def trial(par, bias):
            nonlocal best, bv, n
            first = policy(own, tr, me, turn, par, bias)
            v = rollout(own, tr, pts, turn, first, efirst, par, bias, opar, HORIZON)
            if ROBUST and v > bv:
                v2 = rollout(own, tr, pts, turn, first, preds[oz2], par, bias, OPARS[oz2], HORIZON)
                v = 0.6 * v + 0.4 * v2
            n += 1
            if v > bv:
                bv = v
                best = (par, bias, first)

        inc = mem["best"]
        if remain < 0.02 or clock < 0.25:  # 预算见底：直接用策略函数，每回合约 0.1 毫秒
            first = policy(own, tr, me, turn, inc[0] if inc else DEF, None)
            mem["last"] = None
            mem["used"] += clock_now() - t0
            return [list(o) for o in first]
        if WORST and limit > 0.007:
            par, bias = (inc[0], inc[1]) if inc else (DEF, None)
            first = policy(own, tr, me, turn, par, bias)
            low = 1e18
            for z in range(len(OPARS)):
                if z != oz:
                    v = rollout(own, tr, pts, turn, first, preds[z], par, bias, OPARS[z], HORIZON)
                    if v < low:
                        low = v
                        oz2 = z
        if inc:
            trial(inc[0], inc[1])
        else:
            trial(DEF, None)
        z = 0
        while clock_now() - t0 < limit:
            if z < len(PARS):
                par = PARS[(z + turn) % len(PARS)]
                trial(par, best[1] if z % 2 else None)
            else:
                par, bias, _ = best
                bias = bias[:] if bias else [1.0] * N
                for _ in range(rng.choice((1, 1, 2, 3))):
                    bias[rng.randrange(N)] = rng.choice((0.0, 0.3, 0.6, 1.5, 2.5, 5.0))
                trial(par, bias)
            z += 1
        mem["best"] = best
        mem["last"] = (own, tr, best[2], preds)
        mem["n"] = mem.get("n", 0) + n
        mem["used"] += clock_now() - t0
        return [list(o) for o in best[2]]

    def fallback(turn, own, tr):
        """搜索出意外时退回纯策略函数"""
        mem["best"] = mem["last"] = None
        return [list(o) for o in policy(own, tr, me, turn, DEF)]

    choose.mem = mem
    choose.fallback = fallback
    choose.policy = policy
    choose.step = step
    return choose


def main():
    choose = None
    for line in sys.stdin:
        msg = json.loads(line)
        kind = msg.get("type")
        if kind == "init":
            choose = build(msg)
            print(json.dumps({"ready": True}), flush=True)
        elif kind == "turn":
            try:
                orders = choose(msg["turn"], msg["owner"], msg["troops"], msg["points"], msg["clock"])
            except Exception as error:  # 任何意外都不能让整局报废
                print(repr(error), file=sys.stderr)
                try:
                    orders = choose.fallback(msg["turn"], msg["owner"], msg["troops"])
                except Exception:
                    orders = []
            print(json.dumps({"orders": orders}), flush=True)
        else:
            break


if __name__ == "__main__":
    main()
