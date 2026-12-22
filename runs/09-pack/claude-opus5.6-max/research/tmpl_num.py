STC = [max(-7.6, min(7.6, v)) for v in ST]                                          # stretch with a floor on certainty


class Shape:
    """Learned distribution of residual / scale on 96 cells of width 1/6, as offset[k] + slope[k] * z."""

    prior = None

    def __init__(self):
        if Shape.prior is None:
            f = []
            for i in range(97):
                z = (i - 48) / 6.0
                t = z / 1.2533
                f.append(0.5 / (1.0 + _exp(-1.386 * z)) + 0.5 / (1.0 + _exp(max(-12.0, min(12.0, -1.5976 * t - 0.070565 * t * t * t)))))
            Shape.prior = [60.0 * (f[i + 1] - f[i]) + 0.024 for i in range(96)]
        self.h = Shape.prior[:]
        self.adds = 0
        self.next = 4
        self.build()

    def build(self):
        t = 0.0
        for v in self.h:
            t += v
        t = 1.0 / t
        c = 0.0
        off = []
        slope = []
        for k, v in enumerate(self.h):
            v *= t
            slope.append(v)
            off.append(c - k * v)
            c += v
        self.off = off
        self.slope = slope

    def add(self, z):
        self.h[0 if z < 0.0 else 95 if z >= 96.0 else int(z)] += 1.0
        self.adds += 1
        if self.adds >= self.next:
            self.next = self.adds + 4 + (self.adds >> 4)
            if self.adds > 6000:
                self.adds = 3000
                self.next = 3200
                self.h = [v * 0.5 for v in self.h]
            self.build()


def solve(A, w):
    """Solve the symmetric system given as upper-triangular rows with the right-hand side appended; keep w if singular."""
    n = len(A)
    reg = 0.0
    for r in A:
        reg += r[0]
    reg = 0.00001 * reg / n + 1e-6
    for r in A:
        r[0] += reg
    for k in range(n):
        r = A[k]
        if r[0] <= 1e-12:
            return w
        p = 1.0 / r[0]
        for i in range(1, n - k):
            f = r[i] * p
            A[k + i] = [a - f * b for a, b in zip(A[k + i], r[i:])]
    w = []
    for r in reversed(A):
        s = r[-1]
        for a, b in zip(r[1:-1], w):
            s -= a * b
        w.insert(0, s / r[0])
    return w


class Scales:
    """Expected |residual| per activity bucket."""

    def __init__(self, floor):
        self.floor = floor
        self.s = [0.0] * 25
        self.n = [0.0] * 25


def bucket(act):
    m, e = frexp(act + 0.02)
    e = 2 * e + 4 + (m >= 0.7071)
    return 0 if e < 0 else 24 if e > 24 else e


def to_int(v, size):
    """Order-preserving integer image of a float (sign-magnitude folded to offset binary)."""
    if size == 4:
        v = 3.4e38 if v > 3.4e38 else -3.4e38 if v < -3.4e38 else v
        u = unpack("<I", pack("<f", v))[0]
        return u ^ 0xFFFFFFFF if u >> 31 else u | 0x80000000
    u = unpack("<Q", pack("<d", v))[0]
    return u ^ 0xFFFFFFFFFFFFFFFF if u >> 63 else u | 1 << 63


def to_float(x, size):
    if size == 4:
        v = unpack("<f", pack("<I", x & 0x7FFFFFFF if x >> 31 else x ^ 0xFFFFFFFF))[0]
    else:
        v = unpack("<d", pack("<Q", x & (1 << 63) - 1 if x >> 63 else x ^ 0xFFFFFFFFFFFFFFFF))[0]
    return v if -1e15 < v < 1e15 else 0.0


