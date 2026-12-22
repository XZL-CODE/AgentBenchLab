"""结构解码器：给定若干 (点, 读数)，枚举“整系数线性部分 + 至多两个非线性项”的全部精确解。

不预设新一轮仍是 min(x,y) 加 z 拐点。非线性项取自一个大库：
  - 折线 max(0, u - s)：u 为 13 个方向（单变量、两两差、两两和、三变量组合），s 为任意整数阈值；
  - 可选的扩展库：复合折线、阶跃、同余、二次项（见 library(extended=True)）。
min/max/绝对值都是折线加线性项，例如 min(x,y) = x - max(0, x-y)，因此已包含在内。

做法：用整数左零空间消去 [1, x, y, z] 四个线性列，余下的是低维整数向量方程
  d1*w1 + d2*w2 = r，
对每个 (第二项, d2) 用哈希表反查第一项。全程整数/有理数，没有浮点。
"""
from fractions import Fraction as Fr
from math import gcd
import random

DIRS = [(1,0,0),(0,1,0),(0,0,1),(1,-1,0),(1,0,-1),(0,1,-1),(1,1,0),(1,0,1),(0,1,1),(1,1,1),(1,1,-1),(1,-1,1),(-1,1,1)]
R = 30


def dirname(u):
    s = "".join(("+" if c > 0 else "-") + v for c, v in zip(u, "xyz") if c)
    return s.lstrip("+")


def library(extended=False, maxs=60):
    """返回 [(名称, 函数)]。名称唯一。"""
    out = []
    for u in DIRS:
        top = min(maxs, R * sum(map(abs, u)) - 1)
        for s in range(-top, top + 1):
            out.append((f"max(0,{dirname(u)}{-s:+d})" if s else f"max(0,{dirname(u)})",
                        lambda p, u=u, s=s: max(0, u[0]*p[0] + u[1]*p[1] + u[2]*p[2] - s)))
    if not extended:
        return out
    comp = {"min(x,y)": lambda p: min(p[0], p[1]), "max(x,y)": lambda p: max(p[0], p[1]), "min(x,z)": lambda p: min(p[0], p[2]),
            "max(x,z)": lambda p: max(p[0], p[2]), "min(y,z)": lambda p: min(p[1], p[2]), "max(y,z)": lambda p: max(p[1], p[2]),
            "min(x,y,z)": min, "max(x,y,z)": max, "mid(x,y,z)": lambda p: sorted(p)[1],
            "|x|+|y|": lambda p: abs(p[0]) + abs(p[1]), "|x|+|z|": lambda p: abs(p[0]) + abs(p[2]), "|y|+|z|": lambda p: abs(p[1]) + abs(p[2]),
            "|x|+|y|+|z|": lambda p: sum(map(abs, p)), "max|.|": lambda p: max(map(abs, p)), "min|.|": lambda p: min(map(abs, p)),
            "|x-y|": lambda p: abs(p[0] - p[1]), "|x-z|": lambda p: abs(p[0] - p[2]), "|y-z|": lambda p: abs(p[1] - p[2]),
            "z-min(x,y)": lambda p: p[2] - min(p[0], p[1]), "z-max(x,y)": lambda p: p[2] - max(p[0], p[1]),
            "z+min(x,y)": lambda p: p[2] + min(p[0], p[1]), "z+max(x,y)": lambda p: p[2] + max(p[0], p[1])}
    for n, f in comp.items():
        out.append((n, f))
        for s in range(-45, 61):
            out.append((f"max(0,{n}{-s:+d})", lambda p, f=f, s=s: max(0, f(p) - s)))
    for u in DIRS:
        top = min(45, R * sum(map(abs, u)) - 1)
        for s in range(-top, top + 1):
            out.append((f"[{dirname(u)}>{s}]", lambda p, u=u, s=s: int(u[0]*p[0] + u[1]*p[1] + u[2]*p[2] > s)))
        for m in range(2, 14):
            out.append((f"({dirname(u)}) mod {m}", lambda p, u=u, m=m: (u[0]*p[0] + u[1]*p[1] + u[2]*p[2]) % m))
            for r in range(m):
                out.append((f"[({dirname(u)}) mod {m}=={r}]", lambda p, u=u, m=m, r=r: int((u[0]*p[0] + u[1]*p[1] + u[2]*p[2]) % m == r)))
    for n, f in {"xy": lambda p: p[0]*p[1], "xz": lambda p: p[0]*p[2], "yz": lambda p: p[1]*p[2],
                 "x²": lambda p: p[0]**2, "y²": lambda p: p[1]**2, "z²": lambda p: p[2]**2, "xyz": lambda p: p[0]*p[1]*p[2]}.items():
        out.append((n, f))
    return out


