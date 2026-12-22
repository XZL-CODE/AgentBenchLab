"""Shared pieces: tables, counter automaton, decomposition tree, range coder.

Everything is built with + - * / only (no math.exp/log), so both sides get bit-identical floats on any IEEE machine.
"""
from bisect import bisect_left

M32 = 0xFFFFFFFF


def _exp(x):
    y = x / 1024.0
    s = 1.0 + y * (1.0 + y * (0.5 + y * (1.0 / 6.0 + y / 24.0)))
    for _ in range(10):
        s *= s
    return s


def _ln(v):
    k = 0
    while v > 1.4:
        v *= 0.5
        k += 1
    while v < 0.7:
        v *= 2.0
        k -= 1
    z = (v - 1.0) / (v + 1.0)
    q = z * z
    return 2.0 * z * (1.0 + q * (1 / 3 + q * (0.2 + q * (1 / 7 + q * (1 / 9 + q * (1 / 11 + q / 13)))))) + k * 0.6931471805599453


SQ = [1.0 / (1.0 + _exp(12.0 - (i + 0.5) / 256.0)) for i in range(6145)]            # squash, 1/256 steps over -12..12
ST = [_ln((i + 0.5) / (4095.5 - i)) for i in range(4096)]                           # stretch, 1/4096 steps
APM0 = [1.0 / (1.0 + _exp(12.0 - j * 0.5)) for j in range(50)]


def _automaton():
    """Counter states (n0, n1, last bit while n0+n1 <= 8). The opposite count is cut back when a bit surprises."""
    ids = {(0, 0, 2): 0}
    todo = [(0, 0, 2)]
    nx = ([], [])
    init = []
    for a, b, l in todo:
        for y in (0, 1):
            n = [a, b]
            n[y] += 1
            if n[1 - y] > 4:
                n[1 - y] = int(4 + (n[1 - y] - 4) * 0.25)
            lo, hi = min(n), max(n)
            if lo + hi > (40, 30, 24, 16)[min(lo, 3)]:
                if n[y] == hi and lo < hi:
                    n[y] -= 1
                else:
                    n = [v - (v > 1) for v in n]
            k = (n[0], n[1], y if n[0] and n[1] and n[0] + n[1] <= 8 else 2)
            if k not in ids:
                ids[k] = len(todo)
                todo.append(k)
            nx[y].append(ids[k])
        init.append(_ln((b + 0.3 + 0.3 * (l == 1)) / (a + 0.3 + 0.3 * (l == 0))))
    return nx[0], nx[1], init


N0, N1, XI = _automaton()


def kind(c):
    """Character classes: 0 vowel 1 consonant 2 blank 3 digit 4 upper 5 punctuation 6 control 7 other letters 8 CJK marks."""
    if 97 <= c <= 122:
        return 0 if c in (97, 101, 105, 111, 117) else 1
    if c == 32 or c == 10:
        return 2
    if 48 <= c <= 57:
        return 3
    if 65 <= c <= 90:
        return 4
    if c < 32 or c == 127:
        return 6
    if c < 128:
        return 5
    return 8 if 0x3000 <= c < 0x3100 or c >= 0xFF00 else 7


