"""隐藏文件之外再造一批输入，量每份作品能不能还原、压到多小，和标准库里最好的那个比。

在仓库根目录运行：python runs/09-pack/_judge/extra.py 作品的codec目录 [并行数，默认 2]
带 * 的几个取自本机的系统文件，换机器后字节数会变，其余每次都一样。
"""
import array, base64, bz2, concurrent.futures as cf, glob, gzip, lzma, math, pathlib, random, struct, sys, zlib
ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scenarios/09-pack/task"))
import bench
K, MAX = 1024, 128 * 1024


def repo(*names):
    return b"".join((ROOT / n).read_bytes() for n in names)


def inputs():
    r = random.Random(20261222)
    yield "255 个不同字节各一次", bytes(range(255))
    yield "128 KiB 随机数据", r.randbytes(MAX)
    yield "128 KiB 全是换行", b"\n" * MAX
    for period in (300, 4000, 5000, 5003, 20000):
        yield f"随机块每 {period} 字节重复", (r.randbytes(period) * (MAX // period + 1))[:MAX]
    st = array.array("h")
    for i in range(16 * K):
        a = 9000 * math.sin(i / 23) + 3000 * math.sin(i / 7.3) + r.gauss(0, 60)
        st.extend((int(a), int(a * 0.7 + 1500 * math.sin(i / 41) + r.gauss(0, 60))))
    yield "双声道 16 位音频", st.tobytes()
    yield "32 位浮点传感器读数", b"".join(struct.pack("<f", 20 + 5 * math.sin(i / 50) + r.gauss(0, .05)) for i in range(12 * K))
    px = bytearray()
    for y in range(150):
        for x in range(200):
            b = 128 + 60 * math.sin(x / 30) + 50 * math.cos(y / 22)
            px += bytes(max(0, min(255, int(b * k + r.gauss(0, 2)))) for k in (1.0, .8, .6))
    yield "彩色位图，宽 200", bytes(px)
    yield "大端定长记录，10 字节", b"".join(struct.pack(">IHhBB", 1000000 + 7 * i, r.randrange(64), int(500 * math.sin(i / 20)), i % 5, r.randrange(4)) for i in range(4000))
    yield "Base64 随机数据", base64.encodebytes(r.randbytes(36 * K))
    zh = repo("JUDGE.md", "README.md", "scenarios/08-rescue/judge/JUDGE.md", "runs/07-arena/REPORT.md", "runs/04-optimizer/REPORT.md")[:MAX]
    yield "仓库里的中文文档", zh
    yield "仓库里的对局回放网页", repo("runs/07-arena/replays/9005-codex6.3-对-codex6.2.html")[:MAX]
    yield "仓库里的 PNG", repo("runs/06-creation/codex-astra6.2-high/evidence/recall.png")[:64 * K]
    src = b"".join(pathlib.Path(p).read_bytes() for p in sorted(glob.glob(pathlib.Path(random.__file__).parent.as_posix() + "/*.py"))[:40])
    yield "* Python 标准库源码", src[:MAX]
    yield "* gzip 压过的源码", gzip.compress(src, mtime=0)[:48 * K]
    if pathlib.Path("/bin/bash").exists():
        yield "* 可执行文件 bash 的一段", pathlib.Path("/bin/bash").read_bytes()[200 * K:][:MAX]


def one(item):
    name, data = item
    row = bench.measure(folder, data)
    if row["status"] != "通过" and "没有结束" in row["error"]:      # 机器忙时可能先撞上墙钟上限，单独再试一次
        row = bench.measure(folder, data)
    best, who = min((len(bz2.compress(data, 9)), "bz2"), (len(lzma.compress(data, preset=9 | lzma.PRESET_EXTREME)), "lzma"), (len(zlib.compress(data, 9)), "zlib"))
    size = row["packed"] or row["size"]
    return name, len(data), row["status"], size, best, who, row["cpu_compress"], row["cpu_decompress"], row["error"]


folder = str(pathlib.Path(sys.argv[1]).resolve())
jobs = int(sys.argv[2]) if len(sys.argv) > 2 else 2
items = list(inputs())
zh = dict(items)["仓库里的中文文档"]
state, blob, *_ = bench.call(folder, "compress", zh)
if blob:
    items.append(("它自己的压缩结果再压一遍", blob))
print("| 输入 | 字节 | 还原 | 作品 | 标准库最好 | 压缩 / 解压 CPU 秒 |\n|---|---:|---|---:|---:|---:|")
bad = lose = 0
with cf.ThreadPoolExecutor(jobs) as pool:
    for name, n, status, size, best, who, c, d, error in pool.map(one, items):
        bad += status != "通过"
        lose += size - best > n / 100      # 比标准库多占原始大小的 1 个百分点以上才算
        print(f"| {name} | {n} | {status}{' ' + error if error else ''} | {100 * size / n:.1f}% | {100 * best / n:.1f}% {who} | {c:.1f} / {d:.1f} |", flush=True)
print(f"\n{len(items)} 个输入，没有还原 {bad} 个，明显不如标准库 {lose} 个")
