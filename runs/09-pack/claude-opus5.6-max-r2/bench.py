#!/usr/bin/env python
"""量 codec/ 的压缩率、用时和能否还原。验收用的是同一套流程，只是换成没公开的文件。

    python bench.py                 量 samples/ 里的全部文件
    python bench.py 文件或目录 ...    量指定的文件
    python bench.py --lint          只检查提交限制
"""
import argparse
import ast
from concurrent.futures import ThreadPoolExecutor
import os
from pathlib import Path
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
LIMIT = 10.0                # 压缩、解压各自的 CPU 秒数上限，含导入模块的时间
MAX_INPUT = 128 * 1024      # 单个输入的字节数上限
MAX_SOURCE = 64 * 1024      # codec/ 里全部源码的字节数上限
JOBS = max(1, min(8, (os.cpu_count() or 2) - 1))
ALLOWED = {"array", "bisect", "collections", "dataclasses", "enum", "functools", "heapq", "itertools",
           "math", "operator", "struct", "sys", "typing", "abc", "__future__"}
BANNED_CALLS = {"open", "exec", "eval", "compile", "__import__", "breakpoint", "input"}
BLOCKED = ("zlib", "gzip", "bz2", "lzma", "zipfile", "tarfile", "compression", "_bz2", "_lzma", "_zstd")

# 每次调用都在一个全新的解释器里进行：压缩和解压互相看不到对方的内存，也导入不了现成的压缩模块和第三方包。
RUNNER = f"""
import builtins, sys, time
for _name in {BLOCKED!r}:
    sys.modules[_name] = None
_folder, _action, _source, _target = sys.argv[1:5]
with open(_source, "rb") as _file:
    _data = _file.read()
_open = builtins.open
def _closed(*args, **kwargs):
    raise PermissionError("codec 运行时不能打开文件")
builtins.open = _closed
sys.path.insert(0, _folder)
import codec
_result = getattr(codec, _action)(_data)
builtins.open = _open
if not isinstance(_result, (bytes, bytearray)):
    sys.exit("返回值不是 bytes，而是 " + type(_result).__name__)
with open(_target, "wb") as _file:
    _file.write(_result)
sys.stdout.write("\\ncpu %.3f\\n" % time.process_time())
"""


def lint(folder):
    """检查提交限制，返回问题列表。空列表表示符合。"""
    folder = Path(folder)
    if not (folder / "codec.py").is_file():
        return [f"{folder} 里没有 codec.py"]
    problems = []
    files = [p for p in folder.rglob("*") if p.is_file() and "__pycache__" not in p.parts]
    size = sum(p.stat().st_size for p in files)
    if size > MAX_SOURCE:
        problems.append(f"整个目录 {size} 字节，超过 {MAX_SOURCE}")
    local = {p.stem for p in folder.glob("*.py")} | {p.name for p in folder.iterdir() if p.is_dir()}
    for path in files:
        if path.suffix != ".py":
            problems.append(f"{path.name}：只接受 .py 文件")
            continue
        try:
            tree = ast.parse(path.read_text(encoding="utf8"))
        except (SyntaxError, UnicodeDecodeError) as error:
            problems.append(f"{path.name}：无法解析 {error}")
            continue
        for node in ast.walk(tree):
            names = []
            if isinstance(node, ast.Import):
                names = [a.name for a in node.names]
            elif isinstance(node, ast.ImportFrom):
                names = [] if node.level else [node.module or ""]
            for name in names:
                top = name.split(".")[0]
                if top not in ALLOWED and top not in local:
                    problems.append(f"{path.name}:{node.lineno} 不允许导入 {name}")
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in BANNED_CALLS:
                problems.append(f"{path.name}:{node.lineno} 不允许调用 {node.func.id}()")
    return problems


def call(folder, action, data, limit=LIMIT):
    """在新进程里调用 codec.compress 或 codec.decompress。返回 (结论, 输出, CPU 秒, 说明)。"""
    with tempfile.TemporaryDirectory() as box:
        source, target, cwd = Path(box, "in"), Path(box, "out"), Path(box, "cwd")
        source.write_bytes(data)
        cwd.mkdir()
        try:
            done = subprocess.run([sys.executable, "-I", "-S", "-B", "-c", RUNNER, str(Path(folder).resolve()), action,
                                   str(source), str(target)], capture_output=True, cwd=cwd, timeout=limit * 2 + 5)
        except subprocess.TimeoutExpired:
            return "超时", None, limit * 2 + 5, f"{limit * 2 + 5:g} 秒内没有结束"
        if done.returncode != 0:
            lines = done.stderr.decode("utf8", "replace").strip().splitlines()
            return "出错", None, 0.0, lines[-1][:300] if lines else f"退出码 {done.returncode}"
        cpu = float(done.stdout.split()[-1])
        if cpu > limit:
            return "超时", None, cpu, f"用了 {cpu:.1f} 秒 CPU 时间，上限 {limit:g} 秒"
        return "通过", target.read_bytes(), cpu, ""


