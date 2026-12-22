"""生成 codec/core.py：把逐比特的预测与更新循环按输入个数展开。

用法：python dev/gen_core.py        （改动本文件后重新运行，再跑 bench.py）
纯 Python 里循环和下标是主要开销，展开成局部变量后每比特快一倍多；手写几份展开代码容易出错，所以用脚本生成。
生成的文件还会缩短变量名、去掉空白，因为提交的源码总量有 64 KiB 上限。

模型结构：每个上下文在每个节点上存一个状态。H 类存比特历史（经自适应映射变成预测），C 类存原始计数（查静态表），
B 类两者都存。专家和匹配模型各再给一个输入。几组权重（按树节点、字符类别、命中的上下文数等选取）各自算出一个预测，
第二层混合后经三个 SSE 修正，得到最终概率交给区间编码器。
"""
import io
import keyword
import tokenize
from collections import Counter
from pathlib import Path

HEAD = '''"""逐比特的预测、编码和学习。由 dev/gen_core.py 生成，请改生成器；带注释的版本也在那里。

编码和解码走同一条路径，只在“这一比特从哪里来”上分叉，所以两边的模型状态始终一致。
"""
from bisect import bisect_right
from itertools import accumulate
from math import frexp

from tables import SQ, LN, HIST0, HIST1, HIST_LOGIT, COUNT0, COUNT1, COUNT_LOGIT

# 节点：1-15 是主状态，16-31 是下一块的子节点；B 类另有 33-47 存原始计数
EMPTY = {"H": [0] * 32, "C": [0] * 32, "B": [0] * 48}
CURVE = [SQ[int((j - 16) / 2.0 * 170.0 + 2048.0)] for j in range(33)]
LONGEST = 208


def finish(out, low, span):
    """在 [low, low + span) 里选末尾零字节最多的数收尾；解码端缺的字节按零补，所以末尾的零不用存。"""
    for shift in range(56, -1, -8):
        value = (low + (1 << shift) - 1) >> shift << shift
        if value < low + span:
            break
    if value >> 56:
        carry(out)
    out += (value & 0xffffffffffffff).to_bytes(7, "big")
    return bytes(out).rstrip(b"\\0")


def carry(out):
    at = len(out) - 1
    while out[at] == 255:
        out[at] = 0
        at -= 1
    out[at] += 1


def emit(out, low):
    """编码端移出 3 个字节，必要时向前进位。"""
    if low >> 56:
        carry(out)
        low &= 0xffffffffffffff
    out += (low >> 32).to_bytes(3, "big")
    return (low & 0xffffffff) << 24


def pull(source, at, value):
    """解码端移入 3 个字节，不够的补零。"""
    return value << 24 | int.from_bytes(source[at:at + 3].ljust(3, b"\\0"), "big")


def flat(source, size, decode):
    """0 阶自适应编码：只看每个字节出现的次数。给没有上下文规律的数据用，又快又没有多余的噪声。"""
    counts, total, out = [1] * 256, 256, bytearray()
    low, span, at = 0, 1 << 56, 7
    value = int.from_bytes(source[:7].ljust(7, b"\\0"), "big")
    for i in range(size):
        span //= total
        if decode:
            symbol = bisect_right(list(accumulate(counts)), min(value // span, total - 1))
            value -= sum(counts[:symbol]) * span
            out.append(symbol)
        else:
            symbol = source[i]
            low += sum(counts[:symbol]) * span
        span *= counts[symbol]
        counts[symbol] += 24
        total += 24
        while span < 0x100000000:
            span <<= 24
            if decode:
                value = pull(source, at, value)
                at += 3
            else:
                low = emit(out, low)
    return bytes(out) if decode else finish(out, low, span)


def grower(tree, kind):
    """把“只出现过一次、后面是字节 b”的上下文展开成节点，效果和当时就建节点完全相同。"""
    parts = []
    for code in tree.code:
        chunks = []
        for start in range(0, len(code), 4):
            chunk, slot = EMPTY[kind][:], 1
            for bit in code[start:start + 4]:
                history, count = (HIST1 if bit else HIST0)[0], (COUNT1 if bit else COUNT0)[0]
                chunk[slot] = count if kind == "C" else history
                if kind == "B":
                    chunk[slot + 32] = count
                slot = slot * 2 + bit
            chunks.append((chunk, slot))
        parts.append(chunks[::-1])

    def grow(symbol):
        child = None
        for chunk, slot in parts[symbol]:
            node = chunk[:]
            if child is not None:
                node[slot] = child
            child = node
        return child
    return grow


def strength(length):
    """匹配长度折成 0-31 档。"""
    return length if length < 16 else 16 + (length - 16) // 4 if length < 32 else min(20 + (length - 32) // 16, 31)


MATCH = [LN[int((1.0 - 1.0 / (2 + j)) * 4096.0)] for j in range(32)]
RATIO = 4095.99


def setup(source, tree, kinds, experts, rows, sets):
    """各核心共用的初始状态。"""
    grow = {kind: grower(tree, kind) for kind in "HCB"}
    history = sum(kind in "HB" for kind in kinds)
    counts = sum(kind in "CB" for kind in kinds)
    first = ([W_HIST] * history + [W_COUNT] * counts + [W_EXPERT] * experts + [W_MATCH] * 2 + [W_BIAS])
    return (int.from_bytes(source[:7].ljust(7, b"\\0"), "big"),
            [grow[kind] for kind in kinds], [{} for _ in kinds],
            [[HIST_LOGIT[:] for _ in range(history)] for _ in range(4)],
            [[first] * count for count in (256, rows, 1024, len(kinds) + 1, 256)][:sets],
            [[1.0 / sets] * sets for _ in range(256)], [[0.5, 0.5] for _ in range(256)],
            [CURVE[:] for _ in range(256)])


def visit(spaces, keys, growers, nodes, new):
    """取出各上下文的节点，返回其中已出现过的个数。没见过的上下文先用传入的公用空节点，并记进 new。"""
    found = at = 0
    for space, key, grow in zip(spaces, keys, growers):
        node = space.get(key)
        if node is None:
            new.append((space, key))
        else:
            found += 1
            if node.__class__ is int:
                node = space[key] = grow(node)
            nodes[at] = node
        at += 1
    return found


def matcher(buf):
    """匹配模型：找最近 5 个、12 个字节上次出现的位置，沿着它预测下一个字节，直到猜错为止。"""
    where, where2 = {}, {}
    p0 = l0 = p1 = l1 = 0

    def extend(length, spot, i):
        while length < LONGEST and spot > length and buf[spot - length - 1] == buf[i - length - 1]:
            length += 1
        return length

    def match(i, last):
        """返回两组 (猜测的字节, 长度分档, 强度)；分档为 0 表示没有匹配。"""
        nonlocal p0, l0, p1, l1
        if i < 5:
            return 0, 0, 0.0, 0, 0, 0.0
        c = last & 255
        if l0:
            if buf[p0] == c:
                l0 += 1
                p0 += 1
            else:
                l0 = 0
        if l1:
            if buf[p1] == c:
                l1 += 1
                p1 += 1
            else:
                l1 = 0
        key = last & 0xffffffffff
        if not l0:
            p0 = where.get(key, 0)
            if p0:
                l0 = extend(5, p0, i)
        where[key] = i
        if i >= 12:
            if not l1:
                p1 = where2.get(last, 0)
                if p1:
                    l1 = extend(12, p1, i)
            where2[last] = i
        q0, q1 = strength(l0), strength(l1)
        return buf[p0], q0, MATCH[q0], buf[p1], q1, MATCH[q1]
    return match

'''


