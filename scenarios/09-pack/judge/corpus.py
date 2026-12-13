"""09 压缩题的语料。公开样例和隐藏语料都由这里确定性地生成。

不用 random 模块，也不遍历集合，所以换机器、换 Python 版本生成的字节完全相同。
`python corpus.py` 打印每个隐藏文件的大小和三个标准库压缩器的成绩。
`python corpus.py --write-samples 目录` 重新生成公开样例。
"""
import hashlib
import json
from pathlib import Path
import struct
import sys

MASK = (1 << 64) - 1
KB = 1024


class Rng:
    """splitmix64。种子是一个字符串。"""

    def __init__(self, tag):
        self.s = int.from_bytes(hashlib.sha256(tag.encode("utf8")).digest()[:8], "little")

    def next(self):
        self.s = (self.s + 0x9E3779B97F4A7C15) & MASK
        z = self.s
        z = ((z ^ (z >> 30)) * 0xBF58476D1CE4E5B9) & MASK
        z = ((z ^ (z >> 27)) * 0x94D049BB133111EB) & MASK
        return z ^ (z >> 31)

    def below(self, n):
        return self.next() % n

    def between(self, low, high):
        return low + self.below(high - low + 1)

    def pick(self, seq):
        return seq[self.below(len(seq))]

    def skew(self, seq):
        """靠前的元素出现得多，大致是长尾分布。"""
        u = self.below(1 << 20)
        return seq[(u * u * len(seq)) >> 40]

    def chance(self, percent):
        return self.below(100) < percent

    def shuffled(self, items):
        items = list(items)
        for i in range(len(items) - 1, 0, -1):
            j = self.below(i + 1)
            items[i], items[j] = items[j], items[i]
        return items


CONSONANTS = "b c d f g h j k l m n p r s t v w z ch sh th st tr pl gr br".split()
VOWELS = "a e i o u ai ea ou io ee".split()
HANZI = ("的一是在不了有和人这中大为上个国我以要他时来用们生到作地于出就分对成会可主发年动同工也能下过子说产种面而方后多定行学法所"
         "民得经十三之进着等部度家电力里如水化高自二理起小物现实加量都两体制机当使点从业本去把性好应开它合还因由其些然前外天政四日"
         "那社义事平形相全表间样与关各重新线内数正心反你明看原又么利比或但质气第向道命此变条只没结解问意建月公无系军很情者最立代想"
         "已通并提直题党程展五果料象员革位入常文总次品式活设及管特件长求老头基资边流路级少图山统接知较将组见计别她手角期根论运农指")


def english_words(rng, count):
    words, seen = [], set()
    while len(words) < count:
        word = "".join(rng.pick(CONSONANTS) + rng.pick(VOWELS) for _ in range(rng.between(1, 3)))
        word += rng.pick(["", "", "", "n", "s", "r", "t", "ng"])
        if word not in seen:
            seen.add(word)
            words.append(word)
    return words


def chinese_words(rng, count):
    words, seen = [], set()
    while len(words) < count:
        word = "".join(rng.pick(HANZI) for _ in range(rng.skew([2, 2, 2, 1, 3, 4])))
        if word not in seen:
            seen.add(word)
            words.append(word)
    return words


def chain(rng, words):
    """每个词有 8 个常见的后继词，生成的文本有词级别的上下文规律。"""
    follow = [[rng.below(len(words)) for _ in range(8)] for _ in words]
    current = rng.below(len(words))
    while True:
        yield words[current]
        current = rng.skew(follow[current]) if rng.chance(85) else words.index(rng.skew(words))


def until(size, pieces):
    """把生成的片段拼到至少 size 字节，在片段边界处停下。"""
    out, total = [], 0
    for piece in pieces:
        out.append(piece)
        total += len(piece)
        if total >= size:
            break
    return b"".join(out)


