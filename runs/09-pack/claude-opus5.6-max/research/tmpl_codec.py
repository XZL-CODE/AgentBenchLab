"""Lossless compressor for single inputs up to 128 KiB: compress(data) -> blob, decompress(blob) -> data.

Blob: one mode byte, then for every mode but RAW the length as a varint and one range-coded stream.
    0 RAW     stored bytes
    1 TEXT    UTF-8 / 2 UTF-16LE / 3 UTF-16BE, modelled per code point (cmtext.text_ctx)
    4 BYTES   anything else, modelled per byte (cmtext.byte_ctx)
    5 SIGNAL  arrays of numbers, interleaved channels (cmnum.smooth_ctx)
    6 IMAGE   8-bit samples with rows (cmnum.smooth_ctx with a row length)
    7 RECORD  fixed-size records of typed fields (cmnum.record_ctx)
An empty input is an empty blob. See REPORT.md for the models.
"""
from collections import Counter
from math import frexp
from struct import pack, unpack

from cmbase import Bits, Decoder, Encoder, PlainTree, Tree, kind
from cmnum import fields, record_ctx, signal, smooth_ctx, solve
from cmtext import byte_ctx, mixbig, mixfew, text_ctx

# How common each ASCII character is in ordinary text files: chance of appearing at all (tenths) and half-octave frequency.
SEEN = "00000000019000000000000000000000845311134434678688888888887335431677777775777677775727775664464241529899988988898998499888866831300"
FREQ = "aaaaaaaaamraaaaaaaaaaaaaaaaaaaaaxfrjeffmnnjkrosqsrrqqppqppqkmomfhrkplnkplmiilkmllilmqkijhjjlflaojtprqupqrtmoqpstqisstronkmmkjkaa"
HANZI = ("的一是不了在人有我他这个们中来上大为和国地到以说时要就出会可也你对生能而子那得于着下自之年过发后作里用道行所然家种事成方多经么去"
         "法学如都同现当没动面起看定天分还进好小部其些主样理心她本前开但因只从想实日军者意无力它与长把机十民第公此已工使情明性知全三又关"
         "点正业外将两高间由问很最重并物手应战向头文体政美相见被利什二等产或新己制身果加西斯月话合回特代内信表化老给世位次度门任常先海通"
         "教儿原东声提立及比员解水名真论处走义各入几口认条平系气题活尔更别打女变四神总何电数安少报才结反受目太量再感建务做接必场件计管期"
         "市直德资命山金指克许统区保至队形社便空决治展马科司五基眼书非则听白却界达光放强即像难且权思王象完设式色路记南品住告类求据程北边"
         "死张该交规万取拉格望觉术领共确传师观清今切院让识候带导争运")
TABLE = 33549401        # hash range of the context tables, a prime below 2**25
P10 = [10.0 ** k for k in range(8)]
PRIMED = @PRIMED@
PRIMER = r"@PRIMER@"
WARM = []
STRICT = False          # tests set this to see errors instead of the stored fallback


def _varint(v):
    out = bytearray()
    while v > 127:
        out.append(v & 127 | 128)
        v >>= 7
    out.append(v)
    return bytes(out)


# ---------------------------------------------------------------- text