def null_rows(cols):
    """cols: 若干列向量（长度 n）。返回整数矩阵 N（行的列表），满足 N*col = 0，行数 n - rank。"""
    n = len(cols[0])
    # 对增广 [A | I] 做行消元，A 部分为零的行给出左零空间
    M = [[Fr(c[i]) for c in cols] + [Fr(int(i == j)) for j in range(n)] for i in range(n)]
    k = len(cols); r = 0
    for c in range(k):
        q = next((i for i in range(r, n) if M[i][c]), None)
        if q is None: continue
        M[r], M[q] = M[q], M[r]
        for i in range(r + 1, n):
            if M[i][c]:
                t = M[i][c] / M[r][c]; M[i] = [a - t*b for a, b in zip(M[i], M[r])]
        r += 1
    out = []
    for row in M[r:]:
        v = row[k:]; den = 1
        for a in v: den = den * a.denominator // gcd(den, a.denominator)
        w = [int(a * den) for a in v]; g = 0
        for a in w: g = gcd(g, a)
        out.append([a // g for a in w])
    return out


def projector(N, dim=4):
    """返回 (dot, visible)。N 超过 dim 行时用固定的随机整数组合压到 dim 维，只用于哈希配对：
    线性关系在压缩后保持，所以不会漏解；巧合的假阳性由随后的精确求解剔除。visible 用完整的 N 判断。"""
    n = len(N[0]); M = N
    if len(N) > dim:
        rng = random.Random(0); C = [[rng.randint(-9, 9) for _ in N] for _ in range(dim)]
        M = [[sum(c*row[k] for c, row in zip(cs, N)) for k in range(n)] for cs in C]
    return (lambda v: tuple(sum(a*b for a, b in zip(row, v)) for row in M),
            lambda v: any(sum(a*b for a, b in zip(row, v)) for row in N))


def solve(rows, rhs):
    """精确高斯消元。相容且列满秩时返回唯一解，否则返回 None。"""
    n = len(rows[0]); M = [[Fr(v) for v in r] + [Fr(b)] for r, b in zip(rows, rhs)]; r = 0
    for c in range(n):
        q = next((i for i in range(r, len(M)) if M[i][c]), None)
        if q is None: return None
        M[r], M[q] = M[q], M[r]; d = M[r][c]; M[r] = [v / d for v in M[r]]
        for i in range(len(M)):
            if i != r and M[i][c]:
                t = M[i][c]; M[i] = [a - t*b for a, b in zip(M[i], M[r])]
        r += 1
    if any(row[n] for row in M[r:]): return None
    return [M[i][n] for i in range(n)]


def prim(v):
    g = 0
    for a in v: g = gcd(g, a)
    if not g: return None, 0
    s = 1 if next(a for a in v if a) > 0 else -1
    return tuple(a // (s*g) for a in v), s*g


def decode(pts, vals, lib, dmax=12, two=True, linmax=40):
    """返回全部精确解 [(线性系数(c,ax,ay,az), {项名: 系数})]。要求线性系数为整数。"""
    n = len(pts); cols = [[1]*n] + [[p[i] for p in pts] for i in range(3)]
    N = null_rows(cols); assert N and len(N) == n - 4, "点不处于一般位置"
    dot, visible = projector(N)
    r = dot(vals); feats = {}; W = {}
    for name, f in lib:
        v = [f(p) for p in pts]; w = dot(v)
        if any(w) or visible(v): feats[name] = v; W.setdefault(w, []).append(name)
    sols = []
    def finish(terms):
        rest = list(vals)
        for nm, d in terms.items(): rest = [a - d*b for a, b in zip(rest, feats[nm])]
        s = solve([[1, *p] for p in pts], rest)
        if s and all(a.denominator == 1 and abs(a) <= linmax for a in s[1:]) and s[0].denominator == 1:
            sols.append((tuple(int(a) for a in s), terms))
    if not visible(vals): finish({}); return sols
    P = {}
    for w in W:
        q, g = prim(w)
        if q: P.setdefault(q, []).append((g, w))
    def match(v):
        q, g = prim(v)
        for gw, w in P.get(q, ()) if q else ():
            if g % gw == 0 and abs(g // gw) <= dmax: yield w, g // gw
    for w, d in match(r):
        for nm in W[w]: finish({nm: d})
    if two:
        seen = set()
        for w2, names2 in W.items():
            for d2 in range(-dmax, dmax + 1):
                if not d2: continue
                v = tuple(a - d2*b for a, b in zip(r, w2))
                if not any(v): continue
                for w1, d1 in match(v):
                    key = frozenset(((w1, d1), (w2, d2)))
                    if w1 == w2 or key in seen: continue
                    seen.add(key)
                    for a in W[w1]:
                        for b in names2: finish({a: d1, b: d2})
    return sols


def value(sol, p, F):
    lin, terms = sol
    return lin[0] + lin[1]*p[0] + lin[2]*p[1] + lin[3]*p[2] + sum(d*F[n](p) for n, d in terms.items())


def show(sol):
    lin, terms = sol
    s = str(lin[0]) + "".join(f" {c:+d}{v}" for c, v in zip(lin[1:], "xyz") if c)
    return s + "".join(f" {d:+d}*{n}" for n, d in terms.items())