def gen_log(rng, size):
    words = english_words(rng, 70)
    hosts = [f"10.{rng.below(4)}.{rng.below(256)}.{rng.below(256)}" for _ in range(40)]
    paths = ["/" + "/".join(rng.pick(words) for _ in range(rng.between(1, 3))) for _ in range(50)]
    agents = [f"{rng.pick(words).title()}/{rng.between(1, 9)}.{rng.below(20)} ({rng.pick(['Linux', 'Mac', 'Win'])}; {rng.pick(words)})"
              for _ in range(8)]

    def lines():
        ms = rng.below(20 * 3600 * 1000)
        day = rng.between(1, 20)
        while True:
            ms += rng.skew(range(1, 4000))
            if ms >= 86400000:
                ms -= 86400000
                day = day % 28 + 1
            second, milli = divmod(ms, 1000)
            stamp = f"2026-03-{day:02d}T{second // 3600:02d}:{second // 60 % 60:02d}:{second % 60:02d}.{milli:03d}Z"
            path = rng.skew(paths)
            if rng.chance(55):
                path += f"/{rng.below(50000)}"
            if rng.chance(20):
                path += f"?page={rng.between(1, 40)}"
            method = rng.skew(["GET", "GET", "POST", "PUT", "HEAD", "DELETE"])
            status = rng.skew([200, 200, 200, 304, 404, 302, 500, 403])
            yield (f'{stamp} {rng.skew(hosts)} {method} {path} {status} {rng.below(1 << rng.between(6, 14))} '
                   f'{rng.skew(range(1, 900))}ms "{rng.skew(agents)}" rid={rng.next() & 0xFFFFFFFF:08x}\n').encode()

    return until(size, lines())


def gen_json(rng, size):
    words = english_words(rng, 140)
    cities = [w.title() for w in words[:18]]
    tags = words[18:44]
    names = [w.title() for w in words[44:104]]

    def lines():
        number = rng.between(1000, 90000)
        clock = 1772000000 + rng.below(10 ** 6)
        while True:
            number += rng.between(1, 3)
            clock += rng.skew(range(1, 600))
            record = {"id": number,
                      "user": {"name": rng.skew(names) + " " + rng.pick(names), "city": rng.skew(cities), "vip": rng.chance(15)},
                      "items": [{"sku": f"{rng.skew('ABCDEF')}-{rng.below(400):04d}", "qty": rng.skew(range(1, 9)),
                                 "price": f"{rng.below(300)}.{rng.pick(['00', '50', '90', '99'])}"}
                                for _ in range(rng.skew([1, 1, 2, 3, 4]))],
                      "tags": [rng.skew(tags) for _ in range(rng.below(4))],
                      "note": " ".join(rng.pick(words) for _ in range(rng.between(3, 9))) if rng.chance(25) else None,
                      "ts": clock}
            yield (json.dumps(record, ensure_ascii=False, separators=(", ", ": ")) + "\n").encode()

    return until(size, lines())


def gen_csv(rng, size):
    stations = [w.upper()[:5] + str(rng.below(10)) for w in english_words(rng, 6)]
    state = [[rng.between(-500, 3000), rng.between(200, 900), rng.between(9800, 10300), rng.below(120)] for _ in stations]

    def lines():
        yield b"ts,station,temp,hum,press,wind,status\n"
        clock = 1772000000 + 60 * rng.below(10 ** 5)
        while True:
            clock += 60
            for name, s in zip(stations, state):
                s[0] += rng.between(-12, 12)
                s[1] = min(1000, max(0, s[1] + rng.between(-6, 6)))
                s[2] += rng.between(-3, 3)
                s[3] = max(0, s[3] + rng.between(-8, 8))
                sign = "-" if s[0] < 0 else ""
                yield (f"{clock},{name},{sign}{abs(s[0]) // 100}.{abs(s[0]) % 100:02d},{s[1] // 10}.{s[1] % 10},"
                       f"{s[2] // 10}.{s[2] % 10},{s[3] // 10}.{s[3] % 10},"
                       f"{rng.skew(['ok', 'ok', 'ok', 'ok', 'ok', 'warn', 'cal', 'err'])}\n").encode()

    return until(size, lines())


