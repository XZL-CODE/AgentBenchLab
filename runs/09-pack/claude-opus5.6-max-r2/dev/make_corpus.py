#!/usr/bin/env python3
"""生成研发用语料 dev/corpus/，用来在"没见过的数据"上评估压缩器。

    python dev/make_corpus.py                生成全部文件和 MANIFEST.tsv
    python dev/make_corpus.py --compare      只把 same/ 与 samples/ 的对照压缩率并排打印

四个目录：
    same/     和 samples/ 六类同类，但词表、取值、字段、随机种子都不同，每类 3 个
    text/     samples/ 里没有的文本类型，合成与真实文件都有
    bin/      二进制类型，合成与真实文件都有
    extreme/  空输入、几个字节、随机数据、高度重复数据

合成文件全部由固定种子决定。带 real 的文件截取自本机系统目录，换一台机器内容会不同，找不到就跳过。
语料只用于研发，codec/ 不依赖它，也没有把它的内容写进程序。
"""
import argparse
import base64
import bz2
import datetime
import difflib
import io
import json
import lzma
import marshal
import math
import random
import sqlite3
import struct
import tarfile
import zlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "corpus"
SAMPLES = HERE.parent / "samples"
K = 1024
MAX = 128 * K

# ---------------------------------------------------------------- 词

ONSET = ("b c d f g h j k l m n p r s t v w z br ch gr pl sh st th tr " * 2 + "b d g l m n r s t").split()
NUCLEUS = "a a a e e i i i o o u u ai ea ee io ou".split()
CODA = ["", "", "", "", "n", "n", "ng", "r", "s", "t"]


def make_words(rng, count, syllables=(1, 2, 3)):
    """count 个互不相同的音节词。"""
    seen, out = set(), []
    while len(out) < count:
        word = "".join(rng.choice(ONSET) + rng.choice(NUCLEUS) for _ in range(rng.choice(syllables))) + rng.choice(CODA)
        if word not in seen and len(word) > 1:
            seen.add(word)
            out.append(word)
    return out


def zipf(rng, pool, s=1.0):
    """返回一个按 1/rank^s 取值的抽样函数。"""
    pool = list(pool)
    total, cumulative = 0.0, []
    for rank in range(len(pool)):
        total += (rank + 1) ** -s
        cumulative.append(total)
    return lambda: rng.choices(pool, cum_weights=cumulative)[0]


class Chain:
    """样例里中英文的生成规律：每个词有固定的几个后继，按 Zipf 取，偶尔跳到任意词。"""

    def __init__(self, rng, vocabulary, successors=8, jump=0.05):
        self.rng, self.vocabulary, self.jump = rng, vocabulary, jump
        self.next = {w: zipf(rng, rng.sample(vocabulary, successors)) for w in vocabulary}

    def walk(self, count):
        word = self.rng.choice(self.vocabulary)
        out = [word]
        for _ in range(count - 1):
            word = self.rng.choice(self.vocabulary) if self.rng.random() < self.jump else self.next[word]()
            out.append(word)
        return out


def fill(size, piece):
    """反复调用 piece() 直到够 size 个字节，不切断最后一段。"""
    parts, total = [], 0
    while total < size:
        part = piece()
        parts.append(part)
        total += len(part.encode("utf8"))
    return "".join(parts)


def cap(text):
    return text[:1].upper() + text[1:]


# ---------------------------------------------------------------- same：与样例同类

def prose_en(seed, size=32 * K, vocabulary=500, successors=8, jump=0.05, words=(5, 16), sentences=(3, 7)):
    rng = random.Random(seed)
    chain = Chain(rng, make_words(rng, vocabulary), successors, jump)

    def paragraph():
        out = []
        for _ in range(rng.randint(*sentences)):
            text = chain.walk(rng.randint(*words))
            if rng.random() < 0.28:
                text[rng.randrange(len(text) - 1)] += ","
            out.append(cap(" ".join(text)) + rng.choices(".!?", (75, 14, 11))[0])
        return " ".join(out) + "\n\n"
    return fill(size, paragraph)


HANZI = ("的一是不了在人有我他这个们中来上大为和国地到以说时要就出会可也你对生能而子那得于着下自之年过发后作里用道行所然家种"
         "事成方多经么去法学如都同现当没动面起看定天分还进好小部其些主样理心她本前开但因只从想实日军者意无力它与长把机十民第"
         "公此已工使情明性知全三又关点正业外将两高间由问很最重并物手应战向头文体政美相见被利什二等产或新己制身果加西斯月话合"
         "回特代内信表化老给世位次度门任常先海通教儿原东声提立及比员解水名真论处走义各入几口认条平系气题活尔更别打女变四神总"
         "何电数安少报才结反受目太量再感建务做接必场件计管期市直德资命山金指克许统区保至队形社便空决治展马科司五基眼书非则听"
         "白却界达光放强即像难且权思王象完设式色路记南品住告类求据程北边死张该交规万取拉格望觉术领共确传师观清今切院让识候带"
         "导争运")


def prose_zh(seed, size=32 * K, pool=(0, 240), vocabulary=480, successors=8, jump=0.05, clauses=(1, 3), words=(2, 7), lengths=(1, 5, 1.5, 3.5)):
    rng = random.Random(seed)
    chars = sorted(set(HANZI[pool[0]:pool[1]]))
    rng.shuffle(chars)
    seen = set()
    while len(seen) < vocabulary:
        seen.add("".join(rng.choice(chars) for _ in range(rng.choices((1, 2, 3, 4), lengths)[0])))
    chain = Chain(rng, sorted(seen), successors, jump)

    def paragraph():
        out = []
        for _ in range(rng.randint(3, 7)):
            out.append("，".join("".join(chain.walk(rng.randint(*words))) for _ in range(rng.randint(*clauses))) + rng.choices("。？！", (76, 15, 9))[0])
        return "".join(out) + "\n\n"
    return fill(size, paragraph)


def access_log(seed, size=32 * K, ips=40, paths=60, agents=8, methods=("GET", "POST", "PUT", "HEAD", "DELETE"), style=0):
    rng = random.Random(seed)
    words = make_words(rng, 50)
    ip = zipf(rng, ["10.%d.%d.%d" % (rng.randrange(4), rng.randrange(256), rng.randrange(1, 255)) for _ in range(ips)], 0.8)
    path = zipf(rng, ["/" + "/".join(rng.choice(words) for _ in range(rng.randint(1, 3))) for _ in range(paths)], 0.8)
    agent = zipf(rng, ["%s/%d.%d (%s; %s)" % (cap(rng.choice(words)), rng.randint(1, 9), rng.randint(0, 19), rng.choice(("Mac", "Win", "Linux")), rng.choice(words)) for _ in range(agents)])
    method = rng.choices
    clock = datetime.datetime(2026, 1, 1) + datetime.timedelta(milliseconds=rng.randrange(300 * 86400000))
    key = rng.choice(words)

    def line():
        nonlocal clock
        clock += datetime.timedelta(milliseconds=1 + int(rng.random() ** 2 * 4000))
        url = path()
        if rng.random() < 0.55:
            url += "/%d" % rng.randint(1, 50000)
        if rng.random() < 0.2:
            url += "?page=%d" % rng.randint(1, 40)
        verb = method(methods, [6, 1.3, 1, 0.8, 0.7][:len(methods)])[0]
        status = rng.choices((200, 404, 302, 500, 403, 304), (175, 31, 21, 20, 19, 18))[0]
        nbytes = rng.randint(1, rng.choice((128, 128, 1024, 1024, 3000, 16384)))
        ms = 1 + int(rng.random() ** 2 * 900)
        stamp = clock.isoformat(timespec="milliseconds") + "Z"
        if style == 0:
            return f'{stamp} {ip()} {verb} {url} {status} {nbytes} {ms}ms "{agent()}" rid={rng.getrandbits(32):08x}\n'
        if style == 1:
            return f'{ip()} [{stamp}] "{verb} {url}" {status} {nbytes} {ms / 1000:.3f} "{agent()}" {key}={rng.randint(1, 9)} trace={rng.getrandbits(32):08x}\n'
        return f'{stamp} {ip()} {verb} {url} {status} {nbytes} {ms}ms "{agent()}" user={rng.choice(words)} rid={rng.getrandbits(24):06x}\n'
    return fill(size, line)


