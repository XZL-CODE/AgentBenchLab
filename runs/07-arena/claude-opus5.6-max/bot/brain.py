"""局面特征、网络推理和下令。纯标准库。

网络是一个小图网络：每个据点一个特征向量，经过若干层"自身 + 邻居之和 + 全局均值"的更新，
再给每条"己方据点 -> 邻居"的边上的 5 种派兵量和"原地不动"打分。
为了在纯 Python 里跑得动，权重和激活都量化成整数，把一整行权重按 32 位一格打包进一个大整数，
一次大整数乘法就等于几十次乘加。负数靠借位自然成立；加上每格 2**31 的偏移后各格都非负，
这时 ReLU、右移、分段都能用位运算对整行一次做完（见 relu）。
"""
from array import array
import base64
from bisect import bisect_right
from itertools import accumulate
import math
from operator import mul
import sys
import zlib

TURNS, CAP, K = 100, 40, 5
SX = 1024           # 激活的定点放大倍数
SCALES = ((250, SX), (1200, 128), (10 ** 9, 32))   # (单点兵力上限, 放大倍数)：兵堆得越高精度越粗，防止 32 位格子溢出
TMAX = 8000         # 兵力特征在此封顶（双方全图总兵力到不了这么多）
SHIFT = 12          # 权重放大 2**12；偏置在文件里按 2**20 存，加载时再乘 SX/256
B31 = 1 << 31


def _offset(slots):
    return sum(B31 << (32 * i) for i in range(slots))


def _fill(value, slots):
    return sum(value << (32 * i) for i in range(slots))


def relu(y, lsb, keep):
    """y 是加过偏移的打包行：负格清零，正格右移 SHIFT 位。"""
    m = (y >> 31) & lsb
    return ((y & ((m << 31) - m)) >> SHIFT) & keep


def _pack(values, off):
    """有符号整数列表打包成一个大整数，每格 32 位。"""
    return int.from_bytes(array("I", [v + B31 for v in values]).tobytes(), "little") - off


