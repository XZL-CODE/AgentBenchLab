"""gamma: aggressive tempo bot for 断粮.  Policy = scored targets + potential field; plus rollout search over policy variants."""
import json
import random
import sys
import time

pc = time.perf_counter
N = 0
R = range(0)
ADJ = []
VAL = []
BASE = [0, 0]
DIST = []
CAP = 40
TURNS = 100
ME = 0
USED = 0.0
RING = [None, None]


def setup(msg):
    global N, R, ADJ, VAL, BASE, DIST, CAP, TURNS, ME, USED, RING
    nodes = msg["nodes"]
    N = len(nodes)
    R = range(N)
    ADJ = [[] for _ in R]
    VAL = [0] * N
    for nd in nodes:
        VAL[nd["id"]] = nd["value"]
    for a, b in msg["edges"]:
        ADJ[a].append(b)
        ADJ[b].append(a)
    BASE = list(msg["bases"])
    CAP = msg.get("cap", 40)
    TURNS = msg.get("turns", 100)
    ME = msg["you"]
    USED = 0.0
    OPEN[:] = [None, None, True]
    RNG.seed(5)
    DIST = []
    for s in R:
        d = [99] * N
        d[s] = 0
        q = [s]
        for u in q:
            for v in ADJ[u]:
                if d[v] == 99:
                    d[v] = d[u] + 1
                    q.append(v)
        DIST.append(d)
    RING = []
    for p in (0, 1):
        d = DIST[BASE[p]]
        RING.append([[i for i in R if d[i] == k] for k in range(5)])


def supply(own, p):
    b = BASE[p]
    s = [False] * N
    if own[b] != p:
        return s
    s[b] = True
    st = [b]
    for u in st:
        for v in ADJ[u]:
            if own[v] == p and not s[v]:
                s[v] = True
                st.append(v)
    return s