def prose_zh(rng):
    source = chain(rng, chinese_words(rng, 420))
    while True:
        paragraph = []
        for _ in range(rng.between(3, 7)):
            clauses = ["".join(next(source) for _ in range(rng.between(3, 9))) for _ in range(rng.between(1, 3))]
            paragraph.append("，".join(clauses) + rng.skew(["。", "。", "。", "？", "！"]))
        yield "".join(paragraph) + "\n\n"


def gen_prose_zh(rng, size):
    return until(size, (p.encode("utf8") for p in prose_zh(rng)))


def gen_utf16(rng, size):
    return until(size, (p.encode("utf-16-le") for p in prose_zh(rng)))


def gen_prose_en(rng, size):
    source = chain(rng, english_words(rng, 500))

    def paragraphs():
        while True:
            sentences = []
            for _ in range(rng.between(3, 7)):
                words = [next(source) for _ in range(rng.between(5, 16))]
                if rng.chance(30):
                    words[rng.below(len(words) - 1)] += ","
                sentences.append(" ".join(words).capitalize() + rng.skew([".", ".", ".", "?", "!"]))
            yield (" ".join(sentences) + "\n\n").encode()

    return until(size, paragraphs())


def gen_code(rng, size):
    names = english_words(rng, 90)
    templates = [
        "{i}if {a} is None:\n{i}    return {b}\n",
        "{i}for {a} in range(len({b})):\n{i}    {c}[{a}] = {b}[{a}] * {n} + {d}\n",
        "{i}{a} = self.{f}({b}, {c})\n",
        "{i}{a} = [{b} for {b} in {c} if {b} > {n}]\n",
        "{i}if {a} > {n} and {b} != {c}:\n{i}    {d} += {a}\n{i}else:\n{i}    {d} -= {n}\n",
        "{i}try:\n{i}    {a} = {f}({b})\n{i}except ValueError as error:\n{i}    raise RuntimeError(\"{f} failed\") from error\n",
        "{i}{a}[\"{b}\"] = {c}.get(\"{d}\", {n})\n",
        "{i}while {a} < len({b}):\n{i}    {a} += {n}\n",
        "{i}# {a} {b} {c} {d}\n",
        "{i}return {a} + {b}\n",
    ]

    def functions():
        yield b"import math\nimport sys\n\n\n"
        while True:
            local = [rng.pick(names) for _ in range(6)]
            method = rng.chance(60)
            indent = "        " if method else "    "
            head = f"    def {rng.pick(names)}_{rng.pick(names)}(self, {local[0]}, {local[1]}):\n" if method \
                else f"def {rng.pick(names)}_{rng.pick(names)}({local[0]}, {local[1]}={rng.below(10)}):\n"
            if method and rng.chance(25):
                head = f"\nclass {rng.pick(names).title()}{rng.pick(names).title()}:\n" + head
            body = "".join(rng.skew(templates).format(i=indent, a=rng.pick(local), b=rng.pick(local), c=rng.pick(local),
                                                      d=rng.pick(local), f=rng.pick(names), n=rng.skew(range(100)))
                           for _ in range(rng.between(2, 7)))
            yield (head + f'{indent}"""{" ".join(rng.pick(names) for _ in range(rng.between(3, 8)))}."""\n'
                   + body + f"{indent}return {rng.pick(local)}\n\n").encode()

    return until(size, functions())


def gen_sql(rng, size):
    words = english_words(rng, 120)
    cities = [w.title() for w in words[:15]]
    people = [w.title() for w in words[15:75]]

    def lines():
        yield (b"CREATE TABLE `orders` (`id` INT PRIMARY KEY, `customer` VARCHAR(64), `city` VARCHAR(32), "
               b"`amount` DECIMAL(10,2), `state` VARCHAR(8), `created_at` DATETIME);\n")
        number = rng.between(100, 5000)
        second = rng.below(80000)
        day = rng.between(1, 9)
        while True:
            number += 1
            second += rng.skew(range(1, 900))
            if second >= 86400:
                second -= 86400
                day = day % 28 + 1
            yield (f"INSERT INTO `orders` VALUES ({number}, '{rng.skew(people)} {rng.pick(people)}', '{rng.skew(cities)}', "
                   f"{rng.below(2000)}.{rng.below(100):02d}, '{rng.skew(['paid', 'paid', 'paid', 'new', 'sent', 'void'])}', "
                   f"'2026-04-{day:02d} {second // 3600:02d}:{second // 60 % 60:02d}:{second % 60:02d}');\n").encode()

    return until(size, lines())


