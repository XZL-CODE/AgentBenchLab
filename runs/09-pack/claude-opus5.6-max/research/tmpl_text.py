def widths(r, tab):
    """Which numbers of integer digits are plausible for a value near the reference."""
    V, dec, w, fixed = r
    if fixed:
        return (w,)
    ws = [w]
    q = P10[w - 1] * P10[dec]
    if w > 1 and below(q - V, tab) - below(1 - q - V, tab) > 0.002:
        ws.append(w - 1)
    q *= 10
    if below(q - V, tab) - below(1 - q - V, tab) < tab[0][65] + tab[5][-1] + tab[2][65] - 0.002:
        ws.append(w + 1)
    return ws


def digits(r, tab, ws, neg, idg, dd, iv):
    """Masses of the possible next characters: ({digit: mass}, mass of '-', '.' or terminator)."""
    V, dec, w, fixed = r
    got = {}
    other = 0.0
    if neg:
        def B(v):
            return -below(1 - v - V, tab)
    else:
        def B(v):
            return below(v - V, tab)
    if dd < 0:
        sc = P10[dec]
        if idg:
            if idg in ws:
                other = B((iv + 1) * sc) - B(iv * sc)
            if not iv and not fixed:
                ws = ()
        elif not neg and not fixed:
            other = below(-V, tab) + tab[2][65]
        spans = [(P10[k - idg - 1] * sc, k > 1 and not idg and not fixed) for k in ws if k > idg]
    else:
        spans = ((P10[dec - dd - 1], False),)
    aim = -V if neg else V
    for q, first in spans:
        base = iv * 10 * q
        e = (aim - base) // q
        e = first if e < first else 9 if e > 9 else e
        lo = B(base + first * q)
        hi = B(base + 10 * q)
        left = hi - lo
        if left < 1e-9:
            continue
        a = lo if e == first else B(base + e * q)
        b = hi if e == 9 else B(base + (e + 1) * q)
        got[e] = got.get(e, 0.0) + b - a
        lim = left * 0.002
        x = e
        while a - lo > lim:
            x -= 1
            c = lo if x == first else B(base + x * q)
            got[x] = got.get(x, 0.0) + a - c
            a = c
        x = e + 1
        while hi - b > lim:
            c = hi if x == 9 else B(base + (x + 1) * q)
            got[x] = got.get(x, 0.0) + c - b
            b = c
            x += 1
    return got, other