DIGITS = "0123456789abcdefghijklmnopqrstuvwxyz"


def core(name, kinds, experts, second, binary, plain=False):
    """kinds：每个上下文的类型；experts：专家个数；second：第二组权重的行数。

    plain：极简版本，只用第二组权重，不做第二层混合和 SSE，给很长的输入用。"""
    n = len(kinds)
    every = DIGITS[:n]
    kind_of = dict(zip(every, kinds))
    hist = [i for i in every if kind_of[i] in "HB"]
    count = [i for i in every if kind_of[i] in "CB"]
    inputs = [f"x{i}" for i in hist] + [f"y{i}" for i in count] + [f"n{i}" for i in range(experts)] + ["m0", "m1"]
    weights = [f"w{i}" for i in DIGITS[:len(inputs) + 1]]
    unpack = ",".join(weights)
    dot = "+".join(f"{w}*{x}" for w, x in zip(weights, inputs)) + f"+{weights[-1]}*0.3"
    learn = ",".join(f"{w}+e*{x}" for w, x in zip(weights, inputs)) + f",{weights[-1]}+e*0.3"

    def lines(items, depth=12):
        return ("\n" + " " * depth).join(items)
    fetch, store, zero, descend = [], [], [], []
    for i in every:
        k = kind_of[i]
        if k == "H":
            fetch.append(f"s{i}=a{i}[c];x{i}=t{i}[s{i}]")
            store.append(f"a{i}[c]=go[s{i}];t{i}[s{i}]=x{i}+step")
        elif k == "C":
            fetch.append(f"r{i}=a{i}[c];y{i}=logits[r{i}]")
            store.append(f"a{i}[c]=turn[r{i}]")
        else:
            fetch.append(f"s{i}=a{i}[c];x{i}=t{i}[s{i}];r{i}=a{i}[d];y{i}=logits[r{i}]")
            store.append(f"a{i}[c]=go[s{i}];a{i}[d]=turn[r{i}];t{i}[s{i}]=x{i}+step")
        if k != "C":
            zero.append(f"t{i}[0]=")
        descend.append(f"q=a{i}[c]\n{' ' * 16}if q:a{i}=q;found+=1\n{' ' * 16}elif a{i} is blank{k}:a{i}=spare{k}\n{' ' * 16}else:a{i}[c]=a{i}=EMPTY{k}[:]")
    used = [k for k in "HCB" if k in kinds]
    if binary:
        ready = "keys, rows, table, kind, pick3, pick4 = push(None)"
        again = "keys, rows, table, kind, pick3, pick4 = push(symbol)"
        opened = "\n        ".join([",".join(f"(h{j},o{j},z{j},f{j})" for j in range(experts)) + " = rows", "side0, side1 = 0, 256"])
        ask = lines(["middle = middles[node]"] +
                    [f"i{j} = sum(h{j}[o{j}+middle:o{j}+side1])+f{j}; n{j} = LN[int(i{j}/z{j}*RATIO)]" for j in range(experts)])
        narrow1 = lines(["side0 = middle"] + [f"z{j}=i{j}+f{j}" for j in range(experts)], 16)
        narrow0 = lines(["side1 = middle"] + [f"z{j}+=f{j}-i{j}" for j in range(experts)], 16)
    else:
        ready = "keys, " + ", ".join(f"e{j}" for j in range(experts)) + ", table, kind, pick3, pick4 = push(None)"
        again = ready.replace("None", "symbol")
        opened = "pass"
        ask = lines([f"n{j} = e{j}.get(node, 0.0)" for j in range(experts)])
        narrow1 = narrow0 = "pass"
    if binary:
        # 噪声列（浮点尾数、采样低字节等）：该列近期平均码长接近 8 比特时直接写原始字节，每 16 次用模型复查一次
        noise = "loads, rests = [4.0] * 128, [0] * 128"
        bypass = """slot = kind >> 3
        if rests[slot]:
            rests[slot] -= 1
            span >>= 8
            if decode:
                symbol = min(value // span, 255)
                value -= symbol * span
            else:
                symbol = source[i]
                low += symbol * span
            if span < 0x100000000:
                span <<= 24
                if decode:
                    value = pull(source, at, value)
                    at += 3
                else:
                    low = emit(out, low)
            buf.append(symbol)
            last = (last << 8 | symbol) & 0xffffffffffffffffffffffff
            keys, rows, table, kind, pick3, pick4 = push(symbol)
            continue
        chance = 1.0"""
        narrow1 += "\n                chance *= q"
        narrow0 += "\n                chance *= 65536 - q"
        weigh = """part, power = frexp(chance)
        part += part - 1.0
        load = loads[slot]
        load += (16 * depth + 1 - power - part * (1.3465 - 0.3465 * part) - load) * 0.06
        loads[slot] = load
        if load > 7.95:
            rests[slot] = 15"""
    else:
        noise = bypass = weigh = "pass"
    if plain:
        prepare = side = slower = "pass"
        matched = lines(["m0 = g0.get(node, 0.0) * b0 if g0 else 0.0", "m1 = g1.get(node, 0.0) * b1 if g1 else 0.0"])
        mix = lines(["pick = kind + (depth if depth < 7 else 7)", f"{unpack} = v = bank[pick]", f"z = {dot}",
                     "if z > 11.9:", "    z = 11.9", "elif z < -11.9:", "    z = -11.9",
                     "p = SQ[int(z * 170.0 + 2048.0)]", "q = int(p * 65536.0)"])
        raise1 = raise0 = "pass"
        study = lines(["e = step * rate", f"bank[pick] = [{learn}]"], 16)
    else:
        prepare = "check, curve1, curve2 = (False, sets > 2, False, False, False), {}, {}"
        side = "side = c1 << 8"
        slower = """if rate2 > 0.0028:
            rate2 = 0.005 / (1.0 + 0.0025 * seen)
            if rate2 < 0.0028:
                rate2 = 0.0028"""
        matched = f"""level = near = 0
            if g0:
                m0 = g0.get(node, 0.0) * b0
                if m0:
                    level, near = q0, guess
            if g1:
                m1 = g1.get(node, 0.0) * b1
                if m1:
                    level, near = q1, guess1"""
        mix = f"""picks = node, kind + (depth if depth < 7 else 7), pick3, found, pick4
            sums, tops, z = [], top, 0.0
            for bank, pick, ask in zip(banks, picks, check):
                before = z
                {unpack} = bank[pick]
                z = {dot}
                if z > 11.9:
                    z = 11.9
                elif z < -11.9:
                    z = -11.9
                sums.append(z)
                if ask and (z > 4.0 and before > 4.0 or z < -4.0 and before < -4.0):
                    tops = brief      # 前两组都很确信：不再算后面几组
                    break
            v = tops[node]
            g = 0.0
            for w0, z in zip(v, sums):
                g += w0 * z
            if g > 11.9:
                g = 11.9
            elif g < -11.9:
                g = -11.9
            p = SQ[int(g * 170.0 + 2048.0)]
            # SSE：按当前节点、上一字节、匹配预测，把 p 校正到实际频率
            f = (g + 8.0) * 2.0 if -7.999 < g < 7.999 else 31.998 if g > 0 else 0.002
            j = int(f)
            f -= j
            c0 = curve0[node]
            u0 = c0[j]
            v0 = c0[j + 1]
            key = side | node
            c1_ = curve1.get(key)
            if c1_ is None:
                c1_ = curve1[key] = CURVE[:]
            u1 = c1_[j]
            v1 = c1_[j + 1]
            key = (near << 5 | level) << 8 | node
            c2 = curve2.get(key)
            if c2 is None:
                c2 = curve2[key] = CURVE[:]
            u2 = c2[j]
            v2 = c2[j + 1]
            h = 1.0 - f
            q = int((p * 0.05 + (u0 * h + v0 * f) * 0.3135 + ((u1 + u2) * h + (v1 + v2) * f) * 0.31825) * 65536.0)"""
        raise1 = f"""f *= 0.028
                h *= 0.028
                c0[j] = u0 + (1.0 - u0) * h
                c0[j + 1] = v0 + (1.0 - v0) * f
                c1_[j] = u1 + (1.0 - u1) * h
                c1_[j + 1] = v1 + (1.0 - v1) * f
                c2[j] = u2 + (1.0 - u2) * h
                c2[j + 1] = v2 + (1.0 - v2) * f"""
        raise0 = f"""f = 1.0 - f * 0.028
                h = 1.0 - h * 0.028
                c0[j] = u0 * h
                c0[j + 1] = v0 * f
                c1_[j] = u1 * h
                c1_[j + 1] = v1 * f
                c2[j] = u2 * h
                c2[j + 1] = v2 * f"""
        study = f"""e = step * rate2
                tops[node] = [w0 + e * z for w0, z in zip(v, sums)]
                for bank, pick, z, e in zip(banks, picks, sums, (rate, rate, rate, rate * 0.2, rate * 0.2)):
                    e *= bit - SQ[int(z * 170.0 + 2048.0)]
                    {unpack} = bank[pick]
                    bank[pick] = [{learn}]"""
    return f'''
def {name}(source, size, decode, features, tree, sets, slow):
    kids, code, sign, logits = tree.kids, tree.code, tree.sign, COUNT_LOGIT
    {"; ".join(f"EMPTY{k} = EMPTY['{k}']" for k in used)}
    buf, out = bytearray(), bytearray()
    low, span, at = 0, 1 << 56, 7
    value, growers, spaces, maps, banks, top, brief, curve0 = setup(source, tree, "{kinds}", {experts}, {second}, sets)
    push = features(buf).send
    {ready}
    bank = banks[-1]
    {prepare}
    {noise}
    match, middles = matcher(buf), tree.middle
    last = seen = 0
    rate, rate2 = RATE, 0.005
    for i in range(size):
        {bypass}
        {"; ".join(f"blank{k} = EMPTY{k}[:]" for k in used)}
        nodes, new = [{",".join("blank" + k for k in kinds)}], []
        found = visit(spaces, keys, growers, nodes, new)
        {",".join(f"a{i}" for i in every)} = nodes
        {"".join(f"t{i}," for i in hist)} = maps[table]
        guess, q0, b0, guess1, q1, b1 = match(i, last)
        g0 = sign[guess] if q0 else None
        g1 = sign[guess1] if q1 else None
        m0 = m1 = 0.0
        c1 = last & 255
        {side}
        if not decode:
            bits = code[source[i]]
        {opened}
        node, c, depth = 1, 1, 0
        while True:
            {"d = c + 32" if "B" in kinds else ""}
            {lines(fetch)}
            {ask}
            {matched}
            {mix}
            if q < 1:
                q = 1
            elif q > 65535:
                q = 65535
            cut = (span >> 16) * q
            if decode:
                bit = 1 if value < cut else 0
            else:
                bit = bits[depth]
            if bit:
                span = cut
                step = 1.0 - p
                go, turn = HIST1, COUNT1
                {raise1}
                {narrow1}
            else:
                span -= cut
                if decode:
                    value -= cut
                else:
                    low += cut
                step = -p
                go, turn = HIST0, COUNT0
                {raise0}
                {narrow0}
            if span < 0x100000000:
                span <<= 24
                if decode:
                    value = pull(source, at, value)
                    at += 3
                else:
                    low = emit(out, low)
            # 只在预测不够准时学习（类似 PPM 的更新排除）：约七成判决可以跳过，压缩率只差约 0.2%
            if step > 0.01 or step < -0.01:
                {study}
                step *= 0.2
                {lines(store, 16)}
                {"".join(zero)}0.0
            depth += 1
            node = kids[node * 2 + bit]
            if node > 255:
                break
            c = c * 2 + bit
            if c > 15:
                found = 0
                {"; ".join(f"spare{k} = EMPTY{k}[:]" for k in used)}
                {lines(descend, 16)}
                {"; ".join(f"blank{k} = spare{k}" for k in used)}
                c = 1
        symbol = node - 256
        {weigh}
        for space, key in new:
            space[key] = symbol
        buf.append(symbol)
        last = (last << 8 | symbol) & 0xffffffffffffffffffffffff
        seen += depth
        if rate > slow:
            rate = RATE / (1.0 + 0.0025 * seen)
            if rate < slow:
                rate = slow
        {slower}
        {again}
    return bytes(buf) if decode else finish(out, low, span)
'''


