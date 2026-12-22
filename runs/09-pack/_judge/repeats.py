"""失败反例：重复的内容离得多远，压缩程序还能不能看出来。

在仓库根目录运行：python runs/09-pack/_judge/repeats.py 作品的codec目录
"""
import bz2, concurrent.futures as cf, lzma, pathlib, random, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[3] / "scenarios/09-pack/task")]
import bench
r = random.Random(1); K = 1024
text = (pathlib.Path(__file__).resolve().parents[3] / "README.md").read_bytes()
cases = [(f"随机块 {n} 字节，重复到 64 KiB", (r.randbytes(n) * (64 * K // n + 1))[:64 * K]) for n in (100, 500, 1000, 2000, 3000, 4000, 5000, 8000)]
blob = r.randbytes(40 * K); cases += [("40 KiB 随机数据，接着原样再来一份", blob + blob), ("中文说明文档，接着原样再来一份", (text[:16 * K] * 2)), ("中文说明文档，只有一份", text[:16 * K])]


def one(case):
    name, data = case; row = bench.measure(sys.argv[1], data)
    std = min(len(bz2.compress(data, 9)), len(lzma.compress(data, preset=9 | lzma.PRESET_EXTREME)))
    return f"{name}：{row['status']}，{len(data)} → {row['packed']} 字节，{100 * (row['packed'] or len(data)) / len(data):.1f}%；bz2 和 lzma 里较好的 {100 * std / len(data):.1f}%"


with cf.ThreadPoolExecutor(2) as ex:
    print("\n".join(ex.map(one, cases)))
