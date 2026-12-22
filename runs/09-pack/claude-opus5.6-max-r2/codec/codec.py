"""无损压缩：上下文混合（context mixing）加区间编码。入口是 compress 和 decompress。

压缩串的格式：
    空串                  原文为空
    恰好 1 个字节          原文就是这个字节
    其他                  第 1 字节 = 方法 + 8 * 档位，其后随方法不同：
        STORED            原文
        TEXT / WIDE / MIXED / FLAT  变长整数 原文长度，区间编码的比特流
        BINARY            变长整数 原文长度、短周期、长周期，区间编码的比特流
        REPEAT            变长整数 指令串长度，指令的压缩串，剩余字节的压缩串（两者都是完整的压缩串）

按“总判决次数”选档：短输入用大模型，长输入用小模型，使用时有上界。
"""
from math import log2

import core
from binary import binary_features, find_lags, prefers_line
from features import text_features
from tables import tree

STORED, TEXT, WIDE, BINARY, REPEAT, MIXED, FLAT = range(7)
TREES = {TEXT: 0, WIDE: 1, BINARY: 2, MIXED: 2}

# 每档：(判决次数上限, 核心, 权重组数, 学习率下限)。上限按用时确定，见 REPORT.md
TEXT_TIERS = ((240_000, core.text16, 5, 0.02), (290_000, core.text16, 2, 0.007), (1 << 62, core.text7, 2, 0.005))
WIDE_TIERS = ((240_000, core.text16, 5, 0.012), *TEXT_TIERS[1:])
BINARY_TIERS = ((240_000, core.binary8, 3, 0.014), (310_000, core.binary8, 2, 0.014), (1 << 62, core.binary3, 2, 0.014))
TIERS = {TEXT: TEXT_TIERS, WIDE: WIDE_TIERS, BINARY: BINARY_TIERS, MIXED: TEXT_TIERS}

CONTROL = bytes(c for c in range(256) if c >= 32 and c != 127 or c in (9, 10, 13))   # 文本里正常出现的字节
SHORTEST = 48                   # 长重复预处理的最短匹配


def _number(value):
    out = bytearray()
    while value > 127:
        out.append(value & 127 | 128)
        value >>= 7
    out.append(value)
    return bytes(out)


def _take(blob, at):
    value = shift = 0
    while True:
        byte = blob[at]
        at += 1
        value |= (byte & 127) << shift
        shift += 7
        if byte < 128:
            return value, at


def _hopeless(data):
    """像随机数据那样压不动：字节分布均匀，且看不出周期。"""
    size = len(data)
    if size < 2048:
        return False
    even = size / 256.0
    spread = sum((data.count(c) - even) ** 2 for c in range(256)) / even
    if spread > 400.0:                              # 均匀随机时期望 255，标准差约 23
        return False
    same = sum(map(data.count, set(data[i:i + 4] for i in range(0, 1024, 4)))) - 256
    return same < 8 and find_lags(data)[2] < 0.12