def squeeze(code):
    """缩小源码：去掉多余空白和注释，把长的局部变量名换成短名。提交的源码总量有 64 KiB 上限。"""
    tokens = list(tokenize.generate_tokens(io.StringIO(code).readline))
    names, taken = {}, {tok.string for tok in tokens if tok.type == tokenize.NAME}
    often = Counter(tok.string for tok in tokens if tok.type == tokenize.NAME)
    spare = (a + b for a in " ABCDEFGHIJKLMNOPQRSTUVWXYZ" for b in "ABCDEFGHIJKLMNOPQRSTUVWXYZ")
    kept = GLOBALS | {tok.string for before, tok in zip(tokens, tokens[1:]) if before.string == "def"}
    for before, tok in zip(tokens, tokens[1:]):
        name = tok.string
        if tok.type == tokenize.NAME and len(name) > 2 and name not in names and not keyword.iskeyword(name) \
                and name not in kept and before.string not in (".", "def"):
            names[name] = ""
    for name in sorted(names, key=lambda x: (-often[x], x)):
        names[name] = next(s for s in (x.strip() for x in spare) if s not in taken and s not in kept)
    lines, line, level, wordy, last = [], "", 0, False, ""
    for tok in tokens:
        if tok.type == tokenize.INDENT:
            level += 1
        elif tok.type == tokenize.DEDENT:
            level -= 1
        elif tok.type in (tokenize.NEWLINE, tokenize.NL):
            if line and line.strip() != "pass" and not line.strip().startswith('"""'):
                lines.append(line)
            line, wordy, last = "", False, ""
        elif tok.type != tokenize.COMMENT and tok.string:
            text = tok.string
            if tok.type == tokenize.NAME and last not in (".", "def"):
                text = names.get(text, text)
            word = tok.type in (tokenize.NAME, tokenize.NUMBER, tokenize.STRING)
            line = (line or " " * level) + (" " if word and wordy else "") + text
            wordy, last = word, tok.string
    return "\n".join(lines)