def smooth_ctx(size, isfloat, ch, off, scale, order, every, row, near, window, diffs):
    """Coroutine for sampled signals and images: two adaptive linear predictors plus a histogram of plain differences.

    Signals (row = 0) regress on the previous `order` values; their covariance matrices are shifted copies of older rows,
    so one row per sample is enough. Images regress on the listed neighbours with ordinary covariance updates.
    """
    w = size * 8
    top = (1 << w) - 1
    inv = 1.0 / scale
    K = order
    K2 = 6 if row else min(16, order)
    X = [1 << w - 1] * (max(near) if row else ch)
    lead = len(X)
    V = [0.0] * max(lead, K + 2)
    pad = len(V) - lead
    R = V[:]
    rows = [[0.0] * (K + 1) for _ in range(K + ch + 2)]
    rows2 = [[0.0] * (K2 + 1) for _ in range(K2 + ch + 2)]
    cov = [[[0.0] * (K + 1 - p) for p in range(K)] for _ in range(ch)]
    cov2 = [[[0.0] * (K2 + 1 - p) for p in range(K2)] for _ in range(ch)]
    first = [0.0] * K
    first[0 if row else ch - 1] = 1.0
    W1 = [first] * ch
    W2 = [first[:K2] if row or ch <= K2 else first] * ch
    floor = 0.2 * scale if not isfloat else 0.0
    S1 = [Scales(floor) for _ in range(ch)]
    S2 = [Scales(floor) for _ in range(ch)]
    H1 = [Shape() for _ in range(ch)]
    H2 = [Shape() for _ in range(ch)]
    D1 = [Diffs(1000.0, 16) for _ in range(ch)]
    D2 = [Diffs(1000.0, 16) for _ in range(ch)]
    i = 0
    L1, L2 = 0.998, 0.99
    act4 = near[:4] if row else (1, 2, 3, 4)
    while True:
        t = i // ch
        if row:
            f = i % row % ch
            h = [V[-o] for o in near]
        else:
            f = i % ch
            h = V[-1:-K - 2:-1]
            v = h[0]
            rows.append([a * L1 + v * b for a, b in zip(rows[-ch], h)])
            rows2.append([a * L2 + v * b for a, b in zip(rows2[-ch], h)])
            if len(rows) > 1000:
                del rows[:-K - ch - 2]
                del rows2[:-K2 - ch - 2]
            if t >= 8:
                if t % every == 0 or t < 2 * K and t % 8 == 0:
                    b = rows[-ch]
                    W1[f] = solve([rows[-1 - ch - p][:K - p] + [b[p + 1]] for p in range(K)], W1[f])
                if t % 32 == 0 or t == 16:
                    b = rows2[-ch]
                    W2[f] = solve([rows2[-1 - ch - p][:K2 - p] + [b[p + 1]] for p in range(K2)], W2[f])
        p1 = 0.0
        for a, b in zip(W1[f], h):
            p1 += a * b
        p2 = 0.0
        for a, b in zip(W2[f], h):
            p2 += a * b
        act = (abs(R[-act4[0]]) + abs(R[-act4[1]])) * 0.35 + (abs(R[-act4[2]]) + abs(R[-act4[3]])) * 0.15
        k = bucket(act)
        s1, s2 = S1[f], S2[f]
        e1 = s1.s[k] or max(act, 0.5 * scale)
        e2 = s2.s[k] or max(act, 0.5 * scale)
        if isfloat:
            q1 = to_int(p1 * inv + off, size)
            q2 = to_int(p2 * inv + off, size)
            g1 = max(1.0, (to_int((p1 + e1) * inv + off, size) - to_int((p1 - e1) * inv + off, size)) * 0.5)
            g2 = max(1.0, (to_int((p2 + e2) * inv + off, size) - to_int((p2 - e2) * inv + off, size)) * 0.5)
        else:
            q1 = p1 * inv + off
            q2 = p2 * inv + off
            g1 = e1 * inv
            g2 = e2 * inv
        g1 = 6.0 / g1
        g2 = 6.0 / g2
        m1 = 48.0 - (q1 + 0.5) * g1
        m2 = 48.0 - (q2 + 0.5) * g2
        k1 = int(q1 + 0.5) if q1 > 0 else 0
        k1 = top if k1 > top else k1
        N = X[-(row and near[0] or ch)]
        d1 = D1[f]
        a1, a2 = H1[f], H2[f]
        if not window:
            U = X[-row]
            B = X[-1]
            d2 = D2[f]
            x = yield (f, w, N, d1.tab, k1, d2.tab, m1, g1, a1.off, a1.slope, m2, g2, a2.off, a2.slope,
                       f * 0x27D4EB2F & 0x3FFFFF, ((B << 2 | f) * 0x9E3779B1 + 77 & M32) >> 10,
                       (((U >> 2) << 8 | N >> 2) * 0x85EBCA6B + f * 0x3C6EF372 & M32) >> 10, ((k1 << 2 | f) * 0xA24BAED5 + 99 & M32) >> 10)
        else:
            kw = (int(72.0 / g1) + 1).bit_length()
            if kw > w - 2:
                kw = base = 0
            else:
                base = k1 - (1 << kw - 1)
                base = 0 if base < 0 else top + 1 - (1 << kw) if base > top + 1 - (1 << kw) else base
            x = yield f, w, N, d1.tab if diffs else None, m1, g1, a1.off, a1.slope, m2, g2, a2.off, a2.slope, base, kw
        # ---- learn ----
        v = ((to_float(x, size) if isfloat else x) - off) * scale
        X.append(x)
        V.append(v)
        R.append(v - p1)
        i += 1
        for z, e, r in ((s1, e1, abs(v - p1)), (s2, e2, abs(v - p2))):
            n = z.n[k]
            z.n[k] = n + 1.0
            z.s[k] = max(z.floor, r * 0.7 + act * 0.3 + 1e-9 if n == 0.0 else z.s[k] + (r - z.s[k]) / (100.0 if n > 98.0 else n + 1.5))
        a1.add(x * g1 + m1 + 0.5 * g1)
        a2.add(x * g2 + m2 + 0.5 * g2)
        if diffs:
            d1.add(x - N)
            if d1.adds < 9 or (d1.adds - d1.last) * 8 >= d1.adds:
                d1.prepare()
        if not window:
            d2.add(x - k1)
            if d2.adds < 9 or (d2.adds - d2.last) * 8 >= d2.adds:
                d2.prepare()
        if row:
            h.append(v)
            for C, l, m, W, e in ((cov[f], L1, K, W1, every), (cov2[f], L2, K2, W2, 16 if window else 4)):
                q = h if m == K else h[:m] + [v]
                for p in range(m) if t & 1 or t < 2000 or not window else ():
                    a = q[p]
                    C[p] = [y * l + a * b for y, b in zip(C[p], q[p:])]
                if t % e == 0 and t > 8:
                    W[f] = solve([r[:] for r in C], W[f])