class Tree:
    """Binary decomposition of the alphabet: classes joined by Huffman, inside a class an order-preserving balanced tree."""

    def __init__(self, alpha, weight):
        ch = []
        groups = {}
        for s, c in enumerate(alpha):
            groups.setdefault(kind(c), []).append(s)

        def split(sy):
            if len(sy) == 1:
                return ~sy[0]
            total = sum(weight[s] for s in sy)
            acc = 0
            best = None
            cut = 1
            for k in range(len(sy) - 1):
                acc += weight[sy[k]]
                d = abs(total - 2 * acc)
                if best is None or d < best:
                    best = d
                    cut = k + 1
            a = split(sy[:cut])
            b = split(sy[cut:])
            ch.append((a, b))
            return len(ch) - 1

        items = [(sum(weight[s] for s in sy), g, split(sy)) for g, sy in sorted(groups.items())]
        while len(items) > 1:
            items.sort(key=lambda t: (-t[0], t[1]))
            a = items.pop()
            b = items.pop()
            ch.append((b[2], a[2]))
            items.append((a[0] + b[0], 100 + len(ch), len(ch) - 1))
        self._finish(ch, items[0][2], len(alpha))

    def _finish(self, ch, root, nsym):
        order = [root]
        ids = {root: 0}
        for r in order:
            for c in ch[r]:
                if c >= 0:
                    ids[c] = len(order)
                    order.append(c)
        self.left = [ids.get(ch[r][0], ch[r][0]) if ch[r][0] >= 0 else ch[r][0] for r in order]
        self.right = [ids.get(ch[r][1], ch[r][1]) if ch[r][1] >= 0 else ch[r][1] for r in order]
        self.nn = len(order)
        self.path = [()] * nsym
        self.depth = [0] * self.nn
        self._walk(0, ())
        self.code = [sum(b << k for k, (_, b) in enumerate(p)) for p in self.path]
        self.size = [len(p) for p in self.path]
        self.sign = [{n: 1.0 if b else -1.0 for n, b in p} for p in self.path]

    def _walk(self, node, pre):
        self.depth[node] = min(len(pre), 3)
        for b, c in ((0, self.left[node]), (1, self.right[node])):
            if c < 0:
                self.path[~c] = pre + ((node, b),)
            else:
                self._walk(c, pre + ((node, b),))


class PlainTree(Tree):
    """Plain most-significant-bit-first decomposition of bytes."""

    def __init__(self):
        self._finish([None] + [tuple(2 * n + b if n < 128 else ~(2 * n + b - 256) for b in (0, 1)) for n in range(1, 256)], 1, 256)
        self.depth = [0] * 255


class Encoder:
    """Binary range coder kept in floats: every value is an integer below 2**53, so the arithmetic is exact and faster
    than Python's multi-digit ints. Carries are resolved once at the end."""

    enc = True

    def __init__(self):
        self.low = 0.0
        self.rng = 281474976710656.0
        self.out = []
        self.cap = 1 << 30      # give up (trial runs) after this many 16-bit units

    def bit(self, p, y):
        """Code y with probability p = P(y=1)."""
        r = self.rng * p // 1.0
        if y:
            self.rng = r
        else:
            self.low += r
            self.rng -= r
        while self.rng < 4294967296.0:
            q = self.low // 4294967296.0
            self.out.append(q)
            self.low = (self.low - q * 4294967296.0) * 65536.0
            self.rng *= 65536.0
        return y

    def finish(self):
        """Pick the value with most trailing zeros inside the final interval; the decoder reads zeros past the end."""
        low = int(self.low)
        for k in range(48, -1, -1):
            m = (1 << k) - 1
            v = (low + m) & ~m
            if v < low + int(self.rng):
                break
        out = [int(q) for q in self.out] + [v >> 32, v >> 16 & 65535, v & 65535]
        carry = 0
        raw = bytearray()
        for q in reversed(out):
            q += carry
            carry = q >> 16
            raw += bytes((q & 255, q >> 8 & 255))
        raw.reverse()
        return bytes(raw).rstrip(b"\0")


class Decoder:
    enc = False

    def __init__(self, blob, pos):
        raw = bytes(blob[pos:]) + bytes(16 - (len(blob) - pos & 1))
        self.buf = [float(raw[i] << 8 | raw[i + 1]) for i in range(0, len(raw), 2)]
        self.value = (self.buf[0] * 65536.0 + self.buf[1]) * 65536.0 + self.buf[2]
        self.pos = 3
        self.rng = 281474976710656.0

    def bit(self, p, _=0):
        r = self.rng * p // 1.0
        if self.value < r:
            self.rng = r
            y = 1
        else:
            self.value -= r
            self.rng -= r
            y = 0
        while self.rng < 4294967296.0:
            self.rng *= 65536.0
            self.value = self.value * 65536.0 + (self.buf[self.pos] if self.pos < len(self.buf) else 0.0)
            self.pos += 1
        return y