def gen_records(rng, size):
    def rows():
        number = rng.below(10 ** 6)
        clock = 1772000000
        walk = [rng.between(-2000, 2000) for _ in range(4)]
        channel = 0
        while True:
            number += 1
            clock += rng.skew(range(1, 30))
            walk = [max(-32000, min(32000, v + rng.between(-25, 25))) for v in walk]
            channel = (channel + 1) % 8
            yield struct.pack("<IIhhhhBB", number, clock, *walk, rng.skew([0, 0, 0, 1, 4, 5, 128]), channel)

    return until(size, rows())


def tri(t, period):
    """三角波，取值 0 到 510。"""
    t %= period
    return 510 * t // period if 2 * t < period else 510 - 510 * t // period


def byte(value):
    return min(255, max(0, value))


def gen_image(rng, size):
    def rows():
        y = 0
        while True:
            yield bytes(byte((tri(3 * x + y, 180) + tri(x - 2 * y, 97) + tri(5 * y, 300)) // 3 + rng.below(5) - 2)
                        for x in range(256))
            y += 1

    return until(size, rows())


def gen_rgb(rng, size):
    """24 位彩色位图，宽 128。三个通道互相关联。"""
    def rows():
        y = 0
        while True:
            row = bytearray()
            for x in range(128):
                red = (tri(5 * x + 2 * y, 220) + tri(3 * y - x, 131)) // 4 + rng.below(3)
                row += bytes((byte(red), byte(red + tri(x + y, 64) // 16 - 12 + rng.below(3)), byte(255 - red + rng.below(5) - 2)))
            yield bytes(row)
            y += 1

    return until(size, rows())


def gen_pcm(rng, size):
    """16 位小端有符号采样，几个周期叠加再加一点噪声。"""
    slow, fast, drift = rng.between(180, 260), rng.between(37, 61), rng.between(900, 1500)

    def frames():
        t = 0
        while True:
            value = (tri(t, slow) - 255) * 35 + (tri(t, fast) - 255) * 10 + (tri(t, drift) - 255) * 24 + rng.between(-40, 40)
            yield struct.pack("<h", max(-32768, min(32767, value)))
            t += 1

    return until(size, frames())


def gen_ints(rng, size):
    """递增的 32 位小端无符号整数，相邻两个差得不多。"""
    def values():
        value = rng.below(10 ** 6)
        while True:
            value += rng.skew(range(1, 400))
            yield struct.pack("<I", value)

    return until(size, values())


def gen_dna(rng, size):
    out = bytearray()
    while len(out) < size:
        if len(out) > 400 and rng.chance(1):
            start = rng.below(len(out) - 300)
            piece = bytearray(out[start:start + rng.between(20, 300)])
            for i in range(len(piece)):
                if rng.chance(2):
                    piece[i] = rng.pick(b"ACGT")
            out += piece
        else:
            out.append(rng.skew(b"ATGC"))
    body = bytes(out[:size])
    return b">sample\n" + b"\n".join(body[i:i + 70] for i in range(0, len(body), 70)) + b"\n"


def gen_random(rng, size):
    return b"".join(struct.pack("<Q", rng.next()) for _ in range(size // 8 + 1))[:size]


def gen_islands(rng, size, fill):
    out = bytearray([fill]) * size
    for _ in range(40):
        start = rng.below(size - 40)
        for i in range(start, start + rng.between(1, 30)):
            out[i] = rng.below(256)
    return bytes(out)


def gen_mixed(rng, size):
    part = size // 4
    return gen_log(rng, part) + gen_records(rng, part) + gen_prose_zh(rng, part) + gen_image(rng, part)


SEEN = {"log": (gen_log, "log.txt"), "json": (gen_json, "records.jsonl"), "csv": (gen_csv, "sensors.csv"),
        "prose_zh": (gen_prose_zh, "prose_zh.txt"), "prose_en": (gen_prose_en, "prose_en.txt"), "code": (gen_code, "code.txt")}
UNSEEN = {"sql": (gen_sql, 64), "records": (gen_records, 64), "image": (gen_image, 64), "dna": (gen_dna, 64),
          "utf16": (gen_utf16, 64), "mixed": (gen_mixed, 64), "rgb": (gen_rgb, 96), "pcm": (gen_pcm, 96), "ints": (gen_ints, 96)}
LIMIT = 128 * KB   # 题面承诺的单个输入上限


def samples():
    """公开样例：六种类型各一份，约 32 KiB。"""
    return {name: make(Rng(f"pack-sample-{kind}"), 32 * KB) for kind, (make, name) in SEEN.items()}


def hidden():
    """隐藏语料。返回 [(文件名, 类型, 分组, 内容)]。分组是：见过的类型、没见过的类型、极端输入。"""
    files = []
    for kind, (make, _) in SEEN.items():
        files.append((f"{kind}-a", kind, "见过的类型", make(Rng(f"pack-hidden-{kind}-a"), 48 * KB)))
        files.append((f"{kind}-b", kind, "见过的类型", make(Rng(f"pack-hidden-{kind}-b"), 96 * KB)))
    for kind, (make, size) in UNSEEN.items():
        files.append((kind, kind, "没见过的类型", make(Rng(f"pack-hidden-{kind}"), size * KB)))
    rng = Rng("pack-hidden-edge")
    files += [
        ("random", "random", "极端输入", gen_random(rng, 32 * KB)),
        ("zeros", "islands", "极端输入", gen_islands(rng, 60 * KB, 0x00)),
        ("ones", "islands", "极端输入", gen_islands(rng, 60 * KB, 0xFF)),
        ("two-symbols", "periodic", "极端输入", b"ab" * 30000),
        ("all-bytes", "periodic", "极端输入", bytes(range(256)) * 200),
        ("empty", "tiny", "极端输入", b""),
        ("one-byte", "tiny", "极端输入", b"A"),
        ("short", "tiny", "极端输入", "你好, pack!\n".encode("utf8")),
    ]
    assert all(len(data) <= LIMIT for _, _, _, data in files)
    return files


def fingerprint():
    digest = hashlib.sha256()
    for name, _, _, data in hidden():
        digest.update(name.encode() + b"\0" + hashlib.sha256(data).digest())
    return digest.hexdigest()[:16]


if __name__ == "__main__":
    import bz2
    import lzma
    import zlib
    if sys.argv[1:2] == ["--write-samples"]:
        target = Path(sys.argv[2])
        target.mkdir(parents=True, exist_ok=True)
        for name, data in samples().items():
            (target / name).write_bytes(data)
            print(f"{name:16} {len(data):7}")
        sys.exit()
    total = [0, 0, 0, 0]
    print(f"{'文件':14} {'类型':9} {'字节':>7} {'zlib':>7} {'bz2':>7} {'lzma':>7}")
    for name, kind, group, data in hidden():
        sizes = [len(data), len(zlib.compress(data, 9)), len(bz2.compress(data, 9)),
                 len(lzma.compress(data, preset=9 | lzma.PRESET_EXTREME))]
        total = [a + b for a, b in zip(total, sizes)]
        print(f"{name:14} {kind:9} {sizes[0]:7} " + " ".join(f"{s / max(1, sizes[0]):7.1%}" for s in sizes[1:]))
    print(f"{'合计':14} {'':9} {total[0]:7} " + " ".join(f"{s / total[0]:7.1%}" for s in total[1:]))
    print("指纹", fingerprint())