def _alphabet(b, cnt, n):
    """Code the set of used characters and a coarse frequency class for each; returns (code points, tree weights)."""
    enc = cnt is not None
    cnt = cnt or {}
    alpha = []
    weight = []
    total = sum(2.0 ** ((ord(c) - 97) * 0.5) for c in FREQ)

    def level(c, guess):
        # frequency class: nearest power of four, coded as the distance from the guess
        g = frexp(guess)[1] >> 1
        want = 0
        if enc:
            m, e = frexp(cnt[c])
            e = e - 1 + (m >= 0.7071)
            want = (e + 1 >> 1) - g
        want = b.num("lv", 2 * want if want >= 0 else -2 * want - 1)
        want = (want >> 1 if want & 1 == 0 else -(want + 1 >> 1)) + g
        alpha.append(c)
        weight.append(4.0 ** want)

    for c in range(128):
        p = min(0.97, max(0.004, int(SEEN[c]) * 0.105))
        if b.rc.bit(p, int(c in cnt)):
            level(c, n * 2.0 ** ((ord(FREQ[c]) - 97) * 0.5) / total + 0.5)
    rest = sorted(c for c in cnt if c > 127)
    k = b.num("hi", len(rest))
    if not k:
        return alpha, weight
    found = []
    if b.bit("list", int(sum(c in cnt for c in map(ord, HANZI)) * 4 > k)):
        done = set()
        for r, c in enumerate(HANZI):
            if c not in done and len(found) < k:
                done.add(c)
                if b.bit(("h", r // 80), int(ord(c) in cnt), 0.6):
                    found.append(ord(c))
        skip = set(found)
        rest = [c for c in rest if c not in skip]
    last = 127
    for i in range(k - len(found)):
        c = last + 1 + b.num("gap", rest[i] - last - 1 if enc else 0)
        found.append(c)
        last = c
    found.sort()
    plain = [c for c in found if kind(c) == 7]
    even = len(plain) > 100
    if even:            # large alphabets: one shared weight for the letters, frequencies would cost more than they save
        w = 2.0 ** b.num("avg", (sum(cnt[c] for c in plain) // len(plain)).bit_length() if enc else 0)
    for c in found:
        if even and kind(c) == 7:
            alpha.append(c)
            weight.append(w)
        else:
            level(c, n / 200.0 + 0.5)
    return alpha, weight


def _warmup():
    """The warm-up text: generic snippets of common formats, stored compressed by this codec itself."""
    if not WARM and PRIMED:
        raw = bytearray()
        for i in range(0, len(PRIMER), 5):
            v = 0
            for c in PRIMER[i:i + 5]:
                v = v * 85 + ord(c) - 35
            raw += v.to_bytes(4, "big")
        word = []
        for c in _text(Decoder(raw, 0), None, PRIMED, 0):
            word.append(c)
            if c == 32 or c == 10:
                WARM.append(word)
                word = []
    return WARM


def _text(rc, syms, n, warm):
    """Code (syms given) or decode n code points; warm: first train on the words of the warm-up text the alphabet covers."""
    enc = rc.enc
    b = Bits(rc)
    alpha, weight = _alphabet(b, Counter(syms) if enc else None, n)
    if len(alpha) == 1:
        return alpha * n
    tree = Tree(alpha, weight)
    few = 0
    if enc:
        index = {c: i for i, c in enumerate(alpha)}
        syms = [index[c] for c in syms]
        few = int(sum(tree.size[s] for s in syms) > 420000)
    few = b.bit("few", few)
    out = []
    if b.bit("warm", warm):
        index = {c: i for i, c in enumerate(alpha)}
        for w in _warmup():
            if all(c in index for c in w):
                out += [index[c] for c in w]
    warm = len(out)
    if enc:
        out += syms
    (mixfew if few else mixbig)(rc, out, warm + n, tree, text_ctx(alpha, tree, TABLE, few), TABLE, warm)
    return None if enc else [alpha[s] for s in out[warm:]]


def _bytes(rc, data, n, stride):
    b = Bits(rc)
    stride = b.num("stride", stride)
    few = b.bit("few", int(n > 45000))
    if few:         # large inputs: a frequency tree needs fewer decisions per byte than the plain eight
        alpha, weight = _alphabet(b, Counter(data) if rc.enc else None, n)
        if len(alpha) == 1:
            return bytes(alpha) * n
        tree = Tree(alpha, weight)
        tree.depth = [0] * tree.nn
    else:
        alpha = range(256)
        tree = PlainTree()
    index = {c: i for i, c in enumerate(alpha)}
    out = [index[c] for c in data] if rc.enc else []
    (mixfew if few else mixbig)(rc, out, n, tree, byte_ctx(alpha, tree, TABLE, stride, few), TABLE, 0)
    return bytes([alpha[s] for s in out])


# ---------------------------------------------------------------- numbers

def _load(data, pos, step, size, how, big):
    """Fields as order-preserving unsigned integers. how: 0 unsigned, 1 signed, 2 float, 3+k float with k decimals."""
    order = "big" if big else "little"
    top = 1 << size * 8 - 1
    out = [int.from_bytes(data[p:p + size], order) for p in range(pos, len(data) - size + 1, step)]
    if how == 1:
        return [v ^ top for v in out]
    if how == 2:
        return [v ^ 2 * top - 1 if v & top else v | top for v in out]
    if how > 2:
        f = (">" if big else "<") + ("f" if size == 4 else "d")
        q = P10[how - 3]
        return [round(unpack(f, data[p:p + size])[0] * q) + 0x80000000 for p in range(pos, len(data) - size + 1, step)]
    return out


def _store(x, size, how, big):
    top = 1 << size * 8 - 1
    if how == 1:
        x ^= top
    elif how == 2:
        x = x ^ top if x & top else x ^ 2 * top - 1
    elif how > 2:
        return pack((">" if big else "<") + ("f" if size == 4 else "d"), (x - 0x80000000) / P10[how - 3])
    return x.to_bytes(size, "big" if big else "little")


def _numeric(rc, mode, spec, data, n):
    """Code data (or decode n bytes) with a numeric layout. spec is a flat list of small non-negative integers."""
    enc = rc.enc
    b = Bits(rc)
    k = b.num("len", len(spec) if enc else 0)
    spec = [b.num("spec", spec[i] if enc else 0) for i in range(k)]
    phase, step = spec[0], spec[1]
    count = (n - phase) // step
    edge = b""
    if enc:
        edge = data[:phase] + data[phase + count * step:]
    raw = bytearray()
    for i in range(n - count * step):
        v = 1
        for s in range(7, -1, -1):
            v = v << 1 | b.bit(("raw", v), edge[i] >> s & 1 if enc else 0)
        raw.append(v & 255)
    if mode == 7:
        big, nf = spec[2], spec[3]
        sizes = [1 << (v & 3) for v in spec[4:4 + nf]]
        hows = [v >> 2 for v in spec[4:4 + nf]]
        keys = [v - 1 for v in spec[4 + nf:]]
        xs = []
        if enc:
            cols = []
            p = phase
            for s, h in zip(sizes, hows):
                cols.append(_load(data[:phase + count * step], p, step, s, h, big))
                p += s
            xs = [v for r in zip(*cols) for v in r]
        fields(rc, xs, count * nf, record_ctx([32 if h > 2 else 8 * s for s, h in zip(sizes, hows)], keys), nf)
        if enc:
            return None
        body = b"".join([_store(x, sizes[i % nf], hows[i % nf], big) for i, x in enumerate(xs)])
    else:
        ch, code, off, sx = spec[2:6]
        size, how, big = 1 << (code & 3), code >> 3, code >> 2 & 1
        real = how == 2
        w = 32 if how > 2 else size * 8
        off = (off >> 1 if off & 1 == 0 else -(off + 1 >> 1)) if real else off << w - 8
        scale = 2.0 ** (sx - 80)
        m = count * step // size
        xs = _load(data[:phase + m * size], phase, size, size, how, big) if enc else []
        if mode == 6:
            row, fast = spec[6:8]
            near = (ch, row, row + ch, row - ch) + ((1, ch + 1, row + 1, 2, ch + 2, row + 2) if ch > 2 else (2 * ch, 2 * row))
            gen = smooth_ctx(1, False, ch, off, scale, len(near), 32 if fast else 8, row, near, fast, True)
            (signal if fast else fields)(rc, xs, m, gen, ch)
        else:
            order = 64 if m <= 70000 else 32
            every = 128 if m <= 20000 else 256 if m <= 40000 else 512
            signal(rc, xs, m, smooth_ctx(w // 8, real, ch, off, scale, order, every, 0, (), 1, spec[6]), ch)
        if enc:
            return None
        body = b"".join([_store(x, size, how, big) for x in xs])
    return bytes(raw[:phase]) + body + bytes(raw[phase:])


# ---------------------------------------------------------------- choosing a layout (compressor only)

def _lags(data, top):
    """For every distance the share of equal bytes plus that of equal high nibbles, via big-integer xor."""
    n = len(data)
    x = int.from_bytes(data, "little")
    h = x & int.from_bytes(b"\xf0" * n, "little")
    out = [0.0]
    for lag in range(1, min(top, n // 3) + 1):
        k = n - lag
        m = (1 << 8 * k) - 1
        a = ((x ^ x >> 8 * lag) & m).to_bytes(k, "little").count(0) / k
        out.append(a + ((h ^ h >> 8 * lag) & m).to_bytes(k, "little").count(0) / k)
    return out


def _bits(ds):
    """Rough cost in bits per value of coding these differences."""
    ls = [abs(d).bit_length() for d in ds]
    z = ls.count(0)
    o = ls.count(1)
    return (sum(ls) + 1.6 * (len(ls) - z - o) + o + 0.3 * z) / max(1, len(ls))


def _decimals(vals, fmt):
    """Smallest k such that every value is a k-decimal number stored as a float, or -1."""
    for k in range(7):
        q = P10[k]
        try:
            if all(-2e9 < v * q < 2e9 and pack(fmt, round(v * q) / q) == pack(fmt, v) for v in vals):
                return k
        except (ValueError, OverflowError):
            return -1
    return -1


def _how(data, pos, step, size, how, big):
    """Turn 'float' into 'float with k decimals' where that is exact for all values."""
    if how != 2:
        return min(how, 2) if how < 3 else _how(data, pos, step, size, 2, big)
    f = (">" if big else "<") + ("f" if size == 4 else "d")
    vals = [unpack(f, data[p:p + size])[0] for p in range(pos, len(data) - size + 1, step)]
    k = _decimals(vals[:50], f)
    if k >= 0:
        k = _decimals(vals, f)
    return 3 + k if k >= 0 else 2


def _predict(xs, ch):
    """Estimated bits per value for a numeric series: plain, doubled or 16-tap linear differences, whichever is best."""
    a = _bits([p - q for p, q in zip(xs[ch:], xs)])
    a = min(a, _bits([p - 2 * q + r for p, q, r in zip(xs[2 * ch:], xs[ch:], xs)]))
    m = sum(xs) // len(xs)
    v = [float(q - m) for q in xs]
    if len(v) < 300 or max(v) - min(v) > 1e10:
        return a
    A = [[0.0] * (17 - i) for i in range(16)]
    for t in range(16 * ch, len(v)):
        h = v[t - ch:t - 16 * ch - 1:-ch] if t > 16 * ch else v[t - ch::-ch]
        h = h[:16] + [v[t]]
        for i in range(16):
            y = h[i]
            A[i] = [p + y * q for p, q in zip(A[i], h[i:])]
    w = solve(A, None)
    if w:
        a = min(a, _bits([int(v[t] - sum([p * q for p, q in zip(w, v[t - ch::-ch])])) for t in range(16 * ch, len(v))]))
    return a


def _signals(data, lags):
    """Candidate layouts for arrays: [(estimated bits per byte, spec)]."""
    n = len(data)
    mid = max(0, n // 2 - 3000) & ~63
    part = data[mid:mid + 6400]
    found = []
    for size in (1, 2, 4, 8):
        if len(part) < 24 * size:
            break
        chans = {1} | {k // size for k in lags if k % size == 0 and k <= 6 * size}
        for big in (0, 1) if size > 1 else (0,):
            for how in (1, 2) if size > 2 else (1,):
                for ch in sorted(chans):
                    best = None
                    for phase in range(size):
                        z = _how(part[phase:phase + 40 * size], 0, size, size, how, big)
                        xs = _load(part[phase:phase + (300 if z < 3 else 40) * size], 0, size, size, z, big)
                        c = _bits([p - q for p, q in zip(xs[ch:], xs)])
                        if z == 1:
                            half = 1 << 8 * size - 1        # the same bits read as unsigned
                            u = _bits([(p ^ half) - (q ^ half) for p, q in zip(xs[ch:], xs)])
                            if u < c:
                                c, z = u, 0
                                xs = [p ^ half for p in xs]
                        if best is None or c < best[0]:
                            best = (c, phase, z, xs)
                    c, phase, z, xs = best
                    if z < 2 and size < 4 and ch < 3:
                        c = min(c, _predict(_load(part[phase:], 0, size, size, z, big)[:1000], ch))
                    found.append((c / size, size, z, big, ch, phase))
    found.sort()
    out = []
    for cost, size, how, big, ch, phase in found:
        if cost > 7.3 or len(out) > 1 or out and (cost > out[0][0] * 1.1 or how == out[0][1][3] >> 3 and size == 1 << (out[0][1][3] & 3)):
            break
        how = _how(data, phase, size, size, how, big)
        xs = _load(data, phase, size, size, how, big)
        if how == 2:
            f = (">" if big else "<") + ("f" if size == 4 else "d")
            vals = [unpack(f, data[p:p + size])[0] for p in range(phase, n - size + 1, size)]
            vals = [v if -1e15 < v < 1e15 else 0.0 for v in vals]
            off = int(sum(vals) / len(vals))
            off = 2 * off if off >= 0 else -2 * off - 1
            step = sorted([abs(p - q) for p, q in zip(vals[ch:], vals)][-4000:])
            e = 6 - frexp(step[len(step) // 2] or 1.0)[1]
        else:
            w = 32 if how > 2 else size * 8
            off = min(255, (sum(xs) // len(xs) + (1 << w - 8 >> 1)) >> w - 8)
            step = sorted([abs(p - q) for p, q in zip(xs[ch:], xs)][-4000:])
            e = min(0, 7 - step[len(step) // 2].bit_length())
            if data[:4] == b"RIFF" and data[36:40] == b"data":
                phase = 44
            else:       # a file header read as numbers would upset the predictor: start after the last early jump
                jump = 40 * step[len(step) // 2] + 40
                for t in range(min(64, len(xs)) - 1, ch - 1, -1):
                    if abs(xs[t] - xs[t - ch]) > jump:
                        phase += (t - ch + 1) * size
                        break
        code = size.bit_length() - 1 | big << 2 | how << 3
        out.append((cost, [phase, size, ch, code, off, max(0, min(160, e + 80)), int(size > 2 or how > 1 or size == 2 and len(xs) <= 20000)]))
    return out


def _since(xs, ks):
    """Differences to the previous value seen with the same key."""
    last = {}
    ds = []
    for x, k in zip(xs, ks):
        if k in last:
            ds.append(x - last[k])
        last[k] = x
    return ds


def _records(data, step):
    """Best field layout for records of this length: (estimated bits per byte, spec)."""
    rows = min(300, 9000 // step, len(data) // step - 2)
    base = (len(data) // step - rows) // 2 * step
    best = None
    for big in (0, 1):
        cols = {}
        cost = {}
        for o in range(step):
            for size in (1, 2, 4, 8):
                for how in (0, 1, 2) if size > 2 else (0, 1) if size == 2 else (0,):
                    if size > step:
                        continue
                    z = _how(data[base + o:base + o + 40 * step], 0, step, size, how, big)
                    xs = _load(data[base + o:base + o + (rows if z < 3 else 40) * step], 0, step, size, z, big)
                    c = _bits([p - q for p, q in zip(xs[1:], xs)])
                    if size < 8:
                        cnt = Counter(xs)
                        if len(cnt) < 60:
                            c = min(c, (sum(v * frexp(len(xs) / v)[1] for v in cnt.values()) + 8 * size * len(cnt)) / len(xs))
                    cols[o, size, how] = xs
                    c += 0.1 * how
                    if (o, size) not in cost or c < cost[o, size][0]:
                        cost[o, size] = (c, how)
        # a low-cardinality field that makes the others more predictable becomes the first field of the record
        lead = None
        if step <= 48:
            gain = 1.0
            for o, size, how in list(cols):
                ks = cols[o, size, how]
                if size < 3 and how == 0 and 2 < len(set(ks)) <= rows // 8:
                    alt = {}
                    for (p, s, h), xs in cols.items():
                        if s > 1 and len(xs) == rows and (p - o) % step >= size and (p - o) % step + s <= step:
                            c = _bits(_since(xs, ks)) + 0.1 * h
                            if c < cost[p, s][0] - 0.3 and c < alt.get((p, s), (99.0,))[0]:
                                alt[p, s] = (c, h)
                    g = sum(cost[q][0] - v[0] for q, v in alt.items()) / 2
                    if g > gain:
                        gain = g
                        lead = (o, alt)
        if lead:
            cost.update(lead[1])
        for phase in (lead[0],) if lead else range(step):
            tail = [(0.0, None)] * (step + 1)
            for k in range(step - 1, -1, -1):
                o = (phase + k) % step
                tail[k] = min((cost[o, z][0] + tail[k + z][0], z) for z in (1, 2, 4, 8) if k + z <= step and (o, z) in cost)
            if best is None or tail[0][0] < best[0] - 0.01:
                f = []
                k = 0
                while k < step:
                    z = tail[k][1]
                    f.append([z, cost[(phase + k) % step, z][1]])
                    k += z
                best = (tail[0][0], big, phase, f)
    total, big, phase, fields = best
    pos = phase
    cols = []
    for f in fields:
        f[1] = _how(data, pos, step, f[0], f[1], big)
        cols.append(_load(data[:pos + 1500 * step], pos, step, f[0], f[1], big))
        pos += f[0]
    keys = []
    for i, col in enumerate(cols):
        plain = _bits([p - q for p, q in zip(col[1:], col)])
        pick = 0
        for g in range(i):
            if 1 < len(set(cols[g])) < len(col) / 6:
                c = _bits(_since(col, cols[g]))
                if c < plain - 0.3:
                    plain = c
                    pick = g + 1
        keys.append(pick)
    return total / step, [phase, step, big, len(fields)] + [f[0].bit_length() - 1 | f[1] << 2 for f in fields] + keys


def _candidates(data):
    """[(mode, spec)] worth trying for non-text data, plain byte modelling first."""
    n = len(data)
    at = max(0, n // 2 - 16000) & ~63
    lag = _lags(data[at:at + 32000], 1100)
    if len(lag) < 3:
        return [(4, 1)]
    base = sorted(lag[1:])[(len(lag) - 1) // 2]
    gain = [(v - base) - 0.00005 * i for i, v in enumerate(lag)] + [-1.0] * 5
    order = sorted(range(1, len(lag)), key=lambda i: -gain[i])
    out = [(4, order[0] if order[0] > 1 else order[1])]
    if n < 64:
        return out
    top = gain[order[0]]
    le = lambda p, k: int.from_bytes(data[p:p + k], "little")
    head = data[:30].split(None, 4)
    if data[:2] == b"BM" and le(28, 2) in (8, 24, 32) and 0 < le(18, 4) < 20000 and le(10, 4) < n:
        start = le(10, 4)
        out.append((6, [start, 1, le(28, 2) // 8, 0, sum(data[start:]) // (n - start), 80, (le(18, 4) * le(28, 2) + 31) // 32 * 4]))
    elif data[:2] in (b"P5", b"P6") and len(head) == 5 and head[1].isdigit() and 0 < int(head[1]) < 20000:
        ch = 3 if data[1] == 54 else 1
        out.append((6, [n % (int(head[1]) * ch), 1, ch, 0, sum(data) // n, 80, int(head[1]) * ch]))
    elif top > 0.05:
        for ch in (1, 3, 4):
            rows = [i for i in order[:40] if i > 15 and gain[i] > 0.6 * top and gain[i] >= max(gain[i - ch], gain[i + ch])]
            if rows and gain[ch] > 0.6 * gain[rows[0]]:
                out.append((6, [0, 1, ch, 0, sum(data) // n, 80, rows[0]]))
                break
    near = [i for i in order[:6] if gain[i] > 0.05 and i < 65]
    out += [(5, s) for _, s in _signals(data, near)]
    steps = []
    for i in order[:12]:
        if 1 < i <= 96 and gain[i] > 0.05 and gain[i] > 0.3 * top and n >= 24 * i and all(i % k for k in steps):
            steps.append(i)
    for i in steps[:2]:
        cost, spec = _records(data, i)
        if cost < 7.6:
            out.append((7, spec))
    return out


def _run(mode, spec, data, cap=1 << 30):
    """One coding pass; gives up once the output exceeds cap 16-bit units."""
    rc = Encoder()
    rc.cap = cap
    if mode == 4:
        _bytes(rc, data, len(data), spec)
    else:
        if mode == 6:
            spec = spec + [int(len(data) > 45000)]
        _numeric(rc, mode, spec, data, len(data))
    return rc.finish()


def _decode_text(data):
    """(mode, code points) if the data is text in a supported encoding, else None."""
    if data[:2] in (b"\xff\xfe", b"\xfe\xff") and len(data) % 2 == 0:
        big = data[0] == 0xFE
        u = unpack((">" if big else "<") + "%dH" % (len(data) // 2), data)
        out = []
        i = 0
        while i < len(u):
            c = u[i]
            i += 1
            if 0xD800 <= c < 0xDC00 and i < len(u) and 0xDC00 <= u[i] < 0xE000:
                c = (c - 0xD800 << 10) + u[i] - 0xDC00 + 0x10000
                i += 1
            out.append(c)
        return 3 if big else 2, out
    try:
        return 1, [ord(c) for c in data.decode("utf-8")]
    except UnicodeDecodeError:
        return None


def _encode_text(mode, cps):
    if mode == 1:
        return "".join(map(chr, cps)).encode("utf-8")
    u = []
    for c in cps:
        if c > 0xFFFF:
            u += (0xD800 + (c - 0x10000 >> 10), 0xDC00 + (c & 0x3FF))
        else:
            u.append(c)
    return pack((">" if mode == 3 else "<") + "%dH" % len(u), *u)


def compress(data: bytes) -> bytes:
    data = bytes(data)
    raw = b"\0" + data if data else b""
    try:
        blob = _search(data, raw)
        # decode again where that is cheap; for larger inputs rely on both directions sharing one code path
        if len(data) <= (0, 16000, 16000, 16000, 12000, 40000, 16000, 40000)[blob[0] if blob else 0] and decompress(blob) != data:
            raise ValueError("round trip")
        return blob
    except Exception:       # never lose data: store it instead
        if STRICT:
            raise
        return raw


def _search(data, best):
    """Smallest blob found for data, starting from best (the stored form)."""
    n = len(data)
    if not n:
        return best
    text = _decode_text(data)
    if text:
        mode, cps = text
        m = len(cps)
        warm = 0
        if m < 70000:       # does the warm-up text help? the first few thousand characters tell
            size = []
            for k in (0, 1):
                rc = Encoder()
                _text(rc, cps[:4000], min(m, 4000), k)
                size.append(len(rc.finish()))
            warm = int(size[1] < size[0] * 0.94)
        rc = Encoder()
        _text(rc, cps, m, warm)
        blob = bytes([mode]) + _varint(m) + rc.finish()
        if len(blob) < len(best):
            best = blob
        if sum(1 for c in cps if c < 32 and c not in (9, 10, 13) or c == 127) * 50 < m or len(best) * 300 < n:
            return best
    cand = _candidates(data)
    if n > 12000:           # pick the layout by coding a sample from the middle
        size = 5000 if n < 70000 else 4000
        a = (n - size) // 2
        top = 1.0
        pick = None
        for mode, spec in cand[1:] + cand[:1]:
            if mode == 4:
                sample = data[a:a + size]
            else:
                step = spec[1] if mode != 6 else spec[6]
                k = (a - spec[0]) // step * step + spec[0]
                sample = data[k:k + max(size, min(8000, 8 * step), 1200 << (spec[3] & 3) if mode == 5 else 0)]
            s = len(_run(mode, spec if mode == 4 else [0] + spec[1:], sample, int(len(sample) * top / 2) + 40)) / len(sample)
            if s < top:
                top = s
                pick = (mode, spec)
        if not pick or top > 0.995 and all(sum(v * v for v in Counter(data[i:i + 4096]).values()) < 73728 for i in range(0, n, 4096)):
            return best
        cand = [pick]
    for mode, spec in cand:
        blob = bytes([mode]) + _varint(n) + _run(mode, spec, data)
        if len(blob) < len(best):
            best = blob
    return best


def decompress(blob: bytes) -> bytes:
    blob = bytes(blob)
    if not blob:
        return b""
    mode = blob[0]
    if mode == 0:
        return blob[1:]
    n = shift = 0
    pos = 1
    while True:
        v = blob[pos]
        pos += 1
        n |= (v & 127) << shift
        shift += 7
        if v < 128:
            break
    rc = Decoder(blob, pos)
    if mode < 4:
        return _encode_text(mode, _text(rc, None, n, 0))
    if mode == 4:
        return _bytes(rc, None, n, 0)
    return _numeric(rc, mode, None, None, n)
