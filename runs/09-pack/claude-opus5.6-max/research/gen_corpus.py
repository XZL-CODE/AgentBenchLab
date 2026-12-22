#!/usr/bin/env python3
"""Deterministic test-corpus generator (stdlib only, Python 3.11+).

    python research/gen_corpus.py            write corpus/dev and corpus/holdout, then print the ratio table
    python research/gen_corpus.py --table    only print the ratio table of what is already on disk

c1_*   imitations of the six files in samples/ (fresh vocabulary, pools and value ranges per seed)
c2t_*  text types that samples/ does not contain
c2b_*  binary types that samples/ does not contain

Every file has its own random.Random("<split>/<name>"), so adding a file never changes the others.
Some class 2 files are excerpts of files on this machine (read only); see sysfile().
"""
import base64
import bz2
import datetime as dt
import difflib
import gettext
import importlib.util
import io
import json
import lzma
import marshal
import math
import pickle
import random
import re
import sqlite3
import struct
import sys
import tarfile
import zlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "corpus"
SAMPLES = HERE.parent / "samples"
MAX = 128 * 1024
K = 1024

# ------------------------------------------------------------------ helpers

ONSETS = "b c d f g h j k l m n p r s t v w z br tr gr pl st sh ch th".split()
VOWELS = "a e i o u ai ea ee io ou".split()
CODAS = ["", "", "", "n", "r", "s", "t", "ng"]


def words(r, n):
    """n distinct invented words: 1-3 onset+vowel syllables, coda only on the last one."""
    seen = {}
    while len(seen) < n:
        seen["".join(r.choice(ONSETS) + r.choice(VOWELS) for _ in range(r.randint(1, 3))) + r.choice(CODAS)] = 1
    return list(seen)


class Zipf:
    def __init__(self, items, s=1.0):
        self.items, self.cw, t = list(items), [], 0.0
        for i in range(len(self.items)):
            t += (i + 1) ** -s
            self.cw.append(t)

    def __call__(self, r):
        return r.choices(self.items, cum_weights=self.cw)[0]


def skew(r, n):
    """0..n-1 with density falling like 1/sqrt(x); the samples use this shape for gaps, times and constants."""
    return int(n * r.random() ** 2)


def fill(size, parts):
    """Join parts until size bytes are reached (never beyond the 128 KiB contest limit)."""
    out, n = [], 0
    for p in parts:
        b = p.encode() if isinstance(p, str) else p
        if n + len(b) > MAX:
            break
        out.append(b)
        n += len(b)
        if n >= size:
            break
    return b"".join(out)


def cap(w):
    return w[0].upper() + w[1:]


def clamp(v, lo, hi):
    return lo if v < lo else hi if v > hi else v


def sysfile(*candidates):
    for c in candidates:
        p = Path(c)
        if p.is_file():
            return p.read_bytes()
    raise FileNotFoundError("none of these exist: " + ", ".join(map(str, candidates)))


def pylib(name):
    return sysfile(f"/usr/local/lib/python3.13/{name}", f"/usr/lib/python3.13/{name}", f"/usr/lib/python3.12/{name}")


def excerpt(data, size, skip=0):
    """About size bytes of text, cut at line ends."""
    a = data.find(b"\n", skip) + 1 if skip else 0
    b = data.find(b"\n", a + size - 1)
    return data[a:b + 1 if b >= 0 else len(data)][:MAX]


def sentences(data):
    """Real English sentences out of a licence or a doc file."""
    t = re.sub(r"\s+", " ", data.decode("utf-8", "replace"))
    return [s.strip() for s in re.split(r"(?<=[.;:])\s", t) if 25 < len(s) < 260]


GPL3 = "/usr/share/common-licenses/GPL-3"
GPL2 = "/usr/share/common-licenses/GPL-2"
MPL2 = "/usr/share/common-licenses/MPL-2.0"
GFDL = "/usr/share/common-licenses/GFDL-1.3"
APACHE = "/usr/share/common-licenses/Apache-2.0"


def stamp(r):
    return dt.datetime(r.choice([2024, 2025, 2026]), r.randint(1, 12), r.randint(1, 28), r.randint(0, 23),
                       r.randint(0, 59), r.randint(0, 59), r.randrange(1000) * 1000)


# ------------------------------------------------------------------ class 1: same kinds as samples/

def c1_log(r, size, ips=40, paths=48, uas=8, gap=4000, ids=50000, pages=40, ms=900, vocab=75, net="10.%d.%d.%d",
           osl=("Mac", "Win", "Linux"), year=None):
    v = words(r, vocab)
    pool = {}
    while len(pool) < ips:
        pool[net % tuple([r.randint(0, 3), r.randint(0, 255), r.randint(1, 255)][3 - net.count("%d"):])] = 1
    ip = Zipf(pool, r.uniform(0.6, 0.85))
    pp = {}
    while len(pp) < paths:
        pp["/" + "/".join(r.choice(v) for _ in range(r.randint(1, 3)))] = 1
    path = Zipf(pp, r.uniform(0.65, 0.85))
    ua = Zipf([f"{cap(r.choice(v))}/{r.randint(1, 9)}.{r.randint(0, 19)} ({r.choice(osl)}; {r.choice(v)})"
               for _ in range(uas)], 0.95)
    t = stamp(r)

    def lines():
        nonlocal t
        while True:
            p = path(r)
            if r.random() < 0.55:
                p += f"/{r.randint(1, ids)}"
            if r.random() < 0.2:
                p += f"?page={r.randint(1, pages)}"
            m = "GET" if r.random() < 0.6 else r.choice(["POST", "PUT", "HEAD", "DELETE"])
            st = 200 if r.random() < 0.6 else r.choice([302, 304, 403, 404, 500])
            yield (f"{t:%Y-%m-%dT%H:%M:%S}.{t.microsecond // 1000:03d}Z {ip(r)} {m} {p} {st} "
                   f"{max(1, int(r.lognormvariate(5.85, 2.0)))} {1 + skew(r, ms)}ms \"{ua(r)}\" rid={r.getrandbits(32):08x}\n")
            t += dt.timedelta(milliseconds=1 + skew(r, gap))
    return fill(size, lines())


def c1_records(r, size, vocab=130, names=58, cities=20, tags=25, start=None, step=3, gap=600, skus="AAAABBCDEF", skun=400,
               price=300, vip=0.1, note=0.25, cents=("00", "50", "90", "99")):
    v = words(r, vocab)
    pool = r.sample(v, names)
    first, last = Zipf(map(cap, pool), 0.7), list(map(cap, r.sample(pool, names)))
    city, tag = Zipf(map(cap, r.sample(v, cities)), 0.9), Zipf(r.sample(v, tags), 0.95)
    i, ts = start or r.randint(10000, 99999), int(stamp(r).replace(tzinfo=dt.timezone.utc).timestamp())

    def lines():
        nonlocal i, ts
        while True:
            items = [{"sku": f"{r.choice(skus)}-{r.randint(1, skun):04d}",
                      "qty": 1 if r.random() < 0.3 else r.randint(1, 8),
                      "price": f"{r.randint(1, price)}.{r.choice(cents)}"} for _ in range(r.choice([1] * 7 + [2, 3, 4]))]
            tg = {}
            for _ in range(r.randint(0, 3)):
                tg[tag(r)] = 1
            yield json.dumps({"id": i, "user": {"name": f"{first(r)} {r.choice(last)}", "city": city(r), "vip": r.random() < vip},
                              "items": items, "tags": list(tg),
                              "note": " ".join(r.choice(v) for _ in range(r.randint(3, 9))) if r.random() < note else None,
                              "ts": ts}, ensure_ascii=False) + "\n"
            i += r.randint(1, step)
            ts += 1 + skew(r, gap)
    return fill(size, lines())


def c1_sensors(r, size, stations=6, every=60, inc=(12, 6, 3, 8), ok=0.8):
    v = [w for w in words(r, 400) if len(w) >= 5]
    st = [f"{w[:5].upper()}{r.randint(0, 9)}" for w in r.sample(v, stations)]
    val = [[r.randint(-900, 2600), r.randint(250, 850), r.randint(9950, 10300), r.randint(5, 130)] for _ in st]
    ts = r.randint(1_600_000_000, 1_790_000_000) // 60 * 60 + 20

    def lines():
        nonlocal ts
        yield "ts,station,temp,hum,press,wind,status\n"
        while True:
            for s, x in zip(st, val):
                status = "ok" if r.random() < ok else r.choice(["ok", "warn", "err", "cal"])
                yield f"{ts},{s},{x[0] / 100:.2f},{x[1] / 10:.1f},{x[2] / 10:.1f},{x[3] / 10:.1f},{status}\n"
                for j, d in enumerate(inc):
                    x[j] += r.randint(-d, d)
                x[1], x[3] = clamp(x[1], 0, 1000), max(0, x[3])
            ts += every
    return fill(size, lines())


class Chain:
    """Bigram chain: every word has k possible successors (Zipf weighted); with probability jump any word follows."""

    def __init__(self, r, vocab, k=7, s=1.0, jump=0.2):
        self.v, self.jump = vocab, jump
        self.next = {w: Zipf(r.sample(vocab, k), s) for w in vocab}

    def run(self, r, n):
        w = r.choice(self.v)
        out = [w]
        for _ in range(n - 1):
            w = r.choice(self.v) if r.random() < self.jump else self.next[w](r)
            out.append(w)
        return out


