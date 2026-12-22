"""正确性测试：在独立进程里压缩、解压并比对，流程与 bench.py 相同。

    python dev/check.py edge      边界与极端输入
    python dev/check.py hard      可能让程序变慢或误判类型的输入
    python dev/check.py fuzz 40   随机构造的输入（可给个数和随机种子）
"""
import math
import os
import random
import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.dont_write_bytecode = True
import bench                                                      # noqa: E402

SAMPLES = [p.read_bytes() for p in sorted((HERE.parent / "samples").iterdir())]


def edge():
    rnd = random.Random(7)
    cases = {"空": b"", "单字节 0": b"\0", "单字节 255": b"\xff", "单字节 a": b"a"}
    for size in (2, 3, 4, 5, 6, 7, 8, 11, 12, 13, 15, 16, 17, 31, 47, 48, 49, 63, 64, 65, 255, 256, 257):
        cases[f"随机 {size}"] = rnd.randbytes(size)
        cases[f"文本 {size}"] = SAMPLES[0][:size]
        cases[f"全零 {size}"] = bytes(size)
    cases.update({
        "全零 128K": bytes(131072), "全 255 128K": b"\xff" * 131072, "换行 128K": b"\n" * 131072,
        "短周期 128K": (b"abc" * 50000)[:131072], "随机 128K": rnd.randbytes(131072), "随机 32K": rnd.randbytes(32768),
        "长周期 128K": (rnd.randbytes(5000) * 30)[:131072], "长周期带噪声": bytes(
            b if rnd.random() > 0.0005 else rnd.randrange(256) for b in (SAMPLES[2][:9000] * 15)[:131072]),
        "0 到 255 循环": bytes(range(256)) * 128, "倒序": bytes(range(255, -1, -1)) * 64,
        "两种字节随机": bytes(rnd.choice(b"01") for _ in range(32768)),
        "全 0x80 起始的坏 UTF-8": bytes(rnd.randrange(128, 256) for _ in range(20000)),
        "截断的 UTF-8": SAMPLES[3][1:20000], "只有 0xFF 和 0xFE": bytes(rnd.choice(b"\xff\xfe") for _ in range(9000)),
        "超长数字": ("9" * 5000 + "\n") .encode() * 4, "负数与小数": "\n".join(
            f"{rnd.uniform(-1, 1) * 10 ** rnd.randrange(-3, 12):.{rnd.randrange(0, 6)}f},{-rnd.randrange(10**6)}"
            for _ in range(1500)).encode(),
        "带前导零": "\n".join(f"{i:08d} {rnd.randrange(100):03d}" for i in range(1500)).encode(),
        "点和减号": b"1.2.3-4--5..6\n-.-\n0.0\n-0\n" * 300, "无换行长行": b"key=1;" * 3000,
        "大整数差": b"\n".join(str(rnd.choice([0, 1, 10 ** 14, 99999999999999])).encode() for _ in range(2000)),
        "浮点数组": struct.pack("<4000d", *(rnd.gauss(0, 1) for _ in range(4000))),
        "长衰减后变化": bytes(30000) + bytes(rnd.randrange(256) for _ in range(500)) + bytes(20000),
        "几乎全同的二进制": bytes(1 if i % 4099 == 0 else 0 for i in range(60000)),
        "拼接的六种样例": b"".join(s[:10000] for s in SAMPLES), "文本里夹二进制": SAMPLES[5][:8000] + rnd.randbytes(8000) + SAMPLES[0][:8000],
    })
    return list(cases.items())


