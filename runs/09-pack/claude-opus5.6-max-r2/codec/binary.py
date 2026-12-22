"""二进制数据：周期检测、上下文键，以及以“参照字节 + 差值直方图”为核心的专家。

定长记录、数组、采样波形、未压缩图像的共同点是：固定距离之前的字节是好参照，两者之差集中在 0 附近。
"""
from operator import mul

from features import CLASS, KIND, LOWER, MASK, PRIME
from tables import SQ

SIGNED = list(range(128)) + list(range(-128, 0))


# 差值的粗分类：0 为相等，1-3 为正（由小到大），4-6 为负
SHAPE = [0] + [1] * 3 + [2] * 28 + [3] * 96 + [6] * 97 + [5] * 28 + [4] * 3
# 上一字节的粗分类 0-15
GROUP = [0 if c == 0 else 1 if c < 32 else 2 + (c >> 5) if c < 128 else 15 if c == 255 else 6 + (c - 128 >> 4)
         for c in range(256)]
# 差值大小的代价：约为 log2(1 + |d|)
COST = [(1 + d).bit_length() - 2 + (1 + d) / (1 << (1 + d).bit_length() - 1) for d in range(129)]
COST += COST[127:0:-1]
# 局部起伏的对数分级 0-7
ROUGH = [min(7, (1 + a).bit_length() - 1) for a in range(1024)]
# 差值直方图的初值：越接近 0 越大，总和为 3
START = [1.0]
for _ in range(128):
    START.append(START[-1] * 0.92)
START = [0.02 + v for v in START + START[127:0:-1]]
START = [v * 3.0 / sum(START) for v in START] * 2