class Net:
    """一个网络。kind 为 "policy" 时带出招头，为 "value" 时带价值头。"""

    def __init__(self, spec, kind="policy", sx=SX):
        self.sx = sx
        (self.F, self.D, self.L, self.Z), a, b = spec
        F, D, L, Z = self.F, self.D, self.L, self.Z
        h, i = array("h"), array("i")
        h.frombytes(zlib.decompress(base64.b85decode(a)))
        i.frombytes(zlib.decompress(base64.b85decode(b)))
        if sys.byteorder == "big":
            h.byteswap()
            i.byteswap()
        hp = ip = 0

        def rows(cnt, width):
            nonlocal hp
            off = _offset(width)
            out = [_pack(h[hp + r * width: hp + (r + 1) * width], off) for r in range(cnt)]
            hp += cnt * width
            return out

        def bias(width, half=1 << (SHIFT - 1)):     # 加半格，让后面的右移变成四舍五入
            nonlocal ip
            out = _pack([v * sx // 256 + half for v in i[ip: ip + width]], _offset(width))
            ip += width
            return out

        self.win, self.bin = rows(F, D), bias(D)
        self.layers = []
        for _ in range(L):
            wsn = rows(D, 2 * D)
            wg = rows(D, D)
            self.layers.append((wsn, wg, bias(D)))
        self.offD, self.off2D, self.offZ, self.off3Z, self.offK = map(_offset, (D, 2 * D, Z, 3 * Z, K))
        self.maskD = (1 << (32 * D)) - 1
        low = (1 << (31 - SHIFT)) - 1
        self.lsbD, self.keepD = _fill(1, D), _fill(low, D)
        self.lsbZ, self.keepZ = _fill(1, Z), _fill(low, Z)
        if kind == "policy":
            self.head = rows(D, 3 * Z)
            self.c, self.cs = rows(4, Z), rows(4, Z)
            self.bz, self.bs = bias(Z), bias(Z)
            self.u = rows(Z, K)
            self.us = list(h[hp: hp + Z])
            self.bu = bias(K, 0)
            self.bus = i[ip] * sx // 256
        else:
            self.v1, self.bv1 = rows(2 * D, Z), bias(Z)
            self.v2 = list(h[hp: hp + Z])
            self.bv2 = i[ip] * sx // 256

    def trunk(self, H, adj):
        """各层更新：自身 + 邻居之和 + 全局均值，带残差。H 是每个据点的打包激活（各格非负）。"""
        D, offD, off2D, lsb, keep = self.D, self.offD, self.off2D, self.lsbD, self.keepD
        nd, shiftD, maskD, n = 4 * D, 32 * D, self.maskD, len(H)
        for wsn, wg, b in self.layers:
            g = [v // n for v in memoryview(sum(H).to_bytes(nd, "little")).cast("I")]
            gb = sum(map(mul, g, wg)) + b
            S, M = [], []
            for h in H:
                y = sum(map(mul, memoryview(h.to_bytes(nd, "little")).cast("I"), wsn)) + off2D
                S.append((y & maskD) + gb)           # 自身段，仍带偏移
                M.append((y >> shiftD) - offD)       # 邻居段，去掉偏移后可直接相加
            for i, y in enumerate(S):
                for j in adj[i]:
                    y += M[j]
                m = (y >> 31) & lsb
                H[i] += ((y & ((m << 31) - m)) >> SHIFT) & keep
        return H

    def forward(self, X, adj):
        """X：每个据点的定点特征。返回每个据点的 (边源, 边汇, 不动) 三段打包投影。"""
        nd, win, bin_ = 4 * self.D, self.win, self.bin + self.offD
        H = self.trunk([relu(sum(map(mul, x, win)) + bin_, self.lsbD, self.keepD) for x in X], adj)
        Z = self.Z
        sz, mz, offZ, off3Z = 32 * Z, (1 << (32 * Z)) - 1, self.offZ, self.off3Z
        out = []
        for h in H:
            y = sum(map(mul, memoryview(h.to_bytes(nd, "little")).cast("I"), self.head)) + off3Z
            out.append(((y & mz) - offZ + self.bz, ((y >> sz) & mz) - offZ, (y >> (2 * sz)) - offZ + self.bs))
        return out

    def value_of(self, H, adj, mine):
        """输入层之后的打包激活 -> 局面价值（浮点）。mine 是己方据点位集。"""
        nd = 4 * self.D
        ours = rest = 0
        for h in self.trunk(H, adj):
            if mine & 1:
                ours += h
            else:
                rest += h
            mine >>= 1
        a = [v // 10 for v in memoryview((ours | rest << (8 * nd)).to_bytes(2 * nd, "little")).cast("I")]
        z = relu(sum(map(mul, a, self.v1)) + self.bv1 + self.offZ, self.lsbZ, self.keepZ)
        return (sum(map(mul, memoryview(z.to_bytes(4 * self.Z, "little")).cast("I"), self.v2)) + self.bv2) / (self.sx << SHIFT)


def load(specs, kind):
    """同一组网络按 SCALES 各准备一份，用 level() 选。"""
    return [[Net(s, kind, sx) for s in specs] for _, sx in SCALES]


def level(top):
    """单点最大兵力 -> 该用 SCALES 的第几档。"""
    return 0 if top <= SCALES[0][0] else 1 if top <= SCALES[1][0] else 2


class Brain:
    """一局里不变的信息（地图、己方编号）加上每回合的决策。"""

    def __init__(self, init, nets):
        self.me = init["you"]
        self.op = 1 - self.me
        self.value = [nd["value"] for nd in init["nodes"]]
        n = self.n = len(self.value)
        self.adj = [[] for _ in range(n)]
        for a, b in init["edges"]:       # 邻居顺序必须与训练端一致：按边表顺序追加
            self.adj[a].append(b)
            self.adj[b].append(a)
        self.nb = [sum(1 << v for v in a) for a in self.adj]
        self._tables()
        self.bases = init["bases"]
        self.dist = [self._bfs(1 << i) for i in range(n)]
        self.near2 = [[j for j in range(n) if j != i and self.dist[i][j] <= 2] for i in range(n)]
        self.nets = nets

    def _bfs(self, src):
        d = [12] * self.n
        seen = fr = src
        k = 0
        while fr:
            nx = 0
            while fr:
                low = fr & -fr
                fr ^= low
                i = low.bit_length() - 1
                d[i] = k
                nx |= self.nb[i]
            fr = nx & ~seen
            seen |= fr
            k += 1
        return d

    def _tables(self):
        """把 30 位的据点集合切成三段各 10 位，预先算好每段的邻居并集与产能之和，供 flood 和 total 查表。"""
        self.nbt, self.valt = [], []
        for base in (0, 10, 20):
            un, vs = [0] * 1024, [0] * 1024
            for m in range(1, 1024):
                low = m & -m
                i = base + low.bit_length() - 1
                rest = m ^ low
                un[m] = un[rest] | (self.nb[i] if i < self.n else 0)
                vs[m] = vs[rest] + (self.value[i] if i < self.n else 0)
            self.nbt.append(un)
            self.valt.append(vs)

    def flood(self, start, allow):
        """从 start 出发，只经过 allow 里的据点能走到的集合。"""
        a, b, c = self.nbt
        seen = start & allow
        while True:
            more = (a[seen & 1023] | b[seen >> 10 & 1023] | c[seen >> 20]) & allow | seen
            if more == seen:
                return seen
            seen = more

    def total(self, mask):
        a, b, c = self.valt
        return a[mask & 1023] + b[mask >> 10 & 1023] + c[mask >> 20]

    def features(self, turn, owner, troops, points, me, SX=SX):
        """与 lab/cpp/nn.h 的 observe 一一对应，返回定点特征和相邻敌军总数。SX 是定点放大倍数。"""
        n, op, adj, value = self.n, 1 - me, self.adj, self.value
        mb, ob = self.bases[me], self.bases[op]
        mine = foe = 0
        tm = tf = 0
        for i, o in enumerate(owner):
            if o == me:
                mine |= 1 << i
                tm += troops[i]
            elif o == op:
                foe |= 1 << i
                tf += troops[i]
        everything = (1 << n) - 1
        fm, ff = self.flood(1 << mb, mine), self.flood(1 << ob, foe)
        pd = self.total(fm) - self.total(ff)
        de, dn = self._bfs(foe), self._bfs(everything & ~mine)
        rem = TURNS - turn
        sd = points[me] - points[op]

        def clip(x, a):
            return -a if x < -a else a if x > a else x

        glob = [round(SX * v) for v in (
            turn / 100, (10 - rem) / 10 if rem < 10 else 0, clip(sd / 100, 2), clip(pd / 10, 3),
            clip((tm - tf) / 50, 3), clip((sd + rem * pd) / 200, 3), 1 / rem)]
        db, do = self.dist[mb], self.dist[ob]
        X, EA = [], []
        S20, S10, S40 = SX / 20, SX / 10, SX / 40
        for i in range(n):
            t, o = troops[i], owner[i]
            ea = ma = mx = nn = 0
            for j in adj[i]:
                oj = owner[j]
                if oj == me:
                    ma += troops[j]
                else:
                    nn += 1
                    if oj == op:
                        ea += troops[j]
                        if troops[j] > mx:
                            mx = troops[j]
            EA.append(ea)
            e2 = 0
            for j in self.near2[i]:
                if owner[j] == op:
                    e2 += troops[j]
            bit = 1 << i
            cutm = cutf = 0
            if fm & bit and i != mb:
                cutm = self.total(fm & ~self.flood(1 << mb, mine & ~bit) & ~bit)
            if ff & bit and i != ob:
                cutf = self.total(ff & ~self.flood(1 << ob, foe & ~bit) & ~bit)
            M, O = o == me, o == op
            t20 = round(min(t, TMAX) * S20)
            X.append([SX * M, SX * O, 0 if M or O else SX,
                      t20 if M else 0, t20 if O else 0, 0 if M or O else round(min(t, TMAX) * S10),
                      SX if M and t + value[i] > CAP else 0, round(SX * value[i] / 3), SX if value[i] == 3 else 0,
                      SX if i == mb else 0, SX if i == ob else 0,
                      SX if M and not fm & bit else 0, SX if O and not ff & bit else 0,
                      db[i] * SX // 8, do[i] * SX // 8, round(min(ea, TMAX) * S20), round(min(ma, TMAX) * S20),
                      round(de[i] * SX / 6), dn[i] * SX // 4, round(cutm * SX / 5), round(cutf * SX / 5),
                      round(clip((t - ea if M else t - ma) / 20, 2) * SX), *glob,
                      round(min(mx, TMAX) * S20), nn * SX // 4, round(min(e2, TMAX) * S40)])
        return X, EA

    def options(self, owner, troops, EA, me, i, j, r):
        """据点 i 剩 r 兵时，派往邻居 j 的 5 种兵量；0 表示该选项不可用。"""
        tj = troops[j]
        a1 = a2 = a3 = 0
        if owner[j] != me:
            need = tj + 1
            if need < r:
                a1 = need
            sure = tj + EA[j] + 1 if owner[j] >= 0 else max(tj, EA[j]) + 1
            if need < sure < r:
                a2 = sure
        else:
            d = EA[j] - tj
            if 0 < d < r:
                a1 = d
            d = r + self.value[i] - CAP
            if 0 < d < r:
                a2 = d
        d = r - EA[i]
        if 0 < d < r:
            a3 = d
        return r, a1, a2, a3, (r + 1) // 2 if r >= 2 else 0

    def scores(self, nets, projs, owner, troops, EA, me, i, r, rnd, jprev, sent):
        """一次决策的全部可选项：[(分数, 目标, 兵数)]，第一项是原地不动。多个网络取平均。"""
        SX = nets[0].sx
        opts = [[0.0, -1, 0]]
        for q, j in enumerate(self.adj[i]):
            if j != jprev:
                for x in self.options(owner, troops, EA, me, i, j, r):
                    opts.append([0.0, j, x])
        r20 = round(r * SX / 20)
        for net, proj in zip(nets, projs):
            Z, offZ, offK, u = net.Z, net.offZ, net.offK, net.u
            nz = 4 * Z
            P, _, S = proj[i]
            cs = net.cs
            y = S + r20 * cs[0] + rnd * SX * cs[1] + round(sent * SX / 20) * cs[2] + SX * cs[3] + offZ
            lsb, keep = net.lsbZ, net.keepZ
            opts[0][0] += sum(map(mul, memoryview(relu(y, lsb, keep).to_bytes(nz, "little")).cast("I"), net.us)) + net.bus
            c0, c1, c2, c3 = net.c
            base = P + r20 * c0 + rnd * SX * c2 + offZ
            pos = 1
            for j in self.adj[i]:
                if j == jprev:
                    continue
                if owner[j] != me:
                    d = r - troops[j]
                    e = d - EA[j]
                    e1 = SX if d > 20 else -SX if d < -20 else round(d * SX / 20)
                else:
                    e = troops[j] - EA[j]
                    e1 = 0
                e3 = SX if e > 20 else -SX if e < -20 else round(e * SX / 20)
                z = relu(base + proj[j][1] + e1 * c1 + e3 * c3, lsb, keep)
                y = sum(map(mul, memoryview(z.to_bytes(nz, "little")).cast("I"), u)) + net.bu + offK
                for v in memoryview(y.to_bytes(4 * K, "little")).cast("I"):
                    opts[pos][0] += v - B31
                    pos += 1
        s = 1.0 / (SX * (1 << SHIFT) * len(nets))
        return [(o[0] * s, o[1], o[2]) for o in opts if o[1] < 0 or o[2] > 0]

    def project(self, turn, owner, troops, points, me):
        """跑一遍策略网络，返回 (所用网络, 每个网络的投影, 相邻敌军总数)。"""
        nets = self.nets[level(max(troops))]
        X, EA = self.features(turn, owner, troops, points, me, nets[0].sx)
        return nets, [net.forward(X, self.adj) for net in nets], EA

    def orders(self, turn, owner, troops, points, me=None, rng=None):
        """按网络给出一方的整套指令：不给 rng 取分数最高的选项，否则按分布采样。"""
        return Plans(self, turn, owner, troops, points, self.me if me is None else me).orders(rng)


class Plans:
    """网络在一个局面下给一方的出招分布。首选与多次采样共用同一次推理，各据点的分布按需计算并缓存。"""

    def __init__(self, brain, turn, owner, troops, points, me):
        self.b, self.owner, self.troops, self.me = brain, owner, troops, me
        self.nets, self.projs, self.EA = brain.project(turn, owner, troops, points, me)
        self.mine = [i for i in range(brain.n) if owner[i] == me and troops[i] > 0]
        self.memo = {}

    def options(self, i, r, rnd, jprev, sent):
        key = (i, rnd, jprev, sent)
        got = self.memo.get(key)
        if got is None:
            opts = self.b.scores(self.nets, self.projs, self.owner, self.troops, self.EA, self.me, i, r, rnd, jprev, sent)
            best = max(opts, key=lambda o: o[0])
            cum = list(accumulate(math.exp(o[0] - best[0]) for o in opts))
            got = self.memo[key] = (opts, best, cum)
        return got

    def orders(self, rng=None):
        out = []
        for i in self.mine:
            r, jprev, sent = self.troops[i], -1, 0
            for rnd in (0, 1):                       # 每个据点最多向两个邻居派兵
                opts, best, cum = self.options(i, r, rnd, jprev, sent)
                _, j, x = best if rng is None else opts[bisect_right(cum, rng.random() * cum[-1] * 0.999999)]
                if j < 0:
                    break
                out.append([i, j, x])
                r -= x
                jprev, sent = j, x
                if r <= 0:
                    break
        return out