def c1_prose_en(r, size, vocab=500, k=5, jump=0.2):      # defaults fitted to samples/prose_en.txt
    ch = Chain(r, words(r, vocab), k, 1.0, jump)

    def paras():
        while True:
            out = []
            for _ in range(r.randint(3, 7)):
                w = ch.run(r, r.randint(5, 16))
                if r.random() < 0.28:
                    w[r.randrange(len(w) - 1)] += ","
                out.append(cap(" ".join(w)) + r.choices(".!?", (0.75, 0.13, 0.12))[0])
            yield " ".join(out) + "\n\n"
    return fill(size, paras())


# The 500 most frequent characters in frequency order; the sample only uses the first ~247 of them.
HANZI = ("的一是在不了有和人这中大为上个国我以要他时来用们生到作地于出就分对成会可主发年动同工也能下过子说产种面而方后多定行学法所民得"
         "经十三之进着等部度家电力里如水化高自二理起小物现实加量都两体制机当使点从业本去把性好应开它合还因由其些然前外天政四日那社义事平形相全"
         "表间样与关各重新线内数正心反你明看原又么利比或但质气第向道命此变条只没结解问意建月公无系军很情者最立代想已通并提直题党程展五果料象员革"
         "位入常文总次品式活设及管特件长求老头基资边流路级少图山统接知较将组见计别她手角期根论运农指几九区强放决西被干做必战先回则任取据处队南给"
         "色光门即保治北造百规热领七海口东导器压志世金增争济阶油思术极交受联什认六共权收证改清己美再采转更单风切打白教速花带安场身车例真务具万每"
         "目至达走积示议声报斗完类八离华名确才科张信马节话米整空元况今集温传土许步群广石记需段研界拉林律叫且究观越织装影算低持音众书布复容儿须际")
HANZI1 = HANZI[:HANZI.index("指") + 1]


def zh_words(r, n, chars, weights=(10, 70, 10, 10)):
    seen = {}
    while len(seen) < n:
        seen["".join(r.choice(chars) for _ in range(r.choices((1, 2, 3, 4), weights)[0]))] = 1
    return list(seen)


def c1_prose_zh(r, size, vocab=400, chars=HANZI1, k=6, jump=0.2):      # defaults fitted to samples/prose_zh.txt
    ch = Chain(r, zh_words(r, vocab, chars), k, 0.8, jump)

    def paras():
        while True:
            yield "".join("，".join("".join(ch.run(r, r.randint(3, 8))) for _ in range(r.randint(1, 3))) +
                          r.choices("。？！", (0.75, 0.15, 0.1))[0] for _ in range(r.randint(3, 7))) + "\n\n"
    return fill(size, paras())


def c1_code(r, size, vocab=90, local=4, s=0.85, header="import math\nimport sys\n\n\n"):
    v = [w for w in words(r, vocab + 8) if w not in ("is", "in", "if", "as", "or", "not", "for", "pass")][:vocab]
    kinds = ["ifnone", "for", "selfcall", "comp", "try", "get", "ifgt", "retadd", "comment", "while"]
    r.shuffle(kinds)
    kind = Zipf(kinds, s)

    def stmt(ids, p):
        a, b, c, d = (r.choice(ids) for _ in range(4))
        f, n, k = r.choice(v), skew(r, 100), kind(r)
        q = p + "    "
        if k == "ifnone":
            return f"{p}if {a} is None:\n{q}return {b}\n"
        if k == "for":
            return f"{p}for {a} in range(len({b})):\n{q}{c}[{a}] = {b}[{a}] * {n} + {d}\n"
        if k == "selfcall":
            return f"{p}{a} = self.{f}({b}, {c})\n"
        if k == "comp":
            return f"{p}{a} = [{b} for {b} in {c} if {b} > {n}]\n"
        if k == "try":
            return (f"{p}try:\n{q}{a} = {f}({b})\n{p}except ValueError as error:\n"
                    f"{q}raise RuntimeError(\"{f} failed\") from error\n")
        if k == "get":
            return f"{p}{a}[\"{b}\"] = {c}.get(\"{d}\", {n})\n"
        if k == "ifgt":
            return f"{p}if {a} > {n} and {b} != {c}:\n{q}{d} += {a}\n{p}else:\n{q}{d} -= {n}\n"
        if k == "retadd":
            return f"{p}return {a} + {b}\n"
        if k == "comment":
            return f"{p}# {a} {b} {c} {d}\n"
        return f"{p}while {a} < len({b}):\n{q}{a} += {n}\n"

    def blocks():
        yield header
        while True:
            x = r.random()
            method = x < 0.55
            p1, p2 = r.choice(v), r.choice(v)
            ids = [p1, p2] + [r.choice(v) for _ in range(local)]
            p = "    " if method else ""
            out = f"\nclass {cap(r.choice(v))}{cap(r.choice(v))}:\n" if x < 0.15 else ""
            sig = f"self, {p1}, {p2}" if method else f"{p1}, {p2}={r.randint(0, 9)}"
            out += f"{p}def {r.choice(v)}_{r.choice(v)}({sig}):\n"
            out += f"{p}    \"\"\"{' '.join(r.choice(v) for _ in range(r.randint(3, 8)))}.\"\"\"\n"
            for _ in range(r.randint(2, 7)):
                out += stmt(ids, p + "    ")
            yield out + f"{p}    return {r.choice(ids)}\n\n"
    return fill(size, blocks())


# ------------------------------------------------------------------ class 2: text

def t_xml(r, size):
    v = words(r, 160)
    reg, cur, col = r.sample(v, 5), ["EUR", "USD", "CNY"], ["red", "green", "blue", "black", "white", "grey"]
    noun = Zipf(v, 0.8)
    day = stamp(r)

    def parts():
        yield ('<?xml version="1.0" encoding="UTF-8"?>\n<inventory xmlns="http://example.org/ns/inventory" version="2.1">\n')
        n = 1000
        w = 0
        while True:
            w += 1
            yield f'  <warehouse code="W{w:02d}" region="{r.choice(reg)}">\n'
            for _ in range(r.randint(8, 25)):
                n += r.randint(1, 4)
                d = day + dt.timedelta(days=r.randint(0, 200))
                s = (f'    <item id="{n}" status="{r.choices(["active", "retired", "draft"], (8, 1, 1))[0]}">\n'
                     f'      <name>{cap(noun(r))} {noun(r)}</name>\n      <colour>{r.choice(col)}</colour>\n'
                     f'      <price currency="{r.choice(cur)}">{r.randint(1, 400)}.{r.choice(["00", "50", "95", "99"])}</price>\n'
                     f'      <stock min="{r.choice([5, 10, 20])}">{r.randint(0, 500)}</stock>\n'
                     f'      <updated>{d:%Y-%m-%d}</updated>\n')
                if r.random() < 0.4:
                    s += f'      <description>{cap(" ".join(noun(r) for _ in range(r.randint(5, 14))))}.</description>\n'
                yield s + '    </item>\n'
            yield '  </warehouse>\n'
    out = fill(size - 30, parts())
    return out + (b"" if out.endswith(b"</warehouse>\n") else b"  </warehouse>\n") + b"</inventory>\n"


def t_gpx(r, size):
    lat, lon, ele, t = r.uniform(30, 60), r.uniform(-10, 40), r.uniform(100, 900), stamp(r).replace(microsecond=0)
    hr = 110

    def parts():
        nonlocal lat, lon, ele, t, hr
        yield ('<?xml version="1.0" encoding="UTF-8" standalone="no" ?>\n<gpx xmlns="http://www.topografix.com/GPX/1/1" '
               'creator="trk 4.2" version="1.1">\n <trk>\n  <name>Morning ride</name>\n  <trkseg>\n')
        a = 1.0
        while True:
            a += r.gauss(0, 0.12)
            lat, lon = lat + 6e-5 * math.sin(a), lon + 9e-5 * math.cos(a)
            ele, hr = ele + r.gauss(0, 0.4), clamp(hr + r.randint(-2, 2), 80, 185)
            t += dt.timedelta(seconds=r.choice([1, 1, 1, 2, 3]))
            yield (f'   <trkpt lat="{lat:.6f}" lon="{lon:.6f}">\n    <ele>{ele:.1f}</ele>\n    <time>{t:%Y-%m-%dT%H:%M:%SZ}</time>\n'
                   f'    <extensions><hr>{hr}</hr></extensions>\n   </trkpt>\n')
    return fill(size - 35, parts()) + b"  </trkseg>\n </trk>\n</gpx>\n"


def t_html(r, size):
    sn = sentences(sysfile(MPL2, APACHE, GPL2))
    v = words(r, 60)

    def parts():
        yield ('<!DOCTYPE html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n<title>Project handbook</title>\n'
               '<link rel="stylesheet" href="/static/main.css">\n<style>\nbody { font-family: sans-serif; margin: 0 auto; max-width: 60em; }\n'
               'table td { padding: 4px 8px; border-bottom: 1px solid #ddd; }\n.note { background: #ffc; }\n</style>\n</head>\n<body>\n<nav>\n<ul>\n')
        for w in v[:12]:
            yield f'<li><a href="/docs/{w}.html">{cap(w)}</a></li>\n'
        yield '</ul>\n</nav>\n<main>\n'
        n = 0
        while True:
            n += 1
            w = r.choice(v)
            yield f'<section id="sec-{n}">\n<h2>{n}. {cap(w)} and {r.choice(v)}</h2>\n'
            for _ in range(r.randint(1, 4)):
                t = " ".join(r.sample(sn, r.randint(1, 3))).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
                if r.random() < 0.5:
                    a = r.choice(v)
                    t += f' See <a href="/docs/{a}.html#sec-{r.randint(1, 30)}"><code>{a}</code></a> for details.'
                yield f'<p{r.choice(["", "", chr(32) + "class=" + chr(34) + "note" + chr(34)])}>{t}</p>\n'
            if r.random() < 0.5:
                yield '<table>\n<thead><tr><th>Name</th><th>Type</th><th>Default</th><th>Size</th></tr></thead>\n<tbody>\n'
                for _ in range(r.randint(3, 9)):
                    yield (f'<tr><td><code>{r.choice(v)}_{r.choice(v)}</code></td><td>{r.choice(["int", "str", "bool", "list"])}</td>'
                           f'<td>{r.choice(["None", "0", "true", "auto"])}</td><td class="num">{r.randint(1, 9999)}</td></tr>\n')
                yield '</tbody>\n</table>\n'
            yield '</section>\n'
    return fill(size - 24, parts()) + b"</main>\n</body>\n</html>\n"