def find_lags(data):
    """返回 (短周期, 长周期, 显著程度)：记录长度、像素或采样宽度，以及行距（没有则为 0）。

    把每个字节与 r 字节之前相比，按差值大小打分；抽样用连续窗口，避免步长与周期重合。
    """
    size = len(data)
    if size < 64:
        return 1, 0, 9.0
    most = min(size // 3, 2048)
    count, span = 12, 160
    if size - most <= count * span:
        spots = range(most, size)
    else:
        spots = [s for w in range(count) for s in range(most + (size - most - span) * w // (count - 1),
                                                        most + (size - most - span) * w // (count - 1) + span)]
    now = [data[s] for s in spots]
    score = [1e9]
    for lag in range(1, most + 1):
        score.append(sum([COST[a - data[s - lag]] for a, s in zip(now, spots)]) / len(now))
    middle = sorted(score[1:])[most // 2]
    reach = max(0.02, middle - min(score))
    short = 1
    for lag in range(2, min(most, 64) + 1):
        if score[lag] < score[short] - 0.06 * reach - 0.005:
            short = lag
    long, best = 0, middle - 0.12 * reach - 0.02
    for lag in range(16, most + 1):
        if lag <= 64 and lag % short or lag <= 4 * short and short >= 4 or lag <= short:
            continue
        if score[lag] < best - 0.04 * reach:
            long, best = lag, score[lag]
    if reach < 1.2:  # 各种周期都差不多，说明没有固定周期
        return 1, 0, reach
    return short, long, reach


def prefers_line(data, short, long):
    """沿时间方向线性外推是否明显好于图像式的梯度预测（采样波形通常如此）。"""
    line = slope = 0.0
    for at in range(max(2 * short, long + short), len(data), max(1, len(data) // 3000) | 1):
        c, west, north, corner = data[at], data[at - short], data[at - long], data[at - long - short]
        line += COST[(c - 2 * west + data[at - 2 * short]) & 255]
        low, high = min(west, north), max(west, north)
        slope += COST[(c - (low if corner >= high else high if corner <= low else west + north - corner)) & 255]
    return line < slope * 0.97


FLAT = [1.0] * 512


class Delta:
    """一个专家：按情境（列号、前一字节差值的形状等）分别学习“当前字节 - 参照字节”的分布。

    直方图存两遍首尾相接，这样对任意参照字节都能用一段连续切片求和。新样本的权重逐渐增大，等价于旧样本衰减。
    """
    __slots__ = ("tables", "table", "shift")

    def __init__(self):
        self.tables = {}

    def row(self, key, ref):
        """返回 (直方图, 起点, 总和 + 2 * 下限, 下限)：字节 v 的权重是 直方图[起点 + v]。

        区间总和靠相减得到，舍入误差可能大过剩余权重；加上下限才能保证概率严格在 0 和 1 之间。
        """
        table = self.tables.get(key)
        if table is None:
            table = self.tables[key] = [START[:], 1.0, 3.0]
        self.table = table
        self.shift = shift = -ref & 255
        floor = table[2] * 1e-5
        return table[0], shift, table[2] + 2.0 * floor, floor

    def learn(self, symbol):
        """记下实际的差值并返回它（0-255，按模 256 理解）。"""
        diff = (symbol + self.shift) & 255
        table = self.table
        hist, gain, total = table
        hist[diff] += gain
        hist[diff + 256] += gain
        near = gain * 0.15
        for at in ((diff + 1) & 255, (diff - 1) & 255):
            hist[at] += near
            hist[at + 256] += near
        near = gain * 0.05
        for at in ((diff + 2) & 255, (diff - 2) & 255):
            hist[at] += near
            hist[at + 256] += near
        total += gain * 1.4
        if total > 200.0 * gain:
            gain *= 1.005
            if gain > 1e100:
                hist[:] = [v / gain for v in hist]
                total /= gain
                gain = 1.0
        table[1] = gain
        table[2] = total
        return diff


class Wave:
    """16 位小端整数的专家：每个声道用自适应线性预测，误差按 logistic 分布折算成高低字节的概率。"""
    ORDER = 16

    def __init__(self, stride):
        self.taps = [[2.0, -1.0] + [0.0] * (self.ORDER - 2) for _ in range(stride // 2)]
        self.past = [[0.0] * self.ORDER for _ in range(stride // 2)]
        self.size = [200.0] * (stride // 2)  # 误差绝对值的滑动平均
        self.folded = {}
        self.guess = 0.0

    def _fold(self, size):
        """误差平均大小为 size 时，误差按 256 折叠后的分布（首尾相接存两遍）。"""
        level = 0
        while size > 0.45:  # 尺度按 1.19 倍一档量化，每档的表只算一次
            size *= 0.84
            level += 1
        table = self.folded.get(level)
        if table is None:
            scale = 566.7 * 0.84 ** level
            table = [0.0] * 256
            for at in range(-1536, 1536):
                x, y = (at - 0.5) * scale, (at + 0.5) * scale
                if y > -2040.0 and x < 2040.0:
                    table[at & 255] += ((SQ[int(y + 2048.0)] if y < 2040.0 else 1.0)
                                        - (SQ[int(x + 2048.0)] if x > -2040.0 else 0.0))
            table = self.folded[level] = [v + 1e-6 for v in table] * 2
        return table

    def low(self, part):
        """低字节的分布。误差很大时低字节接近均匀。"""
        self.guess = guess = min(33000.0, max(-33000.0, sum(map(mul, self.taps[part], self.past[part]))))
        size = self.size[part]
        if size > 140.0:
            return FLAT, 0, 258.0, 1.0
        return self._fold(size), -int(guess + 65536.5) & 255, 1.0008, 0.0002

    def high(self, part, low):
        """已知低字节后，高字节的分布。"""
        size, middle = self.size[part], self.guess - low
        if size > 700.0:  # 误差远大于 256：换成以 256 为单位，查同样的表
            if size > 20000.0:
                return FLAT, 0, 258.0, 1.0
            return self._fold(size / 256.0), -int(middle / 256.0 + 1024.5) & 255, 1.0008, 0.0002
        scale = 235.6 / max(0.42, size)
        table, total, reach = [0.0] * 256, 1e-9, 4.0 / scale
        for at in range(max(-128, int(middle / 256.0 - reach - 1.0)), min(127, int(middle / 256.0 + reach + 1.0)) + 1):
            x = (at * 256.0 - middle - 0.5) * scale
            if -2040.0 < x < 2040.0 - scale:
                table[at & 255] = weight = SQ[int(x + scale + 2048.0)] - SQ[int(x + 2048.0)] + 1e-7
                total += weight
        return table, 0, total * 1.0004, total * 0.0002

    def learn(self, part, value):
        value = float(value - 65536 if value > 32767 else value)
        error = value - self.guess
        size, past = self.size[part], self.past[part]
        self.size[part] = size + (min(abs(error), 8.0 * size + 50.0) - size) * 0.03
        gain = 0.16 * error / (1.0 + sum(map(mul, past, past)))
        self.taps[part] = [a + gain * b for a, b in zip(self.taps[part], past)]
        past.insert(0, value)
        past.pop()


def binary_features(buf, short, long, light):
    """生成器：send(字节) 之后得到 (上下文键, 专家的直方图切片, 状态映射分表号, 三组权重的选择器)。light 表示小核心。"""
    record = long if 0 < long <= 256 else short
    last8 = i = word = kinds = 0
    after1 = [0] * 256  # 每个字节之后最近出现过的 3 个字节
    e0, e2, e4, e5, e6 = [Delta() for _ in range(5)]
    carry0 = carry2 = 0  # 多字节整数的进位：-1、0、1
    shape0 = shape2 = 0
    off = (FLAT, 0, 258.0, 1.0)
    # 小核心只有两个专家的位置：单声道波形由线性预测领头，其他由同列差值领头
    lead = light and short == 2
    wave = Wave(short) if short & 1 == 0 and (not light or lead or short < 9 and not long) else None
    spare = not light or lead or not wave
    slope, line = spare and long, spare and not (light and long)
    pad = bytes(max(3 * short, long + short, 2 * record, record + 1, 8) + 1)
    view = bytearray(pad)  # 前面补零，省去越界判断
    base = len(pad)
    while True:
        c1 = last8 & 255
        c2 = last8 >> 8 & 255
        at = base + i
        # 每个位置的类型（历史或计数）见 dev/gen_core.py
        up = at - record
        keys = (c1, last8 & 0xffffff, c2) if light else (
            c1, c2, last8 >> 16 & 0xffff, kinds, view[up] << 8 | view[up - record], word, last8 & 0xffffff, after1[c1])
        column = i % short
        west, west2, west3 = view[at - short], view[at - 2 * short], view[at - 3 * short]
        ref0 = west + carry0  # 上一条记录的同一列
        rows = () if lead else (e0.row(column << 3 | shape0, ref0),)
        if slope:
            north, corner = view[at - long], view[at - long - short]
            low, high = (west, north) if west < north else (north, west)
            band = (column if column < 3 else 3) << 3  # 图像：与 JPEG-LS 相同的梯度预测
            rough = abs(west - corner) + abs(north - corner)
            rows += e4.row(band | ROUGH[rough],
                           low if corner >= high else high if corner <= low else west + north - corner),
        if line:
            ref2 = 2 * west - west2 + carry2  # 按前两条记录线性外推
            rows += e2.row(column << 3 | shape2, ref2),
        if not light:
            if long:
                east = view[at - long + short]
                rows += e5.row(band | ROUGH[rough + abs(north - east)], (2 * west + north + east + 2) >> 2),
            else:
                rows += off, off
        if wave:
            rows += wave.high(column >> 1, c1) if column & 1 else wave.low(column >> 1),
        elif not light:  # 前两条记录的平均
            rows += e6.row(column << 3 | ROUGH[abs(west - west2) + abs(west2 - west3)], (west + west2 + 1) >> 1),
        kind = CLASS[c1] if i else 0
        group = (i % record) << 4 | GROUP[c1] if record < 4 else i % record & 127
        c = yield keys, rows, 2 if kind == 1 else 3 if 2 <= kind <= 3 else 0, group << 3, c2, 0

        inside = column != short - 1  # 进位只在同一条记录内传递
        if not lead:
            diff = e0.learn(c)
            shape0 = SHAPE[diff]
            carry0 = ((ref0 & 255) + SIGNED[diff] >> 8) if inside else 0
        if slope:
            e4.learn(c)
        if line:
            diff = e2.learn(c)
            shape2 = SHAPE[diff]
            carry2 = ((ref2 & 255) + SIGNED[diff] >> 8) if inside else 0
        if wave:
            if column & 1:
                wave.learn(column >> 1, c << 8 | c1)
        elif not light:
            e6.learn(c)
        if not light:
            if long:
                e5.learn(c)
            after1[c1] = (after1[c1] << 8 | c) & 0xffffff
        last8 = (last8 << 8 | c) & 0xffffffffffffffff
        kinds = (kinds << 4 | KIND[c]) & 0xffffff
        if 2 <= CLASS[c] <= 4:
            word = (word + LOWER[c] + 1) * PRIME & MASK
        else:
            word = 0
        view.append(c)
        i += 1
