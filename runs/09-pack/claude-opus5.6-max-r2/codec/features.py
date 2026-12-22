"""文本类数据的特征：每读入一个字节，给出下一个字节的全部上下文键，以及数值专家的预测。

只使用已经处理过的字节，所以编码端和解码端得到的键必然一致。
"""
from bisect import bisect_left, bisect_right
from itertools import accumulate

from tables import LN

MASK = (1 << 60) - 1
PRIME = 0x2545F4914F6CDD1D
NONE = {}

# 字节类别：1 数字，2 小写，3 大写，4 非 ASCII，5 空格，6 换行，7 其他
CLASS = [4 if c >= 128 else 1 if 48 <= c < 58 else 2 if 97 <= c < 123 else 3 if 65 <= c < 91
         else 5 if c == 32 else 6 if c == 10 else 7 for c in range(256)]
KIND = [8 + (c & 7) if CLASS[c] == 7 else CLASS[c] for c in range(256)]
LOWER = [c + 32 if CLASS[c] == 3 else c for c in range(256)]
SEPARATOR = [chr(c) in ',\t |;":=/\n()[]<>&?{}\'' for c in range(256)]
STOPS = {*range(0xe38080, 0xe380c0), *range(0xefbc81, 0xefbc90), *range(0xefbc9a, 0xefbca1),
         *range(0xe28090, 0xe280a8)}  # 全角标点的 UTF-8 编码
NAMING = [c in (58, 61) for c in range(256)]  # 冒号和等号：前面是键名
POWERS = [10 ** k for k in range(20)]