def t_sql(r, size):
    v = words(r, 220)
    first, last, city = Zipf(map(cap, v[:60]), 0.5), Zipf(map(cap, v[60:140]), 0.5), Zipf(map(cap, v[140:170]), 0.8)
    dom = ["example.com", "mail.test", "corp.example.org"]

    def parts():
        yield ("-- MySQL dump 10.13  Distrib 8.0.36, for Linux (x86_64)\n--\n-- Host: localhost    Database: shop\n"
               "-- ------------------------------------------------------\nSET NAMES utf8mb4;\nSET FOREIGN_KEY_CHECKS = 0;\n\n")
        uid, oid, t = 0, 5000, stamp(r)
        while True:
            yield ("DROP TABLE IF EXISTS `customers`;\nCREATE TABLE `customers` (\n  `id` int NOT NULL AUTO_INCREMENT,\n"
                   "  `name` varchar(80) NOT NULL,\n  `email` varchar(120) DEFAULT NULL,\n  `city` varchar(60) DEFAULT NULL,\n"
                   "  `balance` decimal(10,2) NOT NULL DEFAULT '0.00',\n  `created_at` datetime NOT NULL,\n  PRIMARY KEY (`id`)\n"
                   ") ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;\n\n") if uid == 0 else "\n"
            for _ in range(6):
                rows = []
                for _ in range(r.randint(15, 30)):
                    uid += 1
                    t += dt.timedelta(seconds=skew(r, 90000))
                    f, l = first(r), last(r)
                    mail = "NULL" if r.random() < 0.1 else f"'{f.lower()}.{l.lower()}{r.choice(['', '', r.randint(1, 99)])}@{r.choice(dom)}'"
                    rows.append(f"({uid},'{f} {l}',{mail},'{city(r)}',{r.lognormvariate(4, 1.5):.2f},'{t:%Y-%m-%d %H:%M:%S}')")
                yield "INSERT INTO `customers` VALUES " + ",".join(rows) + ";\n"
            yield "\n"
            for _ in range(120):
                oid += 1
                t += dt.timedelta(seconds=skew(r, 9000))
                yield (f"INSERT INTO orders (id, customer_id, status, total, note, created_at) VALUES ({oid}, {r.randint(1, uid)}, "
                       f"'{r.choices(['paid', 'shipped', 'open', 'cancelled'], (6, 3, 2, 1))[0]}', {r.randint(1, 900)}.{r.randint(0, 99):02d}, "
                       f"{'NULL' if r.random() < .7 else chr(39) + ' '.join(r.choice(v) for _ in range(4)) + chr(39)}, '{t:%Y-%m-%d %H:%M:%S}');\n")
    return fill(size, parts())


def t_yaml(r, size):
    v = words(r, 90)

    def parts():
        while True:
            n, ns = f"{r.choice(v)}-{r.choice(v)}", r.choice(v[:6])
            port = r.choice([80, 443, 3000, 5432, 6379, 8080, 9090, r.randint(1024, 9999)])
            s = (f"---\napiVersion: apps/v1\nkind: Deployment\nmetadata:\n  name: {n}\n  namespace: {ns}\n  labels:\n    app: {n}\n"
                 f"    tier: {r.choice(['frontend', 'backend', 'cache', 'worker'])}\nspec:\n  replicas: {r.randint(1, 8)}\n  selector:\n"
                 f"    matchLabels:\n      app: {n}\n  template:\n    metadata:\n      labels:\n        app: {n}\n    spec:\n      containers:\n"
                 f"        - name: {n}\n          image: registry.example.com/{ns}/{n}:{r.randint(0, 5)}.{r.randint(0, 20)}.{r.randint(0, 30)}\n"
                 f"          ports:\n            - containerPort: {port}\n          env:\n")
            for _ in range(r.randint(2, 7)):
                k = f"{r.choice(v)}_{r.choice(['url', 'timeout', 'level', 'token', 'path'])}".upper()
                x = r.choice([f'"{r.randint(1, 600)}"', f"/var/lib/{r.choice(v)}", f"http://{r.choice(v)}.{ns}.svc:{port}", "info", '"true"'])
                s += f"            - name: {k}\n              value: {x}\n"
            s += (f"          resources:\n            limits:\n              cpu: {r.choice([100, 250, 500, 1000])}m\n"
                  f"              memory: {r.choice([64, 128, 256, 512])}Mi\n          livenessProbe:\n            httpGet:\n"
                  f"              path: /{r.choice(['healthz', 'ping', 'status'])}\n              port: {port}\n"
                  f"            periodSeconds: {r.choice([5, 10, 30])}\n")
            yield s
    return fill(size, parts())


def t_ini(r, size):
    v = words(r, 120)

    def parts():
        yield "; generated by setup, edit with care\n"
        while True:
            yield f"\n[{r.choice(v)}{r.choice(['', '.' + r.choice(v)])}]\n"
            for _ in range(r.randint(3, 10)):
                x = r.choice([str(skew(r, 5000)), r.choice(["true", "false", "yes", "no"]), f"/etc/{r.choice(v)}/{r.choice(v)}.conf",
                              f"{r.random() * 10:.3f}", r.choice(v), f"10.0.{r.randint(0, 9)}.{r.randint(1, 254)}:{r.randint(1000, 9999)}",
                              ", ".join(r.sample(v, 3))])
                if r.random() < 0.15:
                    yield f"# {' '.join(r.choice(v) for _ in range(r.randint(3, 8)))}\n"
                yield f"{r.choice(v)}_{r.choice(['size', 'max', 'path', 'mode', 'host', 'limit'])} = {x}\n"
    return fill(size, parts())


def t_json(r, size):
    v = words(r, 150)

    def node(depth):
        if depth == 0 or r.random() < 0.15:
            return r.choice([r.randint(0, 5000), round(r.uniform(0, 100), 3), r.random() < 0.5, None, r.choice(v),
                             f"{r.choice(v)}/{r.choice(v)}", " ".join(r.choice(v) for _ in range(r.randint(2, 6)))])
        if r.random() < 0.3:
            return [node(depth - 1) for _ in range(r.randint(1, 5))]
        return {r.choice(v[:50]): node(depth - 1) for _ in range(r.randint(2, 6))}

    mods, n = {}, 0
    while n < size - 200:
        key = f"node_modules/{r.choice(v)}-{r.choice(v)}"
        mods[key] = {"version": f"{r.randint(0, 9)}.{r.randint(0, 20)}.{r.randint(0, 9)}",
                     "resolved": f"https://registry.example.org/{key[13:]}/-/{key[13:]}.tgz",
                     "integrity": "sha256-" + base64.b64encode(r.randbytes(32)).decode(),
                     "dev": r.random() < 0.5, "engines": {"node": f">={r.choice([12, 14, 16, 18])}"}} if r.random() < 0.4 else node(4)
        n += len(json.dumps({"packages": {key: mods[key]}}, indent=2)) - 22
    return (json.dumps({"name": r.choice(v), "lockfileVersion": 3, "packages": mods}, indent=2) + "\n").encode()[:MAX]


def t_tsv(r, size):
    v = words(r, 300)
    cat = Zipf(v[:14], 0.9)

    def parts():
        yield "id\tuuid\tname\tcategory\tcreated\tamount\tratio\tactive\tparent\tcomment\n"
        i, t = r.randint(1, 5000), stamp(r)
        while True:
            i += 1
            t += dt.timedelta(minutes=skew(r, 700))
            h = f"{r.getrandbits(128):032x}"
            yield (f"{i}\t{h[:8]}-{h[8:12]}-4{h[13:16]}-a{h[17:20]}-{h[20:]}\t{r.choice(v)} {r.choice(v)}\t{cat(r)}\t{t:%d/%m/%Y %H:%M}\t"
                   f"{r.gauss(500, 220):.2f}\t{r.random():.4f}\t{r.choice('YN')}\t{r.choice([chr(92) + 'N', max(1, i - skew(r, 50))])}\t"
                   f"{' '.join(r.choice(v) for _ in range(r.choice([0, 0, 2, 5])))}\n")
    return fill(size, parts())