def record_ctx(widths, keys):
    """Coroutine for fixed-layout records: differences to the previous record (or the previous one with the same key field)
    and to its linear extrapolation, plus a few exact contexts."""
    nf = len(widths)
    last = [{} for _ in widths]
    D1 = [Diffs(1000.0, 16) for _ in widths]
    D2 = [Diffs(1000.0, 16) for _ in widths]
    prev = [0] * nf
    now = [0] * nf
    x = 0
    while True:
        for f in range(nf):
            w = widths[f]
            k = now[keys[f]] if keys[f] >= 0 else 0
            N, NN = last[f].get(k) or (prev[f], prev[f])
            L = 2 * N - NN
            L = 0 if L < 0 else (1 << w) - 1 if L >> w else L
            a, b = D1[f], D2[f]
            z = f * 0x9E3779B1
            W = x
            x = yield (f, w, N, a.tab, L, b.tab, None, None, None, None, None, None, None, None, z & 0x3FFFFF, ((N * 0x9E3779B97F4A7C15 + z) * 0xC2B2AE3D & M32) >> 10,
                       ((W * 0x9E3779B97F4A7C15 + z) * 0x27D4EB2F & M32) >> 10, (((N * 0x9E3779B97F4A7C15 + NN) * 0x85EBCA77 + z) * 0xA24BAED5 & M32) >> 10)
            now[f] = x
            prev[f] = x
            last[f][k] = (x, N)
            a.add(x - N)
            b.add(x - L)
            if a.adds < 9 or (a.adds - a.last) * 8 >= a.adds:
                a.prepare()
                b.prepare()