# 差值直方图的分档：0 到 16 每个整数一档，之后每档宽 1.25 倍
EDGES = list(range(17))
while EDGES[-1] < 4_000_000_000:
    EDGES.append(EDGES[-1] * 5 // 4)
BINS = len(EDGES) - 1
_prior = [1.0 / (1.5 + k) if k <= 16 else 0.2 for k in range(BINS)]
_prior = _prior[:0:-1] + _prior
_scale = 2.0 / sum(_prior)
PRIOR = [0.0, 0.0] + [v * _scale for v in _prior] + [0.0, 0.0]  # 两端各多留两格，更新邻档时不用判断越界
CENTER = BINS + 1  # 差值 0 所在的下标
del _prior, _scale


class Column:
    """某一列数值相对参照值的差值分布：精确计数与平滑直方图的混合。

    混合比例用 Good-Turing 估计：只出现过一次的差值越多，越依赖平滑直方图。
    """
    __slots__ = ("keys", "hits", "cum", "total", "single", "bins", "bcum", "fresh", "smooth", "exact", "base")

    def __init__(self):
        self.keys, self.hits, self.total, self.single = [], [], 0, 0
        self.bins = PRIOR[:]
        self.fresh = False

    def add(self, delta):
        keys = self.keys
        at = bisect_left(keys, delta)
        if at < len(keys) and keys[at] == delta:
            if self.hits[at] == 1:
                self.single -= 1
            self.hits[at] += 1
        else:
            keys.insert(at, delta)
            self.hits.insert(at, 1)
            self.single += 1
        self.total += 1
        size = delta if delta >= 0 else -delta
        level = min(bisect_right(EDGES, size) - 1, BINS - 1)
        at = CENTER + level if delta >= 0 else CENTER - level
        bins = self.bins
        bins[at] += 0.6
        bins[at - 1] += 0.15
        bins[at + 1] += 0.15
        bins[at - 2] += 0.05
        bins[at + 2] += 0.05
        self.fresh = False

    def refresh(self):
        self.cum = list(accumulate(self.hits, initial=0))
        self.bcum = list(accumulate(self.bins, initial=0.0))
        blend = min(1.0, (self.single + 0.5) / (self.total + 0.5))
        self.smooth = blend / self.bcum[-1]
        self.exact = (1.0 - blend) / self.total if self.total else 0.0
        self.fresh = True

    def below(self, x):
        """差值小于 x 的概率。"""
        if x >= 1:
            if x >= EDGES[BINS]:
                part = self.bcum[-1]
            else:
                level = bisect_right(EDGES, x) - 1
                low = EDGES[level]
                part = self.bcum[CENTER + level] + self.bins[CENTER + level] * (x - low) / (EDGES[level + 1] - low)
        else:
            size = 1 - x
            if size >= EDGES[BINS]:
                part = 0.0
            else:
                level = bisect_right(EDGES, size) - 1
                low = EDGES[level]
                part = (self.bcum[CENTER - level + 1]
                        - self.bins[CENTER - level] * (size - low) / (EDGES[level + 1] - low))
        return self.exact * self.cum[bisect_left(self.keys, x)] + self.smooth * part


class Number:
    """数值专家：参照位置上是一个数时，按该列的差值分布，算出当前这个数每一位的概率。"""
    __slots__ = ("columns", "on", "value", "digits", "places", "fixed", "stop", "seen", "count", "dot", "minus",
                 "column", "path", "nodes")

    def __init__(self, path):
        self.columns, self.on, self.count, self.path = {}, False, 0, path
        # 代码树保序，每个节点覆盖一段连续的字节：[起点, 右半边起点, 终点)，换算成数字下标 0-10
        spans = {}
        for symbol in range(256):
            for node, bit in path[symbol]:
                span = spans.setdefault(node, [symbol, 256, 0])
                span[2] = symbol + 1
                if bit:
                    span[1] = min(span[1], symbol)
        clip = [min(10, max(0, x - 48)) for x in range(257)]
        self.nodes = [(node, clip[x], clip[y], clip[z]) for node, (x, y, z) in spans.items() if clip[x] < clip[z]]

    def start(self, buf, at, end, key):
        """buf[at:] 是参照处。那里不是数就保持关闭。"""
        self.on = False
        if at < 0 or at >= end:
            return
        negative = buf[at] == 45
        at += negative
        first, value, digits, places, dot = at, 0, 0, 0, False
        while at < end and digits < 16:
            c = buf[at]
            if 48 <= c < 58:
                value = value * 10 + c - 48
                digits += 1
                places += dot
            elif c == 46 and not dot and digits and at + 1 < end and 48 <= buf[at + 1] < 58:
                dot = True
            else:
                break
            at += 1
        if at >= end or not 0 < digits < 15:
            return
        self.stop = buf[at]
        self.value = -value if negative else value
        self.digits, self.places = digits, places
        self.fixed = buf[first] == 48 and digits > 1 and digits > places + 1
        self.on, self.seen, self.count, self.dot, self.minus = True, 0, 0, False, False
        self.column = self.columns.get(key)
        if self.column is None:
            self.column = self.columns[key] = Column()

    def feed(self, c):
        if 48 <= c < 58:
            self.seen = self.seen * 10 + c - 48
            self.count += 1
            if self.count > 15:
                self.on = False
        elif c == 46 and not self.dot and self.places:
            self.dot = True
        elif c == 45 and not self.count and not self.minus:
            self.minus = True
        else:
            if self.count and (self.dot or not self.places):
                self.column.add((-self.seen if self.minus else self.seen) - self.value)
            self.on = False

    def predict(self):
        """返回 {内部节点: ln(P(1)/P(0))}，只含可能的下一个字符会经过的节点。"""
        column = self.column
        if not column.fresh:
            column.refresh()
        below, value, seen, count = column.below, self.value, self.seen, self.count
        places, dot, minus = self.places, self.dot, self.minus
        digits, others, total = None, {}, 0.0
        if not count and not minus and not self.fixed:
            weight = below(-value)
            if weight > 1e-7:
                others[45] = total = weight
        for size in range(max(1, places + 1, self.digits - 1), self.digits + 2):
            if count > size or self.fixed and size != self.digits:
                continue
            unit = POWERS[size - count]
            low = seen * unit
            if minus:
                start = below(1 - low - value)
                whole = start - below(1 - low - unit - value)
            else:
                start = below(low - value)
                whole = below(low + unit - value) - start
            if whole <= 1e-7:
                continue
            if places and not dot and count == size - places:
                others[46] = others.get(46, 0.0) + whole
            elif count == size:
                if not dot and places:
                    continue
                others[self.stop] = others.get(self.stop, 0.0) + whole
            else:
                # 前缀后接 0-9 各对应一段相邻的取值区间，累积概率相减就是各数字的概率
                unit //= 10
                if minus:
                    line = [start - below(1 - low - unit * k - value) for k in range(1, 10)]
                else:
                    line = [below(low + unit * k - value) - start for k in range(1, 10)]
                line = [0.0] + line + [whole]
                if not count and not self.fixed and size > places + 1:  # 没有前导零
                    zero = line[1]
                    line = [0.0] + [x - zero for x in line[1:]]
                    whole = line[10]
                digits = [x + y for x, y in zip(digits, line)] if digits else line
            total += whole
        if total <= 0.0:
            return NONE
        floor = 1e-4 * total
        if not others:
            return {node: LN[int((digits[z] - digits[y] + floor) / (digits[z] - digits[x] + 2.0 * floor) * 4095.99)]
                    for node, x, y, z in self.nodes}
        if digits:
            both = {node: digits[z] - digits[x] for node, x, y, z in self.nodes}
            ones = {node: digits[z] - digits[y] for node, x, y, z in self.nodes}
        else:
            both, ones = {}, {}
        path = self.path
        for symbol, weight in others.items():
            for node, bit in path[symbol]:
                both[node] = both.get(node, 0.0) + weight
                if bit:
                    ones[node] = ones.get(node, 0.0) + weight
        return {node: LN[int((ones.get(node, 0.0) + floor) / (weight + 2.0 * floor) * 4095.99)]
                for node, weight in both.items()}


def text_features(buf, wide, path, light):
    """生成器：send(字节) 之后得到 (上下文键, 数值专家的预测, 状态映射分表号, 三组权重的选择器)。

    buf 是已处理的字节，调用方先追加再 send。wide 表示以多字节字符为主；light 表示小核心，不用数值专家。
    """
    last8 = i = 0  # 最近 8 个字节；已处理字节数
    word = word1 = 0  # 单词前缀（忽略大小写）、上一个单词
    token = token1 = token2 = 0  # 字母数字串：当前前缀、前一个、再前一个
    token_at, alpha = 0, False  # 当前记号的起点、其中是否出现过字母
    name = since = 0  # 最近一个含字母的记号，以及其后的标点数
    marks = 0  # 最近 8 个标点或空白
    runs, run, before = 0, 0, 0  # 折叠后的类别序列、当前同类长度、上一类
    line, previous = 0, -1  # 本行、上一行的起点
    field = head = 0  # 行内字段号、行首记号
    slots, slot, slot_value = {}, 0, 0  # 槽位（最近 3 个标点 + 字段号）上次的记号
    up, up_state, up_step = -1, 3, 0  # 指针：上一行的对应位置
    ref, ref_state, ref_step = -1, 3, 0  # 指针：同一个键上次出现处的对应位置
    names = {}
    char = char1 = char2 = char3 = need = 0  # UTF-8：未完成的字节、前三个字符
    words, known, length = set(), False, 0  # 出现过的完整单词；当前前缀是否已是完整单词；它的长度
    said = commas = 0  # 本句已有的单词数、逗号数
    clause = 0  # 多字节文本：上个标点之后的字数
    after_word, after_token = {}, {}  # 某个前缀之后最近一次跟着的字节
    number = Number(path)
    kind1 = 0
    while True:
        c1 = last8 & 255
        above = buf[up] if 0 <= up < i else 0
        near = buf[ref] if 0 <= ref < i else 0
        near2 = buf[ref + 1] if 0 <= ref and ref + 1 < i else 0
        edge = 0 if word else c1
        spot = token, marks & 0xffff
        # 键按重要性排列，小核心只用前 7 个；每个位置的类型（历史或计数）见 dev/gen_core.py
        if wide:
            keys = (c1, char, (char, char1, char2), (char, char1), last8 & 0xffff, (word, word1, edge), last8 & 0xffffff,
                    last8 & 0xffffffffffff, (marks & 0xffffff, i - token_at), (up_state, up_step, field, above), word,
                    (token, token1, c1), (char, char2, char3), last8, (clause if clause < 40 else 40, char),
                    (runs & 0xffff, run))
            pick, pick2 = c1, last8 >> 8 & 255
        else:
            keys = (c1, word, (runs & 0xffffffffffff, run), (word, word1, edge), (runs & 0xffffffff, token),
                    (runs & 0xffff, run), (marks & 0xffffff, i - token_at), last8 & 0xffffffffffff,
                    (up_state, up_step, field, above), last8 & 0xffff, (slot, slot_value, token),
                    (head, field, token, c1), (ref_state, ref_step, near, near2, c1), (token, token1, token2, c1),
                    (said if said < 31 else 31, known, commas > 0, word > 0),
                    after_word.get(word, 0) << 8 | after_token.get(spot, 0))
            pick = ((marks & 0xffffff) * 40503 >> 8 & 255) << 2 | (i - token_at if i - token_at < 3 else 3)
            pick2 = known + 2 * (length if length < 7 else 7) + 16 * (said // 3 if said < 9 else 3)
        kind = CLASS[c1] if i else 0
        table = 0
        expert = NONE
        if number.on:
            expert = number.predict()
            table = 1
        elif kind:
            table = 2 if kind == 1 else 3 if kind <= 3 else 0
        c = yield keys, expert, table, (kind * 8 + kind1) * 8, pick, pick2
        kind1 = kind

        after_word[word] = after_token[spot] = c
        kind = CLASS[c]
        last8 = (last8 << 8 | c) & 0xffffffffffffffff
        if 2 <= kind <= 4:
            word = (word + LOWER[c] + 1) * PRIME & MASK
            length += 1
        elif word:
            words.add(word)
            word1, word, length = word, 0, 0
            said += 1
        if kind >= 5 and c != 32:
            if c in (44, 58, 59):
                commas += 1
            else:
                said = commas = 0
        if kind <= 4:
            if kind > 1:
                alpha = True
            token = (token + c + 1) * PRIME & MASK
        else:
            since += 1
            if token:
                if alpha:
                    name, since, alpha = token, 0, False
                token2, token1 = token1, token
                if not head:
                    head = token
                token = 0
            token_at = i + 1
            marks = (marks << 8 | c) & 0xffffffffffffffff
        if kind != before or kind >= 5:
            runs, run, before = (runs << 4 | KIND[c]) & 0xffffffffffff, 1, kind
        else:
            run += 1
        separator = SEPARATOR[c]
        at = i
        i += 1
        if number.on:
            number.feed(c)
        if c == 10:
            previous, line = line, i
            field = head = 0
        elif separator:
            field += 1
        if wide:
            if c < 128:
                char3, char2, char1, char, need = char2, char1, c, 0, 0
            elif c >= 192:
                char, need = c, 3 if c >= 240 else 2 if c >= 224 else 1
            else:
                char = (char << 8 | c) & 0xffffffff
                if need > 0:
                    need -= 1
                    if not need:
                        char3, char2, char1, char = char2, char1, char, 0
                        clause += 1
                        if char1 in STOPS:  # 全角标点与 ASCII 标点同样对待：结束单词和记号
                            words.add(word)
                            word1, word, length, said, clause = word, 0, 0, 0, 0
                            token2, token1, token, token_at = token1, token, 0, i
                            marks = (marks << 8 | c) & 0xffffffffffffffff
            if kind >= 5:
                clause = 0
        else:
            known = word in words
        # 两个参照指针各走一步：相同就前进；失配后在下一个相同的分隔符处重新对齐
        if c == 10:
            up, up_state, up_step = previous, 0, 0
            ref, ref_state, ref_step = previous, 0, 0
        else:
            if up_state == 0 and buf[up] == c:
                up += 1
            elif up_state < 2:
                up, up_state, up_step = _resync(buf, up, up_state, up_step, c, separator, at)
            if ref_state == 0 and buf[ref] == c:
                ref += 1
            elif ref_state < 2:
                ref, ref_state, ref_step = _resync(buf, ref, ref_state, ref_step, c, separator, at)
        if kind >= 5:
            slots[slot] = token1
            slot = (marks & 0xffffff) << 16 | field
            slot_value = slots.get(slot, 0)
            if since <= 3 and name:
                key = (name, since, marks & ((256 << 8 * since) - 1))
                if c != 10:
                    found = names.get(key)
                    if found is not None:
                        ref, ref_state, ref_step = found, 0, 0
                names[key] = i
            if c != 46 and c != 45 and not light and not (number.on and number.count):
                # 键值型文本按键名归列，表格按字段号归列
                named = since <= 3 and name and any(NAMING[marks >> shift & 255] for shift in (0, 8, 16))
                number.start(buf, ref if ref_state == 0 else -1, i, (name, since) if named else field)


def _resync(buf, at, state, step, c, separator, end):
    """参照指针失配时的处理。step 记录失配处的大小关系，给后面的数字位当线索。"""
    if state == 0:
        step = max(-3, min(3, c - buf[at]))
    elif not separator:
        step &= 255
    if separator:
        seek = buf.find(c, at, min(end, at + 300))  # 限制距离，避免没有换行的长文件反复扫描
        if seek >= 0 and buf.find(10, at, seek) < 0:
            return seek + 1, 0, 0
        return at, 2, step
    if not SEPARATOR[buf[at]] and at < end:
        at += 1
    return at, 1, step