def t_diff(r, size):
    v = words(r, 40)

    def parts():
        for name in ("subprocess.py", "shutil.py", "zipfile/__init__.py", "ast.py", "pickle.py"):
            old = pylib(name).decode().splitlines(keepends=True)
            new, i = [], 0
            ren = {w: r.choice(v) for w in r.sample(sorted({x for l in old for x in re.findall(r"\b[a-z_]{4,12}\b", l)}), 12)}
            while i < len(old):
                x, l = r.random(), old[i]
                if x < 0.02:
                    i += r.randint(1, 5)
                    continue
                if x < 0.04:
                    ind = l[:len(l) - len(l.lstrip())] if l.strip() else "    "
                    new += [f"{ind}{r.choice(v)} = {r.choice(v)}.{r.choice(v)}({r.choice(v)}, {r.randint(0, 99)})\n" for _ in range(r.randint(1, 4))]
                if x < 0.3:
                    l = re.sub(r"\b[a-z_]{4,12}\b", lambda m: ren.get(m[0], m[0]), l)
                new.append(l)
                i += 1
            a, b = f"{r.getrandbits(44):011x}", f"{r.getrandbits(44):011x}"
            yield f"diff --git a/Lib/{name} b/Lib/{name}\nindex {a}..{b} 100644\n"
            yield from difflib.unified_diff(old, new, f"a/Lib/{name}", f"b/Lib/{name}")
    return fill(size, parts())


def t_syslog(r, size):
    v = words(r, 60)
    hosts, users = r.sample(v, 3), v[:12]
    t = stamp(r)
    pid = {p: r.randint(300, 30000) for p in ("sshd", "systemd", "cron", "kernel", "nginx", "dhclient")}

    def ip():
        return f"{r.choice([192, 203, 45, 61])}.{r.randint(0, 255)}.{r.randint(0, 255)}.{r.randint(1, 254)}"

    def parts():
        nonlocal t
        up = r.uniform(1000, 90000)
        while True:
            h, x = r.choices(hosts, (5, 2, 1))[0], r.random()
            gap = skew(r, 60)
            t += dt.timedelta(seconds=gap)
            up += gap + r.random()
            p = f"{t:%b} {t.day:2d} {t:%H:%M:%S} {h} "
            if x < 0.35:
                pid["sshd"] += r.randint(0, 3)
                m = r.choice([f"Failed password for {r.choice(['', 'invalid user '])}{r.choice(users)} from {ip()} port {r.randint(1024, 65535)} ssh2",
                              f"Accepted publickey for {r.choice(users)} from {ip()} port {r.randint(1024, 65535)} ssh2: RSA SHA256:{base64.b64encode(r.randbytes(15)).decode()}",
                              f"Connection closed by {ip()} port {r.randint(1024, 65535)} [preauth]",
                              f"pam_unix(sshd:session): session opened for user {r.choice(users)}(uid={r.randint(1000, 1020)}) by (uid=0)"])
                yield f"{p}sshd[{pid['sshd']}]: {m}\n"
            elif x < 0.6:
                u = f"{r.choice(v)}.{r.choice(['service', 'timer', 'socket'])}"
                yield p + "systemd[1]: " + r.choice([f"Started {u} - {cap(r.choice(v))} {r.choice(v)} daemon.", f"Stopping {u}...",
                                                    f"{u}: Main process exited, code=exited, status={r.randint(0, 3)}/FAILURE",
                                                    f"{u}: Deactivated successfully.", f"{u}: Consumed {r.random() * 9:.3f}s CPU time."]) + "\n"
            elif x < 0.75:
                pid["cron"] += r.randint(1, 40)
                yield f"{p}CRON[{pid['cron']}]: (root) CMD (command -v {r.choice(v[:8])} > /dev/null && {r.choice(v[:8])} --quiet)\n"
            elif x < 0.92:
                yield (f"{p}kernel: [{up:12.6f}] [UFW BLOCK] IN=eth0 OUT= MAC=52:54:00:{r.randint(16, 255):02x}:1f:0a SRC={ip()} DST=10.0.0.{r.randint(2, 9)} "
                       f"LEN={r.choice([40, 44, 60])} TOS=0x00 TTL={r.randint(38, 250)} ID={r.randint(0, 65535)} PROTO=TCP SPT={r.randint(1024, 65535)} "
                       f"DPT={r.choice([22, 23, 80, 443, 3389, 8080])} WINDOW={r.choice([1024, 65535, 29200])} SYN\n")
            else:
                yield f"{p}dhclient[{pid['dhclient']}]: DHCPREQUEST for 10.0.0.{r.randint(2, 9)} on eth0 to 10.0.0.1 port 67\n"
    return fill(size, parts())


