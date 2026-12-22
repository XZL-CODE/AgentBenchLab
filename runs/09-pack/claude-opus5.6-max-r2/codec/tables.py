"""公用查表：squash/stretch、两种状态机、保序代码树。

只用四则运算生成，不调用 libm，所以不同机器、不同 Python 版本得到的表逐位相同。
"""


def _exp(x):
    """e**x。先缩小到 |x| <= 1/64 再用泰勒级数，避免依赖平台的 libm。"""
    x /= 1024.0
    term = total = 1.0
    for i in range(1, 12):
        term *= x / i
        total += term
    for _ in range(10):
        total *= total
    return total


# SQ[int(x * 170 + 2048)] = 1 / (1 + e**-x)，x 取 [-12, 12)
SQ = [1.0 / (1.0 + _exp(-(i - 2047.5) / 170.0)) for i in range(4096)]


def _stretch_table():
    """LN[int(p * 4096)] 约等于 ln(p / (1 - p))，由 SQ 反查得到。"""
    out, j = [], 0
    for i in range(4097):
        p = min(1 - 1 / 8192, max(1 / 8192, (i + 0.5) / 4096))
        while j < 4095 and SQ[j] < p:
            j += 1
        out.append((j - 2047.5) / 170.0)
    return out


LN = _stretch_table()


def logit(p):
    return LN[int(p * 4096.0)]


def _explore(first, step):
    """从 first 出发枚举全部可达状态。返回 (状态列表, 观察到 0 后的去向, 观察到 1 后的去向)。"""
    index, states, goto = {first: 0}, [first], ([], [])
    for state in states:
        for bit in (0, 1):
            new = step(state, bit)
            if new not in index:
                index[new] = len(states)
                states.append(new)
            goto[bit].append(index[new])
    return states, goto[0], goto[1]


def _history_step(state, bit, limit=10, keep=7):
    """比特历史：两种比特的次数加最近 7 个比特。出现相反的比特时，旧次数超过 3 的部分减半。"""
    zeros, ones, last, size = state
    if bit:
        ones = min(ones + 1, limit)
        zeros = zeros if zeros <= 3 else 3 + (zeros - 3) // 2
    else:
        zeros = min(zeros + 1, limit)
        ones = ones if ones <= 3 else 3 + (ones - 3) // 2
    size = min(size + 1, keep)
    return zeros, ones, (last * 2 + bit) & ((1 << size) - 1), size


def _count_step(state, bit, cap=90, longest=255):
    """原始计数：总数超过 cap 时按 3/4 缩小；几乎只见过一种比特时允许数到 longest。"""
    zeros, ones = state
    if bit:
        ones += 1
    else:
        zeros += 1
    if min(zeros, ones) <= 3:
        return min(zeros, longest), min(ones, longest)
    if zeros + ones > cap:
        return (zeros * 3 + 2) // 4, (ones * 3 + 2) // 4
    return zeros, ones


_states, HIST0, HIST1 = _explore((0, 0, 0, 0), _history_step)
HIST_LOGIT = [logit((s[1] + 0.05) / (s[0] + s[1] + 0.1)) if s[3] else 0.0 for s in _states]
_states, COUNT0, COUNT1 = _explore((0, 0), _count_step)
COUNT_LOGIT = [logit((s[1] + 0.214) / (s[0] + s[1] + 0.428)) if s != (0, 0) else 0.0 for s in _states]
del _states


class Tree:
    """保序代码树：把一个字节拆成若干次二元判决。

    lengths[c] 是字节 c 的判决次数。叶子按字节值排列，数字、字母各自聚在一起，这对预测很重要
    （换成 Huffman 形状会差约 4%）。
    kids[node * 2 + bit] 小于 256 是下一个内部节点，否则减去 256 就是解出的字节。
    """

    def __init__(self, lengths):
        self.kids = [0] * 512
        self.code = [()] * 256     # 每个字节的判决序列
        self.path = [()] * 256     # 每个字节经过的 (内部节点, 判决)
        self.middle = [0] * 256    # 每个节点右半边的第一个字节
        self._used, self._next = 0, 0
        self._lengths = lengths
        self._grow(0, ())
        self.sign = [{node: 1.0 if bit else -1.0 for node, bit in path} for path in self.path]

    def _grow(self, depth, path):
        if self._lengths[self._next] == depth:
            symbol = self._next
            self._next += 1
            self.path[symbol] = path
            self.code[symbol] = tuple(bit for _, bit in path)
            return 256 + symbol
        self._used += 1
        node = self._used
        self.kids[node * 2] = self._grow(depth + 1, path + ((node, 0),))
        self.middle[node] = self._next
        self.kids[node * 2 + 1] = self._grow(depth + 1, path + ((node, 1),))
        return node


# 每个字节的判决次数（36 进制一位）。由混合语料的平均字节直方图求最优保序树得到，不含样例文件。
TEXT_LENGTHS = "999999aa966aaaaaaaaaaabbbbbbbbbb477bbbb98899666656667777776887899788899799aa9999aa887999aa999aa8856654665588765566555578888999dggiiiiiiiiiiiihiiiiiighiiiiiihhiihffdghhggffdgghhhiigghiiiihegghhhhbchhiiiiiiiiiiiiiiiiiiiiiiiiiiiigiiiiiiiiiiiiiiiiiiiiiiiiiiijj"
WIDE_LENGTHS = "bbbbbbcccc8bbbbbbbbbbbcccccccccc699aeeeeeeeecc9abbbbbbbbbb9ffffeffcbeedccddddcdddeebdeedggfgghhhh8aa989987bba989aa8789abdddfffgg65677788777777777899887888877888888777887998887767777677677666779aa999aa88999999458899889aaaaccba99554556699aa97aa9bccaaa99aaabb"


BYTE_LENGTHS = "3667777777788887888998997888899869999888899888899889989988899888778998997899899999988899899888888678868876888877887777889989988879988899888888999999999988998999999999999999999999999999999999988899999999999999999999998999999999999999999999999999999999999886"


def tree(kind):
    """kind：0 以 ASCII 为主的文本；1 以多字节字符为主的文本；2 二进制（零和小整数走短路径）。"""
    return Tree([int(ch, 36) for ch in (TEXT_LENGTHS, WIDE_LENGTHS, BYTE_LENGTHS)[kind]])