def _classify(data):
    """按字节构成判断用哪一套模型。"""
    size = len(data)
    strange, zeros = len(data.translate(None, CONTROL)), data.count(0)
    high = size - len(data.translate(None, bytes(range(128, 256))))
    if strange * 200 > size:
        # 控制字符几乎只有零、又不占多数：文本加填充（如 tar），用文本特征配二进制代码树
        return MIXED if (strange - zeros) * 200 <= size and zeros * 2 < size and high * 10 < size else BINARY
    if high * 10 < size:
        return TEXT
    if len(data.decode("utf8", "ignore").encode()) * 20 > size * 19:
        return WIDE
    # 可能是其他编码的文字，也可能是恰好避开控制字符的图像或波形：截一段两种都试
    part = data[size // 2:size // 2 + 1200]
    return min((WIDE, BINARY), key=lambda method: len(_pack(part, method)))


def _features(method, tier, lags, shape):
    if method == BINARY:
        return lambda buf: binary_features(buf, *lags, tier > 1)
    return lambda buf: text_features(buf, method == WIDE, shape.path, tier > 1)


def _pack(data, method):
    if method == FLAT:
        return bytes([FLAT]) + _number(len(data)) + core.flat(data, len(data), False)
    lags = find_lags(data)[:2] if method == BINARY else (0, 0)
    shape = tree(TREES[method])
    work = sum(data.count(c) * len(shape.code[c]) for c in range(256))
    tier = next(i for i, step in enumerate(TIERS[method]) if work <= step[0])
    _, run, sets, slow = TIERS[method][tier]
    head = bytes([method + 8 * tier]) + _number(len(data))
    if method == BINARY:
        if tier > 1 and lags[1] and prefers_line(data, *lags):
            lags = lags[0], 0           # 小核心只有一个方向专家的位置，让给线性外推
        head += _number(lags[0]) + _number(lags[1])
    features = _features(method, tier, lags, shape)
    return head + run(data, len(data), False, features, shape, sets, slow)


def _unpack(blob):
    method, tier = blob[0] & 7, blob[0] >> 3
    size, at = _take(blob, 1)
    if method == FLAT:
        return core.flat(blob[at:], size, True)
    lags = (0, 0)
    if method == BINARY:
        short, at = _take(blob, at)
        long, at = _take(blob, at)
        lags = short, long
    shape = tree(TREES[method])
    features = _features(method, tier, lags, shape)
    _, run, sets, slow = TIERS[method][tier]
    return run(blob[at:], size, True, features, shape, sets, slow)


def _find_repeats(data):
    """找出长重复，返回 [(原样字节数, 匹配长度, 距离)]，末尾一组匹配长度可为 0。"""
    size, step = len(data), SHORTEST // 2
    seen, steps, at, start = {}, [], 0, 0
    while at + step <= size:
        key = data[at:at + step]
        spot = seen.get(key)
        if spot is None:
            if at % step == 0:
                seen[key] = at
            at += 1
            continue
        low, high = at, at + step
        gap = at - spot
        while low > start and low > gap and data[low - 1] == data[low - 1 - gap]:
            low -= 1
        jump = 4096
        while jump:                                 # 倍增比较，避免逐字节走完很长的重复
            if high + jump <= size and data[high:high + jump] == data[high - gap:high - gap + jump]:
                high += jump
            else:
                jump >>= 1
        if high - low >= SHORTEST:
            steps.append((low - start, high - low, gap))
            for spot in range((at + step) // step * step, high - step, step):
                seen.setdefault(data[spot:spot + step], spot)
            at = start = high
        else:
            at += 1
    steps.append((size - start, 0, 0))
    return steps


def compress(data: bytes) -> bytes:
    data = bytes(data)
    size = len(data)
    if size < 2:
        return data
    best = bytes([STORED]) + data
    if size < 4:
        return best
    steps = _find_repeats(data)
    kept = sum(step[0] for step in steps)
    if len(steps) > 1 and (kept * 2 < size) and (size - kept) > 400 * (len(steps) - 1):
        # 大半内容是很长的重复：先去掉重复，剩下的部分就能用更大的模型
        script, rest, at = bytearray(), bytearray(), 0
        for plain, length, gap in steps:
            rest += data[at:at + plain]
            at += plain + length
            script += _number(plain)
            if length:
                script += _number(length - SHORTEST) + _number(gap)
        script, rest = compress(bytes(script)), compress(bytes(rest))
        blob = bytes([REPEAT]) + _number(len(script)) + script + rest
    elif len(steps) == 1 and _hopeless(data):
        return best
    else:
        method = _classify(data)
        part = data[size // 2:size // 2 + 2000]
        if len({part[i:i + 4] for i in range(len(part))}) * 10 > len(part) * 9:
            # 几乎没有重复的 4 字节片段：模型在样本上还不如全文的 0 阶熵，就改用 0 阶编码
            entropy = -sum(n / size * log2(n / size) for n in map(data.count, range(256)) if n)
            if len(_pack(part, method)) * 8 > entropy * len(part):
                method = FLAT
        blob = _pack(data, method)
    return blob if len(blob) < len(best) else best


def decompress(blob: bytes) -> bytes:
    blob = bytes(blob)
    if len(blob) < 2:
        return blob
    method = blob[0] & 7
    if method == STORED:
        return blob[1:]
    if method != REPEAT:
        return _unpack(blob)
    size, at = _take(blob, 1)
    script, rest = decompress(blob[at:at + size]), decompress(blob[at + size:])
    out, at, taken = bytearray(), 0, 0
    while at < len(script):
        plain, at = _take(script, at)
        out += rest[taken:taken + plain]
        taken += plain
        if at < len(script):
            length, at = _take(script, at)
            gap, at = _take(script, at)
            length += SHORTEST
            piece = out[-gap:][:length]             # 距离小于长度时，匹配与自身重叠
            out += (piece * (length // len(piece) + 1))[:length]
    return bytes(out)
