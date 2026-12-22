"""与 src/core/lexicon.ts 里 tokenize() 相同的分词规则，保证离线拟合和产品运行时切出来的词一致。"""
import math, re

RUN = re.compile(r'[\u3400-\u4dbf\u4e00-\u9fff]+|[A-Za-z][A-Za-z0-9+#.\-]*|\d+(?:\.\d+)?%?')
UNKNOWN = -9.5


class Seg:
    def __init__(self, words, probs):
        self.lp = {w: math.log10(p) for w, p in zip(words, probs)}
        self.longest = max(map(len, words))

    def cut(self, text):
        out = []
        for m in RUN.finditer(text):
            r = m.group()
            if not '\u3400' <= r[0] <= '\u9fff':
                r = r.lower().rstrip('.-')
                if r:
                    out.append(r)
                continue
            n = len(r)
            best = [0.0] * (n + 1)
            nxt = [0] * n
            lp = self.lp
            for i in range(n - 1, -1, -1):
                top, to = -1e18, i + 1
                for l in range(1, min(self.longest, n - i) + 1):
                    p = lp.get(r[i:i + l])
                    if p is None:
                        if l > 1:
                            continue
                        p = UNKNOWN
                    s = p + best[i + l]
                    if s > top:
                        top, to = s, i + l
                best[i], nxt[i] = top, to
            i = 0
            while i < n:
                out.append(r[i:nxt[i]])
                i = nxt[i]
        return out