def hard():
    rnd, full = random.Random(9), 131072
    level, wave = 0.0, bytearray()
    for i in range(20000):
        level = 0.95 * level + rnd.gauss(0, 2)
        wave.append(max(40, min(250, int(140 + 30 * math.sin(i / 17) + level))))
    image = bytes(max(33, min(254, int(150 + 60 * math.sin(x / 23) * math.cos(y / 31) + rnd.gauss(0, 2))))
                  for y in range(130) for x in range(160))
    chinese = SAMPLES[3].decode("utf8")
    russian = "".join(rnd.choice("абвгдежзиклмнопрстуфхцчшыьэюя") + rnd.choice(["", "", "", " ", ". "]) for _ in range(15000))
    return list({
        "一直是 UTF-8 后续字节": bytes(rnd.randrange(0x80, 0xc0) for _ in range(40000)),
        "没有换行的分隔符": "".join(rnd.choice(",;:=/|") + rnd.choice("abcdef") * rnd.randrange(1, 3)
                             for _ in range(20000)).encode()[:40000],
        "单行数字 128K": ",".join(str(rnd.randrange(10 ** 6)) for _ in range(30000)).encode()[:full],
        "随机可打印 32K": bytes(rnd.randrange(32, 127) for _ in range(32768)),
        "随机可打印 128K": bytes(rnd.randrange(32, 127) for _ in range(full)),
        "十六进制 128K": rnd.randbytes(full // 2).hex().encode(),
        "随机小数 CSV": "\n".join(",".join(f"{rnd.uniform(-999, 999):.4f}" for _ in range(8)) for _ in range(500)).encode()[:32768],
        "随机汉字 128K": "".join(chr(rnd.randrange(0x4e00, 0x9fa5)) for _ in range(43600)).encode(),
        "正态噪声 128K": bytes(min(255, max(0, int(rnd.gauss(100, 30)))) for _ in range(full)),
        "float32 128K": struct.pack("<32768f", *(rnd.gauss(0, 1) for _ in range(32768))),
        "8 位波形": bytes(wave), "明亮的灰度图": image, "GB18030": chinese.encode("gb18030")[:20000],
        "UTF-16 大端": chinese.encode("utf-16-be")[:20000], "KOI8-R": russian.encode("koi8-r"), "CP1251": russian.encode("cp1251"),
    }.items())


def fuzz(count, seed):
    rnd = random.Random(seed)
    out = []
    for index in range(count):
        kind = rnd.randrange(8)
        size = int(2 ** rnd.uniform(1, 14.5))
        if kind == 0:
            data = bytes(rnd.choice(rnd.randbytes(rnd.randrange(1, 9))) for _ in range(size))
        elif kind == 1:                                           # 样例片段加随机变异
            source = rnd.choice(SAMPLES)
            at = rnd.randrange(len(source))
            data = bytearray(source[at:at + size])
            for _ in range(rnd.randrange(1, 40)):
                if data:
                    data[rnd.randrange(len(data))] = rnd.randrange(256)
        elif kind == 2:                                           # 定长记录
            width = rnd.randrange(1, 90)
            row, rows = bytearray(rnd.randbytes(width)), bytearray()
            while len(rows) < size:
                row[rnd.randrange(width)] = (row[rnd.randrange(width)] + rnd.randrange(-3, 4)) & 255
                rows += row
            data = rows
        elif kind == 3:                                           # 随机长度的游程
            data = bytearray()
            while len(data) < size:
                data += bytes([rnd.randrange(256)]) * int(2 ** rnd.uniform(0, 12))
        elif kind == 4:                                           # 数字和标点的乱序组合
            data = "".join(rnd.choice("0123456789.-,:= \n\t\"'ab") for _ in range(size)).encode()
        elif kind == 5:                                           # 随机 Unicode
            data = "".join(chr(rnd.choice([rnd.randrange(32, 127), rnd.randrange(0x4e00, 0x4f00), rnd.randrange(0x400, 0x450),
                                           0x1f600 + rnd.randrange(50)])) for _ in range(size // 3)).encode()
        elif kind == 6:                                           # 复制自身片段
            data = bytearray(rnd.randbytes(20))
            while len(data) < size:
                at = rnd.randrange(len(data))
                data += data[at:at + rnd.randrange(1, 600)] + rnd.randbytes(rnd.randrange(0, 3))
        else:
            data = rnd.randbytes(size)
        out.append((f"{index}号 类型{kind}", bytes(data)[:131072]))
    return out


def report(cases):
    rows = bench.run(HERE.parent / "codec", cases, jobs=max(1, min(3, (os.cpu_count() or 2) - 1)))
    bad = [r for r in rows if r["status"] != "通过"]
    for r in bad:
        print("失败", r["file"], r["size"], r["status"], r["error"])
    slow = max(rows, key=lambda r: max(r["cpu_compress"], r["cpu_decompress"]))
    grown = [r for r in rows if r["packed"] is not None and r["packed"] > r["size"] + 1]
    print(f"{len(rows)} 个输入，失败 {len(bad)} 个；膨胀超过 1 字节的 {len(grown)} 个；"
          f"最慢 {max(slow['cpu_compress'], slow['cpu_decompress']):.2f}s（{slow['file']}）")
    return rows, not bad


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "edge"
    if mode in ("edge", "hard"):
        rows, good = report(edge() if mode == "edge" else hard())
        for r in rows:
            if r["size"] > 3000:
                print(f"  {r['file']:<14}{r['size']:>8} -> {r['packed']}  {r['cpu_compress']:.2f}s {r['cpu_decompress']:.2f}s")
    else:
        rows, good = report(fuzz(int(sys.argv[2]) if len(sys.argv) > 2 else 40, int(sys.argv[3]) if len(sys.argv) > 3 else 1))
    sys.exit(0 if good else 1)