class Bits:
    """Small adaptive bit models on top of the coder, for headers and other low-volume side information."""

    def __init__(self, rc):
        self.rc = rc
        self.p = {}

    def bit(self, key, y=0, p0=0.5):
        p, n = self.p.get(key, (p0, 2))
        y = self.rc.bit(min(0.99, max(0.01, p)), y)
        self.p[key] = (p + (y - p) / (n + 1.0), min(n + 1, 30))
        return y

    def num(self, key, v=0):
        """Elias-gamma style number >= 0 with adaptive length bits."""
        v += 1
        k = v.bit_length() - 1
        i = 0
        while self.bit((key, i), int(i < k)):
            i += 1
        r = 1
        for j in range(i - 1, -1, -1):
            r = r << 1 | self.bit((key, i, r if i < 4 or j >= i - 2 else -j), v >> j & 1)
        return r - 1


P10 = [10 ** k for k in range(20)]


class Diffs:
    """Adaptive distribution of integer differences: one bucket per octave and sign plus exact counts for |d| < 2**exact.

    score tracks how often the distribution was clearly better than guessing digits, so useless fields switch it off.
    """

    __slots__ = ("ds", "dc", "oct", "n", "adds", "last", "score", "tab", "limit", "exact")

    def __init__(self, limit=400.0, exact=12):
        self.limit = limit
        self.exact = exact
        self.ds = []
        self.dc = []
        self.oct = [[0.0] * 65, [0.0] * 65]
        self.n = 0.0
        self.adds = 0
        self.last = 0
        self.score = 1.0
        self.prepare()

    def rate(self, d, places):
        p = below(d + 1, self.tab) - below(d, self.tab)
        self.score += ((p * P10[places] > 3.0) - self.score) * 0.1

    def add(self, d):
        a = abs(d)
        k = a.bit_length()
        if k > 64:
            return
        self.oct[d < 0][k] += 1.0
        self.n += 1.0
        self.adds += 1
        if k <= self.exact:
            i = bisect_left(self.ds, d)
            if i < len(self.ds) and self.ds[i] == d:
                self.dc[i] += 1.0
            else:
                self.ds.insert(i, d)
                self.dc.insert(i, 1.0)
        if self.n > self.limit:
            self.n *= 0.5
            self.oct = [[v * 0.5 for v in r] for r in self.oct]
            self.dc = [v * 0.5 for v in self.dc]

    def prepare(self):
        """Rebuild the cumulative tables: below(x) = offset[k] + slope[k] * x + spikes for |x| in octave k."""
        self.last = self.adds
        exact = self.exact
        t = 1.0 / (self.n + 1.2)
        off = ([], [])
        slope = ([], [])
        spike = ([], [])
        for q in (0, 1):
            c = 0.0
            h = 0.5
            for k, C in enumerate(self.oct[q]):
                p = 0.0 if q and not k else (C + (0.02 if k < 24 else 0.002)) * t
                if k <= exact:
                    s = p / (C + 4.0)
                    p = s * 4.0
                    spike[q].append(s)
                if k:
                    slope[q].append(p / h)
                    off[q].append(c - p / h * (h - q))
                else:
                    slope[q].append(p)
                    off[q].append(0.0)
                h *= 2.0
                c += p
            off[q].append(c)
        cs = [0.0]
        c = 0.0
        for d, v in zip(self.ds, self.dc):
            c += v * spike[d < 0][abs(d).bit_length()]
            cs.append(c)
        self.tab = (off[0], slope[0], off[1], slope[1], self.ds[:], cs)


def below(x, tab):
    """Mass of the differences < x, up to a constant."""
    if x > 0:
        k = x.bit_length()
        if k > 64:
            return tab[0][65] + tab[5][-1]
        return tab[0][k] + tab[1][k] * x + tab[5][bisect_left(tab[4], x)]
    if x < 0:
        k = x.bit_length()
        if k > 64:
            return -tab[2][65]
        return tab[3][k] * x - tab[2][k] + tab[5][bisect_left(tab[4], x)]
    return tab[5][bisect_left(tab[4], 0)]