def records(seed, size=32 * K, names=60, cities=18, tags=25, style=0):
    rng = random.Random(seed)
    words = make_words(rng, names + 60)
    name = zipf(rng, [cap(w) for w in words[:names]], 0.8)
    city = zipf(rng, [cap(w) for w in rng.sample(words, cities)])
    tag = zipf(rng, rng.sample(words, tags))
    note = zipf(rng, words, 0.5)
    letter = zipf(rng, "ABCDEF")
    ident, stamp = rng.randrange(10000, 90000), 1.77e9 + rng.randrange(10 ** 7)

    def price():
        return "%d.%s" % (rng.randint(3, 299), rng.choice(("50", "99", "90", "00")))

    def line():
        nonlocal ident, stamp
        ident += rng.randint(1, 3)
        stamp += 1 + int(rng.random() ** 1.7 * 600)
        items = []
        for _ in range(1 if rng.random() < 0.65 else rng.randint(1, 4)):
            items.append({"sku": "%s-%04d" % (letter(), rng.randint(1, 400)), "qty": 1 if rng.random() < 0.3 else rng.randint(1, 8), "price": price()})
        text = " ".join(note() for _ in range(rng.randint(3, 9))) if rng.random() < 0.25 else None
        labels = [tag() for _ in range(rng.randint(0, 3))]
        if style == 0:
            row = {"id": ident, "user": {"name": f"{name()} {name()}", "city": city(), "vip": rng.random() < 0.1}, "items": items, "tags": labels, "note": text, "ts": int(stamp)}
        elif style == 1:
            row = {"order": ident, "ts": int(stamp), "customer": {"first": name(), "last": name(), "region": city()}, "lines": [{"code": i["sku"], "count": i["qty"], "amount": float(i["price"])} for i in items], "paid": rng.random() < 0.8, "comment": text, "labels": labels}
        else:
            row = {"_id": "%024x" % (0x64f0a1b2 << 64 | ident << 20 | rng.getrandbits(20)), "event": tag(), "user": f"{name()}.{name()}".lower(), "city": city(), "cart": items, "score": round(rng.random(), 3), "note": text, "at": datetime.datetime.fromtimestamp(int(stamp), datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")}
        return json.dumps(row) + "\n"
    return fill(size, line)


def sensors(seed, size=32 * K, stations=6, step=60, columns=None, states=("ok", "warn", "cal", "err"), iso=False, separator=","):
    """样例里每列都是整数步长均匀分布在 [-R, R] 的随机游走。columns 是 (列名, 小数位, 起点范围, R)。"""
    rng = random.Random(seed)
    columns = columns or (("temp", 2, (-600, 1600), 12), ("hum", 1, (250, 850), 6), ("press", 1, (9950, 10250), 3), ("wind", 1, (0, 150), 8))
    names = [w.upper() + str(rng.randint(0, 9)) for w in make_words(rng, stations, (1, 2))]
    values = [[rng.randint(*c[2]) for c in columns] for _ in names]
    clock = rng.randrange(1774000000, 1776000000) // step * step
    out = [separator.join(["ts", "station", *(c[0] for c in columns), "status"]) + "\n"]
    total = len(out[0])
    while total < size:
        for who, row in zip(names, values):
            cells = []
            for i, (_, digits, low_high, reach) in enumerate(columns):
                row[i] += rng.randint(-reach, reach)
                if low_high[0] >= 0:
                    row[i] = max(0, row[i])
                cells.append(f"{row[i] / 10 ** digits:.{digits}f}")
            stamp = datetime.datetime.fromtimestamp(clock, datetime.timezone.utc).strftime("%Y-%m-%d %H:%M:%S") if iso else str(clock)
            out.append(separator.join([stamp, who, *cells, states[0] if rng.random() < 0.81 else rng.choice(states[1:])]) + "\n")
            total += len(out[-1])
        clock += step
    return "".join(out)


def code(seed, size=32 * K, pool=117, local=5, style=0):
    """带模板的 Python 风格代码。每个函数只用少数几个局部名字，这是样例里标识符重复的主要来源。"""
    rng = random.Random(seed)
    words = make_words(rng, pool, (1, 2, 3))
    word = zipf(rng, words, 0.35)
    errors = ("ValueError", "KeyError", "OSError", "TypeError") if style else ("ValueError",)

    def statement(names, pad, depth=0):
        def v():
            return rng.choice(names)
        kind = rng.choices(range(9 if style == 0 else 13), [10, 5, 3, 3, 2.5, 2, 2.5, 2, 1.5, 2, 2, 2, 2][:9 if style == 0 else 13])[0]
        a, b, c = v(), v(), v()
        if kind == 0:
            return [f"{pad}if {a} is None:", f"{pad}    return {v() if rng.random() < 0.25 else a}"]
        if kind == 1:
            return [f"{pad}for {a} in range(len({b})):", f"{pad}    {c}[{a}] = {b}[{a}] * {rng.randint(0, 99)} + {v()}"]
        if kind == 2:
            return [f"{pad}{a} = [{b} for {b} in {c} if {b} > {rng.randint(0, 99)}]"]
        if kind == 3:
            return [f"{pad}{a} = self.{word()}({b}, {c})"]
        if kind == 4:
            f = word()
            return [f"{pad}try:", f"{pad}    {a} = {f}({b})", f"{pad}except {rng.choice(errors)} as error:", f'{pad}    raise RuntimeError("{f} failed") from error']
        if kind == 5:
            n = rng.randint(0, 99)
            return [f"{pad}if {a} > {n} and {b} != {c}:", f"{pad}    {b} += {a}", f"{pad}else:", f"{pad}    {b} -= {n}"]
        if kind == 6:
            return [f'{pad}{a}["{word()}"] = {b}.get("{word()}", {rng.randint(0, 30)})']
        if kind == 7:
            return [f"{pad}while {a} < len({b}):", f"{pad}    {a} += {rng.randint(1, 99)}"]
        if kind == 8:
            return [f"{pad}# " + " ".join(word() for _ in range(4))]
        if kind == 9:
            return [f'{pad}logger.info("%s: %d", {a}, len({b}))']
        if kind == 10 and depth < 2:
            return [f"{pad}with self.{word()} as {a}:"] + statement(names, pad + "    ", depth + 1) + statement(names, pad + "    ", depth + 1)
        if kind == 11:
            return [f"{pad}assert isinstance({a}, ({rng.choice(('int', 'str', 'dict', 'list'))}, {rng.choice(('float', 'bytes', 'tuple', 'set'))}))"]
        return [f"{pad}{a} = dict({b}={c}, {word()}={rng.randint(0, 9)})"]

    def function(pad, method):
        names = [word() for _ in range(local)]
        args = f"self, {names[0]}, {names[1]}" if method else f"{names[0]}, {names[1]}={rng.randint(0, 9)}"
        out = [f"{pad}def {word()}_{word()}({args}):", f'{pad}    """' + " ".join(word() for _ in range(rng.randint(3, 8))) + '."""']
        for _ in range(rng.randint(1, 6)):
            out += statement(names, pad + "    ")
        tail = rng.choice(names)
        return out + [f"{pad}    return {tail}" + (f" + {rng.choice(names)}" if rng.random() < 0.25 else "")]

    def block():
        if rng.random() < 0.35:
            out = ["", "", f"class {cap(word())}{cap(word())}:"]
            for _ in range(rng.randint(3, 5)):
                out += function("    ", True) + [""]
            return "\n".join(out) + "\n"
        return "\n".join(function("", False)) + "\n\n"
    return "import math\nimport sys\n\n" + ("import logging\n\nlogger = logging.getLogger(__name__)\n\n" if style else "\n") + fill(size, block)


# ---------------------------------------------------------------- text：样例里没有的文本

def html_page(seed, size):
    rng = random.Random(seed)
    words = make_words(rng, 300)
    chain, css = Chain(rng, words), rng.sample(words, 12)

    def text(a, b):
        return cap(" ".join(chain.walk(rng.randint(a, b))))

    def part():
        kind = rng.randrange(5)
        if kind == 0:
            rows = "".join(f'      <li class="{css[0]}-item"><a href="/{rng.choice(words)}/{rng.randint(1, 9999)}">{text(1, 4)}</a></li>\n' for _ in range(rng.randint(3, 8)))
            return f'    <ul class="{css[0]}">\n{rows}    </ul>\n'
        if kind == 1:
            rows = "".join("        <tr>" + "".join(f"<td>{rng.choice((text(1, 2), str(rng.randint(1, 5000))))}</td>" for _ in range(4)) + "</tr>\n" for _ in range(rng.randint(3, 7)))
            return f'    <table class="{css[1]} {css[2]}">\n      <tbody>\n{rows}      </tbody>\n    </table>\n'
        if kind == 2:
            return f'    <div class="{rng.choice(css)}" id="{rng.choice(words)}-{rng.randint(1, 99)}">\n      <h{rng.randint(2, 4)}>{text(2, 6)}</h2>\n      <p>{text(12, 40)}.</p>\n    </div>\n'
        if kind == 3:
            return f'    <img src="/static/img/{rng.choice(words)}.png" alt="{text(1, 3)}" width="{rng.choice((120, 240, 480))}" height="{rng.choice((90, 180, 360))}">\n'
        return f'    <p>{text(8, 25)} <strong>{text(1, 2)}</strong>, {text(5, 20)} &amp; <a href="https://www.{rng.choice(words)}.com/">{text(1, 3)}</a>.</p>\n'
    head = f'<!DOCTYPE html>\n<html lang="en">\n<head>\n  <meta charset="utf-8">\n  <title>{text(2, 5)}</title>\n  <link rel="stylesheet" href="/static/css/main.css">\n</head>\n<body>\n  <div id="content">\n'
    return head + fill(size - 400, part) + "  </div>\n</body>\n</html>\n"


def xml_feed(seed, size):
    rng = random.Random(seed)
    words = make_words(rng, 200)
    chain, kind = Chain(rng, words), zipf(rng, rng.sample(words, 9))
    ident = rng.randrange(1000, 9000)

    def part():
        nonlocal ident
        ident += rng.randint(1, 4)
        props = "".join(f'      <property name="{k}" value="{rng.randint(0, 999)}"/>\n' for k in rng.sample(words[:8], rng.randint(1, 4)))
        return f'  <item id="{ident}" type="{kind()}" active="{rng.choice(("true", "false"))}">\n    <title>{cap(" ".join(chain.walk(rng.randint(2, 6))))}</title>\n    <price currency="{rng.choice(("USD", "EUR", "CNY"))}">{rng.randint(1, 900)}.{rng.randint(0, 99):02d}</price>\n    <updated>2026-{rng.randint(1, 12):02d}-{rng.randint(1, 28):02d}</updated>\n    <properties>\n{props}    </properties>\n  </item>\n'
    return '<?xml version="1.0" encoding="UTF-8"?>\n<catalog xmlns="http://www.example.org/schema/catalog">\n' + fill(size, part) + "</catalog>\n"


def sql_dump(seed, size):
    rng = random.Random(seed)
    words = make_words(rng, 150)
    name, status = zipf(rng, [cap(w) for w in words[:80]], 0.7), zipf(rng, ("active", "pending", "closed", "refunded"))
    ident, clock = rng.randrange(1000, 90000), datetime.datetime(2025, 3, 1)
    table = rng.choice(words)

    def part():
        nonlocal ident, clock
        rows = []
        for _ in range(rng.randint(8, 20)):
            ident += 1
            clock += datetime.timedelta(seconds=int(rng.random() ** 2 * 5000))
            mail = "NULL" if rng.random() < 0.2 else f"'{name().lower()}{rng.randint(1, 99)}@{rng.choice(words[:6])}.com'"
            rows.append(f"({ident},'{name()} {name()}',{mail},{rng.randint(1, 90000) / 100:.2f},'{status()}','{clock}',{rng.randint(0, 1)})")
        return f"INSERT INTO `{table}` (`id`, `name`, `email`, `amount`, `status`, `created_at`, `flag`) VALUES\n" + ",\n".join(rows) + ";\n"
    return f"DROP TABLE IF EXISTS `{table}`;\nCREATE TABLE `{table}` (\n  `id` int NOT NULL AUTO_INCREMENT,\n  `name` varchar(255) DEFAULT NULL,\n  `email` varchar(255) DEFAULT NULL,\n  `amount` decimal(10,2) NOT NULL,\n  `status` varchar(16) NOT NULL,\n  `created_at` datetime NOT NULL,\n  `flag` tinyint(1) NOT NULL,\n  PRIMARY KEY (`id`)\n);\n" + fill(size - 400, part)


def markdown(seed, size):
    rng = random.Random(seed)
    chain = Chain(rng, make_words(rng, 400))

    def text(a, b):
        return cap(" ".join(chain.walk(rng.randint(a, b))))

    def part():
        kind = rng.randrange(6)
        if kind == 0:
            return "#" * rng.randint(2, 4) + f" {text(2, 5)}\n\n"
        if kind == 1:
            return "".join(f"- **{text(1, 2)}**: {text(4, 12)}\n" for _ in range(rng.randint(3, 6))) + "\n"
        if kind == 2:
            return f"```python\nfrom {chain.walk(1)[0]} import {chain.walk(1)[0]}\n\n{chain.walk(1)[0]} = {chain.walk(1)[0]}({rng.randint(1, 99)})\nprint({chain.walk(1)[0]})\n```\n\n"
        if kind == 3:
            return "| Name | Value | Note |\n| --- | ---: | --- |\n" + "".join(f"| `{chain.walk(1)[0]}` | {rng.randint(1, 9999)} | {text(2, 5)} |\n" for _ in range(rng.randint(3, 6))) + "\n"
        return ". ".join(text(6, 18) for _ in range(rng.randint(2, 5))) + f". See [{text(1, 3)}](https://example.com/{chain.walk(1)[0]}#{chain.walk(1)[0]}).\n\n"
    return f"# {text(2, 4)}\n\n" + fill(size, part)


def config(seed, size, style):
    rng = random.Random(seed)
    words = make_words(rng, 120)
    word = zipf(rng, words, 0.5)

    def value():
        kind = rng.randrange(6)
        return (str(rng.randint(0, 65535)), rng.choice(("true", "false")), f"{rng.random() * 10:.2f}", f"/var/lib/{word()}/{word()}", f"{word()}.{word()}.local", f"{rng.randint(1, 60)}s")[kind], kind

    def part():
        if style == "ini":
            return f"[{word()}]\n" + "".join(f"{word()}_{word()} = {value()[0]}\n" for _ in range(rng.randint(3, 8))) + (f"; {word()} {word()} {word()}\n" if rng.random() < 0.3 else "") + "\n"
        if style == "toml":
            rows = []
            for _ in range(rng.randint(3, 8)):
                v, kind = value()
                rows.append(f"{word()}_{word()} = " + (v if kind < 3 else f'"{v}"') + "\n")
            return f"[{word()}.{word()}]\n" + "".join(rows) + f'{word()} = ["{word()}", "{word()}"]\n\n'
        return f"  - name: {word()}-{word()}\n    image: registry.example.com/{word()}/{word()}:{rng.randint(1, 9)}.{rng.randint(0, 20)}\n    replicas: {rng.randint(1, 5)}\n    env:\n" + "".join(f"      - name: {word().upper()}_{word().upper()}\n        value: \"{value()[0]}\"\n" for _ in range(rng.randint(1, 5))) + f"    resources:\n      limits:\n        cpu: {rng.choice(('100m', '250m', '500m'))}\n        memory: {rng.choice(('128Mi', '256Mi', '512Mi'))}\n"
    return ("version: \"3\"\nservices:\n" if style == "yaml" else "") + fill(size, part)


def curly(seed, size, language):
    """C、JavaScript 或 CSS 风格的合成源码。"""
    rng = random.Random(seed)
    words = make_words(rng, 130)
    word = zipf(rng, words, 0.5)

    def css():
        return f".{word()}-{word()}{rng.choice((':hover', '', '', ' > li', ' .' + word()))} {{\n" + "".join("  " + rng.choice((f"color: #{rng.getrandbits(24):06x};", f"margin: {rng.randint(0, 40)}px {rng.randint(0, 40)}px;", f"padding: {rng.randint(0, 24)}px;", "display: flex;", f"font-size: {rng.randint(10, 32)}px;", f"border: 1px solid #{rng.getrandbits(12):03x};", f"width: {rng.randint(1, 100)}%;", "position: relative;", f"background-color: rgba({rng.randint(0, 255)}, {rng.randint(0, 255)}, {rng.randint(0, 255)}, 0.{rng.randint(1, 9)});")) + "\n" for _ in range(rng.randint(2, 6))) + "}\n\n"

    def c():
        names = [word() for _ in range(4)]
        v = lambda: rng.choice(names)
        body = []
        for _ in range(rng.randint(3, 9)):
            a, b, n = v(), v(), rng.randint(0, 255)
            body += rng.choice(([f"\tif ({a} == NULL)", "\t\treturn -EINVAL;"], [f"\tfor (int i = 0; i < {a}->len; i++) {{", f"\t\t{b}->data[i] ^= 0x{n:02x};", "\t}"], [f"\t{a} = {word()}_{word()}({b}, {n});"], [f"\tif ({a} < 0) {{", f'\t\tfprintf(stderr, "{word()}: %d\\n", {a});', "\t\tgoto out;", "\t}"], [f"\tmemcpy({a}, {b}, sizeof(*{a}));"], [f"\t/* {word()} {word()} {word()} */"]))
        return f"static int {word()}_{word()}(struct {word()} *{names[0]}, size_t {names[1]})\n{{\n\tint {names[2]} = 0;\n\n" + "\n".join(body) + f"\n\treturn {names[2]};\n}}\n\n"

    def js():
        names = [word() for _ in range(4)]
        v = lambda: rng.choice(names)
        body = []
        for _ in range(rng.randint(2, 7)):
            a, b = v(), v()
            body += rng.choice(([f"  if (!{a}) {{", "    return null;", "  }"], [f"  const {a} = await fetch(`/api/{word()}/${{{b}}}`);"], [f"  {a}.forEach(({b}) => {{", f"    {v()}.push({b}.{word()});", "  });"], [f"  console.log('{word()}', {a});"], [f"  let {a} = {b}.{word()} || {rng.randint(0, 99)};"], [f"  document.querySelector('.{word()}').addEventListener('click', {a});"]))
        return f"export async function {word()}{cap(word())}({names[0]}, {names[1]}) {{\n" + "\n".join(body) + f"\n  return {v()};\n}}\n\n"
    return ("#include <errno.h>\n#include <stdio.h>\n#include <string.h>\n\n" if language == "c" else "") + fill(size, {"c": c, "js": js, "css": css}[language])


def tsv(seed, size):
    rng = random.Random(seed)
    names = make_words(rng, 40)
    out = ["gene\tchr\tstart\tend\tscore\tpvalue\tfold\n"]
    start, chromosome, total = 10000, 1, 0
    while total < size:
        start += rng.randint(100, 9000)
        if rng.random() < 0.01:
            start, chromosome = rng.randint(1000, 20000), chromosome + 1
        out.append(f"{rng.choice(names).upper()}{rng.randint(1, 30)}\tchr{chromosome}\t{start}\t{start + rng.randint(50, 3000)}\t{rng.gauss(50, 12):.3f}\t{10 ** -rng.uniform(0, 12):.2e}\t{rng.gauss(0, 2):.4f}\n")
        total += len(out[-1])
    return "".join(out)


def business_csv(seed, size):
    rng = random.Random(seed)
    words = make_words(rng, 120)
    customer, product = zipf(rng, [f"{cap(a)} {cap(b)} {rng.choice(('Ltd', 'Inc', 'GmbH'))}" for a, b in zip(words[:40], words[40:80])], 0.8), [(cap(w), rng.randint(199, 99900)) for w in words[80:]]
    region, rep = zipf(rng, ("North", "South", "East", "West", "Central")), zipf(rng, [cap(w) for w in words[:9]])
    day, order, out, total = datetime.date(2025, 1, 2), rng.randrange(100000, 200000), ["order_id,date,customer,region,rep,product,unit_price,quantity,discount,total,paid\n"], 0
    while total < size:
        order += rng.randint(1, 5)
        day += datetime.timedelta(days=rng.random() < 0.35)
        item, cents = rng.choice(product)
        quantity, discount = rng.choice((1, 1, 1, 2, 3, 5, 10, 20)), rng.choice((0, 0, 0, 5, 10, 15))
        out.append(f'{order},{day},"{customer()}",{region()},{rep()},{item},{cents / 100:.2f},{quantity},{discount}%,{cents * quantity * (100 - discount) / 10000:.2f},{rng.choice(("yes", "yes", "yes", "no"))}\n')
        total += len(out[-1])
    return "".join(out)


def hexdump(data, width=16):
    return "".join(f"{i:08x}: " + " ".join(data[i + j:i + j + 2].hex() for j in range(0, width, 2)).ljust(width // 2 * 5) + " " + "".join(chr(b) if 32 <= b < 127 else "." for b in data[i:i + width]) + "\n" for i in range(0, len(data), width))


def fasta(seed, size):
    rng = random.Random(seed)
    genome = "".join(rng.choices("ACGT", (30, 20, 20, 30), k=6000))
    out, total, index = [], 0, 0
    while total < size:
        index += 1
        at, length = rng.randrange(len(genome) - 1500), rng.randint(300, 1500)
        gene = "".join(rng.choice("ACGT") if rng.random() < 0.05 else b for b in genome[at:at + length]) if rng.random() < 0.5 else "".join(rng.choices("ACGT", (30, 20, 20, 30), k=length))
        out.append(f">seq{index:04d} len={length} organism={rng.choice(('E.coli', 'S.cerevisiae'))}\n" + "".join(gene[i:i + 60] + "\n" for i in range(0, length, 60)))
        total += len(out[-1])
    return "".join(out)


def mailbox(seed, size):
    rng = random.Random(seed)
    words = make_words(rng, 350)
    chain, people = Chain(rng, words), [f"{cap(a)} {cap(b)} <{a}.{b}@example.com>" for a, b in zip(words[:12], words[12:24])]
    clock = datetime.datetime(2026, 2, 3, 8, 0)

    def part():
        nonlocal clock
        clock += datetime.timedelta(minutes=rng.randint(3, 600))
        subject, body = " ".join(chain.walk(rng.randint(2, 6))), []
        for _ in range(rng.randint(1, 4)):
            body.append(cap(" ".join(chain.walk(rng.randint(10, 40)))) + ".")
        quote = "".join("> " + line + "\n" for line in body[:1]) if rng.random() < 0.4 else ""
        return f"From: {rng.choice(people)}\nTo: {rng.choice(people)}\nDate: {clock:%a, %d %b %Y %H:%M:%S} +0000\nSubject: {rng.choice(('Re: ', '', 'Fwd: '))}{cap(subject)}\nMessage-ID: <{rng.getrandbits(48):012x}@mail.example.com>\nContent-Type: text/plain; charset=utf-8\n\n" + "\n\n".join(body) + "\n\n" + quote + f"--\n{cap(rng.choice(words))}\n\n"
    return fill(size, part)


def chat(seed, size):
    rng = random.Random(seed)
    chain = Chain(rng, make_words(rng, 250))
    nick = zipf(rng, make_words(rng, 9))
    clock = datetime.datetime(2026, 5, 6, 9, 0)

    def part():
        nonlocal clock
        clock += datetime.timedelta(seconds=int(rng.random() ** 3 * 400))
        return f"[{clock:%H:%M:%S}] <{nick()}> {' '.join(chain.walk(rng.randint(1, 14)))}{rng.choice(('', '', '?', '!', ' :)', '...'))}\n"
    return fill(size, part)


def diff(seed, size):
    rng = random.Random(seed)
    before = code(seed, size * 3, style=1).splitlines(True)
    after = []
    for line in before:
        r = rng.random()
        if r < 0.03:
            continue
        after.append(line.replace("self", "this") if r < 0.08 else line)
        if r > 0.97:
            after.append(line.replace("return", "yield"))
    return "".join(difflib.unified_diff(before, after, "a/src/module.py", "b/src/module.py"))[:size]


def syslog(seed, size):
    rng = random.Random(seed)
    words = make_words(rng, 60)
    host, user, clock = rng.choice(words), zipf(rng, words[:15]), datetime.datetime(2026, 7, 3, 4, 5, 6)

    def part():
        nonlocal clock
        clock += datetime.timedelta(seconds=int(rng.random() ** 2 * 90))
        ip, port = f"192.168.{rng.randint(0, 3)}.{rng.randint(1, 254)}", rng.randint(1024, 65535)
        message = rng.choice((f"sshd[{rng.randint(900, 32000)}]: Failed password for invalid user {user()} from {ip} port {port} ssh2", f"sshd[{rng.randint(900, 32000)}]: Accepted publickey for {user()} from {ip} port {port} ssh2: RSA SHA256:{base64.b64encode(rng.randbytes(18)).decode()}", f"systemd[1]: Started Session {rng.randint(1, 9999)} of user {user()}.", f"kernel: [{rng.randint(1000, 999999)}.{rng.randint(0, 999999):06d}] {rng.choice(('eth0', 'eth1'))}: link up, 1000Mbps, full-duplex", f"CRON[{rng.randint(900, 32000)}]: (root) CMD (/usr/lib/{rng.choice(words[:5])}/run --quiet)"))
        return f"{clock:%b} {clock.day:2d} {clock:%H:%M:%S} {host} {message}\n"
    return fill(size, part)


def logfmt(seed, size):
    rng = random.Random(seed)
    words = make_words(rng, 60)
    service, message, clock = zipf(rng, words[:8]), zipf(rng, [" ".join(rng.choice(words) for _ in range(rng.randint(2, 5))) for _ in range(25)]), 1.77e9

    def part():
        nonlocal clock
        clock += rng.random() * 3
        return f'time={clock:.3f} level={rng.choices(("info", "warn", "error", "debug"), (7, 1, 1, 3))[0]} svc={service()} msg="{message()}" dur={rng.expovariate(0.05):.2f}ms span={rng.getrandbits(64):016x} retries={rng.choice((0, 0, 0, 1, 2))}\n'
    return fill(size, part)


def latex(seed, size):
    rng = random.Random(seed)
    chain = Chain(rng, make_words(rng, 350))

    def part():
        kind = rng.randrange(5)
        a, b, n = rng.choice("xyzuvw"), rng.choice("ijkmn"), rng.randint(1, 9)
        if kind == 0:
            return f"\\section{{{cap(' '.join(chain.walk(rng.randint(1, 4))))}}}\n\\label{{sec:{chain.walk(1)[0]}}}\n\n"
        if kind == 1:
            return f"\\begin{{equation}}\n  \\sum_{{{b}=1}}^{{N}} {a}_{{{b}}}^{{{n}}} = \\frac{{\\partial {a}}}{{\\partial t}} + \\alpha_{{{n}}}\n\\end{{equation}}\n\n"
        if kind == 2:
            return "\\begin{itemize}\n" + "".join(f"  \\item {cap(' '.join(chain.walk(rng.randint(4, 12))))}.\n" for _ in range(rng.randint(2, 5))) + "\\end{itemize}\n\n"
        return " ".join(cap(" ".join(chain.walk(rng.randint(6, 16)))) + f" ${a}_{{{b}}}$ \\cite{{{chain.walk(1)[0]}{rng.randint(1990, 2025)}}}." for _ in range(rng.randint(2, 4))) + "\n\n"
    return "\\documentclass[11pt]{article}\n\\usepackage{amsmath}\n\\begin{document}\n\n" + fill(size, part) + "\\end{document}\n"


CYRILLIC = str.maketrans({"a": "а", "b": "б", "c": "ц", "d": "д", "e": "е", "f": "ф", "g": "г", "h": "х", "i": "и", "j": "ж", "k": "к", "l": "л", "m": "м", "n": "н", "o": "о", "p": "п", "r": "р", "s": "с", "t": "т", "u": "у", "v": "в", "w": "ш", "z": "з"})


def gettext(seed, size):
    rng = random.Random(seed)
    chain = Chain(rng, make_words(rng, 250))
    line = rng.randint(10, 60)

    def part():
        nonlocal line
        line += rng.randint(1, 60)
        text = cap(" ".join(chain.walk(rng.randint(1, 9))))
        return f'#: src/{chain.walk(1)[0]}.c:{line}\nmsgid "{text}"\nmsgstr "{text.lower().translate(CYRILLIC)}"\n\n'
    return 'msgid ""\nmsgstr ""\n"Content-Type: text/plain; charset=UTF-8\\n"\n"Language: ru\\n"\n\n' + fill(size, part)


def properties(seed, size):
    rng = random.Random(seed)
    chain, groups = Chain(rng, make_words(rng, 200)), make_words(rng, 12)
    return fill(size, lambda: f"{rng.choice(groups)}.{chain.walk(1)[0]}.{chain.walk(1)[0]}={cap(' '.join(chain.walk(rng.randint(1, 7))))}\n")


def japanese(seed, size):
    rng = random.Random(seed)
    kana = "あいうえおかきくけこさしすせそたちつてとなにぬねのはひふへほまみむめもやゆよらりるれろわをん"
    vocabulary = ["".join(rng.choice(HANZI[:200]) for _ in range(rng.randint(1, 2))) + "".join(rng.choice(kana) for _ in range(rng.randint(0, 3))) for _ in range(350)]
    vocabulary += ["".join(rng.choice(kana) for _ in range(rng.randint(2, 4))) for _ in range(120)]
    chain, particle = Chain(rng, sorted(set(vocabulary))), zipf(rng, "はがをにでともの")
    return fill(size, lambda: "".join(w + particle() for w in chain.walk(rng.randint(3, 9))) + rng.choice(("です。", "ました。", "ます。", "、", "か？")) + ("\n" if rng.random() < 0.15 else ""))


def mixed_zh_en(seed, size):
    rng = random.Random(seed)
    chars = sorted(set(HANZI[:300]))
    chinese = Chain(rng, sorted({"".join(rng.choice(chars) for _ in range(rng.choice((1, 2, 2, 2, 3, 4)))) for _ in range(400)}))
    english = zipf(rng, [cap(w) for w in make_words(rng, 60)], 0.7)

    def part():
        bits = []
        for _ in range(rng.randint(2, 6)):
            bits.append("".join(chinese.walk(rng.randint(2, 6))))
            if rng.random() < 0.6:
                bits.append(f" {english()} " if rng.random() < 0.8 else f" {rng.randint(1, 2000)} ")
        return "".join(bits).strip() + rng.choice(("。", "。", "，", "；", "！")) + ("\n\n" if rng.random() < 0.2 else "")
    return fill(size, part)


def pretty_json(seed, size):
    rng = random.Random(seed)
    words = make_words(rng, 90)
    keys, value = words[:14], zipf(rng, words, 0.6)

    def node(depth):
        out = {}
        for key in rng.sample(keys, rng.randint(2, 6)):
            r = rng.random()
            out[key] = node(depth + 1) if r < 0.25 and depth < 3 else [rng.randint(0, 999) for _ in range(rng.randint(1, 5))] if r < 0.35 else value() if r < 0.65 else rng.randint(0, 99999) if r < 0.8 else rng.random() < 0.5 if r < 0.9 else round(rng.random() * 100, 2)
        return out
    rows = []
    while len(json.dumps(rows, indent=2)) < size:
        rows += [node(0) for _ in range(5)]
    return json.dumps(rows, indent=2)


def urls(seed, size):
    rng = random.Random(seed)
    words = make_words(rng, 150)
    word, host = zipf(rng, words, 0.5), zipf(rng, words[:12])
    return fill(size, lambda: f"https://{rng.choice(('www', 'cdn', 'api'))}.{host()}.{rng.choice(('com', 'org', 'net'))}/{word()}/{word()}-{rng.randint(1, 99999)}" + (f"?{word()}={rng.randint(1, 500)}&ref={word()}" if rng.random() < 0.4 else "") + "\n")


# ---------------------------------------------------------------- bin：二进制

def struct_records(seed, count):
    rng = random.Random(seed)
    clock, level, out = 1.77e9, 20.0, []
    for i in range(count):
        clock += rng.randint(1, 30)
        level += rng.gauss(0, 0.3)
        out.append(struct.pack("<IIffhBBI", 1000 + i, int(clock), level, rng.gauss(100, 15), rng.randint(-300, 300), rng.choice((0, 0, 0, 1, 4)), rng.randrange(8), rng.choice((0, 0, 0, rng.getrandbits(16)))))
    return b"".join(out)


def walk_f64(seed, count):
    rng = random.Random(seed)
    x, out = 100.0, []
    for _ in range(count):
        x += rng.gauss(0, 0.5)
        out.append(x)
    return struct.pack(f"<{count}d", *out)


def pcm(seed, frames, channels, header=False):
    rng = random.Random(seed)
    tones = [(rng.uniform(80, 900), rng.uniform(1500, 6000), rng.uniform(0, 6)) for _ in range(5)]
    out = []
    for i in range(frames):
        t = i / 22050
        envelope = 0.4 + 0.6 * abs(math.sin(t * 3))
        base = sum(a * math.sin(2 * math.pi * f * t + p) for f, a, p in tones) * envelope
        for c in range(channels):
            out.append(max(-32768, min(32767, int(base * (1 - 0.25 * c) + rng.gauss(0, 60)))))
    body = struct.pack(f"<{len(out)}h", *out)
    if not header:
        return body
    return b"RIFF" + struct.pack("<I", 36 + len(body)) + b"WAVEfmt " + struct.pack("<IHHIIHH", 16, 1, channels, 22050, 22050 * 2 * channels, 2 * channels, 16) + b"data" + struct.pack("<I", len(body)) + body


def bmp(width, height, bits, rows, palette=b""):
    offset = 54 + len(palette)
    return b"BM" + struct.pack("<IHHIIiiHHIIiiII", offset + sum(map(len, rows)), 0, 0, offset, 40, width, height, 1, bits, 0, 0, 2835, 2835, len(palette) // 4, 0) + palette + b"".join(rows)


def picture(seed, width, height, channels, noise):
    rng = random.Random(seed)
    blobs = [(rng.uniform(0, width), rng.uniform(0, height), rng.uniform(8, width / 3), [rng.uniform(-90, 90) for _ in range(channels)]) for _ in range(14)]
    boxes = [(rng.randrange(width), rng.randrange(height), rng.randrange(8, width // 2), rng.randrange(8, height // 2), [rng.randrange(256) for _ in range(channels)]) for _ in range(5)]
    rows = []
    for y in range(height):
        row = bytearray()
        for x in range(width):
            box = next((b for b in boxes if b[0] <= x < b[0] + b[2] and b[1] <= y < b[1] + b[3]), None)
            for c in range(channels):
                v = box[4][c] if box else 110 + x * 0.3 + y * 0.2 + sum(b[3][c] * math.exp(-((x - b[0]) ** 2 + (y - b[1]) ** 2) / (2 * b[2] ** 2)) for b in blobs)
                row.append(max(0, min(255, int(v + rng.gauss(0, noise)))))
        row += bytes(-len(row) % 4)
        rows.append(bytes(row))
    return rows


def gray_bmp(seed, side):
    return bmp(side, side, 8, picture(seed, side, side, 1, 2.0), b"".join(bytes((i, i, i, 0)) for i in range(256)))


def bilevel(seed, width, height):
    rng = random.Random(seed)
    glyphs = [[rng.getrandbits(8) & rng.getrandbits(8) | 0x18 for _ in range(10)] for _ in range(40)]
    pick, rows = zipf(rng, glyphs, 0.8), []
    for _ in range(height // 14):
        line = [pick() if rng.random() < 0.85 else [0] * 10 for _ in range(width // 8 - 8)]
        rows += [bytes(4) + bytes(g[y] for g in line) + bytes(4) for y in range(10)] + [bytes(width // 8)] * 4
    return bmp(width, len(rows), 1, rows, b"\xff\xff\xff\0\0\0\0\0")


def palette_image(seed, width, height):
    rng = random.Random(seed)
    canvas = [bytearray([rng.randrange(3)] * width) for _ in range(height)]
    for _ in range(60):
        x, y, w, h, color = rng.randrange(width), rng.randrange(height), rng.randrange(4, 60), rng.randrange(4, 40), rng.randrange(16)
        for row in canvas[y:y + h]:
            row[x:x + w] = bytes([color]) * len(row[x:x + w])
    for _ in range(width * height // 60):
        canvas[rng.randrange(height)][rng.randrange(width)] = rng.randrange(16)
    return b"".join(map(bytes, canvas))


def varint(n):
    out = bytearray()
    while n > 127:
        out.append(n & 127 | 128)
        n >>= 7
    out.append(n)
    return bytes(out)


def protobuf(seed, size):
    rng = random.Random(seed)
    words = make_words(rng, 80)
    word, ident, out, total = zipf(rng, words, 0.7), 5000, [], 0
    while total < size:
        ident += rng.randint(1, 9)
        name, tag = word().encode(), word().encode()
        body = b"\x08" + varint(ident) + b"\x12" + varint(len(name)) + name + b"\x18" + varint(rng.randint(0, 100000)) + (b"\x20\x01" if rng.random() < 0.3 else b"") + b"\x2d" + struct.pack("<f", rng.uniform(0, 100)) + b"\x32" + varint(len(tag)) + tag
        out.append(b"\x0a" + varint(len(body)) + body)
        total += len(out[-1])
    return b"".join(out)


def framed_log(seed, size):
    rng = random.Random(seed)
    chain, sequence, clock, out, total = Chain(rng, make_words(rng, 120)), 0, 1770000000000, [], 0
    while total < size:
        sequence += 1
        clock += rng.randint(1, 4000)
        text = " ".join(chain.walk(rng.randint(2, 9))).encode()
        out.append(struct.pack(">HBBQI", len(text) + 14, rng.choice((1, 1, 2, 3)), 0, clock, sequence) + text)
        total += len(out[-1])
    return b"".join(out)


def sparse(seed, size):
    rng = random.Random(seed)
    data = bytearray(size)
    for _ in range(size // 90):
        at = rng.randrange(size - 8)
        data[at:at + rng.choice((1, 2, 4))] = rng.randbytes(rng.choice((1, 2, 4)))
    return bytes(data[:size])


def rising_u32(seed, count):
    rng = random.Random(seed)
    x, out = 1000, []
    for _ in range(count):
        x += rng.randint(1, 200)
        out.append(x)
    return struct.pack(f"<{count}I", *out)


def points(seed, count):
    rng = random.Random(seed)
    out = []
    for i in range(count):
        a, b = i * 0.05, i * 0.0013
        out += [math.cos(a) * math.sin(b) * 10 + rng.gauss(0, 0.01), math.sin(a) * math.sin(b) * 10 + rng.gauss(0, 0.01), math.cos(b) * 10]
    return struct.pack(f"<{len(out)}f", *out)


def database(seed, rows):
    rng = random.Random(seed)
    words = make_words(rng, 120)
    word, base = zipf(rng, words, 0.6), sqlite3.connect(":memory:")
    base.execute("PRAGMA page_size=4096")
    base.execute("CREATE TABLE person(id INTEGER PRIMARY KEY, name TEXT, city TEXT, score REAL, born INTEGER)")
    base.execute("CREATE INDEX by_name ON person(name)")
    base.executemany("INSERT INTO person VALUES(?,?,?,?,?)", [(i, f"{cap(word())} {cap(word())}", cap(word()), round(rng.uniform(0, 100), 2), rng.randint(1950, 2010)) for i in range(1, rows)])
    base.commit()
    data = base.serialize()
    base.close()
    return data


def small_tar(seed):
    rng = random.Random(seed)
    box = io.BytesIO()
    with tarfile.open(fileobj=box, mode="w", format=tarfile.USTAR_FORMAT) as archive:
        for i, name in enumerate(make_words(rng, 14)):
            data = rng.choice((lambda: config(seed + i, 900, "ini"), lambda: prose_en(seed + i, 1500), lambda: code(seed + i, 2000), lambda: config(seed + i, 1200, "yaml")))().encode()
            info = tarfile.TarInfo(f"project/{name}.txt")
            info.size, info.mtime, info.mode = len(data), 1770000000 + i * 77, 0o644
            archive.addfile(info, io.BytesIO(data))
    return box.getvalue()


# ---------------------------------------------------------------- 真实文件

def real(paths, start=0, size=32 * K):
    """取第一个存在的文件的一段。文件不够长就用整个文件，都不存在就返回 None。"""
    for pattern in paths:
        root, name = Path("/"), pattern.lstrip("/")
        for path in sorted(root.glob(name)) if "*" in name else [root / name]:
            if path.is_file():
                data = path.read_bytes()
                return data[start:start + size] if len(data) > start + size // 2 else data[:size]
    return None


def bytecode(name, size):
    import importlib.util
    source = Path(importlib.util.find_spec(name).origin)
    return (b"\xf3\x0d\x0d\x0a" + bytes(4) + b"\0\0\0\0\0\0\0\0" + marshal.dumps(compile(source.read_text(encoding="utf8"), name + ".py", "exec")))[:size]


def stdlib(name):
    import importlib.util
    return [importlib.util.find_spec(name).origin]


# ---------------------------------------------------------------- 清单

def build():
    s, t, b, x = "same", "text", "bin", "extreme"
    n = random.Random(99)
    files = {
        (s, "prose_en-1.txt"): prose_en(101),
        (s, "prose_en-2.txt"): prose_en(102, vocabulary=380, successors=8, words=(4, 13)),
        (s, "prose_en-3.txt"): prose_en(103, vocabulary=640, successors=7, jump=0.08, sentences=(2, 9)),
        (s, "prose_zh-1.txt"): prose_zh(111),
        (s, "prose_zh-2.txt"): prose_zh(112, pool=(40, 330), vocabulary=420, words=(2, 6)),
        (s, "prose_zh-3.txt"): prose_zh(113, pool=(0, 200), vocabulary=560, successors=7, jump=0.08),
        (s, "log-1.txt"): access_log(121),
        (s, "log-2.txt"): access_log(122, ips=60, paths=45, agents=6, style=2),
        (s, "log-3.txt"): access_log(123, ips=30, paths=70, agents=10, methods=("GET", "POST", "PATCH"), style=1),
        (s, "records-1.jsonl"): records(131),
        (s, "records-2.jsonl"): records(132, names=45, cities=12, style=1),
        (s, "records-3.jsonl"): records(133, names=70, cities=25, tags=16, style=2),
        (s, "sensors-1.csv"): sensors(141),
        (s, "sensors-2.csv"): sensors(142, stations=4, step=30, columns=(("volt", 3, (3100, 3400), 9), ("amp", 2, (100, 900), 7), ("rpm", 0, (1200, 2800), 15)), states=("ok", "low", "high")),
        (s, "sensors-3.csv"): sensors(143, stations=9, step=300, iso=True, columns=(("t_in", 1, (180, 260), 3), ("t_out", 1, (-50, 220), 5), ("co2", 0, (400, 1200), 12), ("lux", 0, (0, 900), 25), ("bat", 2, (300, 420), 1))),
        (s, "code-1.txt"): code(151),
        (s, "code-2.txt"): code(152, pool=90, local=4),
        (s, "code-3.txt"): code(153, pool=150, local=6, style=1),

        (t, "html-1.html"): html_page(201, 32 * K),
        (t, "html-2.html"): real(["/usr/lib/libreoffice/LICENSE.html", "/opt/cu-desktop/lib/notices.html"], 20000, 64 * K),
        (t, "xml-1.xml"): xml_feed(202, 32 * K),
        (t, "xml-2.xml"): real(["/etc/ImageMagick-6/mime.xml", "/usr/share/mime/packages/*.xml"], 0, 32 * K),
        (t, "sql-1.sql"): sql_dump(203, 32 * K),
        (t, "sql-2.sql"): real(["/usr/share/postgresql/*/information_schema.sql"], 4000, 32 * K),
        (t, "markdown-1.md"): markdown(204, 32 * K),
        (t, "markdown-2.md"): real(["/opt/nvm/README.md", "/opt/node22/README.md"], 0, 32 * K),
        (t, "config-1.ini"): config(205, 8 * K, "ini"),
        (t, "config-2.yaml"): config(206, 32 * K, "yaml"),
        (t, "config-3.toml"): config(207, 10 * K, "toml"),
        (t, "c-1.c"): curly(208, 32 * K, "c"),
        (t, "c-2.h"): real(["/usr/include/curses.h"], 6000, 32 * K),
        (t, "c-3.h"): real(["/usr/include/sqlite3.h", "/usr/include/elf.h"], 100000, 128 * K),
        (t, "js-1.js"): curly(209, 32 * K, "js"),
        (t, "js-2.js"): real(["/usr/libexec/valgrind/dh_view.js", "/opt/node-tools/node_modules/acorn-jsx/index.js"], 9000, 32 * K),
        (t, "css-1.css"): curly(210, 10 * K, "css"),
        (t, "css-2.css"): real(["/opt/node-tools/node_modules/pdfjs-dist/web/pdf_viewer.css", "/usr/share/gitweb/static/gitweb.css"], 0, 32 * K),
        (t, "go-1.go"): real(["/usr/local/go*/src/net/http/server.go", "/usr/local/go*/test/escape2.go"], 20000, 32 * K),
        (t, "tsv-1.tsv"): tsv(211, 32 * K),
        (t, "business-1.csv"): business_csv(212, 32 * K),
        (t, "business-2.csv"): business_csv(213, 64 * K),
        (t, "base64-1.txt"): base64.encodebytes(random.Random(214).randbytes(24 * K)),
        (t, "base64-2.txt"): base64.encodebytes(prose_en(215, 24 * K).encode()),
        (t, "hexdump-1.txt"): hexdump(struct_records(216, 330)),
        (t, "fasta-1.fa"): fasta(217, 32 * K),
        (t, "mail-1.txt"): mailbox(218, 32 * K),
        (t, "chat-1.txt"): chat(219, 32 * K),
        (t, "diff-1.diff"): diff(220, 32 * K),
        (t, "syslog-1.log"): syslog(221, 32 * K),
        (t, "logfmt-1.log"): logfmt(222, 32 * K),
        (t, "latex-1.tex"): latex(223, 32 * K),
        (t, "gettext-1.po"): gettext(224, 32 * K),
        (t, "gettext-2.po"): real(["/usr/lib/libreoffice/share/basic/ScriptForge/po/pt.po"], 3000, 32 * K),
        (t, "properties-1.properties"): properties(225, 8 * K),
        (t, "russian-1.txt"): prose_en(226, 17 * K).lower().translate(CYRILLIC),
        (t, "japanese-1.txt"): japanese(227, 32 * K),
        (t, "mixed_zh_en-1.txt"): mixed_zh_en(228, 32 * K),
        (t, "gbk-1.txt"): prose_zh(229, 32 * K).encode("gbk"),
        (t, "english_real-1.txt"): real(["/usr/share/common-licenses/GPL-3"], 0, 32 * K),
        (t, "english_real-2.txt"): real(["/usr/share/common-licenses/GFDL-1.3"], 1000, 9 * K),
        (t, "english_real-3.rst"): real(["/usr/lib/python3*/email/architecture.rst"], 0, 10 * K),
        (t, "python_real-1.py"): real(stdlib("typing"), 30000, 32 * K),
        (t, "python_real-2.py"): real(stdlib("turtle"), 0, 128 * K),
        (t, "python_real-3.py"): real(stdlib("bisect"), 0, 8 * K),
        (t, "pretty_json-1.json"): pretty_json(230, 32 * K),
        (t, "pretty_json-2.json"): pretty_json(231, 120 * K),
        (t, "urls-1.txt"): urls(232, 32 * K),
        (t, "log_big-1.txt"): access_log(233, 126 * K),

        (b, "struct-1.bin"): struct_records(301, 1360),
        (b, "struct-2.bin"): struct_records(302, 5400),
        (b, "float64-1.bin"): walk_f64(303, 4 * K),
        (b, "pcm_mono-1.wav"): pcm(304, 16 * K, 1, True),
        (b, "pcm_stereo-1.pcm"): pcm(305, 16 * K, 2),
        (b, "pcm_real-1.wav"): real(["/usr/lib/libreoffice/share/gallery/sounds/space2.wav"], 0, 64 * K),
        (b, "gray-1.bmp"): gray_bmp(306, 176),
        (b, "rgb-1.bmp"): bmp(128, 96, 24, picture(307, 128, 96, 3, 1.5)),
        (b, "rgb-2.bmp"): bmp(200, 200, 24, picture(308, 200, 200, 3, 0.0)),
        (b, "bilevel-1.bmp"): bilevel(309, 512, 500),
        (b, "palette-1.raw"): palette_image(310, 200, 164),
        (b, "elf-1.bin"): real(["/usr/bin/git", "/usr/bin/bash"], 300000, 32 * K),
        (b, "elf-2.bin"): real(["/usr/lib/x86_64-linux-gnu/libc.so.6"], 200000, 128 * K),
        (b, "elf-3.bin"): real(["/usr/bin/true", "/bin/true"], 0, 32 * K),
        (b, "pyc-1.pyc"): bytecode("argparse", 32 * K),
        (b, "pyc-2.pyc"): bytecode("bisect", 8 * K),
        (b, "sqlite-1.db"): database(311, 520),
        (b, "protobuf-1.pb"): protobuf(312, 32 * K),
        (b, "utf16-1.txt"): prose_en(313, 16 * K).encode("utf-16-le"),
        (b, "sparse-1.bin"): sparse(314, 32 * K),
        (b, "rising-1.bin"): rising_u32(315, 8 * K),
        (b, "points-1.bin"): points(316, 2700),
        (b, "tar-1.tar"): small_tar(317),
        (b, "deflated-1.zz"): zlib.compress(prose_en(318, 100 * K).encode(), 9)[:32 * K],
        (b, "framed-1.bin"): framed_log(319, 32 * K),
        (b, "framed-2.bin"): framed_log(320, 7 * K),
        (b, "font-1.ttf"): real(["/opt/node-tools/node_modules/pdfjs-dist/standard_fonts/LiberationSans-Bold.ttf"], 0, 64 * K),

        (x, "empty-1.bin"): b"",
        (x, "one-1.bin"): b"A",
        (x, "one-2.bin"): b"\0",
        (x, "one-3.bin"): b"\xff",
        (x, "two-1.bin"): b"ok",
        (x, "three-1.bin"): b"\x00\x01\x02",
        (x, "four-1.bin"): n.randbytes(4),
        (x, "five-1.bin"): b"hello",
        (x, "short-1.txt"): "The quick brown fox jumps over the lazy dog.\n",
        (x, "short-2.txt"): "你好，世界。\n",
        (x, "random-1.bin"): n.randbytes(K),
        (x, "random-2.bin"): n.randbytes(32 * K),
        (x, "random-3.bin"): n.randbytes(128 * K),
        (x, "zeros-1.bin"): bytes(128 * K),
        (x, "period-1.bin"): (b"abc" * 43691)[:128 * K],
        (x, "period-2.bin"): (prose_en(401, 3000).encode()[:3001] * 50)[:128 * K],
        (x, "period-3.bin"): (n.randbytes(4099) * 40)[:128 * K],
        (x, "binary01-1.bin"): bytes(n.choices(b"01", k=32 * K)),
        (x, "runs-1.bin"): b"".join(bytes([n.randrange(256)]) * n.randint(200, 4000) for _ in range(80))[:128 * K],
        (x, "allbytes-1.bin"): bytes(range(256)) * 16,
    }
    return {key: (value.encode("utf8") if isinstance(value, str) else value) for key, value in files.items() if value is not None}


def packed(data):
    return len(zlib.compress(data, 9)), len(bz2.compress(data, 9)), len(lzma.compress(data, preset=9 | lzma.PRESET_EXTREME))


def compare():
    """把 same/ 与 samples/ 在三种对照压缩器下的压缩率并排打印。"""
    print(f"{'文件':<24}{'字节':>8}{'zlib':>9}{'bz2':>8}{'lzma':>8}")
    for sample in sorted(SAMPLES.iterdir()):
        for path in [sample] + sorted((OUT / "same").glob(sample.stem + "-*")):
            data = path.read_bytes()
            print(f"{('样例 ' if path == sample else '  ') + path.name:<24}{len(data):>8}" + "".join(f"{c / len(data):>8.1%}" for c in packed(data)))


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--compare", action="store_true", help="只打印 same/ 与 samples/ 的对照")
    if not parser.parse_args().compare:
        rows = []
        for (folder, name), data in build().items():
            if len(data) > MAX:
                raise SystemExit(f"{folder}/{name} 有 {len(data)} 字节，超过上限")
            path = OUT / folder / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
            rows.append((f"{folder}/{name}", name.split("-")[0], len(data), *packed(data)))
        (OUT / "MANIFEST.tsv").write_text("path\tkind\tbytes\tzlib\tbz2\tlzma\n" + "".join("\t".join(map(str, r)) + "\n" for r in rows), encoding="utf8")
        print(f"写了 {len(rows)} 个文件，合计 {sum(r[2] for r in rows)} 字节")
    compare()


if __name__ == "__main__":
    main()