def text_ctx(alpha, tree, P, few):
    """Coroutine: receives the symbol just coded, yields everything the mixing core needs for the next one."""
    sign, path = tree.sign, tree.path
    index = {c: s for s, c in enumerate(alpha)}
    tails = {d: path[index[48 + d]] for d in range(10) if 48 + d in index}
    stem = ()
    if tails:
        q = list(tails.values())
        k = 0
        while k < min(map(len, q)) and all(p[k] == q[0][k] for p in q):
            k += 1
        stem = q[0][:k]
        tails = {d: p[k:] for d, p in tails.items()}
    attr = []
    for c in alpha:
        k = kind(c)
        letter = k in (0, 1, 4, 7)
        low = c + 32 if k == 4 else c
        fmt = 1 if k < 2 else 2 if k == 3 else 3 if k == 4 else 4 if c > 127 else c + 5
        group = 3 if c == 10 else 1 if letter else 2 if k == 3 else 4 if c == 95 else 5 if c in (45, 46) or c > 127 else 0
        attr.append((c, group, low + 1, fmt & 255, k))
    sh = 8 if len(alpha) <= 256 else 16
    m1 = (1 << sh) - 1
    m2 = (1 << 2 * sh) - 1
    m3 = (1 << 3 * sh) - 1
    m4 = (1 << 4 * sh) - 1
    m6 = (1 << 6 * sh) - 1
    m7 = (1 << 7 * sh) - 1
    M64 = (1 << 64) - 1
    hist = f64 = w0 = w1 = w2 = l1 = l2 = 0
    S = []
    pf = [0]
    cf = [0]
    fld = fst = fp = fe = fh = pfh = nl = i = 0
    sep = 11
    seen = {}
    mp = ml = 0
    mconf = [min(5.0, 1.0 + k * 0.15) for k in range(33)]
    mprob = [SQ[int((v + 12.0) * 256.0)] for v in mconf]
    mcnt = [5.5] * 33
    lb = 0
    k1c = k2c = 0
    lst = tok = ftok = pre = nlen = tlen = 0
    TAG, STG, WTG = 0x1234567, 0x2345671, 0x3456712
    tag, stg = TAG, STG
    neg = idg = iv = 0
    dd = -1
    term = 10
    num = True
    ref = None
    refs = {}
    hists = {}
    tab = ws = None
    empty = {}
    while True:
        # ---- numeric expert ----
        nd = empty
        if ref:
            if dd == ref[1] > 0:
                got = empty
                q = 1.0
            else:
                got, q = digits(ref, tab, ws, neg & 1, idg, dd, iv)
            tot = {}
            nd = {}
            m = 0.0
            for d, v in got.items():
                if d in tails:
                    m += v
                    for node, b in tails[d]:
                        tot[node] = tot.get(node, 0.0) + v
                        if b:
                            nd[node] = nd.get(node, 0.0) + v
            for node, b in stem:
                tot[node] = m
                if b:
                    nd[node] = m
            if q > 1e-9:
                c = index.get(45 if not idg else 46 if dd < 0 < ref[1] else term)
                if c is not None:
                    for node, b in path[c]:
                        tot[node] = tot.get(node, 0.0) + q
                        if b:
                            nd[node] = nd.get(node, 0.0) + q
            for node, m in tot.items():
                m = nd.get(node, 0.0) / m if m > 1e-12 else 0.5
                nd[node] = ST[4 if m < 0.001 else 4091 if m > 0.999 else int(m * 4096.0)]
        # ---- contexts ----
        off = i - fst
        p = fp + off
        if p < fe:
            fa = S[p] + 1
            fan = S[p + 1] + 1 if p + 1 < i else 0
        else:
            fa = fan = 0
        n7 = nlen + tlen
        a = (
            (hist & m1) * 0x9E3779B97F4A7C15 % P,
            (hist & m2) * 0xC2B2AE3D27D4EB4F % P,
            (hist & m3) * 0x165667B19E3779F9 % P,
            w0 * 0xFF51AFD7ED558CCD % P,
            (w0 * 0x9FB21C651E98DF25 + w1) * 0xC4CEB9FE1A85EC53 % P,
            (lst * 0x9E3779B1 + nlen + 64 * tlen) * 0xA0761D6478BD642F % P,
            f64 * 0xE7037ED1A0B428DB % P,
            (((fa << 16 | fan) << 16 | fld) << 16 | off) * 0x589965CC75374CC3 % P,
            (stg * 0x9E3779B1 + pre) * 0x1D8E4E27C47D124F % P,
            (w0 * 0x9FB21C651E98DF25 + w2) * 0x9C6E6877736C46E3 % P,
            (sep << 12 | off & 4095) * 0xC4CEB9FE1A85EC53 % P,
            (hist & m6) * 0x85EBCA77C2B2AE63 % P)
        if not few:
            a += (
                (hist & m4) * 0x27D4EB2F165667C5 % P,
                (fa << 20 | fld) * 0x8EBC6AF09C88C6E3 % P,
                (l1 << 21 | l2) * 0xEB44ACCAB455D165 % P,
                (w0 * 65536 + (0 if f64 & 255 == 1 else f64 & 65535)) * 0xD6E8FEB86659FD93 % P,
                (lst << 20 | hist & m1) * 0xFF51AFD7ED558CCD % P,
                pfh * 0xA24BAED4963EE407 % P)
        s = yield a + (k2c | k1c, (stg + (n7 if n7 < 7 else 7) * 0x9E3779B1 & M32) * 0x9E3779B1 >> 20 & 4095,
                       (hist & m1) << 12, (f64 & 0xFFFFFF) << 12, sign[S[mp]] if ml else empty, mconf[lb], nd)
        # ---- update with the coded symbol ----
        c, g, low, fmt, k = attr[s]
        S.append(s)
        i += 1
        if ml:
            q = mprob[lb]
            q += ((S[mp] == s) - q) / mcnt[lb]
            if mcnt[lb] < 250.0:
                mcnt[lb] += 1.0
            q = 0.5 if q < 0.5 else 0.9998 if q > 0.9998 else q
            mprob[lb] = q
            mconf[lb] = ST[int(q * 4096.0)]
        hist = (hist << sh | s) & m7
        k2c = k1c << 4 & 1023
        k1c = k << 2
        f64 = (f64 << 8 | fmt) & M64
        # match model
        if ml and S[mp] == s:
            ml += 1
            mp += 1
        else:
            ml = 0
        if i >= 7:
            if not ml:
                mp = seen.get(hist, 0)
                if mp:
                    ml = 7
                    while ml < 400 and ml < mp and S[mp - 1 - ml] == S[i - 1 - ml]:
                        ml += 1
            seen[hist] = i
            lb = ml if ml < 16 else 16 + (ml - 16 >> 2) if ml < 32 else min(31, 20 + (ml - 32 >> 4))
        # words, letters, fields
        if g == 1:
            w0 = (w0 + low) * 0x2F0B4C47 & M32
            l2 = l1
            l1 = low
        elif w0:
            w2 = w1
            w1 = w0
            w0 = 0
        if g == 3:
            pf = cf
            cf = [i]
            fst = i
            fp = pf[0]
            fe = pf[1] if len(pf) > 1 else i
            nl = i
            fld = fh = 0
            sep = c << 8 | (f64 >> 8 & 255)
        elif g == 0 or g == 5 and c > 127:
            fld += 1
            fst = i
            cf.append(i)
            if fld < len(pf):
                fp = pf[fld]
                fe = pf[fld + 1] if fld + 1 < len(pf) else nl
            else:
                fe = 0
            if fh:
                pfh = fh
            fh = 0
            sep = c << 8 | (f64 >> 8 & 255)
        else:
            fh = (fh + c + 1) * 0x3C6EF372 + 77 & M32
        # numbers and structure tags
        done = True
        if num:
            if g == 2:
                if nlen < 18:       # longer digit runs are not treated as numbers (and must not grow without bound)
                    iv = iv * 10 + c - 48
                if dd < 0:
                    idg += 1
                    if idg == 2 and iv < 10:
                        neg |= 2
                else:
                    dd += 1
                done = False
            elif c == 46 and idg and dd < 0:
                dd = 0
                done = False
            elif c == 45 and ref and not idg and not neg:
                neg = 1
                done = False
            else:
                ref = None
                num = False
                if idg:
                    dec = dd if dd > 0 else 0
                    if idg + dec < 16:
                        v = -iv if neg & 1 else iv
                        r = refs.get(tag)
                        if r and r[1] == dec:
                            h = hists.get(stg)
                            if h is None:
                                h = hists[stg] = Diffs()
                            h.rate(v - r[0], idg + dec)
                            h.add(v - r[0])
                        refs[tag] = (v, dec, idg, neg > 1)
                    tag = (tag + 35) * 0x2C1B3C6D & M32
                    stg = (stg + 35) * 0x2C1B3C6D & M32
                    lst = (lst + 35) * 0x297A2D39 & M32
                    if dd == 0:
                        tag = (tag + 46) * 0x2C1B3C6D & M32
                        stg = (stg + 46) * 0x2C1B3C6D & M32
                    term = c
                elif neg:
                    tag = (tag + 45) * 0x2C1B3C6D & M32
                    stg = (stg + 45) * 0x2C1B3C6D & M32
        if done:
            if g == 1 or g == 4 or g == 2 and tlen:
                tok = (tok + c + 1) * 0x2F0B4C47 & M32
                tlen += tlen < 20
                pre = (pre + c + 300) * 0x1B873593 & M32
            else:
                if tlen:
                    ftok = ftok or tok
                    tag = tok * 0x2C1B3C6D & M32
                    stg = WTG
                    lst = (lst + 87) * 0x297A2D39 & M32
                    tok = 0
                if g == 3:
                    tag = (TAG + ftok) * 0x2C1B3C6D & M32
                    ftok = 0
                    stg = STG
                    lst = 0
                else:
                    tag = (tag + c + 1) * 0x2C1B3C6D & M32
                    stg = (stg + c + 1) * 0x2C1B3C6D & M32
                    lst = (lst + c + 1) * 0x297A2D39 & M32
                num = True
                tlen = nlen = pre = neg = idg = iv = 0
                dd = -1
                ref = refs.get(tag)
                if ref:
                    h = hists.get(stg)
                    if h is None:
                        h = hists[stg] = Diffs()
                    if h.score < 0.2:
                        ref = None
                    else:
                        if h.adds < 9 or (h.adds - h.last) * 8 >= h.adds:
                            h.prepare()
                        tab = h.tab
                        ws = widths(ref, tab)
        else:
            nlen += 1
            pre = (pre + c + 1) * 0x1B873593 & M32
            if idg + (dd if dd > 0 else 0) > 15 or ref and dd > ref[1]:
                ref = None