def step(own, tr, o0, o1):
    """One engine turn. Returns own, tr, income0, income1, result (-1 running, 0/1 winner, 2 both bases lost)."""
    own = own[:]
    tr = tr[:]
    f0 = {}
    f1 = {}
    for s, d, k in o0:
        tr[s] -= k
        key = s * 64 + d
        f0[key] = f0.get(key, 0) + k
    for s, d, k in o1:
        tr[s] -= k
        key = s * 64 + d
        f1[key] = f1.get(key, 0) + k
    a0 = {}
    a1 = {}
    for key, k in f1.items():
        rk = (key & 63) * 64 + (key >> 6)
        a = f0.get(rk)
        if a:
            if a >= k:
                f0[rk] = a - k
                k = 0
            else:
                f0[rk] = 0
                k -= a
        if k:
            d = key & 63
            a1[d] = a1.get(d, 0) + k
    for key, k in f0.items():
        if k:
            d = key & 63
            a0[d] = a0.get(d, 0) + k
    for d, k in a0.items():
        e = a1.pop(d, 0)
        o = own[d]
        t = tr[d]
        if o == 0:
            k += t
            if k >= e:
                tr[d] = k - e
            else:
                tr[d] = e - k
                own[d] = 1
        elif o == 1:
            e += t
            if e >= k:
                tr[d] = e - k
            else:
                tr[d] = k - e
                own[d] = 0
        else:
            if t >= k and t >= e:
                tr[d] = t - (k if k > e else e)
            elif k > e:
                tr[d] = k - (e if e > t else t)
                own[d] = 0
            elif e > k:
                tr[d] = e - (k if k > t else t)
                own[d] = 1
            else:
                tr[d] = 0
    for d, e in a1.items():
        o = own[d]
        t = tr[d]
        if o == 1:
            tr[d] = t + e
        elif t >= e:
            tr[d] = t - e
        else:
            tr[d] = e - t
            own[d] = 1
    l0 = own[BASE[0]] == 1
    l1 = own[BASE[1]] == 0
    if l0 or l1:
        return own, tr, 0, 0, 2 if (l0 and l1) else (1 if l0 else 0)
    s0 = supply(own, 0)
    s1 = supply(own, 1)
    i0 = i1 = 0
    for i in R:
        o = own[i]
        if o < 0:
            continue
        if o == 0:
            fed = s0[i]
            if fed:
                i0 += VAL[i]
        else:
            fed = s1[i]
            if fed:
                i1 += VAL[i]
        t = tr[i]
        if fed:
            if t < CAP:
                t += VAL[i]
                tr[i] = t if t < CAP else CAP
        else:
            t -= -(-t // 5)
            if t <= 0:
                tr[i] = 0
                own[i] = -1
            else:
                tr[i] = t
    return own, tr, i0, i1, -1


# parameters: hold, marg, Hn, wen, cpen, decay, wdef, gbase, rec
PULL = (0.0, 60.0, 40.0, 25.0, 12.0)
DEF = (1.0, 0.35, 22, 1.0, 0.8, 0.80, 1.0, 160.0, 1.0)


def plan(own, tr, me, P, left, W=None):
    hold, marg, Hn, wen, cpen, decay, wdef, gbase, rec = P
    en = 1 - me
    bm = BASE[me]
    be = BASE[en]
    et = [0] * N
    mt = [0] * N
    mine = []
    for i in R:
        o = own[i]
        if o == me:
            mine.append(i)
            t = tr[i]
            if t:
                for j in ADJ[i]:
                    mt[j] += t
        elif o == en:
            t = tr[i]
            if t:
                for j in ADJ[i]:
                    et[j] += t
    fe = supply(own, en)
    H = Hn if Hn < left else left
    sc = [0.0] * N
    nd = [0] * N
    for t in R:
        o = own[t]
        if o == me:
            continue
        g = tr[t]
        if o == en:
            if t == be:
                gain = gbase
                need = g + 1 + int(0.7 * et[t])
            else:
                gain = VAL[t] * H
                need = g + 1 + int(marg * et[t])
                if fe[t]:
                    gain *= 2
                    if mt[t]:
                        c = 0
                        for j in ADJ[t]:
                            if fe[j]:
                                c += 1
                        if c > 1:
                            own[t] = -2
                            f2 = supply(own, en)
                            own[t] = en
                            for j in R:
                                if fe[j] and not f2[j] and j != t:
                                    gain += VAL[j] * H * 0.7 + tr[j] * 0.5
                gain *= wen
        else:
            gain = VAL[t] * H - g * 0.3
            if gain <= g:
                continue
            need = g + 1 + int(cpen * et[t])
        nd[t] = need
        sc[t] = gain / (need + 3.0) * W[t] if W else gain / (need + 3.0)
    # reserves
    av = [0] * N
    cand = []
    for i in mine:
        t = tr[i]
        if i == bm:
            continue
        e = et[i]
        if e:
            if t + mt[i] < e:
                av[i] = t
            else:
                r = int(e * hold)
                av[i] = t - r if t > r else 0
                if r > t:
                    gain = 2 * VAL[i] * H
                    c = 0
                    for j in ADJ[i]:
                        if own[j] == me:
                            c += 1
                    if c > 1:
                        own[i] = -2
                        f2 = supply(own, me)
                        own[i] = me
                        for j in mine:
                            if not f2[j] and j != i:
                                gain += VAL[j] * H * 0.7 + tr[j] * 0.5
                    cand.append((wdef * gain / (e + 3.0), i, r - t))
        else:
            av[i] = t
    # own base: never capturable, look four rings out; a shortfall also attracts troops from afar
    rg = RING[me]
    e = 0
    t = tr[bm]
    m = 0
    r = 0
    pull = 0.0
    for k in (1, 2, 3, 4):
        x = 0
        for i in rg[k]:
            o = own[i]
            if o == en:
                e += tr[i]
            elif o == me:
                x += tr[i]
        y = e - m
        if y > r:
            r = y
            if y > t and not pull:
                pull = PULL[k] * rec
        m += x + 3
    e1 = et[bm]
    if t > r:
        av[bm] = t - r
    elif t < r:
        cand.append((1000.0 if e1 > t else 5.0, bm, (e1 if e1 > t else r) - t))
    for t in R:
        if mt[t] and sc[t] > 0 and own[t] != me:
            cand.append((sc[t], t, nd[t]))
    cand.sort(reverse=True)
    # potential field on the current map to know the alternatives
    orders = []
    nxt = [o == me for o in own]
    for s, t, need in cand:
        tot = 0
        src = []
        for i in ADJ[t]:
            if own[i] == me and av[i] > 0:
                tot += av[i]
                src.append(i)
        if tot < need:
            continue
        if len(src) > 1:
            src.sort(key=lambda i: (et[i] > 0, av[i]))
        rem = need
        for i in src:
            k = av[i]
            if k > rem:
                k = rem
            av[i] -= k
            rem -= k
            orders.append((i, t, k))
            if not rem:
                break
        nxt[t] = True
    pot = [0.0] * N
    frm = [-1] * N
    nm = [i for i in R if nxt[i]]
    for i in nm:
        b = 0.0
        for t in ADJ[i]:
            if not nxt[t] and sc[t] > b:
                b = sc[t]
        pot[i] = b
    if pull > pot[bm]:
        pot[bm] = pull
    for _ in range(5):
        ch = False
        for i in nm:
            b = pot[i]
            f = -1
            for j in ADJ[i]:
                if nxt[j]:
                    x = pot[j] * decay
                    if x > b:
                        b = x
                        f = j
            if f >= 0:
                pot[i] = b
                frm[i] = f
                ch = True
        if not ch:
            break
    for i in mine:
        k = av[i]
        if k > 0 and frm[i] >= 0:
            orders.append((i, frm[i], k))
    return orders


TOTAL = 1.4
VARS = [
    DEF,
    (0.5, 0.0, 22, 1.5, 0.5, 0.80, 0.7, 260.0, 0.0),
    (1.0, 1.0, 30, 0.7, 1.0, 0.85, 1.5, 120.0, 3.0),
    (0.0, 0.0, 16, 2.0, 0.3, 0.85, 0.3, 400.0, 0.0),
    (1.0, 0.0, 40, 1.0, 0.0, 0.75, 1.0, 160.0, 0.3),
    (0.3, 1.0, 12, 1.5, 1.0, 0.90, 1.0, 300.0, 0.5),
    (1.0, 0.35, 10, 2.5, 1.0, 0.90, 2.0, 160.0, 1.0),
    (0.7, 0.2, 60, 0.5, 0.5, 0.70, 0.5, 60.0, 0.3),
]
RUSH = (0.2, 0.0, 15, 1.5, 0.3, 0.92, 0.3, 1500.0, 0.2)
EVARS = [(DEF, DEF), (RUSH, RUSH), (VARS[2], DEF)]
KD = 6.0
DEPTH = 7
STAT = [0, 0]


def rollout(own, tr, om, er, left, depth, dead):
    """Value (in points, from my view) of playing om against oe and then the default policy on both sides."""
    me = ME
    en = 1 - me
    oe, EP = er
    pts = 0
    d = 0
    while True:
        if me == 0:
            own, tr, a, b, res = step(own, tr, om, oe)
        else:
            own, tr, b, a, res = step(own, tr, oe, om)
        d += 1
        if res >= 0:
            if res == me:
                return 4000.0 - 20 * d + pts
            if res == en:
                return -4000.0 + 20 * d + pts
            return pts
        pts += a - b
        left -= 1
        if d >= depth or left <= 0:
            break
        om = plan(own, tr, me, DEF, left)
        oe = plan(own, tr, en, EP, left)
    tm = te = 0
    for i in R:
        o = own[i]
        if o == me:
            tm += tr[i]
        elif o == en:
            te += tr[i]
    k = left if left < 25 else 25
    w = 2.0 if left > 20 else left * 0.1
    return pts + 1.3 * k * (a - b) + w * (tm - te) + KD * (press(own, tr, en) - press(own, tr, me))


def press(own, tr, p):
    """How badly the opponent outnumbers p around p's base, looking up to four steps out."""
    q = 1 - p
    e = 0
    m = tr[BASE[p]]
    w = 0
    rg = RING[p]
    for k in (1, 2, 3):
        x = 0
        for i in rg[k]:
            o = own[i]
            if o == q:
                e += tr[i]
            elif o == p:
                x += tr[i]
        y = e - m
        if y > w:
            w = y
        m += x + 3
    return w if w < 40 else 40


MINW = 0.4
SLACK = 60.0
MARGIN = 1.0
NSTK = 4


OPEN = [None, None, True]   # best (params, node weights) found for the opening, and whether we are still in it
RNG = random.Random(5)
ODEP = 14
OBUD0 = 0.16
OBUD = 0.03
OPV = [
    DEF,
    (1.0, 0.35, 40, 1.0, 0.0, 0.80, 1.0, 160.0, 1.0),
    (1.0, 0.35, 60, 1.0, 0.5, 0.70, 1.0, 160.0, 1.0),
    (1.0, 0.35, 16, 1.0, 0.0, 0.88, 1.0, 160.0, 1.0),
    (1.0, 0.35, 30, 1.0, 0.0, 0.60, 1.0, 160.0, 1.0),
    (1.0, 0.35, 90, 1.0, 0.0, 0.90, 1.0, 160.0, 1.0),
    (1.0, 0.35, 12, 1.0, 0.0, 0.70, 1.0, 160.0, 1.0),
]


def orollout(own, tr, P, W, left, depth):
    me = ME
    en = 1 - me
    pts = 0
    for d in range(depth):
        om = plan(own, tr, me, P, left, W)
        oe = plan(own, tr, en, DEF, left)
        if me == 0:
            own, tr, a, b, res = step(own, tr, om, oe)
        else:
            own, tr, b, a, res = step(own, tr, oe, om)
        if res >= 0:
            return (4000.0 if res == me else -4000.0 if res == en else 0.0) + pts
        pts += a - b
        left -= 1
    tm = te = 0
    for i in R:
        o = own[i]
        if o == me:
            tm += tr[i]
        elif o == en:
            te += tr[i]
    return pts + 32.0 * (a - b) + 2.0 * (tm - te)


def opening(own, tr, left, dead):
    best = None
    bv = -1e18
    if OPEN[0]:
        best = (OPEN[0], OPEN[1])
        bv = orollout(own, tr, OPEN[0], OPEN[1], left, ODEP)
    for P in OPV:
        if pc() > dead:
            break
        v = orollout(own, tr, P, None, left, ODEP)
        if v > bv:
            bv = v
            best = (P, None)
    while pc() < dead:
        P, W = best
        if RNG.random() < 0.25:
            P = RNG.choice(OPV)
        W = W[:] if W else [1.0] * N
        for _ in range(RNG.choice((1, 1, 2, 3))):
            W[RNG.randrange(N)] *= RNG.choice((0.2, 0.5, 0.7, 1.5, 2.0, 4.0))
        v = orollout(own, tr, P, W, left, ODEP)
        STAT[1] += 1
        if v > bv:
            bv = v
            best = (P, W)
    OPEN[0], OPEN[1] = best
    return plan(own, tr, ME, best[0], left, best[1])


def contact(own):
    m = [i for i in R if own[i] == ME]
    for j in R:
        if own[j] == 1 - ME:
            d = DIST[j]
            for i in m:
                if d[i] < 3:
                    return True
    return False


def think(own, tr, pts, turn, dead):
    left = TURNS - turn
    me = ME
    en = 1 - me
    if OPEN[2]:
        if turn > 15 or contact(own):
            OPEN[2] = False
        else:
            return opening(own, tr, left, pc() + (OBUD0 if turn == 0 else OBUD))
    base = plan(own, tr, me, DEF, left)
    vals = {}
    pool = []
    es = []
    se = set()

    def addc(o):
        k = tuple(sorted(o))
        if k in vals:
            return None
        vals[k] = []
        return (o, k)

    def value(c, stop):
        """Mixed mean/min value of a candidate over all current enemy replies; None when out of time or hopeless."""
        o, k = c
        v = vals[k]
        while len(v) < len(es):
            if pc() > dead:
                return None
            v.append(rollout(own, tr, o, es[len(v)], left, DEPTH, dead))
            STAT[1] += 1
            if v[-1] < stop - SLACK * (1 + 2 * len(es)):
                return -1e17
        return (1 - MINW) * sum(v) / len(v) + MINW * min(v)

    STAT[0] += 1
    for P, Q in EVARS:
        o = plan(own, tr, en, P, left)
        k = (tuple(sorted(o)), Q)
        if k not in se:
            se.add(k)
            es.append((o, Q))
    evar = []
    for P in VARS[1:]:
        o = plan(own, tr, en, P, left)
        k = (tuple(sorted(o)), DEF)
        if k not in se:
            se.add(k)
            evar.append((o, DEF))
    c0 = addc(base)
    pool.append(c0)
    for P in VARS[1:]:
        c = addc(plan(own, tr, me, P, left))
        if c:
            pool.append(c)
    stk = sorted((i for i in R if own[i] == me and tr[i] >= 3), key=lambda i: -tr[i])[:NSTK]
    best = c0
    done = False
    for rnd in range(6):
        # value of the pool under the current enemy replies
        bv = -1e18
        sco = []
        for c in pool:
            v = value(c, bv)
            if v is None:
                done = True
                break
            sco.append((v, c[1], c))
            if v > bv:
                bv = v
                nb = c
        if done:
            if rnd == 0 and sco:
                best = nb
            break
        best = nb
        sco.sort(reverse=True, key=lambda x: x[0])
        pool = [x[2] for x in sco[:6]]
        # coordinate search around the best candidate
        go = True
        it = 0
        while go and it < 2 and not done:
            go = False
            it += 1
            for i in stk:
                rest = [x for x in best[0] if x[0] != i]
                opts = [rest]
                t = tr[i]
                for j in ADJ[i]:
                    opts.append(rest + [(i, j, t)])
                    if t >= 8:
                        opts.append(rest + [(i, j, t // 2)])
                    if own[j] != me and t > tr[j] + 1:
                        opts.append(rest + [(i, j, tr[j] + 1)])
                for o in opts:
                    c = addc(o)
                    if c is None:
                        continue
                    v = value(c, bv)
                    if v is None:
                        done = True
                        break
                    if v > bv + MARGIN:
                        bv = v
                        best = c
                        pool.append(c)
                        go = True
                if done:
                    break
        if done or not evar:
            break
        # enemy oracle: the reply that hurts the current best move most
        w = 1e18
        wj = -1
        for j in range(len(evar)):
            if pc() > dead:
                break
            v = rollout(own, tr, best[0], evar[j], left, DEPTH, dead)
            STAT[1] += 1
            if v < w:
                w = v
                wj = j
        if wj < 0 or w >= min(vals[best[1]]):
            break
        es.append(evar.pop(wj))
    return best[0]


def act(msg, t0):
    global USED
    own = msg["owner"]
    tr = msg["troops"]
    turn = msg["turn"]
    w = 1.0 if turn < 35 else 0.4 if turn < 60 else 0.2
    tot = max(0, 35 - turn) + 0.4 * max(0, min(25, 60 - turn)) + 0.2 * min(40, 100 - turn)
    clock = msg.get("clock", 2.0) - (2.0 - TOTAL)
    left = min(TOTAL - USED, clock)
    o = think(own, tr, msg["points"], turn, t0 + max(0.0, left) * w / tot)
    USED += pc() - t0
    return [list(x) for x in o]


def main():
    out = sys.stdout
    for line in sys.stdin:
        t0 = pc()
        msg = json.loads(line)
        k = msg.get("type")
        if k == "init":
            setup(msg)
            out.write('{"ready": true}\n')
            out.flush()
        elif k == "turn":
            try:
                orders = act(msg, t0)
            except Exception as e:
                sys.stderr.write(repr(e) + "\n")
                orders = []
            out.write(json.dumps({"orders": orders}) + "\n")
            out.flush()
        else:
            break


if __name__ == "__main__":
    main()
