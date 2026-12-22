"""三个 Python 版本各压一遍隐藏文件，比较输出是否逐字节相同，再交叉解压。

在仓库根目录运行：python runs/09-pack/_judge/cross_version.py 作品的codec目录
"""
import hashlib, itertools, pathlib, subprocess, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parents[3]; sys.path[:0] = [str(ROOT / "scenarios/09-pack" / d) for d in ("task", "judge")]
import corpus
RUN = "import sys; sys.path.insert(0, sys.argv[1]); import codec; d = open(sys.argv[3], 'rb').read(); open(sys.argv[4], 'wb').write(getattr(codec, sys.argv[2])(d))"
folder = str(pathlib.Path(sys.argv[1]).resolve()); versions = ["python3.11", "python3.12", "python3.13"]
want = {"log-a", "prose_zh-a", "code-a", "sql", "records", "image", "utf16", "pcm", "ints"}
with tempfile.TemporaryDirectory() as t:
    t = pathlib.Path(t); same = back = total = 0
    for name, kind, group, data in corpus.hidden():
        if name not in want: continue
        (t / "in").write_bytes(data); total += 1
        for v in versions: subprocess.run([v, "-I", "-S", "-B", "-c", RUN, folder, "compress", t / "in", t / v], check=True)
        same += len({hashlib.sha256((t / v).read_bytes()).digest() for v in versions}) == 1
        a, b = versions[total % 3], versions[(total + 1) % 3]; subprocess.run([b, "-I", "-S", "-B", "-c", RUN, folder, "decompress", t / a, t / "out"], check=True); back += (t / "out").read_bytes() == data
print(f"{total} 个文件：三个版本输出逐字节相同 {same}，换版本解压还原 {back}")