def byte_ctx(alpha, tree, P, R, few):
    """Contexts for arbitrary bytes; R is the detected record length."""
    sign = [None] * 256
    for c, p in zip(alpha, tree.sign):
        sign[c] = p
    fmts = []
    for c in range(256):
        k = kind(c)
        fmts.append((1 if k < 2 else 2 if k == 3 else 3 if k == 4 else 4 if c > 127 else c + 5) & 255)
    M64 = (1 << 64) - 1
    S = [0] * R * 2
    lead = len(S)
    hist = f64 = w0 = off = i = lb = mp = ml = 0
    sep = 11
    seen = {}
    mconf = [min(5.0, 1.0 + k * 0.15) for k in range(33)]
    mprob = [SQ[int((v + 12.0) * 256.0)] for v in mconf]
    mcnt = [5.5] * 33
    empty = {}
    while True:
        col = i % R
        N = S[-R]
        o2 = hist & 65535
        a = (
            (hist & 255) * 0x9E3779B97F4A7C15 % P,
            o2 * 0xC2B2AE3D27D4EB4F % P,
            (hist & 0xE0E0E0E0) * 0x165667B19E3779F9 % P,
            (hist >> 24 & 255 | hist >> 48 & 0xFF00) * 0x27D4EB2F165667C5 % P,
            (col << 8 | N) * 0x85EBCA77C2B2AE63 % P,
            (sep << 12 | off & 4095) * 0xC4CEB9FE1A85EC53 % P,
            (hist & 0xFF00FF00) * 0x9FB21C651E98DF25 % P,
            w0 * 0xFF51AFD7ED558CCD % P,
            (hist & 0xF0F0) * 0xA0761D6478BD642F % P,
            (hist & 0xFFFF0000) * 0x8EBC6AF09C88C6E3 % P,
            (hist & 0xFF00FF) * 0x589965CC75374CC3 % P,
            f64 * 0xE7037ED1A0B428DB % P)
        if not few:
            a += (
                (hist & 0xFFFFFF) * 0x1D8E4E27C47D124F % P,
                (hist & M32) * 0xEB44ACCAB455D165 % P,
                (col + 1) * 0x9C6E6877736C46E3 % P,
                (N << 8 | S[-2 * R]) * 0xD6E8FEB86659FD93 % P,
                12345,
                (hist & 0xFFFF00) * 0xA24BAED4963EE407 % P)
        s = alpha[(yield a + (hist << 1 & 0x1C0 | hist >> 10 & 0x38 | hist >> 21 & 7, col & 4095,
                       (hist & 255) << 8, (f64 & 0xFFFFFF) << 8, sign[S[mp]] if ml else empty, mconf[lb], empty))]
        # ---- update ----
        S.append(s)
        i += 1
        if ml:
            q = mprob[lb]
            q += ((S[mp] == s) - q) / mcnt[lb]
            if mcnt[lb] < 250.0:
                mcnt[lb] += 1.0
            q = 0.5 if q < 0.5 else 0.9998 if q > 0.9998 else q
            mprob[lb] = q
            mconf[lb] = ST[int(q * 4096.0)]
            if S[mp] == s:
                ml += 1
                mp += 1
            else:
                ml = 0
        fmt = f64 & 255
        f64 = (f64 << 8 | fmts[s]) & M64
        hist = (hist << 8 | s) & M64
        if i >= 7:
            k = hist & 0xFFFFFFFFFFFFFF
            if not ml:
                mp = seen.get(k, 0)
                if mp:
                    ml = 7
                    j = i + lead
                    while ml < 400 and ml < mp and S[mp - 1 - ml] == S[j - 1 - ml]:
                        ml += 1
            seen[k] = i + lead
            lb = ml if ml < 16 else 16 + (ml - 16 >> 2) if ml < 32 else min(31, 20 + (ml - 32 >> 4))
        k = fmts[s]
        if k == 1 or k == 3 or k == 4:
            w0 = (w0 + (s | 32)) * 0x2F0B4C47 & M32
        else:
            w0 = 0
            if k != 2 and s != 95 and s != 46 and s != 45:
                off = 0
                sep = s << 8 | fmt
                continue
        off += 1