GLOBALS = set("""SQ LN HIST0 HIST1 HIST_LOGIT COUNT0 COUNT1 COUNT_LOGIT setup visit EMPTY CURVE RATIO MATCH finish carry grower matcher
strength LONGEST tables math frexp bisect bisect_right itertools accumulate HIST_LOGIT kids code sign path middle
bytearray bytes int range zip sum len min max dict list enumerate""".split())

# 上下文类型由 dev/lab 里的逐项剔除实验选出，顺序与 features.py / binary.py 给出的键一致
CORES = [("text16", "BBCBCBCHCCBHCHHB", 1, 512, False),
         ("text7", "BBCBCBC", 1, 512, False, True),
         ("binary8", "BBHBHHHH", 5, 1024, True),
         ("binary3", "CHC", 2, 1024, True, True)]
CONSTANTS = {"W_HIST": "0.12", "W_COUNT": "0.1", "W_EXPERT": "0.15", "W_MATCH": "0.15", "W_BIAS": "0.12", "RATE": "0.03"}

if __name__ == "__main__":
    source = HEAD + "\n".join(core(*spec) for spec in CORES)
    for name, value in CONSTANTS.items():
        source = source.replace(name, value)
    title, rest = source.split("\nfrom bisect", 1)
    source = title + "\n" + squeeze("from bisect" + rest) + "\n"
    target = Path(__file__).resolve().parent.parent / "codec" / "core.py"
    target.write_text(source, encoding="utf8")
    print(target, len(source.encode()))