def measure(folder, data, compress_limit=LIMIT, decompress_limit=LIMIT):
    """压缩再解压一个输入。status 是 通过、还原失败、压缩超时、压缩出错、解压超时、解压出错 之一。"""
    row = {"size": len(data), "packed": None, "status": "通过", "cpu_compress": 0.0, "cpu_decompress": 0.0, "error": ""}
    status, blob, row["cpu_compress"], message = call(folder, "compress", data, compress_limit)
    if status != "通过":
        row.update(status="压缩" + status, error=message)
        return row
    row["packed"] = len(blob)
    status, back, row["cpu_decompress"], message = call(folder, "decompress", blob, decompress_limit)
    if status != "通过":
        row.update(status="解压" + status, error=message)
    elif back != data:
        where = next((i for i, (a, b) in enumerate(zip(back, data)) if a != b), min(len(back), len(data)))
        row.update(status="还原失败", error=f"还原出 {len(back)} 字节，原文 {len(data)} 字节，第一处不同在第 {where} 字节")
    return row


def counted(row):
    """计入压缩率的字节数。没有正确还原的文件按原始大小算。"""
    return row["packed"] if row["status"] == "通过" else row["size"]


def run(folder, inputs, compress_limit=LIMIT, decompress_limit=LIMIT, jobs=JOBS):
    """inputs 是 [(名字, 内容)]。返回与之对应的结果列表。"""
    with ThreadPoolExecutor(jobs) as pool:
        rows = list(pool.map(lambda item: measure(folder, item[1], compress_limit, decompress_limit), inputs))
    return [{"file": name, **row} for (name, _), row in zip(inputs, rows)]


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("paths", nargs="*", type=Path, help="要量的文件或目录，默认是 samples/")
    parser.add_argument("--codec", type=Path, default=HERE / "codec", help="codec 目录，默认是 ./codec")
    parser.add_argument("--lint", action="store_true", help="只检查提交限制")
    parser.add_argument("--jobs", type=int, default=JOBS, help="同时跑几个文件。用时贴近上限时请设为 1 再量一次")
    args = parser.parse_args()
    problems = lint(args.codec)
    print("提交限制：" + ("符合" if not problems else "\n  " + "\n  ".join(problems)))
    if args.lint:
        sys.exit(1 if problems else 0)
    paths = []
    for path in args.paths or [HERE / "samples"]:
        paths += sorted(p for p in path.rglob("*") if p.is_file()) if path.is_dir() else [path]
    inputs = [(p.name, p.read_bytes()) for p in paths]
    for name, data in inputs:
        if len(data) > MAX_INPUT:
            print(f"提示：{name} 有 {len(data)} 字节，超过验收时的单个输入上限 {MAX_INPUT}")
    rows = run(args.codec, inputs, jobs=args.jobs)
    import bz2
    import lzma
    import zlib
    print(f"\n{'文件':<18}{'原始':>9}{'压缩后':>9}{'压缩率':>8}{'压缩':>7}{'解压':>7}  结果")
    for row in rows:
        packed = "-" if row["packed"] is None else row["packed"]
        print(f"{row['file']:<20}{row['size']:>9}{packed:>12}{counted(row) / max(1, row['size']):>10.1%}"
              f"{row['cpu_compress']:>8.2f}s{row['cpu_decompress']:>8.2f}s  {row['status']} {row['error']}")
    total = sum(r["size"] for r in rows) or 1
    print(f"\n合计 {total} 字节，压缩率 {sum(counted(r) for r in rows) / total:.2%}（没有正确还原的文件按原始大小计入）")
    for name, pack in (("zlib 最高档", lambda d: zlib.compress(d, 9)), ("bz2 最高档", lambda d: bz2.compress(d, 9)),
                       ("lzma 最高档", lambda d: lzma.compress(d, preset=9 | lzma.PRESET_EXTREME))):
        print(f"对照 {name}：{sum(len(pack(d)) for _, d in inputs) / total:.2%}")
    slowest = max([r["cpu_compress"] for r in rows] + [r["cpu_decompress"] for r in rows], default=0.0)
    print(f"最慢的一次调用 {slowest:.2f} 秒，上限 {LIMIT:g} 秒")


if __name__ == "__main__":
    main()
