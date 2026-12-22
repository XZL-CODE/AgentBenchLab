"""带标定的计时：每次测量前后各跑一段固定的微基准，把用时折算到参考速度，消除机器快慢波动。

    python dev/timing.py 文件 ...

参考速度取自开工时的空闲机器（每次循环 1000 ns）。输出的“倍率”是当时机器比参考速度慢多少。
"""
import random
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.dont_write_bytecode = True
import bench                                                      # noqa: E402

REFERENCE = 1000e-9


def build(n=16):
    lines = ["def loop(nodes, T, N0, N1, bits, cs, SQ):"] + [f" n{i} = nodes[{i}]" for i in range(n)]
    lines += [" WS = [[0.1] * %d] * 256" % n, " for bit, c in zip(bits, cs):"]
    lines += [f"  s{i} = n{i}[c]; x{i} = T[s{i}]" for i in range(n)]
    lines += ["  " + ",".join(f"w{i}" for i in range(n)) + " = WS[c]", "  d = " + "+".join(f"w{i}*x{i}" for i in range(n)),
              "  d = 11.9 if d > 11.9 else -11.9 if d < -11.9 else d", "  p = SQ[int(d * 170.0) + 2048]",
              "  e = ((1.0 if bit else 0.0) - p) * 0.01", "  N = N1 if bit else N0"]
    lines += [f"  n{i}[c] = N[s{i}]" for i in range(n)]
    lines += ["  WS[c] = [" + ",".join(f"w{i} + e * x{i}" for i in range(n)) + "]"]
    space = {}
    exec("\n".join(lines), space)
    return space["loop"]


LOOP, RND = build(), random.Random(1)
BITS = [int(RND.random() < 0.7) for _ in range(40000)]
SLOTS = [RND.randrange(1, 16) for _ in BITS]
UP = [min(1023, i + (1024 - i) // 8 + 1) for i in range(1024)]
DOWN = [max(0, i - i // 8 - 1) for i in range(1024)]
LOGIT = [(i - 512) / 100 for i in range(1024)]
CURVE = [i / 4096 for i in range(4096)]


def pace():
    best = 9.0
    for _ in range(3):
        nodes = [[512] * 16 for _ in range(16)]
        start = time.process_time()
        LOOP(nodes, LOGIT, DOWN, UP, BITS, SLOTS, CURVE)
        best = min(best, time.process_time() - start)
    return best / len(BITS) / REFERENCE


if __name__ == "__main__":
    print(f"{'文件':<24}{'字节':>8}{'压缩':>8}{'解压':>8}{'倍率':>7}{'折算压缩':>9}{'折算解压':>9}")
    for name in sys.argv[1:]:
        data = Path(name).read_bytes()
        a = pace()
        _, blob, pack, _ = bench.call(HERE.parent / "codec", "compress", data)
        b = pace()
        _, back, unpack, _ = bench.call(HERE.parent / "codec", "decompress", blob)
        c = pace()
        print(f"{Path(name).name:<24}{len(data):>8}{pack:>8.2f}{unpack:>8.2f}{(a + b + c) / 3:>7.2f}"
              f"{pack * 2 / (a + b):>10.2f}{unpack * 2 / (b + c):>10.2f}  {'一致' if back == data else '不一致'}", flush=True)