def t_base64(r, size):
    raw = elf_text("/usr/bin/sort", "/usr/bin/ls")[4096:4096 + size * 3 // 4]
    b = base64.b64encode(raw).decode()
    return ("-----BEGIN DATA-----\n" + "\n".join(b[i:i + 64] for i in range(0, len(b), 64)) + "\n-----END DATA-----\n").encode()


def t_hexdump(r, size):
    data = b_structle(r, size // 5) + elf_text("/usr/bin/od", "/usr/bin/ls")[:size // 8]

    def parts():
        for i in range(0, len(data), 16):
            c = data[i:i + 16]
            h = " ".join(f"{x:02x}" for x in c[:8]) + "  " + " ".join(f"{x:02x}" for x in c[8:])
            yield f"{i:08x}  {h:<48}  |{''.join(chr(x) if 32 <= x < 127 else '.' for x in c)}|\n"
    return fill(size, parts())


def t_fasta(r, size):
    def parts():
        lib = ["".join(r.choices("ACGT", (3, 2, 2, 3), k=r.randint(80, 400))) for _ in range(4)]
        n = 0
        while True:
            n += 1
            seq, gc = "", r.uniform(0.35, 0.6)
            while len(seq) < r.randint(600, 6000):
                if r.random() < 0.15:
                    rep = r.choice(lib)
                    seq += "".join(c if r.random() > 0.08 else r.choice("ACGT") for c in rep)
                elif r.random() < 0.05:
                    seq += r.choice(["AC", "A", "CAG", "TTAGGG"]) * r.randint(6, 25)
                else:
                    seq += "".join(r.choices("ACGT", (1 - gc, gc, gc, 1 - gc), k=r.randint(50, 500)))
            yield f">chr{r.randint(1, 22)}_scaffold{n:04d} len={len(seq)} gc={(seq.count('G') + seq.count('C')) / len(seq):.3f}\n"
            yield "".join(seq[i:i + 70] + "\n" for i in range(0, len(seq), 70))
    return fill(size, parts())[:size]


ZH_CHAT = ("早上好|收到，马上看|{w} 的接口又超时了，你那边能复现吗？|刚发版，稍等五分钟再测|这个需求下周三之前能做完吗|好的，没问题|我觉得还是先回滚比较稳妥|"
           "测试环境的数据库连不上了|谁动了 {w} 的配置？|已经修好了，麻烦再验证一下|今天中午吃什么|会议改到下午 {n} 点|文档我更新了，链接在群公告|"
           "这里有个边界情况没有考虑到|日志里全是 timeout，应该是网络的问题|晚点我拉个会讨论一下|哈哈哈哈|辛苦了，早点休息|能不能把 {w} 的权限开给我|"
           "昨天的数据对不上，差了 {n} 条|先合并吧，后面再优化|我请假一天，有事打电话|这个 bug 是上周引入的|代码我看过了，有 {n} 处小问题|可以，就这么定了|"
           "老板说要加一个导出按钮|编译通过了，但是单元测试挂了 {n} 个|周末愉快|稍等，我在开会|图片显示不出来，是不是缓存没刷新").split("|")
EN_CHAT = ("ok|sounds good|can you review {w}#{n} when you get a chance?|build is green again|I'll take a look after lunch|lgtm, merging|"
           "the {w} job failed with exit code {n}|who owns the {w} service?|restarting the pod now|thanks!|just pushed a fix, please pull|"
           "we should add a retry there|FYI prod deploy at {n}:00|not sure, let me check the dashboard|+1|could be a race condition in {w}").split("|")


def t_chat(r, size):
    v = words(r, 40)
    who = ["小王", "李婷", "老张", "Kevin", "阿杰", "Mia Chen", "陈工", "产品-小雨"]
    t = stamp(r)

    def msg(p):
        return r.choice(p).replace("{w}", r.choice(v)).replace("{n}", str(skew(r, 60) + 1))

    def parts():
        nonlocal t
        nick = Zipf(r.sample(who, len(who)), 0.7)
        while True:
            old, t = t, t + dt.timedelta(seconds=skew(r, 900))
            if old.date() != t.date():
                yield f"—————— {t:%Y年%m月%d日} ——————\n"
            m = msg(ZH_CHAT if r.random() < 0.65 else EN_CHAT)
            if r.random() < 0.25:
                m += " " + msg(ZH_CHAT if r.random() < 0.6 else EN_CHAT)
            if r.random() < 0.12:
                m = f"@{r.choice(who)} {m}"
            if r.random() < 0.1:
                m += r.choice(["😂", "👍", "🙏", "[图片]", "[捂脸]", " https://git.example.com/" + r.choice(v) + "/" + str(r.randint(100, 9999))])
            yield f"[{t:%H:%M:%S}] {nick(r)}: {m}\n"
    return fill(size, parts())


def mo_text(lang, r, size, lo=25):
    """Real translated UI messages: natural text in another script."""
    t = gettext.GNUTranslations(io.BytesIO(sysfile(f"/usr/share/vim/vim91/lang/{lang}/LC_MESSAGES/vim.mo")))
    s = sorted({v.strip() for v in t._catalog.values() if isinstance(v, str) and len(v) > lo})
    r.shuffle(s)
    return fill(size, (x + "\n" for x in s))


def t_mbox(r, size):
    sn = sentences(sysfile(GPL2, MPL2))
    v = words(r, 50)
    ppl = [(cap(r.choice(v)), cap(r.choice(v))) for _ in range(9)]
    t = stamp(r)

    def parts():
        nonlocal t
        prev = None
        while True:
            (a, b), (c, d) = r.sample(ppl, 2)
            t += dt.timedelta(seconds=skew(r, 80000))
            fr, to, d822 = f"{a.lower()}@{b.lower()}.example", f"{c.lower()}@{d.lower()}.example", f"{t:%a, %d %b %Y %H:%M:%S} +0000"
            subj = prev[0] if prev and r.random() < 0.6 else cap(" ".join(r.choice(v) for _ in range(r.randint(2, 5))))
            body = [" ".join(r.sample(sn, r.randint(1, 3))) for _ in range(r.randint(1, 4))]
            s = (f"From {fr} {t:%a %b %d %H:%M:%S %Y}\nReturn-Path: <{fr}>\nReceived: from mx{r.randint(1, 4)}.{b.lower()}.example "
                 f"([198.51.100.{r.randint(1, 254)}])\n\tby lists.example.org (Postfix) with ESMTPS id {r.getrandbits(40):010X}\n"
                 f"\tfor <{to}>; {d822}\nMessage-ID: <{r.getrandbits(64):016x}@{b.lower()}.example>\nDate: {d822}\nFrom: {a} {b} <{fr}>\n"
                 f"To: {c} {d} <{to}>\nSubject: {'Re: ' if prev and subj == prev[0] else ''}{subj}\nMIME-Version: 1.0\n"
                 f"Content-Type: text/plain; charset=UTF-8\nContent-Transfer-Encoding: 7bit\n\nHi {c},\n\n")
            if prev and subj == prev[0]:
                s += f"On {t:%b %d}, {prev[1]} wrote:\n" + "".join(f"> {l}\n" for l in wrap(prev[2][0]))
                s += "\n"
            s += "\n".join("".join(l + "\n" for l in wrap(p)) for p in body)
            yield s + f"\n-- \n{a} {b}\n\n"
            prev = (subj, a, body)
    return fill(size, parts())


def wrap(t, n=72):
    out, cur = [], ""
    for w in t.split():
        if cur and len(cur) + len(w) + 1 > n:
            out.append(cur)
            cur = w
        else:
            cur = f"{cur} {w}" if cur else w
    return out + [cur]


def t_srt(r, size):
    sn = [s for s in sentences(sysfile(GFDL, GPL2)) if len(s) < 110]
    lines = [m.replace("{w}", "that").replace("{n}", "ten") for m in EN_CHAT if len(m) > 5]

    def tc(ms):
        return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"

    def parts():
        n, ms = 0, 1500
        while True:
            n += 1
            ms += skew(r, 4000)
            end = ms + r.randint(900, 4800)
            m = r.choice(sn if r.random() < 0.6 else lines)
            if r.random() < 0.2:
                m = f"<i>{m}</i>"
            yield f"{n}\n{tc(ms)} --> {tc(end)}\n" + "\n".join(wrap(m, 42)) + "\n\n"
            ms = end + r.randint(20, 200)
    return b"\xef\xbb\xbf" + fill(size, parts()).replace(b"\n", b"\r\n")[:MAX - 3]


def t_trades(r, size):
    sym = {"".join(r.choices("ABCDEFGHIKLMNOPRSTUVWX", k=r.randint(2, 4))) + r.choice(["USD", "EUR", ""]): r.lognormvariate(4, 1.3) for _ in range(9)}
    names = list(sym)
    pick, venue = Zipf(names, 0.8), ["XNAS", "XNYS", "BATS", "ARCX"]
    t, i = stamp(r).replace(hour=9, minute=30, second=0), r.randint(10 ** 8, 9 * 10 ** 8)

    def parts():
        nonlocal t, i
        yield "trade_id,timestamp,symbol,side,price,quantity,notional,fee,venue\n"
        while True:
            s = pick(r)
            i += r.randint(1, 9)
            t += dt.timedelta(microseconds=skew(r, 900000))
            sym[s] *= math.exp(r.gauss(0, 0.0004))
            q = r.choice([100, 200, 50, 10, 500, r.randint(1, 2000)])
            p = round(sym[s], 2)
            yield (f"{i},{t:%Y-%m-%d %H:%M:%S.%f},{s},{r.choice(['BUY', 'SELL'])},{p:.2f},{q},{p * q:.2f},"
                   f"{p * q * 0.0002:.4f},{r.choice(venue)}\n")
    return fill(size, parts())


def t_logfmt(r, size):
    v = words(r, 40)
    svc = {s: [r.uniform(5, 80), r.uniform(100, 900), r.randint(1000, 90000)] for s in v[:7]}
    t = stamp(r)

    def parts():
        nonlocal t
        while True:
            t += dt.timedelta(milliseconds=r.choice([250, 500, 1000]) + r.randint(0, 9))
            for s, x in svc.items():
                x[0], x[1] = clamp(x[0] + r.gauss(0, 1.5), 0, 100), max(20, x[1] + r.gauss(0, 6))
                x[2] += skew(r, 400)
                yield (f"ts={t:%Y-%m-%dT%H:%M:%S}.{t.microsecond // 1000:03d} level={r.choices(['info', 'warn', 'error'], (90, 7, 3))[0]} svc={s} "
                       f"cpu={x[0]:.1f} mem_mb={x[1]:.0f} req_total={x[2]} p50={r.lognormvariate(2, .3):.2f}ms p99={r.lognormvariate(4, .4):.2f}ms "
                       f"err_rate={max(0, r.gauss(0.002, 0.002)):.4f} trace={r.getrandbits(48):012x}\n")
    return fill(size, parts())


def t_urls(r, size):
    v = words(r, 90)
    dom = Zipf([f"{r.choice(['www.', 'shop.', '', 'static.'])}{w}.{r.choice(['com', 'org', 'net', 'cn', 'io'])}" for w in v[:14]], 0.9)

    def parts():
        while True:
            p = "/".join(r.choice(v) for _ in range(r.randint(0, 4)))
            q = r.choice(["", "", f"?id={r.randint(1, 99999)}", f"?utm_source={r.choice(v[:5])}&utm_campaign={r.choice(v)}",
                          f"?q={r.choice(v)}+{r.choice(v)}&page={skew(r, 40)}", f"#{r.choice(v)}"])
            yield f"http{r.choice(['s', 's', 's', ''])}://{dom(r)}/{p}{r.choice(['', '.html', '/', '.jpg']) if p else ''}{q}\n"
    return fill(size, parts())


# ------------------------------------------------------------------ class 2: binary

def pack16(xs):
    return struct.pack(f"<{len(xs)}h", *(clamp(int(round(x)), -32768, 32767) for x in xs))


def wav(data, rate, ch, bits):
    ba = ch * bits // 8
    return (b"RIFF" + struct.pack("<I", 36 + len(data)) + b"WAVEfmt " + struct.pack("<IHHIIHH", 16, 1, ch, rate, rate * ba, ba, bits) +
            b"data" + struct.pack("<I", len(data)) + data)


def b_wav_mono(r, size, rate=22050, noise=30.0, amp=6000):
    n, out = (size - 44) // 2, []
    while len(out) < n:                                    # plucked notes, three harmonics, exponential decay
        f, m = 220 * 2 ** (r.choice([0, 2, 4, 5, 7, 9, 11, 12]) / 12), int(rate * r.uniform(0.15, 0.4))
        for i in range(m):
            w, e = 2 * math.pi * f * i / rate, amp * min(1, i / 60) * math.exp(-3.0 * i / m)
            out.append(e * (math.sin(w) + 0.4 * math.sin(2 * w + 1) + 0.15 * math.sin(3 * w)) + r.gauss(0, noise))
    return wav(pack16(out[:n]), rate, 1, 16)


def b_wav_stereo(r, size):
    n, rate, out = (size - 44) // 4, 44100, []
    f = [r.uniform(90, 900) for _ in range(5)]
    for i in range(n):
        t = 2 * math.pi * i / rate
        a, b, c = 5000 * math.sin(f[0] * t), 3000 * math.sin(f[1] * t + 0.4 * math.sin(5 * t)), 1500 * math.sin(f[2] * 3 * t)
        out.append(a + b + 0.3 * c + r.gauss(0, 14))
        out.append(0.7 * a + 0.4 * b + c + 900 * math.sin(f[3] * t) + r.gauss(0, 14))
    return wav(pack16(out), rate, 2, 16)


def b_speech(r, size, rate=16000):
    """Source-filter model: glottal pulses through moving formant resonators, fricative noise, pauses."""
    n, out, y = (size - 44) // 2, [], [[0.0, 0.0] for _ in range(3)]
    ph, f0 = 0.0, r.uniform(100, 170)
    while len(out) < n:
        kind = r.choices(["vowel", "fric", "pause"], (6, 2, 2))[0]
        m = int(rate * r.uniform(0.06, 0.22))
        fm = [r.uniform(280, 800), r.uniform(900, 2200), r.uniform(2300, 3200)]
        co = []
        for f, bw in zip(fm if kind == "vowel" else [r.uniform(2500, 5500), 3800, 6200], (80, 110, 160)):
            q = math.exp(-math.pi * bw / rate)
            co.append((2 * q * math.cos(2 * math.pi * f / rate), -q * q, 1 - q))
        f0 = clamp(f0 + r.gauss(0, 12), 85, 220)
        for i in range(m):
            env = math.sin(math.pi * i / m)
            if kind == "vowel":
                ph += f0 / rate
                if ph >= 1:
                    ph -= 1
                x = (1 - 2 * ph) ** 3 * 9000 + r.gauss(0, 120)
            else:
                x = r.gauss(0, 2500 if kind == "fric" else 25)
            s = 0.0
            for st, (a, b, g) in zip(y, co):
                z = g * x + a * st[0] + b * st[1]
                st[1], st[0] = st[0], z
                s += z
            out.append(env * s * 0.9 + r.gauss(0, 6))
    return wav(pack16(out[:n]), rate, 1, 16)


def b_pcm8(r, size):
    f = [r.uniform(60, 700) for _ in range(3)]
    return bytes(clamp(int(128 + 40 * math.sin(2 * math.pi * f[0] * i / 8000) * (1 + 0.5 * math.sin(i / 3000)) +
                           22 * math.sin(2 * math.pi * f[1] * i / 8000) + 9 * math.sin(2 * math.pi * f[2] * i / 8000) +
                           r.gauss(0, 1.3)), 0, 255) for i in range(size))


def scene(r, w, h, shapes=9):
    """Gradient background, discs and boxes, low-frequency texture: returns f(x, y) -> 0..1."""
    gx, gy, base = r.uniform(-0.4, 0.4), r.uniform(-0.4, 0.4), r.uniform(0.35, 0.65)
    objs = [(r.random() < 0.5, r.uniform(0, w), r.uniform(0, h), r.uniform(0.05, 0.22) * w, r.uniform(0.05, 0.2) * h, r.uniform(-0.35, 0.35))
            for _ in range(shapes)]
    fx, fy = r.uniform(4, 15), r.uniform(4, 15)

    def f(x, y):
        z = base + gx * (x / w - 0.5) + gy * (y / h - 0.5) + 0.03 * math.sin(x / fx) * math.cos(y / fy)
        for disc, cx, cy, a, b, d in objs:
            if ((x - cx) / a) ** 2 + ((y - cy) / b) ** 2 < 1 if disc else abs(x - cx) < a and abs(y - cy) < b:
                z += d
        return z
    return f


def b_gray8(r, size, noise=1.6):
    w = int(math.sqrt(size))
    f = scene(r, w, w)
    return bytes(clamp(int(255 * f(x, y) + r.gauss(0, noise)), 0, 255) for y in range(w) for x in range(w))


def bmp(w, h, bpp, rows, palette=b""):
    off, body = 54 + len(palette), b"".join(rows)
    return (b"BM" + struct.pack("<IHHI", off + len(body), 0, 0, off) +
            struct.pack("<IiiHHIIiiII", 40, w, h, 1, bpp, 0, len(body), 2835, 2835, len(palette) // 4, 0) + palette + body)


def b_bmp24(r, w, h, noise=1.2):
    f, g, tint = scene(r, w, h), scene(r, w, h, 3), [r.uniform(0.6, 1.1) for _ in range(3)]
    rows = []
    for y in range(h):
        row = bytearray()
        for x in range(w):
            a, b = f(x, y), g(x, y)
            row += bytes(clamp(int(255 * (0.8 * a + 0.2 * b) * c + r.gauss(0, noise)), 0, 255) for c in tint)
        rows.append(bytes(row) + bytes(-3 * w % 4))
    return bmp(w, h, 24, rows)


def b_bmp8(r, w, h):
    """Tile map in pixel-art style over a 256 colour palette."""
    pal = b"".join(bytes([i * 3 & 255, 255 - i, i * 7 & 255, 0]) for i in range(256))
    tiles = []
    for _ in range(14):
        c, t = r.sample(range(256), 4), [[0] * 16 for _ in range(16)]
        for y in range(16):
            for x in range(16):
                t[y][x] = c[0] if r.random() < 0.8 else c[r.randrange(4)]
        for _ in range(3):
            x0, y0, cc = r.randint(0, 11), r.randint(0, 11), r.choice(c)
            for y in range(y0, y0 + 5):
                t[y][x0:x0 + 5] = [cc] * 5
        tiles.append(t)
    pick = Zipf(range(14), 0.9)
    tm = [[pick(r) for _ in range(w // 16 + 1)] for _ in range(h // 16 + 1)]
    return bmp(w, h, 8, [bytes(tiles[tm[y // 16][x // 16]][y % 16][x % 16] for x in range(w)) + bytes(-w % 4) for y in range(h)], pal)


def b_bmp1(r, w, h):
    f, rows = scene(r, w, h, 6), []
    dither = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]
    glyph = [[r.getrandbits(5) for _ in range(7)] for _ in range(20)]
    text = [[r.choice(glyph) if r.random() < 0.8 else None for _ in range(w // 6 + 1)] for _ in range(h // 10 + 1)]
    for y in range(h):
        v = 0
        for x in range(w):
            if y < h // 2:                                 # lines of 5x7 glyphs, below them an ordered-dithered picture
                g = text[y // 10][x // 6]
                bit = 0 if g and y % 10 < 7 and x % 6 < 5 and g[y % 10] >> (4 - x % 6) & 1 else 1
            else:
                bit = f(x, y) * 16 > dither[y % 4][x % 4]
            v = v << 1 | bit
        rows.append((v << (-w % 32)).to_bytes((w + 31) // 32 * 4, "big"))
    return bmp(w, h, 1, rows, bytes([0, 0, 0, 0, 255, 255, 255, 0]))


def b_structle(r, size):
    """'<IHhBf': timestamp, device id, temperature*100, status bits, measurement."""
    dev = {d: [r.randint(-500, 3000), r.uniform(1, 50)] for d in r.sample(range(100, 4000), 12)}
    ids, t, n = list(dev), r.randint(1_600_000_000, 1_790_000_000), (size - 12) // 13
    out = [struct.pack("<4sHHI", b"DLOG", 2, 13, n)]
    for i in range(n):
        d = r.choice(ids)
        x = dev[d]
        t += r.choice([0, 1, 1, 2, 5])
        x[0], x[1] = clamp(x[0] + r.randint(-15, 15), -32768, 32767), x[1] + r.gauss(0, 0.2)
        out.append(struct.pack("<IHhBf", t, d, x[0], r.choices([0, 1, 3, 128], (85, 8, 4, 3))[0], x[1]))
    return b"".join(out)


def b_structbe(r, size):
    """'>IIhhhHBB': sequence, microseconds, three accelerometer axes, battery mV, flags, checksum."""
    seq, us, bat, out = r.randint(1, 10 ** 6), r.getrandbits(31), 4150.0, []
    for i in range(size // 18):
        seq += 1 if r.random() < 0.995 else r.randint(2, 9)
        us = (us + 10000 + r.randint(-40, 40)) & 0xFFFFFFFF
        bat -= 0.08
        ax = [int(4000 * math.sin(i / 37 + k * 2.1) + (16384 if k == 2 else 0) + r.gauss(0, 60)) for k in range(3)]
        b = struct.pack(">IIhhhHB", seq, us, *(clamp(a, -32768, 32767) for a in ax), int(bat + r.gauss(0, 2)), 0x40 | (i % 100 == 0))
        out.append(b + bytes([sum(b) & 255]))
    return b"".join(out)


def b_structquote(r, size):
    """'<QIfffIHBB' (32 bytes): ns clock, instrument, bid, ask, last, volume, two sizes and a flag; column-like floats."""
    ins = {i: [r.lognormvariate(3, 1), 0] for i in r.sample(range(1, 900), 8)}
    ids, t, out = list(ins), 1_700_000_000 * 10 ** 9 + r.getrandbits(50), []
    for _ in range(size // 32):
        i = r.choice(ids)
        t += skew(r, 5_000_000) + 200
        x = ins[i]
        x[0] = max(0.5, x[0] + r.choice([-0.01, 0, 0, 0.01]))
        q = r.choice([1, 1, 2, 5, 10]) * 100
        x[1] += q
        out.append(struct.pack("<QIfffIHBB", t, i, round(x[0] - 0.01, 2), round(x[0] + 0.01, 2), round(x[0], 2), x[1], q, r.choice([0, 0, 1]), 7))
    return b"".join(out)


def b_i32sorted(r, size):
    n = size // 4
    return struct.pack(f"<{n}i", *sorted(r.sample(range(n * 1200), n)))


def b_i32walk(r, size):
    x, out = r.randint(-10 ** 6, 10 ** 6), []
    for _ in range(size // 4):
        x += r.randint(-1000, 1000)
        out.append(x)
    return struct.pack(f"<{len(out)}i", *out)


def b_i64ts(r, size):
    t, out = r.randint(1_650_000_000, 1_790_000_000) * 10 ** 6, []
    for _ in range(size // 8):
        t += 250_000 + int(r.gauss(0, 900)) + (r.randint(1, 60) * 10 ** 6 if r.random() < 0.01 else 0)
        out.append(t)
    return struct.pack(f"<{len(out)}q", *out)


def b_f32(r, size):
    n, a, b = size // 4, r.uniform(30, 90), r.uniform(200, 900)
    return struct.pack(f"<{n}f", *(20 + 5 * math.sin(i / a) + 3 * math.sin(i / b) + r.gauss(0, 0.05) for i in range(n)))


def b_f64(r, size):
    """Prices kept to two decimals but stored as doubles (mantissas look random, values are not)."""
    p, out = r.uniform(50, 400), []
    for _ in range(size // 8):
        p = max(1.0, p + r.gauss(0, 0.35))
        out.append(round(p, 2))
    return struct.pack(f"<{len(out)}d", *out)


def elf_text(*paths):
    """The .text section of a 64-bit little-endian ELF file."""
    d = sysfile(*paths)
    shoff, = struct.unpack_from("<Q", d, 40)
    size, num, strndx = struct.unpack_from("<HHH", d, 58)
    sec = [struct.unpack_from("<IIQQQQ", d, shoff + i * size) for i in range(num)]
    names = sec[strndx][4]
    for name, _, _, _, off, ln in sec:
        if d[names + name:names + name + 6] == b".text\0":
            return d[off:off + ln]
    raise ValueError("no .text")


def b_pyc(r, size, name="random.py"):
    src = pylib(name)
    code = marshal.dumps(compile(src, f"/usr/lib/python3.13/{name}", "exec", dont_inherit=True, optimize=0))
    return (importlib.util.MAGIC_NUMBER + struct.pack("<III", 0, 1_760_000_000, len(src)) + code)[:MAX]


def b_sqlite(r, size):
    v, db = words(r, 200), sqlite3.connect(":memory:")
    db.executescript("PRAGMA page_size=4096; CREATE TABLE users(id INTEGER PRIMARY KEY, name TEXT NOT NULL, email TEXT, age INT, score REAL);"
                     "CREATE TABLE events(id INTEGER PRIMARY KEY, user_id INT, kind TEXT, at INT, data BLOB);"
                     "CREATE INDEX events_user ON events(user_id, at);")
    t, i = r.randint(1_650_000_000, 1_790_000_000), 0
    while db.execute("PRAGMA page_count").fetchone()[0] * 4096 < size:
        a, b = r.choice(v), r.choice(v)
        db.execute("INSERT INTO users(name, email, age, score) VALUES(?,?,?,?)", (f"{cap(a)} {cap(b)}", f"{a}.{b}@example.net", r.randint(18, 90),
                                                                             round(r.gauss(50, 20), 2)))
        i += 1
        for _ in range(3):
            t += skew(r, 500)
            db.execute("INSERT INTO events(user_id, kind, at, data) VALUES(?,?,?,?)",
                       (r.randint(1, i), r.choice(["login", "logout", "view", "purchase"]), t, r.randbytes(r.choice([0, 0, 4, 8]))))
    db.commit()
    return bytes(db.serialize())[:MAX]


def b_tar(r, size):
    v, buf = words(r, 60), io.BytesIO()
    sn = sentences(sysfile(APACHE, GPL2))
    with tarfile.open(fileobj=buf, mode="w", format=tarfile.USTAR_FORMAT) as tar:
        mt, k = r.randint(1_650_000_000, 1_790_000_000), 0
        while buf.tell() < size - 10 * K:
            k += 1
            kind = r.choice(["ini", "py", "json", "txt"])
            n = r.randint(400, 5000)
            body = {"ini": lambda: t_ini(r, n), "py": lambda: c1_code(r, n, 30), "txt": lambda: "\n\n".join(r.sample(sn, 8)).encode() + b"\n",
                    "json": lambda: (json.dumps([{"id": j, "name": r.choice(v), "ok": r.random() < .5} for j in range(n // 45)], indent=1) + "\n").encode()}[kind]()
            ti = tarfile.TarInfo(f"project-1.{k % 3}/{r.choice(v[:6])}/{r.choice(v)}.{kind}")
            ti.size, ti.mtime, ti.uid, ti.gid, ti.uname, ti.gname, ti.mode = len(body), mt + k * 37, 1000, 1000, "builder", "builder", 0o644
            tar.addfile(ti, io.BytesIO(body))
    return buf.getvalue()[:MAX]


def b_utf16(r, size):
    return b"\xff\xfe" + excerpt(sysfile(GPL2, GFDL), size // 2 - 1, 700).decode("utf-8").replace("\n", "\r\n").encode("utf-16-le")[:MAX - 2]


def varint(n):
    out = bytearray()
    while n > 127:
        out.append(n & 127 | 128)
        n >>= 7
    out.append(n)
    return bytes(out)


def b_protobuf(r, size):
    """Length-delimited protobuf messages: varint id/time, string, float, packed varints, nested message."""
    v, i, t = words(r, 80), r.randint(1, 10 ** 6), r.randint(1_650_000_000_000, 1_790_000_000_000)
    pick = Zipf(v, 0.8)

    def field(n, b):
        return bytes([n << 3 | 2]) + varint(len(b)) + b

    def msgs():
        nonlocal i, t
        while True:
            i += r.randint(1, 3)
            t += skew(r, 60000)
            m = b"\x08" + varint(i) + b"\x10" + varint(t) + field(3, pick(r).encode()) + b"\x25" + struct.pack("<f", r.gauss(100, 15))
            if r.random() < 0.6:
                m += field(5, b"".join(varint(skew(r, 3000)) for _ in range(r.randint(2, 12))))
            if r.random() < 0.5:
                m += field(6, b"\x08" + varint(r.randint(0, 5)) + field(2, f"{pick(r)}/{pick(r)}".encode()) + b"\x18" + bytes([r.random() < 0.8]))
            yield varint(len(m)) + m
    return fill(size, msgs())


def b_pickle(r, size):
    v, rows, t = words(r, 90), [], stamp(r)
    pick = Zipf(v, 0.7)
    while len(pickle.dumps(rows, 4)) < size:
        for _ in range(20):
            t += dt.timedelta(seconds=skew(r, 5000))
            rows.append({"id": len(rows) + 1, "name": f"{pick(r)} {pick(r)}", "when": t, "score": round(r.gauss(0, 1), 4), "tags": tuple(r.sample(v[:15], r.randint(0, 3))),
                         "pos": (r.randint(0, 640), r.randint(0, 480)), "raw": r.randbytes(4) if r.random() < 0.3 else None, "ok": r.random() < 0.9})
    return pickle.dumps(rows, 4)[:MAX]


def b_bitset(r, size):
    """Bitmap index: 8 KiB blocks with different densities, some isolated bits, some long runs."""
    out = b""
    while len(out) < size:
        b, x = bytearray(min(8192, size - len(out))), 0
        runs, dens = r.random() < 0.5, r.choice([0.002, 0.01, 0.03])
        n = len(b) * 8
        while x < n:
            x += int(r.expovariate(dens)) + 1
            for _ in range(r.randint(8, 300) if runs else 1):
                if x < n:
                    b[x >> 3] |= 1 << (x & 7)
                    x += 1
        out += bytes(b)
    return out


def b_png(r, w, h):
    f, rows, prev = scene(r, w, h), [], bytes(w * 3)
    for y in range(h):
        row = bytes(clamp(int(255 * f(x, y) * c + r.gauss(0, 0.8)), 0, 255) for x in range(w) for c in (0.9, 1.0, 0.7))
        rows.append(b"\x02" + bytes((a - b) & 255 for a, b in zip(row, prev)))
        prev = row

    def chunk(t, d):
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d))
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)) + chunk(b"tEXt", b"Software\0gen") +
            chunk(b"IDAT", zlib.compress(b"".join(rows), 9)) + chunk(b"IEND", b""))


# ------------------------------------------------------------------ what goes where

def tables():
    """(split, file name, function(r) -> bytes)"""
    S = 32 * K
    big = MAX - 400
    dev, hold = [], []

    def add(to, name, fn, *a, **kw):
        to.append((name, lambda r: fn(r, *a, **kw)))

    # class 1; seed 1 of every kind keeps the parameters of the sample, the others move them
    add(dev, "c1_log_1.txt", c1_log, S)
    add(dev, "c1_log_2.txt", c1_log, S, ips=70, paths=80, uas=14, gap=900, ids=2000000, pages=9, ms=2500, vocab=140, net="172.16.%d.%d",
        osl=("X11", "Android", "iOS", "Win"))
    add(dev, "c1_log_3.txt", c1_log, 128 * K - 200, ips=24, paths=30, uas=5, gap=20000, ids=9000, vocab=50, net="192.168.%d.%d")
    add(dev, "c1_records_1.jsonl", c1_records, S)
    add(dev, "c1_records_2.jsonl", c1_records, S, vocab=240, names=110, cities=40, tags=60, step=1, gap=60, skus="KLMMNPPP", skun=5000, price=2000,
        vip=0.3, note=0.4, cents=("00", "25", "49", "95", "99"))
    add(dev, "c1_records_3.jsonl", c1_records, 64 * K, vocab=90, names=35, cities=9, tags=12, start=7101, step=9, gap=7000, price=90)
    add(dev, "c1_sensors_1.csv", c1_sensors, S)
    add(dev, "c1_sensors_2.csv", c1_sensors, S, stations=11, every=300, inc=(20, 9, 4, 5), ok=0.93)
    add(dev, "c1_sensors_3.csv", c1_sensors, 12 * K, stations=4, every=10, inc=(6, 4, 2, 10))
    add(dev, "c1_prose_zh_1.txt", c1_prose_zh, S)
    add(dev, "c1_prose_zh_2.txt", c1_prose_zh, S, vocab=520, chars=HANZI[:400], k=7)
    add(dev, "c1_prose_zh_3.txt", c1_prose_zh, 64 * K, vocab=350)
    add(dev, "c1_prose_en_1.txt", c1_prose_en, S)
    add(dev, "c1_prose_en_2.txt", c1_prose_en, S, vocab=620, k=6, jump=0.15)
    add(dev, "c1_prose_en_3.txt", c1_prose_en, 128 * K - 900)
    add(dev, "c1_code_1.txt", c1_code, S)
    add(dev, "c1_code_2.txt", c1_code, S, vocab=140, local=5, header="import json\nimport os\nimport re\n\n\n")
    add(dev, "c1_code_3.txt", c1_code, 12 * K, vocab=70)

    add(hold, "c1_log_11.txt", c1_log, S)
    add(hold, "c1_log_12.txt", c1_log, 110 * K, ips=55, paths=60, uas=10, gap=2500, ids=300000, vocab=100, net="10.%d.%d.%d", osl=("Mac", "BSD", "Win"))
    add(hold, "c1_records_11.jsonl", c1_records, S)
    add(hold, "c1_records_12.jsonl", c1_records, 100 * K, vocab=180, names=80, cities=30, tags=35, step=2, gap=300, skus="QRRSTTTTU", price=700)
    add(hold, "c1_sensors_11.csv", c1_sensors, S)
    add(hold, "c1_sensors_12.csv", c1_sensors, 120 * K, stations=8, every=30, inc=(9, 7, 3, 6), ok=0.85)
    add(hold, "c1_prose_zh_11.txt", c1_prose_zh, S)
    add(hold, "c1_prose_zh_12.txt", c1_prose_zh, 128 * K - 900, vocab=480)
    add(hold, "c1_prose_en_11.txt", c1_prose_en, S)
    add(hold, "c1_prose_en_12.txt", c1_prose_en, 110 * K, vocab=560, k=6)
    add(hold, "c1_code_11.txt", c1_code, S)
    add(hold, "c1_code_12.txt", c1_code, 100 * K, vocab=110)

    # class 2 text, dev
    add(dev, "c2t_xml_1.xml", t_xml, S)
    add(dev, "c2t_html_1.html", t_html, S)
    add(dev, "c2t_sql_1.sql", t_sql, 64 * K)
    add(dev, "c2t_yaml_1.yaml", t_yaml, S)
    add(dev, "c2t_ini_1.ini", t_ini, 8 * K)
    add(dev, "c2t_markdown_1.md", lambda r: excerpt(sysfile("/opt/nvm/README.md", "/opt/node22/README.md"), S))
    add(dev, "c2t_cheader_1.h", lambda r: excerpt(sysfile("/usr/include/stdlib.h", "/usr/include/stdio.h"), S))
    add(dev, "c2t_pysource_1.py", lambda r: excerpt(pylib("argparse.py"), 64 * K, 3000))
    add(dev, "c2t_json_1.json", t_json, S)
    add(dev, "c2t_js_1.js", lambda r: excerpt(sysfile("/usr/share/javascript/underscore/underscore.js", "/usr/share/gitweb/static/gitweb.js"), S))
    add(dev, "c2t_tsv_1.tsv", t_tsv, S)
    add(dev, "c2t_diff_1.diff", t_diff, S)
    add(dev, "c2t_syslog_1.log", t_syslog, S)
    add(dev, "c2t_base64_1.txt", t_base64, 16 * K)
    add(dev, "c2t_hexdump_1.txt", t_hexdump, S)
    add(dev, "c2t_fasta_1.fa", t_fasta, S)
    add(dev, "c2t_english_1.txt", lambda r: excerpt(sysfile(GPL3, GPL2), S))
    add(dev, "c2t_chat_1.txt", t_chat, S)
    add(dev, "c2t_russian_1.txt", lambda r: mo_text("ru", r, S))
    # class 2 binary, dev
    add(dev, "c2b_wav16mono_1.wav", b_wav_mono, S)
    add(dev, "c2b_wav16stereo_1.wav", b_wav_stereo, 64 * K)
    add(dev, "c2b_speech16_1.wav", b_speech, S)
    add(dev, "c2b_pcm8_1.raw", b_pcm8, S)
    add(dev, "c2b_gray8_1.raw", b_gray8, 64 * K)
    add(dev, "c2b_bmp24_1.bmp", b_bmp24, 101, 107)
    add(dev, "c2b_bmp1_1.bmp", b_bmp1, 256, 256)
    add(dev, "c2b_structle_1.bin", b_structle, S)
    add(dev, "c2b_structbe_1.bin", b_structbe, S)
    add(dev, "c2b_i32sorted_1.bin", b_i32sorted, S)
    add(dev, "c2b_i32walk_1.bin", b_i32walk, S)
    add(dev, "c2b_f32_1.bin", b_f32, S)
    add(dev, "c2b_f64_1.bin", b_f64, S)
    add(dev, "c2b_elftext_1.bin", lambda r: elf_text("/usr/bin/bash", "/usr/bin/ls")[100000:100000 + 64 * K])
    add(dev, "c2b_pyc_1.pyc", b_pyc, S)
    add(dev, "c2b_sqlite_1.db", b_sqlite, 64 * K)
    add(dev, "c2b_tar_1.tar", b_tar, 60 * K)
    add(dev, "c2b_utf16_1.txt", b_utf16, S)
    add(dev, "c2b_protobuf_1.bin", b_protobuf, S)
    add(dev, "c2b_png_1.png", b_png, 110, 110)

    # class 2 text, holdout (kinds marked * do not occur in dev)
    add(hold, "c2t_mbox_11.mbox", t_mbox, S)                                   # *
    add(hold, "c2t_latex_11.tex", lambda r: excerpt(sysfile(                   # *
        "/opt/google-cloud-sdk/platform/gsutil/third_party/httplib2/libhttplib2.tex", "/usr/share/automake-1.16/texinfo.tex"), S))
    add(hold, "c2t_srt_11.srt", t_srt, S)                                      # *
    add(hold, "c2t_trades_11.csv", t_trades, S)                                # *
    add(hold, "c2t_logfmt_11.log", t_logfmt, S)                                # *
    add(hold, "c2t_japanese_11.txt", lambda r: mo_text("ja", r, S, 15))        # *
    add(hold, "c2t_urls_11.txt", t_urls, 8 * K)                                # *
    add(hold, "c2t_xml_11.gpx", t_gpx, S)
    add(hold, "c2t_csource_11.c", lambda r: excerpt(sysfile(
        "/usr/local/lib/python3.13/dist-packages/numpy/f2py/src/fortranobject.c", "/usr/include/X11/Xtrans/Xtranssock.c"), S))
    add(hold, "c2t_english_11.txt", lambda r: excerpt(sysfile("/usr/share/cmake-3.28/Help/cpack_gen/rpm.rst", GFDL), S))
    # class 2 binary, holdout
    add(hold, "c2b_i64ts_11.bin", b_i64ts, S)                                  # *
    add(hold, "c2b_bmp8_11.bmp", b_bmp8, 180, 175)                             # *
    add(hold, "c2b_ttf_11.ttf", lambda r: sysfile("/usr/local/lib/python3.13/dist-packages/reportlab/fonts/VeraBd.ttf",  # *
                                                  "/usr/share/fonts/truetype/crosextra/Caladea-Regular.ttf",
                                                  "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")[:MAX])
    add(hold, "c2b_mo_11.mo", lambda r: sysfile("/usr/share/vim/vim91/lang/cs/LC_MESSAGES/vim.mo",                        # *
                                                "/usr/share/vim/vim91/lang/nl/LC_MESSAGES/vim.mo")[:MAX])
    add(hold, "c2b_pickle_11.pkl", b_pickle, S)                                # *
    add(hold, "c2b_bitset_11.bin", b_bitset, 32 * K)                           # *
    add(hold, "c2b_wav16mono_11.wav", b_wav_mono, 128 * K - 2, rate=44100, noise=8.0, amp=9000)
    add(hold, "c2b_bmp24_11.bmp", b_bmp24, 205, 212, 2.0)
    add(hold, "c2b_structle_11.bin", b_structquote, S)
    add(hold, "c2b_elf_11.bin", lambda r: sysfile("/usr/bin/id", "/usr/bin/env", "/usr/bin/true")[:MAX])
    return [("dev", n, f) for n, f in dev] + [("holdout", n, f) for n, f in hold]


def ratios(d):
    n = max(1, len(d))
    x = lzma.compress(d, lzma.FORMAT_XZ, preset=9 | lzma.PRESET_EXTREME)
    return len(zlib.compress(d, 9)) / n, len(bz2.compress(d, 9)) / n, len(x) / n


def table():
    for split in ("dev", "holdout"):
        tot = [0, 0.0, 0.0, 0.0]
        print(f"\n{split:<24} {'size':>7} {'zlib-9':>7} {'bz2-9':>7} {'lzma-e':>7}")
        for p in sorted((OUT / split).iterdir()):
            d = p.read_bytes()
            q = ratios(d)
            print(f"{p.name:<24} {len(d):>7} {q[0]:7.4f} {q[1]:7.4f} {q[2]:7.4f}")
            tot = [tot[0] + len(d)] + [a + b * len(d) for a, b in zip(tot[1:], q)]
        print(f"{'total':<24} {tot[0]:>7} " + " ".join(f"{x / max(1, tot[0]):7.4f}" for x in tot[1:]))


def main():
    if "--table" not in sys.argv[1:]:
        todo = tables()
        for split in ("dev", "holdout"):
            (OUT / split).mkdir(parents=True, exist_ok=True)
            want = {n for s, n, _ in todo if s == split}
            for p in (OUT / split).glob("c[12]*_*"):       # leftovers of an earlier version of this script
                if p.name not in want:
                    p.unlink()
        for split, name, fn in todo:
            d = bytes(fn(random.Random(f"{split}/{name}")))
            assert 0 < len(d) <= MAX, (name, len(d))
            (OUT / split / name).write_bytes(d)
    table()


if __name__ == "__main__":
    main()
