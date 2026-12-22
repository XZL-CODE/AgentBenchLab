"""gamma: aggressive tempo bot for 断粮.  Policy = scored targets + potential field; plus rollout search over policy variants."""
import json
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


# parameters: hold, marg, Hn, wen, cpen, decay, wdef, gbase
DEF = (1.0, 0.35, 22, 1.0, 0.8, 0.80, 1.0, 160.0)


def plan(own, tr, me, P, left):
    hold, marg, Hn, wen, cpen, decay, wdef, gbase = P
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
        sc[t] = gain / (need + 3.0)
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
    # own base: never capturable, look three rings out
    rg = RING[me]
    e1 = et[bm]
    e2 = e1
    a1 = 0
    for i in rg[1]:
        if own[i] == me:
            a1 += tr[i]
    for i in rg[2]:
        if own[i] == en:
            e2 += tr[i]
    e3 = e2
    a2 = a1
    for i in rg[2]:
        if own[i] == me:
            a2 += tr[i]
    for i in rg[3]:
        if own[i] == en:
            e3 += tr[i]
    r = e1
    x = e2 - a1 - 3
    if x > r:
        r = x
    x = e3 - a2 - 6
    if x > r:
        r = x
    t = tr[bm]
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


def think(own, tr, pts, turn, budget):
    left = TURNS - turn
    return plan(own, tr, ME, DEF, left)


def act(msg, t0):
    global USED
    own = msg["owner"]
    tr = msg["troops"]
    o = think(own, tr, msg["points"], msg["turn"], 0.01)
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
