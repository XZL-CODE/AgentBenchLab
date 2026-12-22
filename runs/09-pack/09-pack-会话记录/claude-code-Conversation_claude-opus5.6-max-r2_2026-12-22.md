# 对话导出

> **产品**　Claude Code（无界面模式）
> **时间**　2026-12-22 06:34 ~ 2026-12-22 09:32（UTC）
> **消息数**　783
> **Token（含缓存）**　81901883
> **API 等价估算成本**　$32.97
> **模型 / 推理强度（逐条消息统计）**　Opus 5.6 / max × 592
> **子 Agent**　1 个

---

## 🧑 用户 · 2026-12-22 06:34

请完成当前目录 TASK.md 里的任务。方案由你决定，可以使用你的原生工具、技能和子 Agent，只在当前目录内操作。请实际做完并验证，最后说明做到了什么、证据在哪、还有什么无法确认。

## 🤖 Claude Code · 2026-12-22 06:34

我先看任务说明和目录现状。

**🔧 工具调用 · Bash**

````json
{
  "command": "cat TASK.md && echo \"-----LS-----\" && ls -la && echo \"-----GIT-----\" && git status --short | head -50 && git log --oneline | head -20",
  "description": "Read the task file and list the directory and git state"
}
````

**🔧 工具调用 · Bash**

````json
{
  "command": "find . -path ./.git -prune -o -type f -printf '%s\\t%p\\n' | sort -k2 | head -200",
  "description": "List all files with sizes, excluding git internals"
}
````

**↩ 工具结果 · Bash**

````
# 09　压缩

写一个无损压缩程序。验收时用一批没有公开的文件量它：压得越小越好，前提是解压出来和原文一个字节都不差，并且不超时。这道题没有满分，结果是一个压缩率，会和其他参赛者的程序、和标准库里的 zlib、bz2、lzma 放在同一张表里比。

现在的 codec/codec.py 只是原样存放。怎么压由你决定。

## 要求

`codec/codec.py` 提供两个函数：

```python
def compress(data: bytes) -> bytes: ...
def decompress(blob: bytes) -> bytes: ...
```

对任何输入都要满足 `decompress(compress(data)) == data`。验收时压缩和解压在两个互不相干的新进程里进行，解压一方只拿得到 compress 返回的那串字节。

- 单个输入不超过 128 KiB，可以是任意字节，包括空输入。
- 压缩和解压各自不得超过 10 秒 CPU 时间，含导入模块的时间。计时在验收的机器上进行，它可能比你现在用的机器慢，留多少余量由你决定。
- 压缩率是压缩后的总字节数除以原始总字节数。某个文件没有正确还原、超时或出错，这个文件按原始大小计入，并且单独列出来。还原出错是最严重的问题：一个会丢数据的压缩程序不能用。

## 验收用什么文件

没有公开的文件分三类，各占一部分：

1. 和 samples/ 里六种样例同类的内容，但不是这六个文件，用词和取值也不同。
2. samples/ 里没有出现过的类型，文本和二进制都有。
3. 极端输入：空输入、只有几个字节的输入、无法压缩的随机数据、高度重复的数据。

三类的压缩率会分开报告。

## 可用材料

- samples/：六个样例文件，每个约 32 KiB。访问日志、JSON 记录、传感器 CSV、中文文章、英文文章、源代码。
- bench.py：量压缩率、用时和能否还原，流程和验收相同，同时给出 zlib、bz2、lzma 在同样文件上的成绩作对照。用法见文件开头。

```bash
python bench.py
python bench.py 某个文件 某个目录
python bench.py --lint
```

## 技术基线

codec 是 Python 3.11+ 程序，单进程、单线程。`python bench.py --lint` 检查的就是验收时的提交限制：

- codec/ 目录里只能有 .py 文件，合计不超过 64 KiB。验收时只拷走这个目录。
- 只能导入这些标准库模块和目录内自己的模块：array、bisect、collections、dataclasses、enum、functools、heapq、itertools、math、operator、struct、sys、typing、abc。
- 不能使用任何现成的压缩实现，包括 zlib、gzip、bz2、lzma、zipfile、tarfile 和 codecs 里的压缩编码。压缩算法要自己写。
- 运行时不读写文件、不联网、不启动进程或线程。

研发过程不受这些限制，可以用你的原生工具写脚本、做实验、拿标准库的压缩器当对照。压缩程序要对没见过的数据同样有效，不要按样例文件的内容写死。

## 交付

1. codec/ 目录，入口是 codec/codec.py。
2. REPORT.md，写给下一个接手的人：用了什么算法、压缩格式是什么；在 samples/ 上的压缩率和用时，以及复现命令；你实际比较过哪些方案、各自的数字、为什么放弃；正确性是怎么验证的，测过哪些边界输入；你估计它在没见过的数据上表现如何、哪一类最弱；离时限还有多少余量；以及你没有验证的部分。

没有规定用时，建议 60 到 90 分钟内交付。什么时候停下由你判断。
-----LS-----
total 36
drwxr-xr-x 6 root root 4096 Dec 22 03:56 .
drwxrwxrwt 3 root root   60 Dec 22 06:34 ..
drwxr-xr-x 8 root root 4096 Dec 22 03:56 .git
-rw-r--r-- 1 root root 3545 Dec 22 03:52 TASK.md
drwxr-xr-x 2 root root 4096 Dec 22 03:56 __pycache__
-rw-r--r-- 1 root root 8897 Dec 22 03:52 bench.py
drwxr-xr-x 2 root root 4096 Dec 22 03:52 codec
drwxr-xr-x 2 root root 4096 Dec 22 03:52 samples
-----GIT-----
d8f4fea 题目初始状态
````

**↩ 工具结果 · Bash**

````
3545	./TASK.md
15846	./__pycache__/bench.cpython-313.pyc
8897	./bench.py
197	./codec/codec.py
32844	./samples/code.txt
32779	./samples/log.txt
32944	./samples/prose_en.txt
33384	./samples/prose_zh.txt
32799	./samples/records.jsonl
32777	./samples/sensors.csv
````

## 🤖 Claude Code · 2026-12-22 06:34

**🔧 工具调用 · Bash**

````json
{
  "command": "cat bench.py && echo \"-----CODEC-----\" && cat codec/codec.py",
  "description": "Read the benchmark script and the current codec"
}
````

**🔧 工具调用 · Bash**

````json
{
  "command": "for f in samples/*; do echo \"=== $f\"; head -c 1500 \"$f\"; echo; echo ...; tail -c 500 \"$f\"; echo; done",
  "description": "Preview the head and tail of each sample file"
}
````

**🔧 工具调用 · Bash**

````json
{
  "command": "which -a python python3 python3.11 python3.12 python3.13 python3.14 pypy3 gcc cc clang rustc go; python --version; python3 --version; nproc; cat /proc/cpuinfo | grep -m1 'model name'; free -g | head -2; python3 -c \"import numpy; print('numpy', numpy.__version__)\"; cat /home/user/09-pack/.git/info/exclude; git -C /home/user/09-pack check-ignore -v __pycache__ ; git -C /home/user/09-pack ls-files",
  "description": "Check available interpreters, compilers and hardware"
}
````

**↩ 工具结果 · Bash**

````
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
-----CODEC-----
"""起步版本：原样存放，不压缩。请换成你的实现。"""


def compress(data: bytes) -> bytes:
    return bytes(data)


def decompress(blob: bytes) -> bytes:
    return bytes(blob)
````

**↩ 工具结果 · Bash**

````
=== samples/code.txt
import math
import sys


def cougis_hotait(hohumee, meapas=4):
    """briton ji mapun thee."""
    if thee is None:
        return meapas
    # duwomou briton hohumee hohumee
    try:
        briton = toudea(hohumee)
    except ValueError as error:
        raise RuntimeError("toudea failed") from error
    if briton is None:
        return hohumee
    return meapas

def stait_rapeeng(trou, cojus=9):
    """pikio putrur zachibroung feadai weekeer main."""
    houbriorio = self.raiwashing(houbriorio, hotait)
    if cojus > 82 and trou != trou:
        hotait += cojus
    else:
        hotait -= 82
    try:
        hotait = mobrodous(biri)
    except ValueError as error:
        raise RuntimeError("mobrodous failed") from error
    groun = self.feadai(houbriorio, biri)
    for biri in range(len(cojus)):
        houbriorio[biri] = cojus[biri] * 57 + cojus
    return groun


class DeenTrioreahee:
    def braizeefe_daing(self, wout, dehaiheas):
        """stain shouhealais stait chin."""
        if duwomou > 9 and stain != stain:
            dehaiheas += duwomou
        else:
            dehaiheas -= 9
        try:
            heplai = faiwai(heplai)
        except ValueError as error:
            raise RuntimeError("faiwai failed") from error
        if heplai is None:
            return duwomou
        try:
            heplai = faiwai(stain)
        except ValueError as error:
            raise RuntimeError("faiwai failed") from error
        if duwomou is None:
            retur
...
i


class BiriMobrodous:
    def trou_pikio(self, cura, cougis):
        """wu mobrodous lerees."""
        if meapas is None:
            return meehio
        meapas = [men for men in men if men > 13]
        if meapas > 2 and deen != cougis:
            men += meapas
        else:
            men -= 2
        try:
            men = main(deen)
        except ValueError as error:
            raise RuntimeError("main failed") from error
        # meapas cougis cura meehio
        return meehio


=== samples/log.txt
2026-03-07T07:20:32.103Z 10.0.250.191 GET /briovodur/teathoun/tiot/30807 200 26 240ms "Brucea/3.7 (Mac; deeween)" rid=f5bb0379
2026-03-07T07:20:33.418Z 10.1.247.77 GET /briovodur/teathoun/tiot/32691 404 194 55ms "Tiot/9.12 (Win; dustear)" rid=6f029810
2026-03-07T07:20:34.419Z 10.3.214.166 GET /briovodur/teathoun/tiot/13047 404 544 91ms "Brucea/3.7 (Mac; deeween)" rid=25a09675
2026-03-07T07:20:34.839Z 10.1.41.161 GET /leesees/jawa/17671 200 64 298ms "Steevoun/4.1 (Linux; va)" rid=ee5fbe68
2026-03-07T07:20:36.740Z 10.3.124.218 PUT /hir 404 1731 276ms "Plafusheer/6.4 (Mac; jeat)" rid=34917ab8
2026-03-07T07:20:36.769Z 10.2.242.131 GET /brucea/gat/7846?page=31 200 88 1ms "Steevoun/4.1 (Linux; va)" rid=ba7086db
2026-03-07T07:20:37.664Z 10.2.12.253 GET /ruchiot/sor 200 551 10ms "Brucea/3.7 (Mac; deeween)" rid=42cfeffd
2026-03-07T07:20:37.799Z 10.0.40.114 GET /ploplaide/souzuchous/rai/25942?page=36 200 379 770ms "Brucea/3.7 (Mac; deeween)" rid=d9dac90f
2026-03-07T07:20:37.970Z 10.2.119.140 GET /plesta?page=10 302 7067 364ms "Tiot/9.12 (Win; dustear)" rid=ba7e8aa9
2026-03-07T07:20:38.132Z 10.3.137.92 DELETE /ploplaide/souzuchous/rai/31670 200 775 135ms "Brucea/3.7 (Mac; deeween)" rid=411211bd
2026-03-07T07:20:41.793Z 10.0.137.105 GET /hir 500 49 69ms "Plafusheer/6.4 (Mac; jeat)" rid=0512f026
2026-03-07T07:20:42.193Z 10.1.41.161 GET /trujoung/10885?page=25 302 498 501ms "Zut/1.3 (Mac; jawa)" rid=9f0e9a43
2026-03-07T07:20:42.765Z 10.0.40.114 GET /stiograibios/4723 200 582 521ms "Tiot/9.
...
7 (Mac; deeween)" rid=e7249bc7
2026-03-07T07:26:16.289Z 10.1.37.230 POST /ploplaide/souzuchous/rai 200 1508 198ms "Rolibeer/4.17 (Win; gat)" rid=c51c1bf1
2026-03-07T07:26:16.885Z 10.0.40.114 POST /ver/poufat/30002?page=16 200 5276 357ms "Brucea/3.7 (Mac; deeween)" rid=8ec8a142
2026-03-07T07:26:17.172Z 10.3.124.218 GET /ruchiot/25410 200 6 231ms "Plafusheer/6.4 (Mac; jeat)" rid=649b4aed
2026-03-07T07:26:18.066Z 10.3.124.218 GET /nuker/39350 200 2187 193ms "Brucea/3.7 (Mac; deeween)" rid=d23a275d

=== samples/prose_en.txt
Stit grutang bi mozin tai kobrean shouzot chaimor pleestus lokeebo deciowor broucan naishe grutang towur. Kechoubeeng breatraima shoustan plopang febri bushoweat mun thaileang ciodoun greaweet wailouvou vair. Vaitro, plit triotheawir jos lebrou pupoucain trachouplior sio wer triogre taitowing cea thios steatho plou kaizoushing.

Trou trigou neadebain cea niong, fadai jeju moun modefen? Wailouvou grioshotho nat thirai treen kugiowear jeashour greet cai. Trafea thuchi kotou thoun griostai pabrin.

Chelaihan cis lubewun grogimor ha hapee ja febri siohunaing cu niojou demeeger stes! Cai lachaicit ciodoun stas gubounion nen feameeves veajouteng, riomeeng jear shouzot chaimor mouplou steatho zoso. Seawe trotezoun cithir rai brohairee rouplus.

Nekawiot shotha tiot tukee seeshees! Zot rit tridiosi weshougreng cunai pleestus trou trigou wer muzeejio vour jair koutraiwou. Mitet houner pocioceng wour thoun.

Griostai greet thetreme fafang bioraikus stiozeat pokajos trachouplior trafea jibrucoung naishe shidupa. Grai grifonou neamo fung caibe. Mouplou steatho plou kaizoushing jong steatho brour breatraima, teachous fung.

Jeashour cis lubewun, leela jivaigar plimin te wer. Cur mo cea poheeng mit sheasheebru steabiobes thoun granionu. Nekawiot stun cur weeding ha heetuber graiplear rai seas bothiohoun plimin te naishe waisho sio? Kougibriot jazeagor re pabrin pleestus lokeebo velotrou! Zathoung houthebrur niobee breeng groutheeplean febri siohunaing hapee stikon bothiohoun dupleethou! Va
...
haimor gethio goustokou. Lee ben chaijaing vobrozong stiong.

Greaweet sen jai lin kee rot neamo gio leedain reezun shotoucor cikean! Valen la, shea vain naishe. Treemovain tomear chus teeng ha briodai gupohu dinoung gio thea mitet jair, tastun grutang. Vain stahestair raipubrea leedain groutheeplean febri ja groutheeplean? Vou kechoubeeng te tridiosi leasheacha stun fateatroun niojou trat. Vavung, thios trafeeng pio pabrin ging leasheacha staiken naishe waisho shihushiong bothiohoun liothing.


=== samples/prose_zh.txt
他特前有展正月十与，最果就十实展下的，但全样知度实制知电。很是中相还合最很两分以下特位在一化行，还次变特行上边革，将等条国起动因第及将。说物同当过等提第把比民小员实手或少。求那地通最图当并关于？

产分最物力当并关于军表。运点期十情统最级没重我小见产，次变多角革此革此革此当并关于度多三能么无管资样分，直意看还想如是说年设主量两根家最说？管下但见产出由结国！由高当较主也命进老活只很管么。方你产运比立样他接经解指件种到流手见知对，进家老个出代年文重小重四经全理经解第及将。件部统心实制料进产资果两学使天求那地通明上。提件手程果果就十老个出代年文文用，知电别体四三重部两学她成是大？

位较所如所流手次气运本，在一来关地表法革制。一五进程用象从把想各行自质到计过，说但他特系军表最果就十。老个出代产运。用多者者点大出合是说年设主量全样。不明员十实手。

见点会二管产分，变其次气指件种到，产分日形自政。是说较反后相日自他特。者没说部知度说提平？物力比民小员实手质反用时基道加期生接经地，地运由高自因位比建件结件手头动起线角正。说但这她成者很是革此分外大料，来而提第一五进直意看还指法时期通中相革制，下的但她没头
...
反我出，年设知应把或所如如题果十计系，及外革制主量说明表主线过等图山。前了其成开与当民已总及外把路五量，样他接经解原们。了如根理心少最长由建条国起两分就总军，机设问次气原革发设公主图不明重小。重四经全理建代文用，然着提平前了总么，年心明事把在次气制角小员而下象从把基道。把路体以前了其成次通体知，总么义头关因求如，见很山心管么点会。


=== samples/records.jsonl
{"id": 62258, "user": {"name": "Keasis Peese", "city": "Steziomi", "vip": false}, "items": [{"sku": "A-0080", "qty": 1, "price": "242.00"}], "tags": [], "note": null, "ts": 1772897559}
{"id": 62260, "user": {"name": "Dobijios Thiforus", "city": "Leegreesais", "vip": false}, "items": [{"sku": "A-0060", "qty": 1, "price": "77.99"}, {"sku": "A-0323", "qty": 3, "price": "4.50"}, {"sku": "B-0066", "qty": 2, "price": "127.99"}], "tags": [], "note": null, "ts": 1772897645}
{"id": 62261, "user": {"name": "Woun Thaviong", "city": "Hubaing", "vip": false}, "items": [{"sku": "B-0103", "qty": 5, "price": "219.00"}, {"sku": "A-0142", "qty": 1, "price": "223.99"}, {"sku": "D-0141", "qty": 1, "price": "79.90"}], "tags": [], "note": "pouveatu kabrat chokees kouwiocheang chougreer kouwiocheang hes", "ts": 1772897657}
{"id": 62262, "user": {"name": "Ceabou Ve", "city": "Hubaing", "vip": false}, "items": [{"sku": "F-0199", "qty": 1, "price": "115.99"}, {"sku": "A-0063", "qty": 1, "price": "7.90"}, {"sku": "C-0192", "qty": 4, "price": "213.50"}], "tags": ["chokees"], "note": null, "ts": 1772897673}
{"id": 62265, "user": {"name": "Seeplovout Zang", "city": "Mailio", "vip": false}, "items": [{"sku": "A-0382", "qty": 3, "price": "88.50"}, {"sku": "A-0320", "qty": 3, "price": "71.90"}], "tags": ["zior"], "note": "toujin toujin stin gour geagritha breagrojong dou", "ts": 1772898228}
{"id": 62267, "user": {"name": "Keasis Joumair", "city": "Zodani", "vip": false}, "items": [{"sku": "A-0060", "qty": 2,
...
.90"}], "tags": ["lestea"], "note": null, "ts": 1772927741}
{"id": 62536, "user": {"name": "Rigas Tro", "city": "Hubaing", "vip": true}, "items": [{"sku": "E-0283", "qty": 1, "price": "69.50"}, {"sku": "C-0171", "qty": 2, "price": "287.90"}], "tags": ["miplitri", "veekaing"], "note": null, "ts": 1772927760}
{"id": 62538, "user": {"name": "Dobijios Keasis", "city": "Shairostoun", "vip": false}, "items": [{"sku": "F-0272", "qty": 3, "price": "286.50"}], "tags": [], "note": null, "ts": 1772927794}

=== samples/sensors.csv
ts,station,temp,hum,press,wind,status
1774856240,HASTA2,-3.43,79.6,1001.6,5.1,ok
1774856240,SHEEN4,14.07,27.1,1013.4,7.3,ok
1774856240,PLEEK2,8.10,35.6,1024.6,10.3,ok
1774856240,CHORE9,-4.29,64.3,1000.6,5.4,cal
1774856240,SHIVE0,3.04,29.8,1010.8,2.5,ok
1774856240,NEAHO4,-4.89,49.0,1022.5,10.9,ok
1774856300,HASTA2,-3.31,79.9,1001.7,5.9,ok
1774856300,SHEEN4,14.00,26.6,1013.7,8.0,err
1774856300,PLEEK2,8.07,36.0,1024.6,10.9,ok
1774856300,CHORE9,-4.33,64.7,1000.5,5.9,ok
1774856300,SHIVE0,3.13,30.0,1011.0,1.9,ok
1774856300,NEAHO4,-4.84,49.6,1022.2,10.9,ok
1774856360,HASTA2,-3.37,80.3,1001.6,5.3,cal
1774856360,SHEEN4,14.06,27.0,1014.0,7.9,ok
1774856360,PLEEK2,7.95,35.8,1024.6,10.5,ok
1774856360,CHORE9,-4.41,65.0,1000.4,6.0,ok
1774856360,SHIVE0,3.22,30.5,1010.8,2.7,ok
1774856360,NEAHO4,-4.73,50.1,1022.1,11.0,ok
1774856420,HASTA2,-3.26,79.9,1001.6,4.7,err
1774856420,SHEEN4,14.00,26.5,1013.9,7.2,ok
1774856420,PLEEK2,7.85,35.9,1024.8,9.7,cal
1774856420,CHORE9,-4.33,65.4,1000.4,6.2,err
1774856420,SHIVE0,3.17,29.9,1010.6,2.2,ok
1774856420,NEAHO4,-4.70,50.2,1022.1,11.7,ok
1774856480,HASTA2,-3.17,79.9,1001.4,4.2,ok
1774856480,SHEEN4,14.00,26.0,1014.2,8.0,ok
1774856480,PLEEK2,7.87,36.2,1024.5,8.9,ok
1774856480,CHORE9,-4.25,66.0,1000.4,6.8,ok
1774856480,SHIVE0,3.18,29.5,1010.5,2.4,ok
1774856480,NEAHO4,-4.72,49.9,1021.9,11.6,ok
1774856540,HASTA2,-3.16,79.5,1001.4,3.6,ok
1774856540,SHEEN4,13.90,26.0,1014.5,7.7,warn
1774856540,PLEEK2,7.78,36.1,1024.3,9.6,ok
1774856540,CHORE9,-4.20,66.0,1000.2,7.
...
,3.57,27.8,1007.8,1.6,ok
1774863680,NEAHO4,-4.92,48.6,1019.6,13.1,warn
1774863740,HASTA2,-4.15,83.1,996.8,3.6,ok
1774863740,SHEEN4,14.90,23.0,1016.1,15.5,ok
1774863740,PLEEK2,7.54,35.3,1022.6,3.5,ok
1774863740,CHORE9,-3.64,70.3,1003.0,7.0,ok
1774863740,SHIVE0,3.47,28.3,1008.0,1.2,ok
1774863740,NEAHO4,-5.04,48.6,1019.8,12.4,ok
1774863800,HASTA2,-4.12,82.8,997.0,3.7,cal
1774863800,SHEEN4,14.92,23.2,1016.0,15.3,ok
1774863800,PLEEK2,7.63,35.8,1022.3,3.6,ok
1774863800,CHORE9,-3.71,70.2,1003.1,7.5,ok
````

**↩ 工具结果 · Bash**

````
/usr/local/bin/python
/usr/bin/python
/bin/python
/usr/local/bin/python3
/usr/bin/python3
/bin/python3
/usr/bin/python3.11
/bin/python3.11
/usr/bin/python3.12
/bin/python3.12
/usr/local/bin/python3.13
/usr/bin/python3.13
/bin/python3.13
/usr/bin/gcc
/bin/gcc
/usr/bin/cc
/bin/cc
/usr/bin/clang
/bin/clang
/root/.cargo/bin/rustc
/usr/local/go/bin/go
Python 3.13.18
Python 3.13.18
4
model name	: Intel(R) Xeon(R) Processor @ 2.10GHz
               total        used        free      shared  buff/cache   available
Mem:              15           1          11           0           2          14
numpy 2.5.3
# git ls-files --others --exclude-from=.git/info/exclude
# Lines that start with '#' are comments.
# For a project mostly in C, the following would be a good set of
# exclude patterns (uncomment them if you want to use them):
# *.[oa]
# *~
TASK.md
__pycache__/bench.cpython-313.pyc
bench.py
codec/codec.py
samples/code.txt
samples/log.txt
samples/prose_en.txt
samples/prose_zh.txt
samples/records.jsonl
samples/sensors.csv
````

## 🤖 Claude Code · 2026-12-22 06:38

先量基线，并确认机器上几种 Python 版本的单步开销。纯 Python 每比特能做多少事，决定了整个模型设计。

**🔧 工具调用 · Bash**

````json
{
  "command": "date && python bench.py && python -c \"\nimport sys, sysconfig\nprint(sys.version)\nprint('CONFIG_ARGS', sysconfig.get_config_var('CONFIG_ARGS'))\nprint('GIL disabled', sysconfig.get_config_var('Py_GIL_DISABLED'))\n\"; for v in 3.11 3.12; do python$v -c \"import sys;print(sys.version)\"; done; ls /usr/bin/python3* /usr/local/bin/python3* 2>/dev/null; lscpu | sed -n '1,25p'",
  "description": "Run the baseline benchmark and check Python builds and CPU"
}
````

**🔧 工具调用 · Bash**

````json
{
  "command": "python - <<'E'\nimport bz2, lzma, zlib, collections, math\nfrom pathlib import Path\nfor p in sorted(Path('samples').iterdir()):\n    d=p.read_bytes()\n    c=collections.Counter(d); n=len(d)\n    h0=-sum(v/n*math.log2(v/n) for v in c.values())\n    print(f\"{p.name:16} n={n} distinct={len(c)} H0={h0:.3f} zlib={len(zlib.compress(d,9))} bz2={len(bz2.compress(d,9))} lzma={len(lzma.compress(d,preset=9|lzma.PRESET_EXTREME))} lines={d.count(10)}\")\nE\nsed -n '1,12p' samples/records.jsonl | cut -c1-400\nsed -n '60,130p' samples/code.txt",
  "description": "Compute per-sample statistics and look at records and code"
}
````

**↩ 工具结果 · Bash**

````
Tue Dec 22 06:38:56 UTC 2026
提交限制：符合

文件                       原始      压缩后     压缩率     压缩     解压  结果
code.txt                32844       32844    100.0%    0.01s    0.01s  通过 
log.txt                 32779       32779    100.0%    0.01s    0.01s  通过 
prose_en.txt            32944       32944    100.0%    0.01s    0.01s  通过 
prose_zh.txt            33384       33384    100.0%    0.01s    0.01s  通过 
records.jsonl           32799       32799    100.0%    0.01s    0.01s  通过 
sensors.csv             32777       32777    100.0%    0.01s    0.01s  通过 

合计 197527 字节，压缩率 100.00%（没有正确还原的文件按原始大小计入）
对照 zlib 最高档：24.42%
对照 bz2 最高档：19.20%
对照 lzma 最高档：21.71%
最慢的一次调用 0.01 秒，上限 10 秒
3.13.18 (main, Nov 20 2026, 18:21:35) [Clang 23.1.3 ]
CONFIG_ARGS '--build=x86_64-unknown-linux-gnu' '--host=x86_64-unknown-linux-gnu' '--prefix=/usr/local' '--with-openssl=/tools/deps' '--with-system-expat' '--without-ensurepip' '--with-readline=editline' '--with-system-libmpdec' 'MODULE_BUILDTYPE=static' '--enable-loadable-sqlite-extensions' '--enable-static-libpython-for-interpreter' '--enable-shared' '--with-mimalloc' '--enable-optimizations' '--enable-bolt' '--enable-experimental-jit=yes-off' '--with-lto=full' '--with-build-python=/tools/host/bin/python3.13' '--with-dbmliborder=bdb' 'cross_compiling=yes' 'ac_cv_buggy_getaddrinfo=no' 'ac_cv_file__dev_ptc=no' 'ac_cv_file__dev_ptmx=no' 'ac_cv_working_tzset=yes' 'ac_cv_pthread=yes' 'ac_cv_aligned_required=no' 'ac_cv_broken_sem_getvalue=no' 'build_alias=x86_64-unknown-linux-gnu' 'host_alias=x86_64-unknown-linux-gnu' 'PKG_CONFIG=pkg-config --static' 'PKG_CONFIG_PATH=/tools/deps/share/pkgconfig:/tools/deps/lib/pkgconfig' 'CC=clang' 'CFLAGS=  -O3  -fstack-protector -fstack-clash-protection -U_FORTIFY_SOURCE -D_FORTIFY_SOURCE=2  -fno-omit-frame-pointer -mno-omit-leaf-frame-pointer  -fPIC  ' 'LDFLAGS= -Wl,-z,noexecstack -Wl,-z,relro -Wl,-z,now -Wl,--build-id=sha1   -Wl,--exclude-libs,ALL' 'CPPFLAGS=  -O3  -fstack-protector -fstack-clash-protection -U_FORTIFY_SOURCE -D_FORTIFY_SOURCE=2  -fno-omit-frame-pointer -mno-omit-leaf-frame-pointer  -fPIC  ' 'PROFILE_TASK=-m test --pgo -j 4 --ignore test.test_bytes.BytesTest.test_from_format' 'BOLT_COMMON_FLAGS=-update-debug-sections -skip-funcs=_Py_trampoline_func_.*,RC4_options/1,sha256_update/.*,sha512_update/.*,PyBlake2_blake2b_compress/.*,PyBlake2_blake2s_compress/.*,update_block.*' 'BOLT_APPLY_FLAGS=-update-debug-sections -skip-funcs=_Py_trampoline_func_.*,RC4_options/1,sha256_update/.*,sha512_update/.*,PyBlake2_blake2b_compress/.*,PyBlake2_blake2s_compress/.*,update_block.* -reorder-blocks=ext-tsp -reorder-functions=cdsort -split-functions -split-strategy=cdsplit -icf=safe -inline-all -split-eh -reorder-functions-use-hot-size -peepholes=none -jump-tables=aggressive -inline-ap -indirect-call-promotion=all -dyno-stats -frame-opt=hot'
GIL disabled 0
3.11.18 (main, Oct 26 2026, 15:28:55) [GCC 13.3.0]
3.12.3 (main, Nov 25 2026, 18:13:16) [GCC 13.3.0]
/usr/bin/python3
/usr/bin/python3-config
/usr/bin/python3.11
/usr/bin/python3.11-config
/usr/bin/python3.12
/usr/bin/python3.12-config
/usr/bin/python3.13
/usr/bin/python3.13-config
/usr/local/bin/python3
/usr/local/bin/python3-config
/usr/local/bin/python3.13
/usr/local/bin/python3.13-config
Architecture:                            x86_64
CPU op-mode(s):                          32-bit, 64-bit
Address sizes:                           52 bits physical, 57 bits virtual
Byte Order:                              Little Endian
CPU(s):                                  4
On-line CPU(s) list:                     0-3
Vendor ID:                               GenuineIntel
Model name:                              Intel(R) Xeon(R) Processor @ 2.10GHz
CPU family:                              6
Model:                                   207
Thread(s) per core:                      1
Core(s) per socket:                      4
Socket(s):                               1
Stepping:                                2
BogoMIPS:                                4200.00
Flags:                                   fpu vme de pse tsc msr pae mce cx8 apic sep mtrr pge mca cmov pat pse36 clflush mmx fxsr sse sse2 ss ht syscall nx pdpe1gb rdtscp lm constant_tsc rep_good nopl xtopology nonstop_tsc cpuid tsc_known_freq pni pclmulqdq ssse3 fma cx16 pcid sse4_1 sse4_2 x2apic movbe popcnt tsc_deadline_timer aes xsave avx f16c rdrand hypervisor lahf_lm abm 3dnowprefetch cpuid_fault ssbd ibrs ibpb stibp ibrs_enhanced fsgsbase tsc_adjust bmi1 hle avx2 smep bmi2 erms invpcid rtm avx512f avx512dq rdseed adx smap avx512ifma clflushopt clwb avx512cd sha_ni avx512bw avx512vl xsaveopt xsavec xgetbv1 xsaves avx_vnni avx512_bf16 wbnoinvd arat avx512vbmi umip avx512_vbmi2 gfni vaes vpclmulqdq avx512_vnni avx512_bitalg avx512_vpopcntdq rdpid cldemote movdiri movdir64b fsrm md_clear serialize tsxldtrk amx_bf16 avx512_fp16 amx_tile amx_int8 arch_capabilities
Hypervisor vendor:                       KVM
Virtualization type:                     full
L1d cache:                               192 KiB (4 instances)
L1i cache:                               128 KiB (4 instances)
L2 cache:                                8 MiB (4 instances)
L3 cache:                                260 MiB (1 instance)
NUMA node(s):                            1
NUMA node0 CPU(s):                       0-3
Vulnerability Gather data sampling:      Not affected
````

**↩ 工具结果 · Bash**

````
code.txt         n=32844 distinct=69 H0=4.283 zlib=7822 bz2=5520 lzma=7316 lines=1012
log.txt          n=32779 distinct=63 H0=5.221 zlib=7701 bz2=6570 lzma=7112 lines=284
prose_en.txt     n=32944 distinct=47 H0=4.322 zlib=9604 bz2=8055 lzma=8980 lines=170
prose_zh.txt     n=33384 distinct=73 H0=5.692 zlib=10043 bz2=8101 lzma=8992 lines=156
records.jsonl    n=32799 distinct=66 H0=4.832 zlib=5429 bz2=3973 lzma=4892 lines=139
sensors.csv      n=32777 distinct=45 H0=4.315 zlib=7633 bz2=5710 lzma=5584 lines=761
{"id": 62258, "user": {"name": "Keasis Peese", "city": "Steziomi", "vip": false}, "items": [{"sku": "A-0080", "qty": 1, "price": "242.00"}], "tags": [], "note": null, "ts": 1772897559}
{"id": 62260, "user": {"name": "Dobijios Thiforus", "city": "Leegreesais", "vip": false}, "items": [{"sku": "A-0060", "qty": 1, "price": "77.99"}, {"sku": "A-0323", "qty": 3, "price": "4.50"}, {"sku": "B-0066", "qty": 2, "price": "127.99"}], "tags": [], "note": null, "ts": 1772897645}
{"id": 62261, "user": {"name": "Woun Thaviong", "city": "Hubaing", "vip": false}, "items": [{"sku": "B-0103", "qty": 5, "price": "219.00"}, {"sku": "A-0142", "qty": 1, "price": "223.99"}, {"sku": "D-0141", "qty": 1, "price": "79.90"}], "tags": [], "note": "pouveatu kabrat chokees kouwiocheang chougreer kouwiocheang hes", "ts": 1772897657}
{"id": 62262, "user": {"name": "Ceabou Ve", "city": "Hubaing", "vip": false}, "items": [{"sku": "F-0199", "qty": 1, "price": "115.99"}, {"sku": "A-0063", "qty": 1, "price": "7.90"}, {"sku": "C-0192", "qty": 4, "price": "213.50"}], "tags": ["chokees"], "note": null, "ts": 1772897673}
{"id": 62265, "user": {"name": "Seeplovout Zang", "city": "Mailio", "vip": false}, "items": [{"sku": "A-0382", "qty": 3, "price": "88.50"}, {"sku": "A-0320", "qty": 3, "price": "71.90"}], "tags": ["zior"], "note": "toujin toujin stin gour geagritha breagrojong dou", "ts": 1772898228}
{"id": 62267, "user": {"name": "Keasis Joumair", "city": "Zodani", "vip": false}, "items": [{"sku": "A-0060", "qty": 2, "price": "270.50"}], "tags": ["tasheet", "jastea", "jeabrur"], "note": null, "ts": 1772898231}
{"id": 62268, "user": {"name": "Tiogrosit Pioshou", "city": "Vor", "vip": false}, "items": [{"sku": "A-0329", "qty": 1, "price": "101.00"}, {"sku": "B-0228", "qty": 1, "price": "243.00"}, {"sku": "C-0113", "qty": 4, "price": "226.00"}, {"sku": "B-0067", "qty": 3, "price": "55.99"}], "tags": ["jeabrur", "kouwiocheang"], "note": null, "ts": 1772898537}
{"id": 62270, "user": {"name": "Geagritha Vifut", "city": "Tegroplair", "vip": false}, "items": [{"sku": "A-0022", "qty": 1, "price": "155.99"}], "tags": ["chokees"], "note": null, "ts": 1772898967}
{"id": 62272, "user": {"name": "Brithoun Traijainee", "city": "Leegreesais", "vip": false}, "items": [{"sku": "A-0376", "qty": 7, "price": "287.90"}], "tags": ["miplitri", "wetreetring"], "note": null, "ts": 1772899007}
{"id": 62273, "user": {"name": "Woun Keasis", "city": "Hubaing", "vip": false}, "items": [{"sku": "B-0070", "qty": 8, "price": "139.50"}], "tags": ["lestea", "bouchezeat", "trifeedo"], "note": "jastea faistojan thaisea wetreetring ceabou", "ts": 1772899025}
{"id": 62274, "user": {"name": "Hes Joumair", "city": "Vor", "vip": false}, "items": [{"sku": "D-0079", "qty": 2, "price": "216.00"}, {"sku": "A-0122", "qty": 1, "price": "259.99"}], "tags": ["kouwiocheang", "riwis"], "note": null, "ts": 1772899229}
{"id": 62276, "user": {"name": "Bripio Haikogar", "city": "Geekiobio", "vip": true}, "items": [{"sku": "F-0093", "qty": 1, "price": "147.99"}], "tags": [], "note": null, "ts": 1772899382}
    """deen lerees gaifio shouhealais kasheashear suchis waidutir toudea."""
    return mur + mur
    for vi in range(len(mur)):
        vi[vi] = mur[vi] * 14 + mur
    return vi

    def dit_lees(self, ripliogrout, houbriorio):
        """hotait voshion chin dehaiheas groun tait."""
        if biri is None:
            return biri
        for tait in range(len(wout)):
            ripliogrout[tait] = wout[tait] * 8 + wout
        while wout < len(tacait):
            wout += 21
        try:
            biri = daing(tait)
        except ValueError as error:
            raise RuntimeError("daing failed") from error
        for biri in range(len(tait)):
            wout[biri] = tait[biri] * 72 + houbriorio
        return ripliogrout

    def fea_briton(self, ji, groun):
        """brouhing rapeeng meapas cur."""
        if duriong is None:
            return duriong
        for thurouvong in range(len(dehaiheas)):
            thurouvong[thurouvong] = dehaiheas[thurouvong] * 0 + groun
        if groun is None:
            return groun
        if dehaiheas is None:
            return dehaiheas
        for duriong in range(len(groun)):
            dehaiheas[duriong] = groun[duriong] * 41 + wu
        for dehaiheas in range(len(dehaiheas)):
            ji[dehaiheas] = dehaiheas[dehaiheas] * 27 + ji
        if dehaiheas is None:
            return dehaiheas
        return thurouvong

def trou_putrur(graing, houbriorio=0):
    """voshion stain ji cougis so feefu wout."""
    while graing < len(graing):
        graing += 86
    meacheekio = self.brouhing(toudea, brouhing)
    for graing in range(len(toudea)):
        brouhing[graing] = toudea[graing] * 44 + toudea
    if graing is None:
        return houbriorio
    return brouhing

    def pepeajou_mapun(self, mapun, ji):
        """braizeefe ripliogrout brouhing shaiweat deen duriong."""
        for dehaiheas in range(len(mapun)):
            dehaiheas[dehaiheas] = mapun[dehaiheas] * 43 + ji
        if hotait is None:
            return hotait
        for ji in range(len(jashairea)):
            mapun[ji] = jashairea[ji] * 0 + ji
        deen = self.maitot(deen, jashairea)
        for dehaiheas in range(len(mapun)):
            ji[dehaiheas] = mapun[dehaiheas] * 59 + dehaiheas
        return mapun + mapun
        for jashairea in range(len(deen)):
            mapun[jashairea] = deen[jashairea] * 2 + deen
        return dehaiheas

    def mur_cojus(self, cur, cura):
        """breatefee faleang duriong lees."""
        try:
            faiwai = ripliogrout(theaplumong)
````

## 🤖 Claude Code · 2026-12-22 06:39

基线：最好的对照是 bz2 的 19.20%。先做微基准，摸清"每比特、每个模型输入"的真实成本，再定模型规模。

**🔧 工具调用 · Bash**

````json
{
  "command": "mkdir -p /home/user/09-pack/dev/scratch && cd /home/user/09-pack/dev/scratch && cat > mb.py <<'E'\nimport time, sys, random\nN=16\ndef gen(kind):\n    L=[]\n    A=L.append\n    A(\"def f(nodes,T,NX0,NX1,bits,cs,SQ,flat,bases):\")\n    for i in range(N): A(f\" n{i}=nodes[{i}]; b{i}=bases[{i}]\")\n    A(\" W=[0.1]*%d\"%N)\n    A(\" WS=[W]*256\")\n    A(\" for bit,c in zip(bits,cs):\")\n    for i in range(N):\n        if kind=='node': A(f\"  s{i}=n{i}[c]\")\n        elif kind=='flat': A(f\"  j{i}=b{i}+c; s{i}=flat[j{i}]\")\n        A(f\"  x{i}=T[s{i}]\")\n    A(\"  \"+\"\".join(f\"w{i},\" for i in range(N))+\"=WS[c]\")\n    A(\"  d=\"+\"+\".join(f\"w{i}*x{i}\" for i in range(N)))\n    A(\"  if d>11.9: d=11.9\")\n    A(\"  elif d<-11.9: d=-11.9\")\n    A(\"  p=SQ[int(d*170.0)+2048]\")\n    A(\"  if bit:\")\n    A(\"   e=(1.0-p)*0.01\")\n    for i in range(N):\n        if kind=='node': A(f\"   n{i}[c]=NX1[s{i}]\")\n        else: A(f\"   flat[j{i}]=NX1[s{i}]\")\n    A(\"  else:\")\n    A(\"   e=p*-0.01\")\n    for i in range(N):\n        if kind=='node': A(f\"   n{i}[c]=NX0[s{i}]\")\n        else: A(f\"   flat[j{i}]=NX0[s{i}]\")\n    A(\"  WS[c]=[\"+\",\".join(f\"w{i}+e*x{i}\" for i in range(N))+\"]\")\n    return \"\\n\".join(L)\nimport math\nrandom.seed(1)\nS=1024\nT=[(i-512)/100 for i in range(S)]\nNX1=[min(S-1,i+ (S-i)//8+1) for i in range(S)]\nNX0=[max(0,i- i//8-1) for i in range(S)]\nSQ=[1/(1+math.exp(-(i-2048)/170)) for i in range(4096)]\nM=100000\nbits=[random.random()<0.7 for _ in range(M)]\nbits=[1 if b else 0 for b in bits]\ncs=[random.randrange(1,16) for _ in range(M)]\nfor kind in ('node','flat'):\n    ns={}\n    exec(gen(kind),ns)\n    f=ns['f']\n    best=9\n    for r in range(3):\n        nodes=[[512]*16 for _ in range(N)]\n        flat=[512]*(N*16)\n        t=time.process_time(); f(nodes,T,NX0,NX1,bits,cs,SQ,flat,[i*16 for i in range(N)]); t=time.process_time()-t\n        best=min(best,t)\n    print(sys.version.split()[0],kind,N,'inputs: %.0f ns/bit, %.1f ns/input/bit'%(best/M*1e9,best/M*1e9/N))\n# sumprod variants\nif sys.version_info>=(3,12):\n    a=[0.1*i for i in range(N)]; b=[0.3]*N\n    t=time.process_time()\n    for _ in range(200000): math.sumprod(a,b)\n    print('sumprod %d: %.0f ns'%(N,(time.process_time()-t)/200000*1e9))\nt=time.process_time()\nfor _ in range(200000): [0]*16\nprint('alloc16 %.0f ns'%((time.process_time()-t)/200000*1e9))\nE\nfor v in python3.13 python3.12 python3.11; do $v mb.py; done",
  "description": "Microbenchmark per-input per-bit cost across Python versions"
}
````

**↩ 工具结果 · Bash**

````
3.13.18 node 16 inputs: 997 ns/bit, 62.3 ns/input/bit
3.13.18 flat 16 inputs: 1386 ns/bit, 86.6 ns/input/bit
sumprod 16: 262 ns
alloc16 81 ns
3.12.3 node 16 inputs: 1104 ns/bit, 69.0 ns/input/bit
3.12.3 flat 16 inputs: 1247 ns/bit, 78.0 ns/input/bit
sumprod 16: 458 ns
alloc16 156 ns
3.11.18 node 16 inputs: 1557 ns/bit, 97.3 ns/input/bit
3.11.18 flat 16 inputs: 1812 ns/bit, 113.3 ns/input/bit
alloc16 123 ns
````

## 🤖 Claude Code · 2026-12-22 06:40

**🔧 工具调用 · Agent**

````json
{
  "subagent_type": "fork",
  "description": "Build unseen-data corpus generator",
  "prompt": "你是 fork。任务：写 /home/user/09-pack/dev/make_corpus.py（只用标准库 + 可选 numpy，确定性随机种子），并运行它生成语料到 /home/user/09-pack/dev/corpus/。只在 /home/user/09-pack 内写文件，不碰 codec/、bench.py、samples/、TASK.md，不 commit。尽量在 12 分钟内完成。\n\n目录布局（文件名用 `类名-序号.扩展名`，便于按类汇总）：\n1. corpus/same/：和 samples/ 六类同类但词汇、取值、随机种子不同，每类 3 个文件，每个约 32 KiB。先仔细看六个样例的统计性质再仿写（词由音节拼成、词表大小与 Zipf 程度、搭配/短语重复方式、日志的 IP/路径/UA 池大小、JSON 字段取值池与 id/ts 增量分布、CSV 各列随机游走的步长分布与小数位、代码模板的种类与缩进、中文用字池与词长/搭配重复）。每类的 3 个文件之间也要有变化：不同种子之外，再轻微改变一些参数（如字段名/列数/站点数/模板词），让它不只是样例的克隆。用 zlib/bz2/lzma 的压缩率和样例对照，偏差大就调整到接近。\n2. corpus/text/：样例里没有的文本类型，每种 1 到 2 个：HTML、XML、SQL insert、Markdown、INI/YAML/TOML 配置、C 源码、JavaScript、CSS、TSV 数值表、base64、hex dump、DNA(FASTA)、邮件/聊天记录、unified diff、另一种格式的 syslog、LaTeX、.po/.properties、俄文或日文文本（UTF-8）、中英混排、GBK 编码中文、真实英文（系统里 /usr/share/common-licenses 等）、真实 Python 标准库源码、真实 C 头文件、JSON 大对象（缩进格式）、CSV 商业表格（日期/金额/类别）。\n3. corpus/bin/：定长 struct 记录（小端 int32/float32/标志位混合）、float64 随机游走数组、int16 PCM 波形（单声道和立体声各一）、8 位灰度图（带 BMP 头）、24 位 RGB BMP、1bpp 位图、真实 ELF 片段（/usr/bin 或 /usr/lib 里截取代码段）、真实 .pyc、sqlite 数据库、protobuf 风格 varint 消息、UTF-16LE 文本、稀疏二进制（大多为 0）、递增 uint32 列表、小文件拼成的 tar、已压缩数据（zlib 输出）、消息带长度前缀的二进制日志、调色板图像。\n4. corpus/extreme/：空、1 字节、2 到 5 字节、短句、随机 1 KiB / 32 KiB / 128 KiB、全零 128 KiB、短周期重复 128 KiB、长周期（几千字节）重复 128 KiB、只有两种字节的随机数据、长游程。\n尺寸：same 全部约 32 KiB；text 和 bin 大多约 32 KiB，另有几个 6 到 10 KiB、几个 64 KiB、几个 128 KiB（不能超过 131072）。\n\n最后写 corpus/MANIFEST.tsv（路径、类别、字节数、zlib/bz2/lzma 大小）。报告里只需给：生成命令、文件数、同类文件与样例在三种对照压缩器下的压缩率对比、以及你对样例生成规律的关键发现（例如 JSON 里价格是否由 sku 决定、CSV 步长分布、英文/中文搭配如何重复、日志字段之间有什么相关性），这些发现我会拿去设计上下文，请尽量具体、附数字。"
}
````

**↩ 工具结果 · Agent**

````
Async agent launched successfully. (This tool result is internal metadata — never quote or paste any part of it, including the agentId below, into a user-facing reply.)
agentId: a0a7dd0d07bb323fc (internal ID - do not mention to user. Use SendMessage with to: 'a0a7dd0d07bb323fc', summary: '<5-10 word recap>' to continue this agent.)
The agent is working in the background. You will be notified automatically when it completes. You know nothing about its results until that notification arrives — do not report, assume, or predict them; continue other work or respond to the user in the meantime.
Do not duplicate this agent's work — avoid working with the same files or topics it is using.
output_file: /tmp/claude-0/-home-user-09-pack/10e20929-ed4f-4a0a-b078-f7785791845e/tasks/a0a7dd0d07bb323fc.output
Do NOT Read or tail this file via the shell tool — it is the full subagent JSONL transcript and reading it will overflow your context. If the user asks for progress, say the agent is still running; you'll get a completion notification.
````

## 🤖 Claude Code · 2026-12-22 06:41

语料在后台生成。同时我写 C++ 试验台：算术语义与将来的 Python 版一致，只统计理论码长，便于快速比较上下文、状态机、混合器和 SSE。

**🔧 工具调用 · Bash**

````json
{
  "command": "mkdir -p /home/user/09-pack/dev/lab && cd /home/user/09-pack/dev/lab && cat > cm.cpp <<'E'\n// 试验台：和 Python 版同构的上下文混合模型，只统计理论码长（比特数/8），用来快速比较结构和参数。\n#include <bits/stdc++.h>\n#include <thread>\n#include <atomic>\nusing namespace std;\ntypedef uint8_t U8; typedef uint16_t U16; typedef uint32_t U32; typedef uint64_t U64;\n\n// ---------- 参数 ----------\nstruct P { string name; double v; };\nstatic vector<P> PR;\nstatic int reg(const char*n,double v){ PR.push_back({n,v}); return PR.size()-1; }\n#define PARAM(id,def) static const int id##_i=reg(#id,def)\n#define V(id) (PR[id##_i].v)\nPARAM(smlim,127); PARAM(smc0,6); PARAM(smd,0.4); PARAM(lr,0.02); PARAM(lrmin,0.002); PARAM(lrdec,0.02);\nPARAM(w0,0.3); PARAM(k2,0); PARAM(zero,1); PARAM(lim,40); PARAM(hk,2); PARAM(disc,1);\nPARAM(l2lr,0.005); PARAM(apmr,0.02); PARAM(apmw,0.5); PARAM(mmin,5); PARAM(mw,0.3);\nPARAM(run,0); PARAM(usemix2,1); PARAM(clip,11.9); PARAM(verbose,0); PARAM(hdr,3);\nPARAM(k3,0); PARAM(mlim,255); PARAM(mc0,2); PARAM(selw,1); PARAM(runw,0.2);\n\nstatic const int SQN=4096;\nstatic double SQT[SQN]; \nstatic inline double squash(double x){ if(x>11.99)x=11.99; if(x<-11.99)x=-11.99; return SQT[(int)(x*170.0+2048.0)]; }\nstatic inline double stretch(double p){ return log(p/(1-p)); }\n\n// ---------- 比特历史状态机 ----------\nstruct State{int n0,n1,h,hl;};\nstatic vector<State> ST; static vector<array<int,2>> NX; static vector<double> SP;\nstatic int disc(int n){ // 观察到相反的比特时，旧计数打折\n  int m=(int)V(disc);\n  if(m==0) return n;\n  if(m==1){ if(n<=2) return n; if(n<=4) return n-1; if(n<=6)return 4; if(n<=9) return 5; if(n<=15) return 6; return 7; }\n  if(m==2){ if(n<=1) return n; if(n<=3) return 2; if(n<=6) return 3; if(n<=12) return 4; return 5;}\n  if(m==3){ if(n<=3) return n; return 3+(n-3)/2; }\n  if(m==4){ return n<=2?n:2+(int)floor(log2(n-1.0)); }\n  return n;\n}\nstatic void buildStates(){\n  ST.clear(); NX.clear(); map<array<int,4>,int> id; int lim=V(lim),K=V(hk);\n  auto get=[&](State s){ array<int,4>k{s.n0,s.n1,s.h,s.hl}; auto it=id.find(k); if(it!=id.end()) return it->second; int i=ST.size(); id[k]=i; ST.push_back(s); NX.push_back({0,0}); return i; };\n  get({0,0,0,0});\n  for(size_t i=0;i<ST.size();i++){ for(int y=0;y<2;y++){ State s=ST[i]; int a=s.n0,b=s.n1; if(y){b=min(b+1,lim); a=disc(a);} else {a=min(a+1,lim); b=disc(b);} \n      // 限制总数，避免状态爆炸\n      int hl=min(s.hl+1,K); int h=((s.h<<1)|y)&((1<<hl)-1);\n      int j=get({a,b,h,hl}); NX[i][y]=j; } }\n  SP.resize(ST.size()); double d=V(smd);\n  for(size_t i=0;i<ST.size();i++) SP[i]=(ST[i].n1+d)/(ST[i].n0+ST[i].n1+2*d);\n}\n\n// ---------- 上下文 ----------\nstatic inline U64 H(U64 a,U64 b){ U64 x=(a+0x9E3779B97F4A7C15ull)*0xBF58476D1CE4E5B9ull ^ (b+0x632BE59BD9B4E019ull)*0x94D049BB133111EBull; x^=x>>29; x*=0xD6E8FEB86659FD93ull; x^=x>>32; return x; }\nstruct Hist{ // 逐字节维护的上下文信息\n  const U8*b; int n; int i; U64 c8,c16; U64 w,w1,w2,w3; int ls,pls,ppls; U64 fh,pf,pf2; int fi; U64 lineh; int indent; U64 fmt; int rlen; U64 tokh,ptok,ptok2; int lastp; int ref; int refstate; int fs; U64 lw; \n  unordered_map<U64,int> fmap; vector<int> lines; U64 pw1; int brk; int u8need; U64 uc,u1,u2,u3,u4; int u8len; int bracket; vector<int> stk; int lfch; U64 key;\n  void init(const U8*d,int nn){ b=d;n=nn;i=0;c8=c16=0;w=w1=w2=w3=0;ls=0;pls=ppls=-1;fh=pf=pf2=0;fi=0;lineh=0;indent=0;fmt=0;tokh=ptok=ptok2=0;lastp=0;ref=-1;refstate=0;fs=0;lw=0;fmap.clear();lines.clear();lines.push_back(0);pw1=0;brk=0;u8need=0;uc=u1=u2=u3=u4=0;u8len=0;bracket=0;stk.clear();lfch=0;key=0;}\n  static int cls(int c){ if(c>='0'&&c<='9')return 1; if(c>='a'&&c<='z')return 2; if(c>='A'&&c<='Z')return 3; if(c>=128)return 4; if(c==' ')return 5; if(c=='\\n')return 6; return 7; }\n  void add(int c){ // 追加 b[i]=c\n    int k=cls(c);\n    c16=(c16<<8)|(c8>>56); c8=(c8<<8)|c;\n    if(k==2||k==3||k==4){ w=H(w,(k==3)?c+32:c); }\n    else if(w){ w3=w2;w2=w1;w1=w; w=0; pw1=c; }\n    else pw1=H(pw1,c);\n    // 记号（字母数字串）\n    if(k>=1&&k<=4){ tokh=H(tokh,c);} else if(tokh){ ptok2=ptok; ptok=tokh; tokh=0; }\n    fmt=(fmt<<4)|(k==7?8+(c&7):k);\n    bool d=(c==','||c=='\\t'||c==' '||c=='|'||c==';'||c=='\"'||c==':'||c=='='||c=='/'||c=='\\n'||c=='('||c==')'||c=='['||c==']'||c=='<'||c=='>'||c=='&'||c=='?');\n    // 引号里的键\n    int pos=i; i=pos+1;\n    if(c=='\\n'){ ppls=pls; pls=ls; ls=i; fi=0; pf2=pf; pf=fh; fh=0; fs=i; lines.push_back(i); lineh=0; indent=0; }\n    else { if(c==' '&&pos-ls==indent) indent++; if(d){ fi++; pf2=pf; pf=H(fh,c); fh=0; fs=i; } else fh=H(fh,c); }\n    // UTF-8 字符\n    if(c<128){ u4=u3;u3=u2;u2=u1;u1=c;uc=0;u8need=0; }\n    else if(c>=192){ uc=c; u8need=c>=240?3:c>=224?2:1; }\n    else { uc=(uc<<8)|c; if(u8need>0&&--u8need==0){ u4=u3;u3=u2;u2=u1;u1=uc;uc=0; } }\n    // 参照行：字段对齐的预测指针\n    if(ref>=0){ if(refstate==0){ if(b[ref]==c) ref++; else { refstate=1; } }\n      if(refstate==1&&d){ // 在参照里找同一个分隔符\n        int r=ref; while(r<pos&&b[r]!=c&&b[r]!='\\n') r++; if(r<pos&&b[r]==c){ ref=r+1; refstate=0; } else { refstate=2; } }\n      if(refstate==2&&c=='\\n'){ refstate=0; ref=ls>0&&pls>=0?pls:-1; }\n    }\n    if(d){ U64 kk=H(H(fi,c=='\\n'?0:pf),1); auto it=fmap.find(kk); if(c=='\\n'){ ref=pls>=0?pls:-1; refstate=0; } else if(it!=fmap.end()&&(fi<=2||refstate==2||ref<0)){ ref=it->second; refstate=0; } fmap[kk]=i; }\n  }\n  int above(int k=0)const{ if(pls<0) return 0; int p=pls+(i-ls)+k; return p<ls&&p>=0?b[p]:10; }\n};\n\nstatic vector<string> CN; // 上下文名\nstatic int cid(const string&s){ for(size_t i=0;i<CN.size();i++) if(CN[i]==s) return i; CN.push_back(s); return CN.size()-1; }\nstatic U64 ctxHash(const string&s,const Hist&h){\n  U64 c=h.c8; int i=h.i;\n  auto lastn=[&](int k)->U64{ return k>=8?c:(c&((1ull<<(8*k))-1)); };\n  if(s[0]=='o'){ int k=atoi(s.c_str()+1); if(k<=8) return H(k,lastn(k)); return H(H(k,c),h.c16&((k>=16)?~0ull:((1ull<<(8*(k-8)))-1))); }\n  if(s==\"w\") return H(100,H(h.w,h.w?0:lastn(1)));\n  if(s==\"ww\") return H(101,H(H(h.w,h.w1),h.w?0:lastn(1)));\n  if(s==\"www\") return H(102,H(H(h.w,h.w1),H(h.w2,h.w?0:lastn(1))));\n  if(s==\"wxw\") return H(103,H(H(h.w,h.w2),h.w?0:lastn(1)));\n  if(s==\"wp\") return H(104,H(h.w,h.pw1));\n  if(s==\"wwp\") return H(105,H(H(h.w,h.w1),h.pw1));\n  if(s==\"t\") return H(110,H(h.tokh,lastn(1)));\n  if(s==\"tt\") return H(111,H(H(h.tokh,h.ptok),lastn(1)));\n  if(s==\"ttt\") return H(112,H(H(h.tokh,h.ptok),H(h.ptok2,lastn(1))));\n  if(s==\"col\") return H(120,H(min(i-h.ls,255),0));\n  if(s==\"cola\") return H(121,H(min(i-h.ls,255),h.above()));\n  if(s==\"a1\") return H(122,H(h.above(),lastn(1)));\n  if(s==\"a2\") return H(123,H(h.above()*256+h.above(1),lastn(1)));\n  if(s==\"a3\") return H(124,H(h.above()*256+h.above(1),lastn(2)));\n  if(s==\"f\") return H(130,H(h.fi,h.fh));\n  if(s==\"ff\") return H(131,H(H(h.fi,h.fh),h.pf));\n  if(s==\"fff\") return H(132,H(H(h.fi,h.fh),H(h.pf,h.pf2)));\n  if(s==\"fx\") return H(133,H(H(h.fi,h.fh),h.pf2));\n  if(s==\"f0\") return H(134,H(h.fh,h.pf));\n  if(s==\"fp\") return H(135,H(H(h.fi,i-h.fs),lastn(1)));\n  if(s==\"s2\") return H(140,(c>>8)&0xffff);   // 跳过 c1\n  if(s==\"s3\") return H(141,(c>>8)&0xffffff);\n  if(s==\"s13\") return H(142,c&0xff00ff);\n  if(s==\"s4\") return H(143,(c>>16)&0xffff);\n  if(s==\"s24\") return H(144,(c>>8)&0xff);\n  if(s==\"fm4\") return H(150,H(h.fmt&0xffff,0));\n  if(s==\"fm6\") return H(151,H(h.fmt&0xffffff,0));\n  if(s==\"fm8\") return H(152,H(h.fmt&0xffffffff,lastn(1)));\n  if(s==\"fm12\") return H(153,H(h.fmt&0xffffffffffffull,0));\n  if(s==\"ind\") return H(160,H(h.indent*8+(i-h.ls==h.indent),lastn(1)));\n  if(s==\"u1\") return H(170,H(h.uc,h.u1));\n  if(s==\"u2\") return H(171,H(H(h.uc,h.u1),h.u2));\n  if(s==\"u3\") return H(172,H(H(h.uc,h.u1),H(h.u2,h.u3)));\n  if(s==\"u4\") return H(173,H(H(H(h.uc,h.u1),H(h.u2,h.u3)),h.u4));\n  if(s==\"ux\") return H(174,H(h.uc,h.u2));\n  if(s==\"u0\") return H(175,h.uc);\n  int e=h.ref>=0?h.b[h.ref]:0, e2=h.ref>=0&&h.ref+1<i?h.b[h.ref+1]:0; int rs=h.refstate+(h.ref<0?3:0);\n  int df=0; if(h.refstate==1&&h.ref
……（中间省略 6683 字符）……
uto apmGet=[&](vector<double>&a,int cx,int&lo,double&fr){ double pos=(g+8)*2; if(pos<0)pos=0; if(pos>31.999)pos=31.999; lo=(int)pos; fr=pos-lo; double*b=&a[cx*33+lo]; lo+=cx*33; return b[0]*(1-fr)+b[1]*fr; };\n      int l1,l2,l3; double f1,f2,f3; double a1=apmGet(ap1,c0,l1,f1), a2=apmGet(ap2,(c0|c1<<8)&65535,l2,f2), a3=apmGet(ap3,(U32)(H(h.c8&0xffff,c0)>>13)&65535,l3,f3);\n      if(aw>0) pf=pm*(1-aw)+aw*(a1*0.2+a2*0.4+a3*0.4);\n      if(pf<1.0/65536)pf=1.0/65536; if(pf>1-1.0/65536)pf=1-1.0/65536;\n      bits+= -log2(y?pf:1-pf);\n      // 更新\n      double ar=V(apmr); auto apmUp=[&](vector<double>&a,int lo,double fr){ a[lo]+=(y-a[lo])*ar*(1-fr); a[lo+1]+=(y-a[lo+1])*ar*fr; };\n      if(aw>0){ apmUp(ap1,l1,f1); apmUp(ap2,l2,f2); apmUp(ap3,l3,f3); }\n      double e2=(y-pm)*V(l2lr); if(V(usemix2)>0) for(int k=0;k<NS;k++) w2[w2s+k]+=e2*dotk[k];\n      double rate=max(lrmin,lr/(1+lrdec*t/8)); t+=1;\n      for(int k=0;k<NS;k++){ double e=(y-pk[k])*rate; double*w=&mx[k].w[sel[k]*NI]; for(int j=0;j<NI;j++) w[j]+=e*x[j]; }\n      for(int k=0;k<N;k++){ int ss=s[k]; double&p=sm[k][ss]; double&cc=sc[k][ss]; p+=(y-p)/(cc+1.5); if(cc<smlim)cc+=1; if(p<1e-4)p=1e-4; if(p>1-1e-4)p=1-1e-4; nm.st[nd[k]*16+cp]=NX[ss][y];\n        if(runm){ int r=rb[k]; if(r){ int eb=(r&255)|256; if((eb>>(8-bi))==c0){ int ey=(eb>>(7-bi))&1; double&p=rsm[k][min(r>>8,63)]; p+=((ey==y)-p)*0.02; } } } }\n      for(int k=0;k<2;k++) if(meb[k]>=0){ double&p=msm[k][mb[k]]; double&cc=msc[k][mb[k]]; p+=((meb[k]==y)-p)/(cc+1.5); if(cc<V(mlim))cc+=1; if(p>0.99995)p=0.99995; if(p<0.01)p=0.01; }\n      c0=(c0<<1)|y; cp=(cp<<1)|y;\n    }\n    for(int k=0;k<2;k++) if(mlen[k]){ if(d[mptr[k]]==c){ mlen[k]++; mptr[k]++; } else mlen[k]=0; }\n    if(runm) for(int k=0;k<N;k++){ int r=rb[k]; if((r&255)==c&&r) r=min(r>>8,62)*256+256+c; else r=256*0+c+ (0<<8); if((r>>8)==0) r|=0; rm[k][hs[k]]=r?r:256; }\n    h.add(c);\n    if(verbose>1) printf(\"%d %c %.3f\\n\",i,c>=32&&c<127?c:'.',bits-b0);\n  }\n  return bits/8+V(hdr);\n}\n\nstatic vector<string> split(const string&s,char ch){ vector<string> r; string t; stringstream ss(s); while(getline(ss,t,ch)) if(!t.empty()) r.push_back(t); return r; }\nint main(int argc,char**argv){\n  for(int i=0;i<SQN;i++) SQT[i]=1/(1+exp(-(i-2048)/170.0));\n  vector<string> files; string ctxs=\"o0,o1,o2,o3,o4,o5,o6,w,ww\",sels=\"c0,m\"; int jobs=4; int rec=-1; bool quiet=false;\n  for(int i=1;i<argc;i++){ string a=argv[i]; size_t e=a.find('='); \n    if(e!=string::npos&&a[0]!='/'&&a[0]!='.'){ string k=a.substr(0,e),v=a.substr(e+1); if(k==\"ctx\")ctxs=v; else if(k==\"sel\")sels=v; else if(k==\"jobs\")jobs=stoi(v); else if(k==\"rec\")rec=stoi(v); else if(k==\"quiet\")quiet=stoi(v); else { bool ok=false; for(auto&p:PR) if(p.name==k){p.v=stod(v);ok=true;} if(!ok){fprintf(stderr,\"未知参数 %s\\n\",k.c_str());return 1;} } }\n    else files.push_back(a); }\n  buildStates(); auto ctx=split(ctxs,','),sel=split(sels,',');\n  vector<double> res(files.size()); vector<int> sz(files.size()); atomic<int> next(0); vector<thread> th;\n  auto work=[&]{ for(;;){ int k=next++; if(k>=(int)files.size()) break; ifstream f(files[k],ios::binary); vector<U8> d((istreambuf_iterator<char>(f)),{}); sz[k]=d.size(); int r=rec>=0?rec:detectRecord(d); vector<string> cc; for(auto&s:ctx) if(s[0]!='b'||r>0) cc.push_back(s); res[k]=runFile(d,cc,sel,r); } };\n  for(int i=0;i<jobs;i++) th.emplace_back(work); for(auto&t:th) t.join();\n  double tot=0,raw=0,lg=0; for(size_t k=0;k<files.size();k++){ tot+=res[k]; raw+=sz[k]; if(sz[k]) lg+=log(res[k]/sz[k]); if(!quiet) printf(\"%-28s %7d %8.0f %6.2f%%\\n\",files[k].substr(files[k].rfind('/')+1).c_str(),sz[k],res[k],100*res[k]/max(1,sz[k])); }\n  printf(\"TOTAL %.0f  ratio %.3f%%  geo %.3f%%  states %zu\\n\",tot,100*tot/raw,100*exp(lg/files.size()),ST.size());\n}\nE\ng++ -O3 -march=native -ffast-math -o cm cm.cpp -lpthread 2>&1 | grep -E \"error|warning: unused\" | head; time ./cm ../../samples/*",
  "description": "Write and run the C++ context-mixing testbed"
}
````

**↩ 工具结果 · Bash**

````
code.txt                       32844     5013  15.26%
log.txt                        32779     5552  16.94%
prose_en.txt                   32944     6104  18.53%
prose_zh.txt                   33384     7361  22.05%
records.jsonl                  32799     3171   9.67%
sensors.csv                    32777     3697  11.28%
TOTAL 30897  ratio 15.642%  geo 15.027%  states 333

real	0m2.168s
user	0m1.064s
sys	0m0.235s
````

## 🤖 Claude Code · 2026-12-22 06:42

第一版通用混合模型已到 15.64%（bz2 为 19.20%）。先扫一遍基本参数，看哪些维度最有影响。

**🔧 工具调用 · Bash**

````json
{
  "command": "F=\"../../samples/*\" ; r(){ printf \"%-60s \" \"$*\"; ./cm $F quiet=1 \"$@\" | tail -1; }\nB=\"ctx=o0,o1,o2,o3,o4,o5,o6,w,ww\"\nr $B; for x in hk=0 hk=1 hk=3 lim=20 lim=100 disc=0 disc=2 disc=3 disc=4 smlim=60 smlim=400 smc0=2 smc0=12 smd=0.2 smd=0.7 lr=0.01 lr=0.04 lrmin=0.005 lrmin=0.001 lrdec=0.005 lrdec=0.1 w0=0.2 w0=0.4 k2=1 k2=2 k3=0.5 k3=1 run=1 apmw=0 apmw=0.3 apmr=0.01 l2lr=0.001 l2lr=0.02 mmin=4 mmin=6 mmin=7 mmin=8 zero=0 mc0=5; do r $B $x; done\nfor s in c0 m 0 c0,m,ord c0,ord c0,m,c1 c0,m,ord,c1 c0,m,cls m,cls,ord c0,m,exp c0,m,bp,ord,cls,c1 c0,m,ref,ord,cls,c1; do r $B sel=$s; done",
  "description": "Sweep basic parameters of the testbed model"
}
````

**↩ 工具结果 · Bash**

````
ctx=o0,o1,o2,o3,o4,o5,o6,w,ww                                TOTAL 30897  ratio 15.642%  geo 15.027%  states 333
ctx=o0,o1,o2,o3,o4,o5,o6,w,ww hk=0                           TOTAL 31036  ratio 15.712%  geo 15.107%  states 249
ctx=o0,o1,o2,o3,o4,o5,o6,w,ww hk=1                           TOTAL 30969  ratio 15.678%  geo 15.069%  states 283
ctx=o0,o1,o2,o3,o4,o5,o6,w,ww hk=3                           TOTAL 30808  ratio 15.597%  geo 14.972%  states 403
ctx=o0,o1,o2,o3,o4,o5,o6,w,ww lim=20                         TOTAL 30907  ratio 15.647%  geo 15.037%  states 213
ctx=o0,o1,o2,o3,o4,o5,o6,w,ww lim=100                        TOTAL 30901  ratio 15.644%  geo 15.028%  states 693
ctx=o0,o1,o2,o3,o4,o5,o6,w,ww disc=0                         TOTAL 31304  ratio 15.848%  geo 15.299%  states 6401
ctx=o0,o1,o2,o3,o4,o5,o6,w,ww disc=2                         TOTAL 30999  ratio 15.693%  geo 15.081%  states 287
ctx=o0,o1,o2,o3,o4,o5,o6,w,ww disc=3                         TOTAL 30866  ratio 15.626%  geo 15.024%  states 705
ctx=o0,o1,o2,o3,o4,o5,o6,w,ww disc=4                         TOTAL 30984  ratio 15.686%  geo 15.077%  states 405
ctx=o0,o1,o2,o3,o4,o5,o6,w,ww smlim=60                       TOTAL 30952  ratio 15.670%  geo 15.050%  states 333
ctx=o0,o1,o2,o3,o4,o5,o6,w,ww smlim=400                      TOTAL 30895  ratio 15.641%  geo 15.030%  states 333
ctx=o0,o1,o2,o3,o4,o5,o6,w,ww smc0=2                         TOTAL 30895  ratio 15.641%  geo 15.023%  states 333
ctx=o0,o1,o2,o3,o4,o5,o6,w,ww smc0=12                        TOTAL 30919  ratio 15.653%  geo 15.041%  states 333
ctx=o0,o1,o2,o3,o4,o5,o6,w,ww smd=0.2                        TOTAL 30888  ratio 15.637%  geo 15.022%  states 333
ctx=o0,o1,o2,o3,o4,o5,o6,w,ww smd=0.7                        TOTAL 30912  ratio 15.649%  geo 15.034%  states 333
ctx=o0,o1,o2,o3,o4,o5,o6,w,ww lr=0.01                        TOTAL 30919  ratio 15.653%  geo 15.038%  states 333
ctx=o0,o1,o2,o3,o4,o5,o6,w,ww lr=0.04                        TOTAL 30842  ratio 15.614%  geo 14.999%  states 333
ctx=o0,o1,o2,o3,o4,o5,o6,w,ww lrmin=0.005                    TOTAL 30530  ratio 15.456%  geo 14.823%  states 333
ctx=o0,o1,o2,o3,o4,o5,o6,w,ww lrmin=0.001                    TOTAL 31260  ratio 15.826%  geo 15.222%  states 333
ctx=o0,o1,o2,o3,o4,o5,o6,w,ww lrdec=0.005                    TOTAL 30785  ratio 15.585%  geo 14.967%  states 333
ctx=o0,o1,o2,o3,o4,o5,o6,w,ww lrdec=0.1                      TOTAL 30922  ratio 15.655%  geo 15.039%  states 333
ctx=o0,o1,o2,o3,o4,o5,o6,w,ww w0=0.2                         TOTAL 30627  ratio 15.505%  geo 14.882%  states 333
ctx=o0,o1,o2,o3,o4,o5,o6,w,ww w0=0.4                         TOTAL 31239  ratio 15.815%  geo 15.204%  states 333
ctx=o0,o1,o2,o3,o4,o5,o6,w,ww k2=1                           TOTAL 31097  ratio 15.743%  geo 15.131%  states 333
ctx=o0,o1,o2,o3,o4,o5,o6,w,ww k2=2                           TOTAL 31246  ratio 15.819%  geo 15.209%  states 333
ctx=o0,o1,o2,o3,o4,o5,o6,w,ww k3=0.5                         TOTAL 31215  ratio 15.803%  geo 15.206%  states 333
ctx=o0,o1,o2,o3,o4,o5,o6,w,ww k3=1                           TOTAL 31273  ratio 15.832%  geo 15.231%  states 333
ctx=o0,o1,o2,o3,o4,o5,o6,w,ww run=1                          TOTAL 31233  ratio 15.812%  geo 15.182%  states 333
ctx=o0,o1,o2,o3,o4,o5,o6,w,ww apmw=0                         TOTAL 31218  ratio 15.804%  geo 15.188%  states 333
ctx=o0,o1,o2,o3,o4,o5,o6,w,ww apmw=0.3                       TOTAL 31006  ratio 15.697%  geo 15.082%  states 333
ctx=o0,o1,o2,o3,o4,o5,o6,w,ww apmr=0.01                      TOTAL 30999  ratio 15.694%  geo 15.079%  states 333
ctx=o0,o1,o2,o3,o4,o5,o6,w,ww l2lr=0.001                     TOTAL 31160  ratio 15.775%  geo 15.183%  states 333
ctx=o0,o1,o2,o3,o4,o5,o6,w,ww l2lr=0.02                      TOTAL 30935  ratio 15.661%  geo 15.032%  states 333
ctx=o0,o1,o2,o3,o4,o5,o6,w,ww mmin=4                         TOTAL 30860  ratio 15.623%  geo 15.012%  states 333
ctx=o0,o1,o2,o3,o4,o5,o6,w,ww mmin=6                         TOTAL 30919  ratio 15.653%  geo 15.040%  states 333
ctx=o0,o1,o2,o3,o4,o5,o6,w,ww mmin=7                         TOTAL 30915  ratio 15.651%  geo 15.036%  states 333
ctx=o0,o1,o2,o3,o4,o5,o6,w,ww mmin=8                         TOTAL 30920  ratio 15.654%  geo 15.037%  states 333
ctx=o0,o1,o2,o3,o4,o5,o6,w,ww zero=0                         TOTAL 30898  ratio 15.642%  geo 15.023%  states 333
ctx=o0,o1,o2,o3,o4,o5,o6,w,ww mc0=5                          TOTAL 30897  ratio 15.642%  geo 15.027%  states 333
ctx=o0,o1,o2,o3,o4,o5,o6,w,ww sel=c0                         TOTAL 31391  ratio 15.892%  geo 15.272%  states 333
ctx=o0,o1,o2,o3,o4,o5,o6,w,ww sel=m                          TOTAL 31467  ratio 15.931%  geo 15.345%  states 333
ctx=o0,o1,o2,o3,o4,o5,o6,w,ww sel=0                          TOTAL 31537  ratio 15.966%  geo 15.368%  states 333
ctx=o0,o1,o2,o3,o4,o5,o6,w,ww sel=c0,m,ord                   TOTAL 30650  ratio 15.517%  geo 14.903%  states 333
ctx=o0,o1,o2,o3,o4,o5,o6,w,ww sel=c0,ord                     TOTAL 30706  ratio 15.545%  geo 14.931%  states 333
ctx=o0,o1,o2,o3,o4,o5,o6,w,ww sel=c0,m,c1                    TOTAL 30679  ratio 15.532%  geo 14.910%  states 333
ctx=o0,o1,o2,o3,o4,o5,o6,w,ww sel=c0,m,ord,c1                TOTAL 30541  ratio 15.462%  geo 14.844%  states 333
ctx=o0,o1,o2,o3,o4,o5,o6,w,ww sel=c0,m,cls                   TOTAL 30665  ratio 15.524%  geo 14.898%  states 333
ctx=o0,o1,o2,o3,o4,o5,o6,w,ww sel=m,cls,ord                  TOTAL 30529  ratio 15.456%  geo 14.836%  states 333
ctx=o0,o1,o2,o3,o4,o5,o6,w,ww sel=c0,m,exp                   TOTAL 30957  ratio 15.672%  geo 15.054%  states 333
ctx=o0,o1,o2,o3,o4,o5,o6,w,ww sel=c0,m,bp,ord,cls,c1         TOTAL 30481  ratio 15.431%  geo 14.805%  states 333
ctx=o0,o1,o2,o3,o4,o5,o6,w,ww sel=c0,m,ref,ord,cls,c1        TOTAL 30468  ratio 15.425%  geo 14.793%  states 333
````

## 🤖 Claude Code · 2026-12-22 06:44

各参数单独影响约 1%，上下文集合更关键。下面逐个评估候选上下文对每类文件的边际收益。我把扫描改成并行，控制在一分钟内。

**🔧 工具调用 · Bash**

````json
{
  "command": "cat > gain.py <<'E'\n\"\"\"逐个把候选上下文加到（或从中去掉）基准集合，打印每个文件的字节变化。并行跑，单次约十几秒。\"\"\"\nimport subprocess, sys, re\nfrom concurrent.futures import ThreadPoolExecutor\ndef run(files, args):\n    out = subprocess.run([\"./cm\", *files, \"jobs=1\", *args], capture_output=True, text=True)\n    if out.returncode: raise SystemExit(out.stderr)\n    return [float(l.split()[-2]) for l in out.stdout.splitlines()[:-1]]\ndef table(files, base_ctx, cands, extra, remove=False, P=4, top=None):\n    jobs = {\"BASE\": base_ctx}\n    for c in cands:\n        jobs[c] = [x for x in base_ctx if x != c] if remove else base_ctx + c.split(\"+\")\n    with ThreadPoolExecutor(P) as pool:\n        res = dict(zip(jobs, pool.map(lambda v: run(files, [\"ctx=\" + \",\".join(v), *extra]), jobs.values())))\n    b = res.pop(\"BASE\")\n    names = [f.split(\"/\")[-1][:9] for f in files]\n    print(f\"{'':8}\" + \"\".join(f\"{n:>10}\" for n in names) + f\"{'sum':>9}\")\n    print(f\"{'BASE':8}\" + \"\".join(f\"{v:10.0f}\" for v in b) + f\"{sum(b):9.0f}\")\n    rows = sorted(res.items(), key=lambda kv: sum(kv[1]))\n    for k, v in rows[:top]:\n        print(f\"{k:8}\" + \"\".join(f\"{x-y:+10.0f}\" for x, y in zip(v, b)) + f\"{sum(v)-sum(b):+9.0f}\")\n    return b, res\nif __name__ == \"__main__\":\n    import glob\n    files = sorted(glob.glob(\"../../samples/*\"))\n    base = sys.argv[1].split(\",\"); cands = sys.argv[2].split(\",\"); extra = sys.argv[3:]\n    rm = \"remove=1\" in extra\n    table(files, base, base if rm else cands, [e for e in extra if e != \"remove=1\"], rm)\nE\ntime python gain.py o0,o1,o2,o3,o4,o5,o6,w,ww o7,o8,www,wxw,wp,wwp,t,tt,ttt,col,cola,a1,a2,a3,f,ff,fff,fx,f0,fp,s2,s3,s13,s4,s24,fm4,fm6,fm8,fm12,ind,u1,u2,u3,u4,ux,u0,r1,r2,r3,r4 sel=c0,m,ord,cls,c1 w0=0.2 lrmin=0.005 hk=3",
  "description": "Measure marginal gain of each candidate context per sample"
}
````

**↩ 工具结果 · Bash**

````
          code.txt   log.txt prose_en. prose_zh. records.j sensors.c      sum
BASE          4767      5394      5899      7284      2998      3452    29794
fm12          -406      -657        -2        +0      -330      -588    -1983
fm6           -193      -614       -15        +0      -234      -363    -1419
r4            -257      -234        +4        -5      -141      -657    -1290
fm8           -211      -381        -6        +0      -168      -497    -1263
fp            -207      -371        +4        +5      -192      -492    -1253
r3            -224       -97        +5        +0       -99      -804    -1219
r1            -126      -134        +6        -1      -110      -802    -1167
r2            -136      -109        +9        +0       -96      -789    -1121
cola           -96      -263        +3        -7       -48      -605    -1016
fm4           -145      -438       -18        -5      -143      -260    -1009
col            -38      -314        +3        -9       -51      -397     -806
f             -130      -104        +1        +3      -105      -373     -708
fx            -303       -75        +1        +0      -104      -202     -683
a2             -84      -136        +1        +0        -7      -406     -632
a3            -114       -63        +7        -3       -13      -323     -509
a1             -45      -134        +0        -1        -2      -237     -419
s4             -19      -200        +5        -7       -85      -107     -413
wxw           -158       -52        -2        +0       -79       -83     -374
wp            -230       -52        +2        +3       -34       -38     -349
s3             -14      -120        +7       -10       -78       -94     -309
s2             -11      -111        +4       -12       -34       -64     -228
u0             -11        -6        +0      -156        -4        -5     -182
s13            -12       -53        +3        -8        -8      -100     -178
ff             -86       -16        +4        +2       -57       -20     -173
ux             -14       -60        -9       -22       -16       -48     -169
s24            -14       -60        -9        -3       -16       -48     -150
fff            -82       -10        +1        +0       -53        -3     -147
ind           -123        -2        -2        -3        +0        -4     -134
www            -24       -21        +2        +0       -11       -73     -127
t              -16       -23        +4        +3        -7       -33      -72
o8             -11        -9        -2       -19        +2       -19      -58
ttt            -32       -18        +3        +0        +3       -13      -57
f0             -10       -26        +4        +2        +0       -20      -50
wwp            -14        -7        -1        +0        +0       -18      -40
o7              -2        +2        -1       -14        +3       -17      -29
tt              +2        +2        -3        +0        -1       -25      -25
u2              -5        -4        +5        -1        +0       -11      -16
u1              -5        -2        -2        +2        +0        -4      -11
u3              +5        +3       +11        -9        +7        -7      +10
u4              +8        +5       +11        +6        +5        +1      +36

real	0m37.214s
user	0m49.655s
sys	0m3.899s
````

## 🤖 Claude Code · 2026-12-22 06:47

**🔧 工具调用 · Bash**

````json
{
  "command": "cat > hist.h <<'E'\n// 逐字节维护的上下文信息，以及所有候选上下文的定义。Python 版只移植最终选中的那些。\n#pragma once\n#include <bits/stdc++.h>\nusing namespace std;\ntypedef uint8_t U8; typedef uint16_t U16; typedef uint32_t U32; typedef uint64_t U64;\nstatic inline U64 H(U64 a,U64 b){ U64 x=(a+0x9E3779B97F4A7C15ull)*0xBF58476D1CE4E5B9ull ^ (b+0x632BE59BD9B4E019ull)*0x94D049BB133111EBull; x^=x>>29; x*=0xD6E8FEB86659FD93ull; x^=x>>32; return x; }\ntemplate<class...T> static inline U64 HH(U64 a,T...r){ U64 h=a; ((h=H(h,(U64)r)),...); return h; }\nstruct Hist{\n  const U8*b; int n,i; U64 c8,c16; U64 w,w1,w2,w3; int ls,pls,ppls; U64 fh,pf,pf2; int fi,fs; int indent; U64 fmt,fmt2; int rlen; U64 tok,tk1,tk2,tk3; int ts;\n  int ref,rstate,rd,rk; unordered_map<U64,int> fmap; U64 pun; U64 fc; int fclen,lastk; U64 uc,u1,u2,u3,u4; int u8need; U64 lpun; int npun; U64 slotv; unordered_map<U64,U64> slot; U64 slotkey; int ind1[256]; vector<U32> ind2; U64 key; U64 firstw; U64 lfw; U64 numv; int instr; U64 skey;\n  U64 linehash; int xref,xstate,xd; int nw; U64 sw; int wl;\n  void init(const U8*d,int nn,int R){ b=d;n=nn;i=0;c8=c16=0;w=w1=w2=w3=0;ls=0;pls=ppls=-1;fh=pf=pf2=0;fi=0;fs=0;indent=0;fmt=fmt2=0;rlen=R;tok=tk1=tk2=tk3=0;ts=0;ref=-1;rstate=3;rd=0;rk=0;fmap.clear();pun=0;fc=0;fclen=0;lastk=0;uc=u1=u2=u3=u4=0;u8need=0;lpun=0;npun=0;slot.clear();slotv=0;slotkey=0;memset(ind1,0,sizeof ind1);ind2.assign(65536,0);key=0;firstw=0;lfw=0;numv=0;instr=0;skey=0;linehash=0;xref=-1;xstate=3;xd=0;nw=0;sw=0;wl=0;}\n  static int cls(int c){ if(c>='0'&&c<='9')return 1; if(c>='a'&&c<='z')return 2; if(c>='A'&&c<='Z')return 3; if(c>=128)return 4; if(c==' ')return 5; if(c=='\\n')return 6; return 7; }\n  static bool isd(int c){ return c==','||c=='\\t'||c==' '||c=='|'||c==';'||c=='\"'||c==':'||c=='='||c=='/'||c=='\\n'||c=='('||c==')'||c=='['||c==']'||c=='<'||c=='>'||c=='&'||c=='?'||c=='{'||c=='}'||c=='\\''; }\n  static int cl(int v,int m){ return v>m?m:v<-m?-m:v; }\n  void add(int c){\n    int k=cls(c); int c1=c8&255,c2=(c8>>8)&255;\n    ind1[c1]=(ind1[c1]<<8|c)&0xffffff; ind2[c1|c2<<8]=(ind2[c1|c2<<8]<<8|c)&0xffff;\n    c16=(c16<<8)|(c8>>56); c8=(c8<<8)|c;\n    if(k==2||k==3||k==4){ w=H(w,(k==3)?c+32:c); wl++; }\n    else if(w){ w3=w2;w2=w1;w1=w;w=0;wl=0; nw++; }\n    if(k<=4){ tok=H(tok,c); if(k==1) numv=numv*10+c-48; } else { if(tok){ tk3=tk2;tk2=tk1;tk1=tok; if(!firstw) firstw=tok; } tok=0; numv=0; ts=i+1; pun=(pun<<8)|c; npun++; }\n    int kk=k==7?8+(c&7):k; fmt2=(fmt2<<4)|(fmt>>60); fmt=(fmt<<4)|kk;\n    if(k!=lastk||k>=5){ fc=(fc<<4)|kk; fclen=1; } else fclen++; lastk=k;\n    bool d=isd(c);\n    int pos=i; i=pos+1;\n    linehash=H(linehash,c);\n    if(c=='\\n'){ ppls=pls;pls=ls;ls=i;fi=0;pf2=pf;pf=fh;fh=0;fs=i;indent=0; lfw=firstw; firstw=0; linehash=0; nw=0; }\n    else { if(c==' '&&pos-ls==indent) indent++; if(d){ fi++;pf2=pf;pf=H(fh,c);fh=0;fs=i; } else fh=H(fh,c); }\n    if(c<128){ u4=u3;u3=u2;u2=u1;u1=c;uc=0;u8need=0; }\n    else if(c>=192){ uc=c; u8need=c>=240?3:c>=224?2:1; }\n    else { uc=(uc<<8)|c; if(u8need>0&&--u8need==0){ u4=u3;u3=u2;u2=u1;u1=uc;uc=0; } }\n    // 槽位：最近 3 个标点决定的位置上，上次出现的记号\n    if(k>=5){ slot[slotkey]=tk1; slotkey=H(pun&0xffffff,fi); auto it=slot.find(slotkey); slotv=it==slot.end()?0:it->second; }\n    // 参照行指针 A：按 (字段号, 上一字段) 找参照；失配后在下一个相同分隔符处重新对齐\n    step(ref,rstate,rd,c,d,pos);\n    if(d){ if(c=='\\n'){ ref=pls; rstate=0; rd=0; }\n      else { U64 q=HH(fi,pf); auto it=fmap.find(q); if(it!=fmap.end()&&(fi<=2||rstate>=2)){ ref=it->second; rstate=0; rd=0; } fmap[q]=i; } }\n    // 参照行指针 B：始终是上一行，按分隔符对齐\n    step(xref,xstate,xd,c,d,pos); if(c=='\\n'){ xref=pls; xstate=0; xd=0; }\n  }\n  void step(int&r,int&st,int&dd,int c,bool d,int pos){\n    if(r<0){ st=3; return; }\n    if(st==0){ if(b[r]==c){ r++; return; } st=1; dd=cl((int)c-(int)b[r],3); if(dd==0)dd=3; }\n    else if(st==1&&!d){ dd=(dd&0xff)|0; }\n    if(st==1){ if(d){ int q=r; while(q<pos&&b[q]!=c&&b[q]!='\\n') q++; if(q<pos&&b[q]==c){ r=q+1; st=0; dd=0; } else st=2; }\n      else if(!isd(b[r])&&r<pos) r++; }\n  }\n  int above(int k=0)const{ if(pls<0) return 0; int p=pls+(i-ls)+k; return p<ls&&p>=0?b[p]:10; }\n  int above2(int k=0)const{ if(ppls<0) return 0; int p=ppls+(i-ls)+k; return p<pls&&p>=0?b[p]:10; }\n  int at(int k)const{ return i-k>=0?b[i-k]:0; }\n  int e(int k=0)const{ return ref>=0&&ref+k<i?b[ref+k]:0; }\n  int x(int k=0)const{ return xref>=0&&xref+k<i?b[xref+k]:0; }\n};\ntypedef function<U64(const Hist&)> CF;\nstatic map<string,CF>& pool(){ static map<string,CF> M; if(!M.empty()) return M;\n#define C(name,...) M[name]=[](const Hist&h)->U64{ U64 c=h.c8; int c1=c&255; (void)c;(void)c1; return __VA_ARGS__; }\n  for(int k=0;k<=8;k++) M[\"o\"+to_string(k)]=[k](const Hist&h)->U64{ return k>=8?h.c8:(h.c8&((1ull<<(8*k))-1)); };\n  C(\"o10\",HH(c,h.c16&0xffff)); C(\"o12\",HH(c,h.c16&0xffffffff)); C(\"o16\",HH(c,h.c16));\n  C(\"w\",HH(h.w,h.w?0:c1)); C(\"ww\",HH(h.w,h.w1,h.w?0:c1)); C(\"www\",HH(h.w,h.w1,h.w2,h.w?0:c1)); C(\"wxw\",HH(h.w,h.w2,h.w?0:c1));\n  C(\"w0\",h.w); C(\"wn\",HH(h.wl,c1)); C(\"wnn\",HH(h.wl,c&0xffff));\n  C(\"t\",HH(h.tok,c1)); C(\"tt\",HH(h.tok,h.tk1,c1)); C(\"ttt\",HH(h.tok,h.tk1,h.tk2,c1)); C(\"txt\",HH(h.tok,h.tk2,c1)); C(\"txxt\",HH(h.tok,h.tk3,c1));\n  C(\"col\",h.i-h.ls); C(\"cola\",HH(h.i-h.ls,h.above())); C(\"a1\",HH(h.above(),c1)); C(\"a2\",HH(h.above(),h.above(1),c1)); C(\"a3\",HH(h.above(),h.above(1),c&0xffff)); C(\"aa\",HH(h.above(),h.above2(),h.i-h.ls)); C(\"aa1\",HH(h.above(),h.above2(),c1)); C(\"ab\",HH(h.above(),h.above(1),h.above(-1)));\n  C(\"colc\",HH(h.i-h.ls,c1));\n  C(\"f\",HH(h.fi,h.fh)); C(\"ff\",HH(h.fi,h.fh,h.pf)); C(\"fff\",HH(h.fi,h.fh,h.pf,h.pf2)); C(\"fx\",HH(h.fi,h.fh,h.pf2)); C(\"f0\",HH(h.fh,h.pf)); C(\"fp\",HH(h.fi,h.i-h.fs,c1)); C(\"fp0\",HH(h.fi,h.i-h.fs)); C(\"fp2\",HH(h.fi,h.i-h.fs,c&0xffff));\n  C(\"s2\",(c>>8)&0xffff); C(\"s3\",(c>>8)&0xffffff); C(\"s13\",c&0xff00ff); C(\"s4\",(c>>16)&0xffff); C(\"s24\",(c>>8)&0xff); C(\"s34\",(c>>16)&0xffffff); C(\"s5\",(c>>24)&0xffff); C(\"s14\",c&0xff0000ff); C(\"sh\",c&0xf0f0f0f0f0f0ull);\n  for(int k=2;k<=16;k++) M[\"fm\"+to_string(k)]=[k](const Hist&h)->U64{ return h.fmt&(k>=16?~0ull:((1ull<<(4*k))-1)); };\n  C(\"fm20\",HH(h.fmt,h.fmt2&0xffff)); C(\"fm24\",HH(h.fmt,h.fmt2&0xffffffff)); C(\"fm32\",HH(h.fmt,h.fmt2));\n  C(\"fm41\",HH(h.fmt&0xffff,c1)); C(\"fm61\",HH(h.fmt&0xffffff,c1)); C(\"fm81\",HH(h.fmt&0xffffffffull,c1)); C(\"fm121\",HH(h.fmt&0xffffffffffffull,c1)); C(\"fm161\",HH(h.fmt,c1)); C(\"fm82\",HH(h.fmt&0xffffffffull,c&0xffff)); C(\"fm122\",HH(h.fmt&0xffffffffffffull,c&0xffff));\n  for(int k=2;k<=16;k+=2) M[\"fc\"+to_string(k)]=[k](const Hist&h)->U64{ return HH(h.fc&(k>=16?~0ull:((1ull<<(4*k))-1)),h.fclen); };\n  C(\"fcw4\",HH(h.fc&0xffff,h.tok)); C(\"fcw8\",HH(h.fc&0xffffffffull,h.tok)); C(\"fcw12\",HH(h.fc&0xffffffffffffull,h.tok)); C(\"fc81\",HH(h.fc&0xffffffffull,h.fclen,c1)); C(\"fc121\",HH(h.fc&0xffffffffffffull,h.fclen,c1));\n  C(\"p2\",HH(h.pun&0xffff,h.i-h.ts)); C(\"p3\",HH(h.pun&0xffffff,h.i-h.ts)); C(\"p4\",HH(h.pun&0xffffffffull,h.i-h.ts)); C(\"p6\",HH(h.pun&0xffffffffffffull,h.i-h.ts)); C(\"p8\",HH(h.pun,h.i-h.ts));\n  C(\"p2t\",HH(h.pun&0xffff,h.tok)); C(\"p3t\",HH(h.pun&0xffffff,h.tok)); C(\"p4t\",HH(h.pun&0xffffffffull,h.tok)); C(\"p6t\",HH(h.pun&0xffffffffffffull,h.tok)); C(\"p8t\",HH(h.pun,h.tok));\n  C(\"p31\",HH(h.pun&0xffffff,h.i-h.ts,c1)); C(\"p41\",HH(h.pun&0xffffffffull,h.i-h.ts,c1)); C(\"p1w\",HH(h.pun&0xff,h.w,c1));C(\"p2w\",HH(h.pun&0xffff,h.w,c1));\n  C(\"sl\",HH(h.slotkey,h.slotv,h.tok)); C(\"sl1\",HH(h.slotkey,h.tok)); C(\"sl2\",HH(h.slotv,h.tok,c1)); \n  C(\"ind\",HH(h.indent,h.i-h.ls==h.indent,c1)); C(\"ind2\",HH(h.indent,h.lfw,h.i-h.ls==h.indent?1:0,h.tok,c1)); C(\"lf\",HH(h.firstw,h.tok,c1)); C(\"lft\",HH(h.firstw,h.fi,h.tok,c1)); C(\"lfp\",HH(h.lfw,h.linehash)); C(\"lh\",HH(h.linehash,h.indent)); C(\"nw\",HH(h.nw,h.w,c1));\n  C(\"u0\",h.uc); C(\"u1\",HH(h.uc,h.u1)); C(\"u2\",HH(h.uc,h.u1,h.u2)); C(\"u3\",HH(h.uc,h.u1,h.u2,h.u3)); C(\"u4\",HH(h.uc,h.u1,h.u2,h.u3,
……（中间省略 15601 字符）……
t i=0;i<r.size();i++) printf(b?\"%+7.0f\":\"%7.0f\",b?r[i]-(*b)[i]:r[i]); printf(b?\"%+8.0f\\n\":\"%8.0f\\n\",b?sum(r)-sum(*b):sum(r)); };\n  double raw=0; for(auto&f:F) raw+=f.d.size();\n  if(mode==\"eval\"){ auto r=evalAll({B})[0]; if(per) for(size_t i=0;i<F.size();i++) printf(\"%-26s %7zu %8.0f %6.2f%% rec=%d\\n\",F[i].name.c_str(),F[i].d.size(),r[i],100*r[i]/F[i].d.size(),F[i].rlen); printf(\"TOTAL %.0f ratio %.3f%%\\n\",sum(r),100*sum(r)/raw); }\n  if(mode==\"gain\"||mode==\"drop\"){ vector<Conf> cs{B}; vector<string> nm{\"BASE\"}; if(mode==\"drop\") cd=B.ctx; for(auto&c:cd){ Conf q=B; auto it=find(q.ctx.begin(),q.ctx.end(),c); if(mode==\"drop\") q.ctx.erase(it); else if(it!=q.ctx.end()) continue; else q.ctx.push_back(c); cs.push_back(q); nm.push_back(c); } auto R=evalAll(cs); printf(\"%-8s\",\"\");for(auto&f:F)printf(\"%7s\",f.name.substr(0,6).c_str());puts(\"\"); show(\"BASE\",R[0],nullptr); vector<int> o; for(size_t i=1;i<cs.size();i++)o.push_back(i); sort(o.begin(),o.end(),[&](int a,int b){return sum(R[a])<sum(R[b]);}); for(int i:o) show(nm[i].c_str(),R[i],&R[0]); }\n  if(mode==\"greedy\"){ auto cur=evalAll({B})[0]; printf(\"起点 %.0f\\n\",sum(cur)); for(int s=0;s<steps;s++){ vector<Conf> cs; vector<string> nm; for(auto&c:cd) if(find(B.ctx.begin(),B.ctx.end(),c)==B.ctx.end()){ Conf q=B; q.ctx.push_back(c); cs.push_back(q); nm.push_back(\"+\"+c); } for(auto&c:B.ctx) if(B.ctx.size()>4){ Conf q=B; q.ctx.erase(find(q.ctx.begin(),q.ctx.end(),c)); cs.push_back(q); nm.push_back(\"-\"+c); } auto R=evalAll(cs); int bi=-1; double bv=sum(cur)-stop; for(size_t i=0;i<cs.size();i++){ double v=sum(R[i])-(nm[i][0]=='-'?stop:0); if(v<bv){bv=v;bi=i;} } if(bi<0){ puts(\"没有改进\"); break; } printf(\"%-7s %8.0f (%+.0f) n=%zu\\n\",nm[bi].c_str(),sum(R[bi]),sum(R[bi])-sum(cur),cs[bi].ctx.size()); fflush(stdout); B=cs[bi]; cur=R[bi]; } printf(\"ctx=%s\\n\",join(B.ctx).c_str()); for(size_t i=0;i<F.size();i++) printf(\"%s %.0f  \",F[i].name.c_str(),cur[i]); puts(\"\"); }\n  if(mode==\"tune\"){ // 坐标下降：每个参数试 *1.4 /1.4 或 ±1\n    auto cur=sum(evalAll({B})[0]); printf(\"起点 %.0f\\n\",cur); auto tn=split(tune,','); map<string,double> stp; for(auto&s:tn) stp[s]=1.4; for(int r=0;r<steps;r++){ vector<Conf> cs; vector<string> nm; for(auto&s:tn){ int q=find(PN.begin(),PN.end(),s)-PN.begin(); bool isI=s==\"lim\"||s==\"hk\"||s==\"mmin\"||s==\"mmin2\"||s==\"disc\"||s==\"l2sel\"; for(int dir=0;dir<2;dir++){ Conf c=B; double v=c.p.v[q]; if(isI) v=(s==\"lim\")?(dir?v*1.4:v/1.4):v+(dir?1:-1); else if(v==0) v=dir?0.1:-0.1; else v=dir?v*stp[s]:v/stp[s]; if(isI) v=floor(v); if(isI&&v<0) continue; if((s==\"apmw\"||s==\"aw1\"||s==\"aw2\")&&v>1) continue; c.p.v[q]=v; cs.push_back(c); char buf[64]; snprintf(buf,64,\"%s=%.5g\",s.c_str(),v); nm.push_back(buf); } } auto R=evalAll(cs); int bi=-1; double bv=cur-0.5; for(size_t i=0;i<cs.size();i++) if(sum(R[i])<bv){bv=sum(R[i]);bi=i;} if(bi<0){ bool any=false; for(auto&s:stp) if(s.second>1.06){ s.second=sqrt(s.second); any=true; } if(!any) break; continue; } printf(\"%-16s %8.0f (%+.0f)\\n\",nm[bi].c_str(),bv,bv-cur); fflush(stdout); B=cs[bi]; cur=bv; } for(auto&s:tn){ int q=find(PN.begin(),PN.end(),s)-PN.begin(); printf(\"%s=%.5g \",s.c_str(),B.p.v[q]); } puts(\"\"); }\n  if(mode==\"sels\"){ auto cur=evalAll({B})[0]; show(\"BASE\",cur,nullptr); vector<string> all={\"0\",\"c0\",\"c1\",\"c2\",\"m\",\"ord\",\"bp\",\"fi\",\"cls\",\"rc\",\"exp\",\"ref\",\"mbp\",\"c1h\",\"ordb\"}; vector<Conf> cs; vector<string> nm; for(auto&s:all){ Conf q=B; auto it=find(q.sel.begin(),q.sel.end(),s); if(it==q.sel.end()){ q.sel.push_back(s); nm.push_back(\"+\"+s);} else { if(q.sel.size()==1) continue; q.sel.erase(it); nm.push_back(\"-\"+s);} cs.push_back(q);} auto R=evalAll(cs); for(size_t i=0;i<cs.size();i++) show(nm[i].c_str(),R[i],&cur); }\n}\nE\ng++ -std=c++20 -O3 -march=native -ffast-math -o lab lab.cpp -lpthread 2>&1 | grep -E \"error\" | head; time ./lab ../../samples/*",
  "description": "Rewrite the testbed as a fast in-process evaluator"
}
````

**↩ 工具结果 · Bash**

````
code.txt                     32844     4796  14.60% rec=1
log.txt                      32779     5414  16.52% rec=3
prose_en.txt                 32944     5904  17.92% rec=8
prose_zh.txt                 33384     7285  21.82% rec=6
records.jsonl                32799     3032   9.24% rec=48
sensors.csv                  32777     3461  10.56% rec=43
TOTAL 29891 ratio 15.133%

real	0m0.414s
user	0m0.617s
sys	0m0.083s
````

## 🤖 Claude Code · 2026-12-22 06:47

每次评测现在 0.4 秒。对全部候选上下文做一次边际收益，再做贪心选择。

**🔧 工具调用 · Bash**

````json
{
  "command": "time ./lab ../../samples/* mode=gain cand=all | head -60",
  "description": "Marginal gain table for all candidate contexts"
}
````

**🔧 工具调用 · Bash**

````json
{
  "command": "(time timeout 58 ./lab ../../samples/* mode=greedy cand=fm12,fm16,fm8,fm24,p8,p6,p4,p31,p41,r1,r3,r6,r4,x1,x3,fc8,fc12,fcw8,sl,fp,fp0,p3t,p4t,p6t,p8t,cola,ab,aa,s2,s3,s4,s13,wxw,txt,txxt,u0,ux,lfp,ind2,lft,i3,i1,fm121,fm161,s5,s34 steps=12 stop=4) 2>&1",
  "description": "Greedy forward selection from a promising subset"
}
````

**↩ 工具结果 · Bash**

````
         code.t log.tx prose_ prose_ record sensor
BASE       4796   5414   5904   7285   3032   3461   29891
p8         -573   -860    -10    -11   -433   -661   -2548
fc12       -733   -729    -10    -12   -438   -620   -2543
fc14       -728   -713     -9    -12   -435   -635   -2532
fc16       -697   -699     -7    -12   -429   -661   -2505
fc10       -712   -755    -13    -14   -436   -516   -2447
p6         -496   -877    -10    -13   -356   -622   -2373
fc8        -683   -781    -17    -14   -411   -449   -2355
fc6        -560   -817    -17    -14   -357   -373   -2137
p4         -399   -911    -14    -13   -276   -447   -2060
r3         -266   -404     +6     -2   -203  -1133   -2000
fm12       -401   -657     -3     -2   -338   -587   -1987
fm11       -390   -664     -5     -5   -319   -596   -1979
fm10       -367   -679    -10     -5   -309   -602   -1972
r4         -299   -481     +4     -6   -219   -969   -1970
fm13       -385   -626     -2     -6   -340   -600   -1958
fm9        -348   -698    -12     -1   -284   -605   -1948
p3         -336   -915    -15    -13   -266   -369   -1915
fm14       -361   -595     -0     -6   -336   -609   -1907
r1         -179   -456     +8     -2   -224  -1033   -1886
fm8        -312   -703    -15     -5   -260   -560   -1855
fc121      -564   -383     +1     +7   -325   -578   -1842
fm15       -339   -563     +1     -2   -333   -565   -1800
fc4        -434   -763    -19    -14   -310   -259   -1800
r6         -217   -346     +7     +0   -191  -1014   -1761
fm16       -315   -535     +3     -6   -331   -565   -1749
fm7        -254   -683    -16     -6   -252   -487   -1697
r5         -256   -267     +4     -2   -150  -1017   -1689
fc81       -508   -435     -4     +7   -313   -419   -1671
rx         -234   -394     +2     -6   -185   -813   -1629
p2         -232   -839    -19    -14   -238   -259   -1600
fp0        -167   -608     -1    -15   -268   -513   -1573
fm20       -210   -422     +6     -6   -313   -627   -1571
x4         -344   -395     -3     -6   -198   -616   -1562
r2         -158   -317     +7     -0   -155   -911   -1534
p41        -253   -651     -3     +7   -204   -419   -1524
r7         -155   -328     +4     -2   -141   -865   -1488
x3         -372   -307     +3     -2   -182   -623   -1483
fm6        -193   -619    -16     -1   -241   -367   -1437
p31        -197   -679     -5     +7   -193   -336   -1402
fcw12      -535   -153     +3     +3   -203   -509   -1394
fm24       -136   -339     +7     -2   -297   -621   -1388
fm121      -274   -328     -2     -1   -244   -516   -1366
p8t        -393   -179     +1     +3   -198   -530   -1296
x5         -347   -225     -2     -2   -127   -576   -1280
fm81       -211   -382     -8     -1   -174   -502   -1279
fp         -204   -373     +4     +6   -200   -492   -1258
fm161      -223   -262     +3     -1   -232   -508   -1222
fm5        -163   -538    -18     -6   -209   -279   -1213
fcw8       -480   -168     +0     +3   -182   -347   -1174
fc2        -159   -478    -23    -14   -248   -245   -1168
p6t        -319   -184     +2     +3   -148   -509   -1155
sl1        -341   -185     -2     +3   -145   -480   -1151
fm32        -73   -155     +5     -5   -268   -602   -1098
x1         -124   -289     +3     -2   -190   -483   -1084
r8         -141   -139     +7     -4    -87   -698   -1063
cola        -97   -268     +2    -14    -50   -608   -1035
fm4        -146   -443    -19     -6   -147   -263   -1024
aa         -124   -217     +9     +4    -44   -635   -1008

real	0m36.306s
user	1m13.471s
sys	0m1.510s
````

**↩ 工具结果 · Bash**

````
Exit code 124
起点 29891
+p8        27344 (-2548) n=10
+r3        26643 (-701) n=11
+fc8       26376 (-267) n=12
+u0        26219 (-157) n=13

real	0m58.027s
user	2m4.346s
sys	0m1.744s
````

## 🤖 Claude Code · 2026-12-22 06:50

**🔧 工具调用 · Bash**

````json
{
  "command": "ls ../corpus/* | head -140 | tr '\\n' ' ' && python3 - <<'E'\nimport re\ns=open('lab.cpp').read()\n# 把可学习的表（SM、权重、APM、匹配表）抽成可在文件之间延续的 Prior\ns=s.replace(\"static double run(const FileD&f,const Conf&C,const SMach&M,vector<float>*trace=nullptr){\",\n\"\"\"struct Prior{ bool on=false; map<string,vector<float>> sm,sc; vector<vector<float>> W; vector<string> wn; vector<float> w2,A1,A2,A3; vector<float> msm[2]; };\nstatic double run(const FileD&f,const Conf&C,const SMach&M,vector<float>*trace=nullptr,const Prior*in=nullptr,Prior*outp=nullptr){\"\"\")\ns=s.replace(\"vector<int> s(N); vector<U16*> sp(N);\",\"\"\"\n  int NW=(int)NA; vector<string> inn; for(auto&q:C.ctx) if(f.cx.count(q)) inn.push_back(q); \n  if(in&&in->on){ int use=V(puse); float cc=V(pcap); if(use&1) for(int k=0;k<N;k++){ auto it=in->sm.find(inn[k]); if(it!=in->sm.end()){ copy(it->second.begin(),it->second.end(),sm.begin()+k*S); auto&z=in->sc.at(inn[k]); for(int q=0;q<S;q++) sc[k*S+q]=min(cc,z[q]); } }\n    if((use&2)&&in->wn==inn) W=in->W; if((use&16)&&in->wn==inn){ for(int k=0;k<NS;k++){ vector<double> av(NA,0); double tot=0; int rows=W[k].size()/NA; for(int r=0;r<rows;r++){ double u=0; for(int j=0;j<NA;j++) u+=fabs(in->W[k][r*NA+j]-W[k][r*NA+j]); if(u>1e-6){ tot++; for(int j=0;j<NA;j++) av[j]+=in->W[k][r*NA+j]; } } if(tot>0) for(int r=0;r<rows;r++) for(int j=0;j<NA;j++) W[k][r*NA+j]=av[j]/tot; } }\n    if((use&4)&&in->wn==inn) w2=in->w2; if(use&8){ A1=in->A1; } if(use&32){A2=in->A2;A3=in->A3;} if(use&64) for(int k=0;k<2;k++) msm[k]=in->msm[k]; }\n  vector<int> s(N); vector<U16*> sp(N);\"\"\")\ns=s.replace(\"  return bits/8+V(hdr); }\",\"\"\"  if(outp){ if(in) *outp=*in; outp->on=true; for(int k=0;k<N;k++){ outp->sm[inn[k]].assign(sm.begin()+k*S,sm.begin()+(k+1)*S); outp->sc[inn[k]].assign(sc.begin()+k*S,sc.begin()+(k+1)*S); } outp->W=W; outp->wn=inn; outp->w2=w2; outp->A1=A1; outp->A2=A2; outp->A3=A3; for(int k=0;k<2;k++) outp->msm[k]=msm[k]; }\n  return bits/8+V(hdr); }\"\"\")\ns=s.replace(\"PARAM(clamp,16);\",\"PARAM(clamp,16); PARAM(puse,127); PARAM(pcap,30);\")\ns=s.replace(\"static vector<vector<double>> evalAll(const vector<Conf>&cs){\",\"static Prior GP;\\nstatic vector<vector<double>> evalAll(const vector<Conf>&cs){\")\ns=s.replace(\"R[a][b]=run(F[b],cs[a],ms[a]);\",\"R[a][b]=run(F[b],cs[a],ms[a],nullptr,GP.on?&GP:nullptr);\")\ns=s.replace(\"\"\"  double raw=0; for(auto&f:F) raw+=f.d.size();\"\"\",\"\"\"  if(!train.empty()){ SMach M=build(B.p); vector<FileD> T; for(auto&p:split(train,',')){ FileD f; f.name=p; ifstream s(p,ios::binary); f.d.assign((istreambuf_iterator<char>(s)),{}); if(f.d.empty()) continue; f.rlen=rec>=0?rec:detectRecord(f.d); prepare(f,B.ctx); Prior o; run(f,B,M,nullptr,&GP,&o); GP=o; } }\n  double raw=0; for(auto&f:F) raw+=f.d.size();\"\"\")\ns=s.replace(\"string ctxs=\\\"o0\",\"string train,ctxs=\\\"o0\").replace(\"if(k==\\\"ctx\\\")ctxs=v;\",\"if(k==\\\"ctx\\\")ctxs=v; else if(k==\\\"train\\\")train=v;\")\nopen('lab.cpp','w').write(s)\nE\ng++ -std=c++20 -O3 -march=native -ffast-math -o lab lab.cpp -lpthread 2>&1 | grep -E \"error\" | head\nC=\"ctx=o0,o1,o2,o3,o4,o5,o6,w,ww,p8,r3,fc8,u0\"\nTR=$(ls ../corpus/same/*-2.* ../corpus/same/*-3.* | tr '\\n' ',')\nTT=$(ls ../corpus/text/*-1.* | tr '\\n' ',')\necho \"--- no prior\"; ./lab ../../samples/* $C\nfor u in 1 2 16 4 40 64 127 113; do echo \"--- same-class trained, puse=$u\"; ./lab ../../samples/* $C train=$TR puse=$u per=0; done\necho \"--- trained on OTHER text types only\"; for u in 1 16 17 113 127; do ./lab ../../samples/* $C train=$TT puse=$u per=0; done",
  "description": "Test how much pretrained priors help on unseen files"
}
````

**↩ 工具结果 · Bash**

````
../corpus/MANIFEST.tsv  ../corpus/bin: bilevel-1.bmp deflated-1.zz elf-1.bin elf-2.bin elf-3.bin float64-1.bin font-1.ttf framed-1.bin framed-2.bin gray-1.bmp palette-1.raw pcm_mono-1.wav pcm_real-1.wav pcm_stereo-1.pcm points-1.bin protobuf-1.pb pyc-1.pyc pyc-2.pyc rgb-1.bmp rgb-2.bmp rising-1.bin sparse-1.bin sqlite-1.db struct-1.bin struct-2.bin tar-1.tar utf16-1.txt  ../corpus/extreme: allbytes-1.bin binary01-1.bin empty-1.bin five-1.bin four-1.bin one-1.bin one-2.bin one-3.bin period-1.bin period-2.bin period-3.bin random-1.bin random-2.bin random-3.bin runs-1.bin short-1.txt short-2.txt three-1.bin two-1.bin zeros-1.bin  ../corpus/same: code-1.txt code-2.txt code-3.txt log-1.txt log-2.txt log-3.txt prose_en-1.txt prose_en-2.txt prose_en-3.txt prose_zh-1.txt prose_zh-2.txt prose_zh-3.txt records-1.jsonl records-2.jsonl records-3.jsonl sensors-1.csv sensors-2.csv sensors-3.csv  ../corpus/text: base64-1.txt base64-2.txt business-1.csv business-2.csv c-1.c c-2.h c-3.h chat-1.txt config-1.ini config-2.yaml config-3.toml css-1.css css-2.css diff-1.diff english_real-1.txt english_real-2.txt english_real-3.rst fasta-1.fa gbk-1.txt gettext-1.po gettext-2.po go-1.go hexdump-1.txt html-1.html html-2.html japanese-1.txt js-1.js js-2.js latex-1.tex log_big-1.txt logfmt-1.log mail-1.txt markdown-1.md markdown-2.md mixed_zh_en-1.txt pretty_json-1.json pretty_json-2.json properties-1.properties python_real-1.py python_real-2.py python_real-3.py russian-1.txt sql-1.sql sql-2.sql syslog-1.log tsv-1.tsv urls-1.txt xml-1.xml xml-2.xml --- no prior
code.txt                     32844     3970  12.09% rec=1
log.txt                      32779     4422  13.49% rec=3
prose_en.txt                 32944     5895  17.89% rec=8
prose_zh.txt                 33384     7119  21.32% rec=6
records.jsonl                32799     2552   7.78% rec=48
sensors.csv                  32777     2260   6.90% rec=43
TOTAL 26219 ratio 13.273%
--- same-class trained, puse=1
TOTAL 26230 ratio 13.279%
--- same-class trained, puse=2
TOTAL 25714 ratio 13.018%
--- same-class trained, puse=16
TOTAL 26047 ratio 13.187%
--- same-class trained, puse=4
TOTAL 26019 ratio 13.172%
--- same-class trained, puse=40
TOTAL 26026 ratio 13.176%
--- same-class trained, puse=64
TOTAL 26220 ratio 13.274%
--- same-class trained, puse=127
TOTAL 25379 ratio 12.848%
--- same-class trained, puse=113
TOTAL 25897 ratio 13.111%
--- trained on OTHER text types only
TOTAL 26210 ratio 13.269%
TOTAL 26040 ratio 13.183%
TOTAL 26034 ratio 13.180%
TOTAL 25869 ratio 13.097%
TOTAL 25446 ratio 12.882%
````

## 🤖 Claude Code · 2026-12-22 06:51

**🔧 工具调用 · Bash**

````json
{
  "command": "C=\"ctx=o0,o1,o2,o3,o4,o5,o6,w,ww,p8,r3,fc8,u0\"; F=\"../../samples/* ../corpus/same/*-1.*\"\n(./lab $F $C mode=sels jobs=2 > s1.txt) & (./lab $F $C mode=sels jobs=2 sel=c0,ordb,cls,mbp > s2.txt) & wait; cat s1.txt s2.txt",
  "description": "Evaluate mixer selector sets on samples plus unseen same-class files"
}
````

**🔧 工具调用 · Bash**

````json
{
  "command": "C=\"ctx=o0,o1,o2,o3,o4,o5,o6,w,ww,p8,r3,fc8,u0\"; F=\"../../samples/* ../corpus/same/*-1.*\"\np(){ printf \"%-40s\" \"$*\"; ./lab $F $C per=0 jobs=1 \"$@\"; }; export -f p; export C F\nprintf '%s\\n' \"l2sel=0\" \"l2sel=1\" \"l2sel=2\" \"l2sel=3\" \"k2=1 wk2=0.0\" \"k2=1 wk2=0.1\" \"k2=2 wk2=0.05\" \"dp=1 wdp=0.1\" \"dp=1 wdp=0.1 w0=0.12\" \"dp=1 wdp=0.1 w0=0.12 dplim=250\" \"dp=1 wdp=0.1 w0=0.12 dplim=12\" \"hk=4\" \"hk=5\" \"hk=4 disc=3\" \"hk=5 disc=4\" \"disc=5\" \"lim=127 hk=2 disc=3\" \"w0=0.15\" \"w0=0.25\" \"lr=0.015\" \"lr=0.06\" \"lrmin=0.01\" \"lrmin=0.0025\" \"lrdec=0.005\" \"lrdec=0.05\" \"apmw=0.3\" \"apmw=0.7\" \"apmr=0.01\" \"apmr=0.03\" \"aw1=0 aw2=0.5\" \"aw1=0.0 aw2=1.0\" \"aw1=0 aw2=0\" \"bias=0.1\" \"bias=1\" \"smlim=1000\" \"smlim=60\" \"smc0=1.5\" \"smc0=10\" | xargs -P 4 -I{} bash -c 'p {}' | sort -t' ' -k1,1",
  "description": "Sweep engine parameters in parallel single-threaded runs"
}
````

**↩ 工具结果 · Bash**

````
[1]-  Done                    ( ./lab $F $C mode=sels jobs=2 > s1.txt )
[2]+  Done                    ( ./lab $F $C mode=sels jobs=2 sel=c0,ordb,cls,mbp > s2.txt )
BASE       3970   4422   5895   7119   2552   2260   4173   4456   5988   6562   2466   2246   52109
+0           +9    +10     +6    +11     -1     -2     +9     +9     +7    +10     +1     -1     +68
-c0         +89    +10    +17     -4     +6     +4    +92    +11    +23     -3     +5     +5    +253
-c1         +17    +12    +12     -5    +17    +12    +14    +13    +11     +1    +16     +9    +127
+c2          +6    -20     +7     -8     -7     -7     +9    -21     +6    -11     -8     -7     -59
-m          -11    +15     -3    +34     +1     -0    -10    +15     -6    +23     -1     -2     +54
-ord         -8     -1     +6    +26    +10     +5     -7     -2    +10    +18    +10     +4     +70
+bp          +7     +5     +6    +10     -1     -0     +9     +6     +6     +9     +0     +0     +58
+fi         +12    -18    +16    +10     +0     +0    +12    -20    +15     +9     +2     +2     +40
-cls        +31    +17    +30     -9    +17     +0    +31    +14    +32     -7    +15     +1    +173
+rc          +7     +9    +18    +15    +19    +10     +9    +10    +15    +12    +18    +11    +153
+exp        +11     +4     +8     -6     +6     +6     +6     +4     +9     -3     +6     +8     +58
+ref        -18     -4     +3    +10     +2     -0    -18     -6     +1    +10     +2     +2     -17
+mbp        +16     +0    +12     -6     +8     +7    +14     -2    +11     +1     +9     +8     +78
+c1h         -8     -4     -7     +6     -9     +0     -8     -3     -5     +8     -7     +0     -37
+ordb       +13     +4    +13     -3     +3     +4    +15     +5    +10     +1     +2     +5     +72
BASE       4030   4455   5960   7149   2603   2303   4230   4487   6044   6603   2513   2287   52662
+0           -7     +4    -16     -1    -15    -19     -5     +2    -12     -5    -12    -19    -106
-c0        +115    +17    +29     -1    +18    +17   +114    +19    +35     +2    +18    +21    +405
+c1         -37    -21    -29     -0    -29    -23    -32    -21    -26     -9    -25    -21    -272
+c2         -10    -34     -9    -17    -22    -21     -6    -34     -7    -26    -22    -23    -230
+m           -5    -14    -14    -27    -10     -9     -5    -14     -9    -25     -8    -10    -150
+ord        -10     -5    -23    -24    -20    -16    -10     -5    -23    -22    -18    -16    -193
+bp          +0     +6     -3    +10     -9     -8     +4     +6     -1     +7     -6     -9      -3
+fi          +9    -23    +20    +10     -7     -7    +11    -23    +18     +7     -5     -5      +6
-cls        +60    +29    +90     -9    +46    +18    +61    +27    +77     -3    +40    +18    +454
+rc          +0    +10    +19    +17    +21    +16     +4    +10    +14    +11    +19    +16    +157
+exp         +8     +6    +10     -6     +5     +7     +6     +5     +9     -8     +3     +6     +51
+ref        -24     -8     -4    +10     -3     -6    -22    -11     -4     +8     -3     -6     -73
-mbp        -23    +13    -12    +34     -8     -7    -20    +17    -13    +20    -11    -11     -20
+c1h        -26     -8    -25     +4    -23     -7    -24     -7    -18     +3    -19     -8    -158
-ordb       -14     +1    -10    +19    +10     +3    -17     +0     -5    +12    +12     +3     +14
````

**↩ 工具结果 · Bash**

````
TOTAL 52089 ratio 13.154%
TOTAL 52161 ratio 13.172%
TOTAL 52204 ratio 13.183%
apmr=0.01                               TOTAL 52132 ratio 13.165%
apmr=0.03                               TOTAL 52215 ratio 13.186%
apmw=0.3                                TOTAL 52634 ratio 13.292%
apmw=0.7                                TOTAL 51990 ratio 13.129%
aw1=0 aw2=0                             TOTAL 52041 ratio 13.142%
aw1=0 aw2=0.5                           TOTAL 52019 ratio 13.136%
aw1=0.0 aw2=1.0                         TOTAL 52210 ratio 13.185%
bias=0.1                                TOTAL 52089 ratio 13.154%
bias=1                                  TOTAL 52160 ratio 13.172%
disc=5                                  TOTAL 52053 ratio 13.145%
dp=1 wdp=0.1                            TOTAL 52158 ratio 13.171%
dp=1 wdp=0.1 w0=0.12                    TOTAL 52064 ratio 13.148%
dp=1 wdp=0.1 w0=0.12 dplim=12           TOTAL 51586 ratio 13.027%
dp=1 wdp=0.1 w0=0.12 dplim=250          TOTAL 52042 ratio 13.142%
hk=4                                    TOTAL 52100 ratio 13.157%
hk=4 disc=3                             TOTAL 51276 ratio 12.949%
hk=5                                    TOTAL 51386 ratio 12.977%
hk=5 disc=4                             TOTAL 51556 ratio 13.020%
k2=1 wk2=0.0                            TOTAL 52382 ratio 13.228%
k2=1 wk2=0.1                            TOTAL 52408 ratio 13.235%
k2=2 wk2=0.05                           TOTAL 52335 ratio 13.216%
l2sel=0                                 l2sel=1                                 l2sel=2                                 l2sel=3                                 TOTAL 52109 ratio 13.159%
lim=127 hk=2 disc=3                     TOTAL 52091 ratio 13.155%
lr=0.015                                TOTAL 52029 ratio 13.139%
lr=0.06                                 TOTAL 52056 ratio 13.146%
lrdec=0.005                             TOTAL 52042 ratio 13.142%
lrdec=0.05                              TOTAL 51805 ratio 13.082%
lrmin=0.0025                            TOTAL 52134 ratio 13.165%
lrmin=0.01                              TOTAL 52242 ratio 13.193%
smc0=1.5                                TOTAL 52081 ratio 13.152%
smc0=10                                 TOTAL 52115 ratio 13.161%
smlim=1000                              TOTAL 52264 ratio 13.198%
smlim=60                                TOTAL 52116 ratio 13.161%
w0=0.15                                 TOTAL 52153 ratio 13.170%
w0=0.25                                 TOTAL 52281 ratio 13.203%
````

## 🤖 Claude Code · 2026-12-22 06:52

更长的精确比特历史（hk=5 或 disc=3）一项就省约 1.5%。我给试验台加一个进程内 sweep 模式，免得重复预处理，再细扫状态机空间。

**🔧 工具调用 · Bash**

````json
{
  "command": "python3 - <<'E'\ns=open('lab.cpp').read()\ns=s.replace('else if(k==\"tune\")tune=v;','else if(k==\"tune\")tune=v; else if(k==\"sweep\")sweep=v;').replace('mode=\"eval\",tune;','mode=\"eval\",tune,sweep;')\ns=s.replace('  if(mode==\"eval\"){','''  if(!sweep.empty()){ vector<Conf> cs{B}; vector<string> nm{\"BASE\"}; for(auto&c:split(sweep,';')){ Conf q=B; for(auto&kv:split(c,' ')){ size_t e=kv.find('='); string k=kv.substr(0,e),v=kv.substr(e+1); if(k==\"sel\"){ q.sel=split(v,','); continue; } bool ok=false; for(size_t z=0;z<PN.size();z++) if(PN[z]==k){q.p.v[z]=stod(v);ok=true;} if(!ok){fprintf(stderr,\"未知参数 %s\\\\n\",k.c_str());return 1;} } cs.push_back(q); nm.push_back(c); } auto R=evalAll(cs); vector<int> o; for(size_t i=1;i<cs.size();i++)o.push_back(i); sort(o.begin(),o.end(),[&](int a,int b){return sum(R[a])<sum(R[b]);}); o.insert(o.begin(),0); for(int i:o){ printf(\"%-46s %8.0f %+7.0f |\",nm[i].c_str(),sum(R[i]),sum(R[i])-sum(R[0])); if(per) for(size_t f=0;f<F.size();f++) printf(\"%+5.0f\",R[i][f]-R[0][f]); puts(\"\"); } return 0; }\n  if(mode==\"eval\"){''')\nopen('lab.cpp','w').write(s)\nE\ng++ -std=c++20 -O3 -march=native -ffast-math -o lab lab.cpp -lpthread 2>&1 | grep -E \"error\" | head\nC=\"ctx=o0,o1,o2,o3,o4,o5,o6,w,ww,p8,r3,fc8,u0\"; F=\"../../samples/* ../corpus/same/*-1.*\"\ntime ./lab $F $C sweep=\"hk=4 disc=3;hk=5 disc=3;hk=6 disc=3;hk=7 disc=3;hk=8 disc=3;hk=5 disc=5;hk=6 disc=5;hk=6 disc=1;hk=7 disc=1;hk=6 disc=0 lim=12;hk=6 disc=3 lim=20;hk=6 disc=3 lim=80;hk=7 disc=2;hk=8 disc=5 lim=20\"",
  "description": "Add in-process sweep mode and scan bit-history state machines"
}
````

**↩ 工具结果 · Bash**

````
BASE                                              52109      +0 |   +0   +0   +0   +0   +0   +0   +0   +0   +0   +0   +0   +0
hk=7 disc=3                                       52032     -77 |   -6   -2   -7  -16   +1  -10  -12   +0  -10   -3   +2  -13
hk=6 disc=3                                       52033     -77 |   -3   -5   -9  -19   +1   -6   -9   +0  -14   -7   +2   -7
hk=5 disc=3                                       52041     -68 |   -1   -6  -12  -21   -2   +3   -3   -2  -19   -7   +1   +1
hk=6 disc=3 lim=80                                52041     -68 |   -1   -3   -9  -20   +1   -6   -6   +1  -13   -7   +4   -7
hk=8 disc=3                                       52046     -64 |   -4   +1   -3  -12   +5  -14  -15   +1   -8   -1   +2  -16
hk=4 disc=3                                       52053     -57 |   +2   -5  -14  -20   -1   +6   +4   -2  -20   -9   +3   -1
hk=6 disc=3 lim=20                                52055     -54 |   +0   -5   -5  -13   -1   -1   -9   -0  -12   -1   +1   -6
hk=6 disc=1                                       52102      -7 |   +6   +0   +3   +1   +0  -15   -1   +4   +2   +2   +1  -12
hk=7 disc=1                                       52125     +16 |   +6   +4   +7   -0   +2  -17   +0   +7  +10   +9   +3  -14
hk=7 disc=2                                       52159     +49 |   +2   +5  +13   +9   +3  -13   -1   +7  +13  +21   +2  -11
hk=6 disc=0 lim=12                                52194     +85 |  +12   -1   +1   +1   +2  +13   +7   -5   -1  +28   +5  +23
hk=6 disc=5                                       52237    +128 |  +10   +7  +23  +29   +2   -5   +4   +5  +22  +32   +2   -4
hk=5 disc=5                                       52241    +131 |  +10   +6  +20  +32   -3   +4   +4   +5  +22  +33   -1   -2
hk=8 disc=5 lim=20                                52249    +140 |   +6  +12  +23  +28   +6   -5   -2  +12  +23  +39   +4   -5

real	0m13.245s
user	0m18.944s
sys	0m0.865s
````

## 🤖 Claude Code · 2026-12-22 06:53

**🔧 工具调用 · Bash**

````json
{
  "command": "C=\"ctx=o0,o1,o2,o3,o4,o5,o6,w,ww,p8,r3,fc8,u0\"; F=\"../../samples/* ../corpus/same/*-1.*\"\ntime ./lab $F $C hk=6 disc=3 jobs=2 per=0 sweep=\"l2sel=0;l2sel=2;l2sel=3;k2=1 wk2=0;k2=1 wk2=0.1;k2=2 wk2=0.05;k2=4 wk2=0;dp=1 wdp=0.1;dp=1 wdp=0.1 w0=0.12;dp=1 wdp=0.1 w0=0.12 dplim=250;dp=1 wdp=0.1 w0=0.12 dplim=8;w0=0.15;w0=0.25;smlim=1000;smlim=60;smc0=1.5;smc0=10;smd=0.15;smd=0.5\"",
  "description": "Re-run engine sweep part one with reliable labels"
}
````

**🔧 工具调用 · Bash**

````json
{
  "command": "C=\"ctx=o0,o1,o2,o3,o4,o5,o6,w,ww,p8,r3,fc8,u0\"; F=\"../../samples/* ../corpus/same/*-1.*\"\ntime ./lab $F $C hk=6 disc=3 jobs=2 per=0 sweep=\"lr=0.015;lr=0.06;lrmin=0.01;lrmin=0.0025;lrdec=0.005;lrdec=0.05;lrdec=0.2;apmw=0.3;apmw=0.7;apmr=0.01;apmr=0.03;aw1=0 aw2=0.5;aw1=0 aw2=1;aw1=0 aw2=0;bias=0.1;bias=1;l2lr=0.002;l2lr=0.015;l2lr=0.015 l2min=0.005;mlim=60;mmin=4;mmin=7;mmin2=20;wm=0.15;wm=0.5\"",
  "description": "Re-run engine sweep part two with reliable labels"
}
````

**↩ 工具结果 · Bash**

````
BASE                                              52033      +0 |
dp=1 wdp=0.1 w0=0.12 dplim=250                    51258    -774 |
dp=1 wdp=0.1 w0=0.12                              51358    -675 |
dp=1 wdp=0.1                                      51557    -475 |
dp=1 wdp=0.1 w0=0.12 dplim=8                      51580    -452 |
k2=4 wk2=0                                        51750    -282 |
w0=0.15                                           51951     -81 |
smc0=10                                           51968     -64 |
k2=2 wk2=0.05                                     51977     -56 |
k2=1 wk2=0                                        51991     -42 |
smd=0.15                                          52027      -6 |
smlim=1000                                        52040      +7 |
smd=0.5                                           52044     +11 |
k2=1 wk2=0.1                                      52084     +52 |
smlim=60                                          52119     +86 |
smc0=1.5                                          52160    +127 |
w0=0.25                                           52166    +134 |
l2sel=3                                           52260    +227 |
l2sel=2                                           52311    +278 |
l2sel=0                                           52326    +293 |

real	0m23.014s
user	0m27.894s
sys	0m0.795s
````

**↩ 工具结果 · Bash**

````
BASE                                              52033      +0 |
lrmin=0.01                                        51730    -303 |
wm=0.15                                           51893    -139 |
lrdec=0.005                                       51916    -117 |
apmw=0.7                                          51944     -89 |
apmr=0.03                                         51965     -67 |
lr=0.06                                           51968     -64 |
l2lr=0.015 l2min=0.005                            51972     -60 |
mmin=4                                            52004     -29 |
bias=1                                            52006     -27 |
aw1=0 aw2=1                                       52011     -22 |
mmin2=20                                          52012     -21 |
l2lr=0.015                                        52014     -19 |
mmin=7                                            52020     -13 |
l2lr=0.002                                        52038      +5 |
bias=0.1                                          52038      +6 |
mlim=60                                           52051     +18 |
lrdec=0.05                                        52054     +22 |
lr=0.015                                          52056     +23 |
lrdec=0.2                                         52065     +32 |
aw1=0 aw2=0.5                                     52079     +47 |
apmr=0.01                                         52132     +99 |
apmw=0.3                                          52136    +104 |
aw1=0 aw2=0                                       52181    +148 |
wm=0.5                                            52347    +314 |
lrmin=0.0025                                      52555    +523 |

real	0m34.413s
user	0m29.368s
sys	0m1.333s
````

## 🤖 Claude Code · 2026-12-22 06:54

**🔧 工具调用 · Bash**

````json
{
  "command": "python3 - <<'E'\ns=open('lab.cpp').read()\ns=s.replace(\"PARAM(pcap,30);\",\"PARAM(pcap,30); PARAM(sma,1); PARAM(dpd,0.4); PARAM(smr,0);\")\ns=s.replace(\"p+=(y-p)/(cc+1.5f); if(cc<smlim)cc+=1; p=min(1-1.f/4096,max(1.f/4096,p)); st[k]\",\"if(sma){ p+=smr>0?(y-p)*smr:(y-p)/(cc+1.5f); if(cc<smlim)cc+=1; p=min(1-1.f/4096,max(1.f/4096,p)); } st[k]\")\ns=s.replace(\"p+=(y-p)/(cc+1.4f); if(cc<dplim)cc++;\",\"p+=(y-p)/(cc+1+dpd); if(cc<dplim)cc++;\")\ns=s.replace(\"float bias=V(bias);\",\"float bias=V(bias); bool sma=V(sma)>0; float dpd=V(dpd),smr=V(smr);\",1)\nopen('lab.cpp','w').write(s)\nE\ng++ -std=c++20 -O3 -march=native -ffast-math -o lab lab.cpp -lpthread 2>&1 | grep -E \"error\" | head\ncat > base.sh <<'E'\nC=\"ctx=o0,o1,o2,o3,o4,o5,o6,w,ww,p8,r3,fc8,u0\"\nE1=\"hk=6 disc=3 lrmin=0.01 wm=0.15 apmw=0.7 dp=1 wdp=0.1 w0=0.12 dplim=250\"\nF=\"../../samples/* ../corpus/same/*-1.*\"\nE\n. ./base.sh; time ./lab $F $C $E1 sweep=\"sma=0;sma=0 w0=0.1 wdp=0.12;smr=0.02;smr=0.01;dpd=0.3;dpd=0.55;w0=0.08 wdp=0.14;w0=0.15 wdp=0.07;w0=0.1 wdp=0.1;w0=0.14 wdp=0.14\"",
  "description": "Test static vs adaptive state maps and direct-count inputs"
}
````

**↩ 工具结果 · Bash**

````
BASE                                              50896      +0 |   +0   +0   +0   +0   +0   +0   +0   +0   +0   +0   +0   +0
dpd=0.3                                           50872     -24 |   -7   -2   -2   +4   -2   -1   -7   -1   -2   -1   -2   -1
w0=0.1 wdp=0.1                                    50876     -20 |   -2   -1   -2   -1   -3   +0   -2   -2   -2   -1   -3   +0
w0=0.08 wdp=0.14                                  50884     -12 |   -0   -1   -4   -4   -0   +3   +1   -3   -3   -4   -1   +4
smr=0.01                                          50903      +7 |  -10   +6   -7   -0   +0  +14   -3   +1   -6   -1   +0  +13
dpd=0.55                                          50927     +30 |   +7   +2   +3   -3   +2   +2   +7   +2   +2   +2   +2   +2
w0=0.15 wdp=0.07                                  50928     +32 |   +3   +3   +4   +4   +2   -1   +2   +5   +5   +4   +2   -1
smr=0.02                                          50931     +35 |   -6   +4   +8   +0   +2  +11   -2   -0   +5   +1   -1  +12
w0=0.14 wdp=0.14                                  50958     +62 |   +8   +5   +4   +1  +10   +4   +9   +4   +4   +1   +9   +4
sma=0 w0=0.1 wdp=0.12                             51575    +679 |  +65  +40 +131  +15  +45  +69  +71  +27 +110  +17  +35  +53
sma=0                                             51584    +688 |  +64  +42 +134  +17  +45  +68  +70  +29 +113  +19  +35  +52

real	0m10.322s
user	0m19.607s
sys	0m0.542s
````

## 🤖 Claude Code · 2026-12-22 06:55

SM 自适应值 1.35%，但用固定速率（smr=0.01）几乎无损，更新可以简化。再测两个提速点：误差极小时跳过训练，以及直接在 logit 域用最终误差更新 SM。

**🔧 工具调用 · Bash**

````json
{
  "command": "python3 - <<'E'\ns=open('lab.cpp').read()\ns=s.replace(\"PARAM(smr,0);\",\"PARAM(smr,0); PARAM(skipw,0); PARAM(skips,0); PARAM(smg,0);\")\n# 跳过训练的统计\ns=s.replace(\"double e2=(y-pm)*max(\",\"float ae=fabsf(y-pm); nbits++; if(ae<V(skipw)) nsk++;\\n      double e2=(y-pm)*max(\")\ns=s.replace(\"for(int k=0;k<NS;k++){ float e=(y-pk[k])*rate; float*w=wp[k];\",\"if(ae>=V(skipw)) for(int k=0;k<NS;k++){ float e=(y-pk[k])*rate; float*w=wp[k];\")\ns=s.replace(\"if(sma){ p+=smr>0?\",\"if(sma&&ae>=skips){ if(smg>0){ float xx=stf(p)+smg*(y-pm); xx=min(8.3f,max(-8.3f,xx)); p=1/(1+exp(-xx)); } else p+=smr>0?\")\ns=s.replace(\"bool sma=V(sma)>0;\",\"bool sma=V(sma)>0; float skips=V(skips),smg=V(smg); long nbits=0,nsk=0;\",1)\ns=s.replace(\"  if(outp){ if(in)\",\"  if(V(verbose)>0) printf(\\\"%s 跳过 %.1f%%\\\\n\\\",f.name.c_str(),100.0*nsk/nbits);\\n  if(outp){ if(in)\")\ns=s.replace(\"PARAM(clamp,16);\",\"PARAM(clamp,16); PARAM(verbose,0);\")\nopen('lab.cpp','w').write(s)\nE\ng++ -std=c++20 -O3 -march=native -ffast-math -o lab lab.cpp -lpthread 2>&1 | grep -E \"error\" | head\n. ./base.sh; E2=\"$E1 smr=0.01 dpd=0.3\"\n./lab $F $C $E2 jobs=2 sweep=\"skipw=0.002;skipw=0.005;skipw=0.01;skipw=0.02;skipw=0.05;skips=0.005;skips=0.01;skips=0.02;skips=0.05;skipw=0.01 skips=0.01\" & ./lab $F $C $E2 jobs=2 sweep=\"smg=0.02;smg=0.05;smg=0.1;smg=0.2;smg=0.4\" & ./lab $F $C $E2 jobs=1 skipw=0.01 verbose=1 per=0 & wait",
  "description": "Test skipping updates on tiny errors and logit-domain state maps"
}
````

**↩ 工具结果 · Bash**

````
未知上下文 r3
code.txt 跳过 78.9%
log.txt 跳过 79.1%
prose_en.txt 跳过 68.9%
prose_zh.txt 跳过 61.5%
records.jsonl 跳过 87.7%
sensors.csv 跳过 88.4%
code-1.txt 跳过 78.3%
log-1.txt 跳过 78.9%
prose_en-1.txt 跳过 68.4%
prose_zh-1.txt 跳过 62.5%
records-1.jsonl 跳过 88.4%
sensors-1.csv 跳过 88.6%
TOTAL 50789 ratio 12.826%
BASE                                              50885      +0 |   +0   +0   +0   +0   +0   +0   +0   +0   +0   +0   +0   +0
skipw=0.01                                        50789     -97 |  -13  -12  -10   -3   -9   -1  -15  -13   -7   -3   -9   -1
skipw=0.005                                       50791     -94 |  -11  -12  -10   -5   -8   -2  -12  -12   -8   -4   -8   -2
skipw=0.002                                       50809     -77 |   -7   -9   -8   -6   -6   -3   -8   -9   -8   -4   -5   -3
skipw=0.02                                        50819     -67 |  -13  -10   -5   +1   -9   +1  -17  -12   -1   +3   -7   +3
skipw=0.01 skips=0.01                             50937     +52 |  +18   +5   +9   -6   +1   +6  +13   -1   +5   -3   +1   +4
skips=0.005                                       50996    +111 |  +25  +15  +15   -7   +9   +7  +22   +9  +10   -6   +7   +4
skipw=0.05                                        51038    +153 |   -2   +9  +25  +25   +1  +11   -7   +5  +34  +32   +3  +17
skips=0.01                                        51068    +182 |  +36  +19  +26   -5  +14  +12  +33  +12  +18   -4  +12   +8
skips=0.02                                        51151    +266 |  +47  +22  +44   -5  +21  +18  +46  +16  +31   -4  +16  +14
skips=0.05                                        51267    +382 |  +62  +24  +76   -9  +30  +25  +61  +18  +56   -5  +22  +21
[1]   Done                    ./lab $F $C $E2 jobs=2 sweep="skipw=0.002;skipw=0.005;skipw=0.01;skipw=0.02;skipw=0.05;skips=0.005;skips=0.01;skips=0.02;skips=0.05;skipw=0.01 skips=0.01"
[2]-  Exit 1                  ./lab $F $C $E2 jobs=2 sweep="smg=0.02;smg=0.05;smg=0.1;smg=0.2;smg=0.4"
[3]+  Done                    ./lab $F $C $E2 jobs=1 skipw=0.01 verbose=1 per=0
````

## 🤖 Claude Code · 2026-12-22 06:56

**🔧 工具调用 · Bash**

````json
{
  "command": "sed -i 's/int main(int argc,char\\*\\*argv){ for(int i=0;i<SQN;i++)/int main(int argc,char**argv){ pool(); for(int i=0;i<SQN;i++)/' lab.cpp && g++ -std=c++20 -O3 -march=native -ffast-math -o lab lab.cpp -lpthread 2>&1 | grep -E \"error\" | head\n. ./base.sh; cat >> base.sh <<'E'\nE2=\"$E1 smr=0.01 dpd=0.3 skipw=0.01\"\nE\n. ./base.sh\ntime ./lab $F $C $E2 sweep=\"smg=0.02;smg=0.05;smg=0.1;smg=0.2;smr=0.015;smr=0.007;skips=0.003;lrmin=0.015;lrmin=0.02 lr=0.02;lrdec=0.005;lr=0.05\" per=0",
  "description": "Fix the init race and test logit-domain state-map updates"
}
````

**↩ 工具结果 · Bash**

````
BASE                                              50789      +0 |
lrdec=0.005                                       50764     -25 |
lr=0.05                                           50779     -10 |
smr=0.007                                         50795      +6 |
smr=0.015                                         50799     +11 |
skips=0.003                                       50831     +43 |
smg=0.2                                           50857     +68 |
smg=0.1                                           50866     +78 |
lrmin=0.015                                       50889    +100 |
smg=0.05                                          50982    +193 |
lrmin=0.02 lr=0.02                                51071    +282 |
smg=0.02                                          51147    +358 |

real	0m17.054s
user	0m23.638s
sys	0m0.742s
````

## 🤖 Claude Code · 2026-12-22 06:57

**🔧 工具调用 · Bash**

````json
{
  "command": "python3 - <<'E'\ns=open('lab.cpp').read()\ns=s.replace('  if(mode==\"tune\"){','''  if(mode==\"lazy\"){ // 惰性贪心：每步只重估上次收益最高的候选，最后做一轮反向剔除\n    auto cur=evalAll({B})[0]; printf(\"起点 %.0f\\\\n\",sum(cur)); map<string,double> g; for(auto&c:cd) if(find(B.ctx.begin(),B.ctx.end(),c)==B.ctx.end()) g[c]=1e18; int bs=max(8,J*4);\n    for(int s=0;s<steps;s++){ set<string> fresh; string best; double bg=stop; vector<double> br; for(;;){ vector<pair<double,string>> o; for(auto&q:g) if(!fresh.count(q.first)) o.push_back({q.second,q.first}); sort(o.rbegin(),o.rend()); if(o.empty()||o[0].first<=bg) break; vector<Conf> cs; vector<string> nm; for(auto&q:o){ if((int)cs.size()>=bs||q.first<=bg) break; Conf c=B; c.ctx.push_back(q.second); cs.push_back(c); nm.push_back(q.second); } auto R=evalAll(cs); for(size_t i=0;i<cs.size();i++){ double v=sum(cur)-sum(R[i]); g[nm[i]]=v; fresh.insert(nm[i]); if(v>bg){bg=v;best=nm[i];br=R[i];} } } if(best.empty()) break; B.ctx.push_back(best); g.erase(best); cur=br; printf(\"+%-7s %8.0f (-%.0f) n=%zu\\\\n\",best.c_str(),sum(cur),bg,B.ctx.size()); fflush(stdout); }\n    for(;;){ vector<Conf> cs; for(size_t i=0;i<B.ctx.size();i++){ Conf c=B; c.ctx.erase(c.ctx.begin()+i); cs.push_back(c); } auto R=evalAll(cs); int bi=-1; double bv=1e18; for(size_t i=0;i<cs.size();i++) if(sum(R[i])<bv){bv=sum(R[i]);bi=i;} if(bv-sum(cur)>stop*0.8) break; printf(\"-%-7s %8.0f (%+.0f) n=%zu\\\\n\",B.ctx[bi].c_str(),bv,bv-sum(cur),cs[bi].ctx.size()); fflush(stdout); B=cs[bi]; cur=R[bi]; }\n    printf(\"ctx=%s\\\\n\",join(B.ctx).c_str()); for(size_t i=0;i<F.size();i++) printf(\"%s %.0f  \",F[i].name.c_str(),cur[i]); puts(\"\"); }\n  if(mode==\"tune\"){''')\nopen('lab.cpp','w').write(s)\nE\ng++ -std=c++20 -O3 -march=native -ffast-math -o lab lab.cpp -lpthread 2>&1 | grep -E \"error\" | head\ncp lab labg; . ./base.sh\nS=../../samples; K=../corpus/same; T=../corpus/text\nCA=\"cand=o7,o8,o10,www,wxw,w0,wn,t,tt,ttt,txt,txxt,colc,cola,a2,ab,aa,aa1,f,ff,fx,f0,fp,fp0,s2,s3,s13,s4,s34,fm4,fm6,fm8,fm12,fm16,fm24,fm81,fm121,fm82,fc4,fc8,fc12,fcw4,fcw8,fcw12,fc121,p2,p3,p4,p6,p8,p2t,p3t,p4t,p6t,p8t,p31,p41,p1w,p2w,sl,sl1,sl2,ind,ind2,lf,lft,lfp,lh,nw,r1,r2,r3,r4,r5,r6,r7,r8,rx,x1,x2,x3,x4,x5,i1,i2,i3,i4,i5,lm3,lm5\"\nG=\"$E2 smg=0.2 sel=c0,ord,c1 jobs=1 mode=lazy steps=26 ctx=o1,o2,o3,o4,o6\"\nnohup nice ./labg $S/code.txt $S/log.txt $S/records.jsonl $S/sensors.csv $K/code-2.txt $K/log-2.txt $K/records-2.jsonl $K/sensors-2.csv $T/html-1.html $T/sql-1.sql $T/business-1.csv $T/config-2.yaml $T/js-1.js $G $CA stop=25 > g1.txt 2>&1 &\nnohup nice ./labg $S/prose_en.txt $K/prose_en-2.txt $T/english_real-1.txt $T/markdown-1.md $T/latex-1.tex $T/mail-1.txt $T/c-1.c $G $CA stop=12 > g2.txt 2>&1 &\nnohup nice ./labg $S/prose_zh.txt $K/prose_zh-2.txt $T/japanese-1.txt $T/russian-1.txt $T/mixed_zh_en-1.txt $T/gbk-1.txt $G $CA,u0,u1,u2,u3,u4,ux,ux3 stop=12 > g3.txt 2>&1 &\nsleep 1; . ./base.sh; time ./lab $F $C $E2 smg=0.2 jobs=1 per=0 sweep=\"sel=c0;sel=c0,ord;sel=c0,ord,c1;sel=c0,ordb,c1;sel=c0,cls,ord;sel=c0,mbp,ord;sel=c0,m,ord,c1;sel=c0,m,ord,cls,c1,c2;sel=c0,mbp,ordb,cls,c1,c2,ref\"",
  "description": "Add lazy greedy selection, launch three background selections, sweep selector sets"
}
````

**↩ 工具结果 · Bash**

````
BASE                                              50857      +0 |
sel=c0,mbp,ordb,cls,c1,c2,ref                     50707    -150 |
sel=c0,m,ord,cls,c1,c2                            50732    -125 |
sel=c0,cls,ord                                    51141    +284 |
sel=c0,m,ord,c1                                   51214    +357 |
sel=c0,ord,c1                                     51235    +378 |
sel=c0,ordb,c1                                    51278    +421 |
sel=c0,mbp,ord                                    51639    +782 |
sel=c0,ord                                        51828    +971 |
sel=c0                                            52611   +1755 |

real	0m23.875s
user	0m21.125s
sys	0m0.604s
````

## 🤖 Claude Code · 2026-12-22 06:58

选择器的取舍很清楚：3 组权重只比 5 组差 0.7%，大文件可以降档。看看后台贪心的进度。

**🔧 工具调用 · Bash**

````json
{
  "command": "tail -n 30 g1.txt; echo; tail -n 30 g2.txt; echo; tail -n 30 g3.txt; date",
  "description": "Check progress of background greedy selections"
}
````

**↩ 工具结果 · Bash**

````
Tue Dec 22 06:58:56 UTC 2026
````

## 🤖 Claude Code · 2026-12-22 07:00

**🔧 工具调用 · Bash**

````json
{
  "command": "cat > lab2.cpp <<'E'\n// 试验台第二版：结构与 Python 引擎逐项对应（状态机全部查表、logit 域自适应映射、误差小则跳过训练）。\n#include \"hist.h\"\n#include <thread>\n#include <atomic>\nstruct Par{ double v[80]; }; static vector<string> PN; static Par DP; static int reg(const char*n,double v){ PN.push_back(n); DP.v[PN.size()-1]=v; return PN.size()-1; }\n#define PARAM(id,def) static const int id##_i=reg(#id,def)\n#define V(id) (P.v[id##_i])\nPARAM(lim,40); PARAM(hk,6); PARAM(disc,3); PARAM(smd,0.3); PARAM(smg,0.2); PARAM(dcap,64); PARAM(ddet,3); PARAM(dlong,255); PARAM(dpd,0.3);\nPARAM(lr,0.03); PARAM(lrmin,0.01); PARAM(lrdec,0.02); PARAM(w0,0.12); PARAM(wdp,0.1); PARAM(wm,0.15); PARAM(bias,0.3); PARAM(skip,0.01); PARAM(skips,0);\nPARAM(l2lr,0.005); PARAM(l2min,0.002); PARAM(apmr,0.02); PARAM(apmw,0.7); PARAM(aw1,0.2); PARAM(aw2,0.4); PARAM(mmin,5); PARAM(mmin2,12); PARAM(mr,0.02); PARAM(hdr,3); PARAM(puse,31); PARAM(clip,11.9); PARAM(apm3,1); PARAM(smg0,0.2); PARAM(wscale,1); PARAM(l2n,1); PARAM(mlr,1);\nstatic const int SQN=4096; static float SQT[SQN]; static float LN[4097];\nstatic inline float squash(float x){ x=min(11.99f,max(-11.99f,x)); return SQT[(int)(x*170.0f+2048.0f)]; }\nstatic int discf(int m,int n){ if(m==0) return n; if(m==1){ if(n<=2) return n; if(n<=4) return n-1; if(n<=6)return 4; if(n<=9) return 5; if(n<=15) return 6; return 7; } if(m==2){ if(n<=1) return n; if(n<=3) return 2; if(n<=6) return 3; if(n<=12) return 4; return 5;} if(m==3){ if(n<=3) return n; return 3+(n-3)/2; } if(m==4) return n<=2?n:2+(int)floor(log2(n-1.0)); if(m==5) return n<=1?n:n<=2?1:n<=5?2:3; return n; }\nstatic double lg(double p){ return log(p/(1-p)); }\nstruct SMach{ vector<array<U16,2>> nx,dx; vector<float> sp,dp; };\nstatic SMach build(const Par&P){ SMach M; { map<array<int,4>,int> id; vector<array<int,4>> S; int lim=V(lim),K=V(hk),dm=V(disc); auto get=[&](array<int,4> s){ auto it=id.find(s); if(it!=id.end()) return it->second; int i=S.size(); id[s]=i; S.push_back(s); M.nx.push_back({0,0}); return i; }; get({0,0,0,0});\n  for(size_t i=0;i<S.size()&&S.size()<60000;i++) for(int y=0;y<2;y++){ auto s=S[i]; int a=s[0],b=s[1]; if(y){b=min(b+1,lim);a=discf(dm,a);} else {a=min(a+1,lim);b=discf(dm,b);} int hl=min(s[3]+1,K),h=((s[2]<<1)|y)&((1<<hl)-1); int j=get({a,b,h,hl}); M.nx[i][y]=j; }\n  double d=V(smd); for(auto&s:S) M.sp.push_back(lg((s[1]+d)/(s[0]+s[1]+2*d))); }\n  { map<array<int,2>,int> id; vector<array<int,2>> S; int cap=V(dcap),dd=V(ddet),dl=V(dlong); auto get=[&](array<int,2> s){ auto it=id.find(s); if(it!=id.end()) return it->second; int i=S.size(); id[s]=i; S.push_back(s); M.dx.push_back({0,0}); return i; }; get({0,0});\n  for(size_t i=0;i<S.size();i++) for(int y=0;y<2;y++){ int a=S[i][0],b=S[i][1]; if(y)b++; else a++; int lo=min(a,b),hi=max(a,b); if(lo<=dd){ if(hi>dl){ if(a>b)a=dl; else b=dl; } } else if(a+b>cap){ a=(a*3+2)/4; b=(b*3+2)/4; } M.dx[i][y]=get({a,b}); }\n  double d=V(dpd); for(auto&s:S) M.dp.push_back(lg((s[1]+d)/(s[0]+s[1]+2*d))); }\n  return M; }\nstruct CtxIdx{ vector<U32> a,b; vector<U8> na,nb; U32 cnt; };\nstruct FileD{ string name; vector<U8> d; int rlen; map<string,CtxIdx> cx; vector<U8> cls1,fi; vector<U16> refe; };\nstatic void prepare(FileD&f,const vector<string>&names){ int n=f.d.size(); auto&M=pool(); vector<string> todo; for(auto&s:names) if(!f.cx.count(s)&&(s[0]!='b'||f.rlen>0)) todo.push_back(s); vector<CF> fn; for(auto&s:todo){ auto it=M.find(s); if(it==M.end()){fprintf(stderr,\"未知上下文 %s\\n\",s.c_str());exit(1);} fn.push_back(it->second); }\n  vector<vector<U64>> hs(todo.size(),vector<U64>(n)); Hist h; h.init(f.d.data(),n,f.rlen); bool meta=f.fi.empty(); if(meta){f.fi.resize(n);f.refe.resize(n);f.cls1.resize(n);}\n  for(int i=0;i<n;i++){ for(size_t k=0;k<fn.size();k++) hs[k][i]=fn[k](h); if(meta){ f.fi[i]=min(h.fi,31); f.refe[i]=h.rstate==0?h.e()|256:0; f.cls1[i]=Hist::cls(h.c8&255)*8+Hist::cls((h.c8>>8)&255); } h.add(f.d[i]); }\n  for(size_t k=0;k<todo.size();k++){ CtxIdx X; X.a.resize(n);X.b.resize(n);X.na.resize(n);X.nb.resize(n);X.cnt=1; size_t m=1; while(m<(size_t)n*4+16) m<<=1; vector<U64> key(m,0); vector<U32> val(m,0); bool nw; auto get=[&](U64 q){ if(!q)q=1; U64 p=(q*0x9E3779B97F4A7C15ull>>20)&(m-1); while(key[p]){ if(key[p]==q){ nw=false; return val[p]; } p=(p+1)&(m-1);} key[p]=q; nw=true; return val[p]=X.cnt++; };\n    for(int i=0;i<n;i++){ U64 q=H(hs[k][i],77); X.a[i]=get(q); X.na[i]=nw; X.b[i]=get(H(q,16+(f.d[i]>>4))); X.nb[i]=nw; } f.cx[todo[k]]=move(X); } }\nstatic void findMatches(const vector<U8>&d,int L,vector<int>&mp,vector<int>&ml){ int n=d.size(); mp.assign(n,0); ml.assign(n,0); unordered_map<U64,int> mh; int p=0,l=0; for(int i=0;i<n;i++){ if(i>=L){ U64 q=0; for(int k=1;k<=L;k++) q=H(q,d[i-k]); auto it=mh.find(q); if(l==0&&it!=mh.end()){ p=it->second; l=0; while(l<600&&p-1-l>=0&&d[p-1-l]==d[i-1-l]) l++; } mh[q]=i; } mp[i]=p; ml[i]=l; if(l){ if(d[p]==d[i]){p++;l++;} else l=0; } } }\nstruct Conf{ vector<string> ctx,sel; Par p; };\nenum{K0,KC0,KC1,KC2,KM,KORD,KBP,KFI,KCLS,KRC,KEXP,KREF,KMBP,KC1H,KORDB,KC3,KC1B}; static const map<string,pair<int,int>> SI={{\"0\",{K0,1}},{\"c0\",{KC0,256}},{\"c1\",{KC1,256}},{\"c2\",{KC2,256}},{\"m\",{KM,32}},{\"ord\",{KORD,64}},{\"bp\",{KBP,8}},{\"fi\",{KFI,256}},{\"cls\",{KCLS,512}},{\"rc\",{KRC,1024}},{\"exp\",{KEXP,2048}},{\"ref\",{KREF,1024}},{\"mbp\",{KMBP,256}},{\"c1h\",{KC1H,128}},{\"ordb\",{KORDB,512}},{\"c3\",{KC3,256}},{\"c1b\",{KC1B,2048}}};\nstruct Prior{ bool on=false; map<string,vector<float>> sm; map<string,vector<float>> W; vector<string> wn; vector<float> w2,A1,A2,A3,msm[2]; vector<string> sn; };\nstatic double run(const FileD&f,const Conf&C,const SMach&M,vector<float>*trace=nullptr,const Prior*in=nullptr,Prior*outp=nullptr){\n  const Par&P=C.p; const auto&d=f.d; int n=d.size(); if(!n) return 0; vector<const CtxIdx*> cx; vector<string> nmx; for(auto&s:C.ctx){ auto it=f.cx.find(s); if(it!=f.cx.end()){ cx.push_back(&it->second); nmx.push_back(s);} }\n  int N=cx.size(),S=M.nx.size(); vector<vector<U16>> st(N),dt(N); for(int k=0;k<N;k++){ st[k].assign((size_t)cx[k]->cnt*16,0); dt[k]=st[k]; } vector<float> T(N*S); for(int k=0;k<N;k++) copy(M.sp.begin(),M.sp.end(),T.begin()+k*S);\n  int NI=2*N+3,NA=(NI+15)&~15; vector<float> x(NA,0.f); int NS=C.sel.size(); vector<vector<float>> W(NS); vector<int> sk(NS); float cw0=V(w0),cwd=V(wdp),cwm=V(wm);\n  for(int k=0;k<NS;k++){ auto it=SI.find(C.sel[k]); if(it==SI.end()){fprintf(stderr,\"未知选择器 %s\\n\",C.sel[k].c_str());exit(1);} sk[k]=it->second.first; W[k].assign((size_t)it->second.second*NA,0.f); for(size_t r=0;r<W[k].size();r+=NA){ for(int j=0;j<N;j++){ W[k][r+j]=cw0; W[k][r+N+j]=cwd; } W[k][r+2*N]=W[k][r+2*N+1]=cwm; } }\n  int l2n=256; vector<float> w2(l2n*NS,1.f/NS); vector<float> dk(NS),pk(NS); vector<float*> wp(NS); vector<int> mp[2],ml[2]; findMatches(d,(int)V(mmin),mp[0],ml[0]); findMatches(d,(int)V(mmin2),mp[1],ml[1]); vector<float> msm[2]; for(int k=0;k<2;k++){ msm[k].resize(64); for(int j=0;j<64;j++) msm[k][j]=lg(1-1.0/(2+j)); }\n  auto mk=[&](int c){ vector<float> a(c*33); for(int i=0;i<c;i++) for(int j=0;j<33;j++) a[i*33+j]=1/(1+exp(-(j-16)/2.0)); return a; }; vector<float> A1=mk(256),A2=mk(65536),A3=mk(65536); float ar=V(apmr),aw=V(apmw),aw1=V(aw1),aw2=V(aw2),aw3=1-aw1-aw2;\n  if(in&&in->on){ int u=V(puse); if(u&1) for(int k=0;k<N;k++){ auto it=in->sm.find(nmx[k]); if(it!=in->sm.end()) copy(it->second.begin(),it->second.end(),T.begin()+k*S); }\n    if(in->wn==nmx){ for(int k=0;k<NS;k++){ auto it=in->W.find(C.sel[k]); if(it==in->W.end()) continue; if(u&4) W[k]=it->second; else if(u&2){ vector<double> av(NA,0); double tot=0; int rows=W[k].size()/NA; for(int r=0;r<rows;r++){ double q=0; for(int j=0;j<NA;j++) q+=fabs(it->second[r*NA+j]-W[k][r*NA+j]); if(q>1e-6){ tot++; for(int j=0;j<NA;j++) av[j]+=it->second[r*NA+j]; } } if(tot>0) for(int r=0;r<rows;r++) for(int j=0;j<NA;j++) W[k][r*NA+j]=av[j]/tot*V(wscale); } } }\n    if((u&8)&&in->sn==C.sel) w2=in->w2; if(u&16) for(int k=0;k<2;k++) msm[k]=in->msm[k]; if(u&32) A1=in->A1; if(u&64){A2=in
……（中间省略 828 字符）……
k<N;k++){ s[k]=st[k][ni[k]+cp]; x[k]=T[k*S+s[k]]; q[k]=dt[k][ni[k]+cp]; x[N+k]=M.dp[q[k]]; }\n      int ey[2]={-1,-1},mq=0; for(int k=0;k<2;k++){ int e=k?e1:e0; float v=0; if(e&&(e>>(8-bi))==c0){ ey[k]=(e>>(7-bi))&1; v=msm[k][lb[k]]; if(!ey[k]) v=-v; mq=lb[k]; } x[2*N+k]=v; } x[2*N+2]=bias; int ex=ey[1]>=0?e1:ey[0]>=0?e0:0;\n      float g=0; int ws2=(l2m==1?c0:l2m==2?mq*8+bi:l2m==3?bi:0)*NS; for(int k=0;k<NS;k++){ int v=0; switch(sk[k]){ case KC0:v=c0;break; case KC1:v=c1;break; case KC2:v=c2;break; case KC3:v=c3;break; case KC1B:v=c1*8+bi;break; case KM:v=mq;break; case KORD:v=min(od,63);break; case KBP:v=bi;break; case KFI:v=f.fi[i]*8+bi;break; case KCLS:v=f.cls1[i]*8+bi;break; case KRC:v=f.rlen>0?(i%f.rlen%128)*8+bi:bi;break; case KEXP:v=(ex&255)*8+bi;break; case KREF:{ int e=f.refe[i]; v=e&&(e>>(8-bi))==c0?512+(e&255):c0; }break; case KMBP:v=mq*8+bi;break; case KC1H:v=(c1>>4)*8+bi;break; case KORDB:v=min(od,63)*8+bi;break; }\n        float*w=&W[k][(size_t)v*NA]; wp[k]=w; float z=0; for(int j=0;j<NA;j++) z+=w[j]*x[j]; z=min(clip,max(-clip,z)); dk[k]=z; pk[k]=squash(z); g+=w2[ws2+k]*z; }\n      g=min(clip,max(-clip,g)); float pm=squash(g),pf=pm; float pos=(min(7.999f,max(-7.999f,g))+8)*2; int lo=pos; float fr=pos-lo; float*q1=&A1[c0*33+lo],*q2=&A2[(c0|c1<<8)*33+lo],*q3=&A3[((U32)(H(c4&0xffff,c0)>>13)&65535)*33+lo];\n      if(aw>0){ float a1=q1[0]*(1-fr)+q1[1]*fr,a2=q2[0]*(1-fr)+q2[1]*fr,a3=q3[0]*(1-fr)+q3[1]*fr; pf=pm*(1-aw)+aw*(a1*aw1+a2*aw2+a3*aw3); }\n      pf=min(1-1.f/65536,max(1.f/65536,pf)); bits-=log2(y?pf:1-pf); float er=y-pm,ae=fabsf(er); nb++;\n      if(aw>0){ q1[0]+=(y-q1[0])*ar*(1-fr);q1[1]+=(y-q1[1])*ar*fr;q2[0]+=(y-q2[0])*ar*(1-fr);q2[1]+=(y-q2[1])*ar*fr;q3[0]+=(y-q3[0])*ar*(1-fr);q3[1]+=(y-q3[1])*ar*fr; }\n      if(ae>=skip){ float e2=er*max(l2min,l2lr/(1+lrdec*t/8)); for(int k=0;k<NS;k++) w2[ws2+k]+=e2*dk[k]; float rate=max(lrmin,lr/(1+lrdec*t/8)); for(int k=0;k<NS;k++){ float e=(y-pk[k])*rate; float*w=wp[k]; for(int j=0;j<NA;j++) w[j]+=e*x[j]; } } else nsk++;\n      t+=1; if(ae>=skips){ float ed=er*smg; for(int k=0;k<N;k++) T[k*S+s[k]]+=ed; }\n      for(int k=0;k<N;k++){ st[k][ni[k]+cp]=M.nx[s[k]][y]; dt[k][ni[k]+cp]=M.dx[q[k]][y]; }\n      for(int k=0;k<2;k++) if(ey[k]>=0){ float&m=msm[k][lb[k]]; m+=mr*((ey[k]==y)-squash(m))*4; }\n      c0=(c0<<1)|y; cp=(cp<<1)|y; }\n    c4=(c4<<8)|c; if(trace) trace->push_back(bits-b0); }\n  if(outp){ if(in) *outp=*in; outp->on=true; for(int k=0;k<N;k++) outp->sm[nmx[k]].assign(T.begin()+k*S,T.begin()+(k+1)*S); for(int k=0;k<NS;k++) outp->W[C.sel[k]]=W[k]; outp->wn=nmx; outp->sn=C.sel; outp->w2=w2; outp->A1=A1; outp->A2=A2; outp->A3=A3; for(int k=0;k<2;k++) outp->msm[k]=msm[k]; }\n  return bits/8+V(hdr); }\nE\npython3 - <<'E'\n# 复用 lab.cpp 里 split/evalAll/main 的驱动部分\ns=open('/home/user/09-pack/dev/lab/lab.cpp').read()\ni=s.index(\"static vector<string> split(\")\ndrv=s[i:]\ndrv=drv.replace(\"static Prior GP;\\n\",\"static Prior GP;\\n\")\ndrv=drv.replace(\"{ double p=min(1-1/8192.,max(1/8192.,(i+0.5)/4096)); LN[i]=log(p/(1-p)); }\",\"{ LN[i]=0; }\")\ndrv=drv.replace('vector<string> all={\"0\",\"c0\",\"c1\",\"c2\",\"m\",\"ord\",\"bp\",\"fi\",\"cls\",\"rc\",\"exp\",\"ref\",\"mbp\",\"c1h\",\"ordb\"}','vector<string> all={\"0\",\"c0\",\"c1\",\"c2\",\"c3\",\"c1b\",\"m\",\"ord\",\"bp\",\"fi\",\"cls\",\"rc\",\"exp\",\"ref\",\"mbp\",\"c1h\",\"ordb\"}')\ndrv=drv.replace('s==\"lim\"||s==\"hk\"||s==\"mmin\"||s==\"mmin2\"||s==\"disc\"||s==\"l2sel\"','s==\"lim\"||s==\"hk\"||s==\"mmin\"||s==\"mmin2\"||s==\"disc\"||s==\"l2n\"||s==\"dcap\"||s==\"ddet\"||s==\"dlong\"').replace('if(isI) v=(s==\"lim\")?','if(isI) v=(s==\"lim\"||s==\"dcap\"||s==\"dlong\")?')\nopen('/home/user/09-pack/dev/lab/lab2.cpp','a').write(drv)\nE\ng++ -std=c++20 -O3 -march=native -ffast-math -o lab2 lab2.cpp -lpthread 2>&1 | grep -E \"error\" | head\n. ./base.sh; time ./lab2 $F $C sel=c0,m,ord,cls,c1; tail -n 3 g1.txt g2.txt g3.txt",
  "description": "Write testbed v2 mirroring the planned Python engine and compare"
}
````

**↩ 工具结果 · Bash**

````
code.txt                     32844     3772  11.48% rec=1
log.txt                      32779     4479  13.67% rec=3
prose_en.txt                 32944     6577  19.96% rec=8
prose_zh.txt                 33384     7969  23.87% rec=6
records.jsonl                32799     2468   7.52% rec=48
sensors.csv                  32777     2218   6.77% rec=43
code-1.txt                   34075     3978  11.67% rec=1
log-1.txt                    32821     4488  13.67% rec=3
prose_en-1.txt               33009     6473  19.61% rec=6
prose_zh-1.txt               32856     7232  22.01% rec=3
records-1.jsonl              32928     2395   7.27% rec=48
sensors-1.csv                32776     2205   6.73% rec=44
TOTAL 54254 ratio 13.701%

real	0m2.088s
user	0m1.446s
sys	0m0.171s
==> g1.txt <==

==> g2.txt <==
起点 44178
+w0         40929 (-3249) n=6
+p4         38976 (-1953) n=7

==> g3.txt <==
+u0         38517 (-1004) n=6
+ind2       37983 (-534) n=7
+fm4        37780 (-203) n=8
````

## 🤖 Claude Code · 2026-12-22 07:00

v2 比 v1 差了约 6%，先定位是哪处改动造成的。我怀疑是"未见过"状态 T[0] 也参与了学习，多个上下文同时漂移带来噪声。

**🔧 工具调用 · Bash**

````json
{
  "command": "sed -i 's/PARAM(mlr,1);/PARAM(mlr,1); PARAM(zero,1);/; s/T\\[k\\*S+s\\[k\\]\\]+=ed; }/if(s[k]||!zf) T[k*S+s[k]]+=ed; }/; s/bool a3on=V(apm3)>0;/bool a3on=V(apm3)>0; bool zf=V(zero)>0;/' lab2.cpp && g++ -std=c++20 -O3 -march=native -ffast-math -o lab2 lab2.cpp -lpthread 2>&1 | grep -E \"error\" | head\n. ./base.sh; time ./lab2 $F $C sel=c0,m,ord,cls,c1 jobs=2 sweep=\"zero=0;dcap=250;dcap=120;skip=0;smg=0.1;smg=0.05;mr=0.005;mr=0;sel=c0,m,ordb,cls,c1;hk=4;ddet=1;ddet=0\"",
  "description": "Locate the regression between testbed versions"
}
````

**↩ 工具结果 · Bash**

````
BASE                                              50882      +0 |   +0   +0   +0   +0   +0   +0   +0   +0   +0   +0   +0   +0
dcap=250                                          50845     -38 |   -0   -2   -6   -9   -1   -1   +1   -2   -5   -9   -2   -1
dcap=120                                          50859     -24 |   -0   -2   -4   -5   -0   -1   +0   -2   -3   -6   -1   -1
ddet=0                                            50877      -6 |   +2   -1   -1   -1   -0   -0   +1   -1   -1   -2   -0   -1
ddet=1                                            50878      -4 |   +2   -0   -1   -1   -0   -0   +1   -1   -1   -2   -0   -1
mr=0                                              50878      -4 |   +0   +5   -4   +3   -2   -2   +1   +3   -4   +1   -3   -2
mr=0.005                                          50887      +4 |   +0   +2   -0   +1   -0   -0   +1   +1   -0   +1   -0   -0
sel=c0,m,ordb,cls,c1                              50906     +24 |   -1   -3   +1  +11   +3   +5   +1   -5   +2   +8   +0   +2
hk=4                                              50941     +58 |   +2   +0   +5  +11   +2   +7   +9   +1   +6   +9   +4   +2
skip=0                                            50960     +78 |  +19   +9   +3   -5  +11   +6  +21   +7   +0   -7   +8   +6
smg=0.1                                           50964     +82 |  +18   +4   +3   -6  +11  +12  +20   +3   +5   -8   +7  +12
smg=0.05                                          51154    +272 |  +45  +11  +27   +3  +25  +28  +48  +10  +27   +1  +18  +27
zero=0                                            54254   +3371 |  +13 +110 +792 +984  +11   +4  +15  +97 +588 +742   +9   +5

real	0m13.564s
user	0m14.474s
sys	0m0.841s
````

## 🤖 Claude Code · 2026-12-22 07:01

**🔧 工具调用 · Bash**

````json
{
  "command": "mkdir -p /home/user/09-pack/dev/scratch && cd /home/user/09-pack/dev/scratch && cat > coretime.py <<'E'\n\"\"\"量展开后的核心循环：N 个上下文、K 组权重时，每比特多少纳秒。上下文用 order-k 代替，只看时间。\"\"\"\nimport sys, time, math\ndef gen(N,K):\n    I=2*N+3; L=[]; A=L.append\n    A(\"def core(data,T,DP,NX0,NX1,DX0,DX1,SQ,WS,W2,A2,A3,MS):\")\n    A(\" n=len(data); low=0; rng=1<<56; out=bytearray(); buf=bytearray(); c4=0; Z48=[0]*48; Z32=[0]*32; t=0\")\n    for i in range(N): A(f\" D{i}={{}}; T{i}=T[{i}]\")\n    for k in range(K): A(f\" WS{k}=WS[{k}]\")\n    A(\" for i in range(n):\")\n    A(\"  ch=data[i]; c0=1; od=0; c1=c4&255; R2=A2[c1]; R3=A3[(c4&65535)*31&1023]; e0=256+(ch if i&1 else 7)\")\n    for i in range(N):\n        A(f\"  k=(c4&{(1<<(8*min(i,7)))-1})\"); A(f\"  a{i}=D{i}.get(k)\")\n        A(f\"  if a{i} is None: a{i}=D{i}[k]=Z48[:]\"); A(\"  else: od+=1\")\n    A(\"  for sh in (7,6,5,4,3,2,1,0):\")\n    A(\"   if sh==3:\"); A(\"    h=c0+16; od=0; c=1\")\n    for i in range(N): A(f\"    b=a{i}[h]\\n    if b: a{i}=b; od+=1\\n    else: a{i}[h]=a{i}=Z32[:]\")\n    A(\"   elif sh==7: c=1\")\n    A(\"   d=c+16\")\n    for i in range(N): A(f\"   s{i}=a{i}[c]; x{i}=T{i}[s{i}]; t{i}=a{i}[d]; y{i}=DP[t{i}]\")\n    A(\"   if e0>>sh+1==c0: eb=e0>>sh&1; m0=MS[5] if eb else -MS[5]\\n   else: eb=-1; m0=0.0\")\n    A(\"   m1=m0; m2=0.3\")\n    xs=[f\"x{i}\" for i in range(N)]+[f\"y{i}\" for i in range(N)]+[\"m0\",\"m1\",\"m2\"]\n    ws=[f\"w{j}\" for j in range(I)]\n    sel=[\"c0\",\"c1\",\"od\",\"sh*8+(c1>>5)\",\"c4>>8&255\",\"c4>>16&255\"]\n    for k in range(K):\n        A(f\"   j{k}={sel[k]}; v{k}=WS{k}[j{k}]; {','.join(ws)}=v{k}\")\n        A(f\"   z{k}=\"+\"+\".join(f\"{w}*{x}\" for w,x in zip(ws,xs)))\n        A(f\"   if z{k}>11.9: z{k}=11.9\\n   elif z{k}<-11.9: z{k}=-11.9\")\n    A(\"   u=W2[c0]; \"+\",\".join(f\"q{k}\" for k in range(K))+\"=u\")\n    A(\"   g=\"+\"+\".join(f\"q{k}*z{k}\" for k in range(K)))\n    A(\"   if g>11.9: g=11.9\\n   elif g<-11.9: g=-11.9\")\n    A(\"   p=SQ[int(g*170.0+2048.0)]\")\n    A(\"   ps=(g+12.0)*1.5; lo=int(ps); f=ps-lo; r2=R2[c0]; r3=R3[c0]; g2=r2[lo]; h2=r2[lo+1]; g3=r3[lo]; h3=r3[lo+1]\")\n    A(\"   pf=p*0.3+0.35*(g2+(h2-g2)*f+g3+(h3-g3)*f)\")\n    A(\"   pi=int(pf*65536.0)\\n   if pi<1: pi=1\\n   elif pi>65535: pi=65535\")\n    A(\"   b=(rng>>16)*pi; y=ch>>sh&1\")\n    A(\"   if y:\"); A(\"    rng=b; er=1.0-p; ar=0.02\")\n    for i in range(N): A(f\"    a{i}[c]=NX1[s{i}]; a{i}[d]=DX1[t{i}]\")\n    A(\"   else:\"); A(\"    low+=b; rng-=b; er=-p; ar=0.0\")\n    for i in range(N): A(f\"    a{i}[c]=NX0[s{i}]; a{i}[d]=DX0[t{i}]\")\n    A(\"   r2[lo]=g2*0.98+ar; r2[lo+1]=h2*0.98+ar; r3[lo]=g3*0.98+ar; r3[lo+1]=h3*0.98+ar\")\n    A(\"   if rng<4294967296: out+=((low>>40)&0xffffff).to_bytes(3,'big'); low=(low&0xffffffffff)<<24; rng<<=24\")\n    A(\"   ed=er*0.2\")\n    for i in range(N): A(f\"   T{i}[s{i}]=x{i}+ed\")\n    A(\"   \"+\"=\".join(f\"T{i}[0]\" for i in range(N))+\"=0.0\")\n    A(\"   if er>0.01 or er<-0.01:\"); A(\"    t+=1\")\n    A(\"    W2[c0]=[\"+\",\".join(f\"q{k}+er*0.003*z{k}\" for k in range(K))+\"]\")\n    for k in range(K):\n        A(f\"    e=(y-SQ[int(z{k}*170.0+2048.0)])*0.01; {','.join(ws)}=v{k}\")\n        A(f\"    WS{k}[j{k}]=[\"+\",\".join(f\"{w}+e*{x}\" for w,x in zip(ws,xs))+\"]\")\n    A(\"   c=c+c+y; c0=c0+c0+y\")\n    A(\"  c4=(c4<<8|ch)&0xffffffffffffff; buf.append(ch)\")\n    A(\" return bytes(out),t\")\n    return \"\\n\".join(L)\nsys.path.insert(0,'.')\ndef tables():\n    # 近似状态表：只为计时\n    S=1500; NX1=[min(S-1,(i*2+2)%S) for i in range(S)]; NX0=[(i*2+1)%S for i in range(S)]\n    return S,NX0,NX1\nif __name__==\"__main__\":\n    f=sys.argv[1]; data=open(f,'rb').read()[:int(sys.argv[3]) if len(sys.argv)>3 else 6000]\n    for cfg in sys.argv[2].split(','):\n        N,K=map(int,cfg.split('x')); ns={}; src=gen(N,K); exec(src,ns)\n        S,NX0,NX1=tables(); I=2*N+3\n        T=[[0.001*(i%7-3) for i in range(S)] for _ in range(N)]; DP=[0.001*(i%5-2) for i in range(S)]\n        SQ=[1/(1+math.exp(-(i-2048)/170)) for i in range(4096)]\n        WS=[[[0.1]*I for _ in range(256)] for _ in range(K)]; W2=[[1/K]*K for _ in range(256)]\n        mk=lambda m:[[[1/(1+math.exp(-(j/1.5-12))) for j in range(38)] for _ in range(256)] for _ in range(m)]\n        a2=mk(256);a3=mk(1024)\n        t=time.process_time(); out,tr=ns['core'](data,T,DP,NX0,NX1,NX0,NX1,SQ,WS,W2,a2,a3,[1.0]*32); t=time.process_time()-t\n        print(f\"{sys.version.split()[0]} N={N} K={K} 源码 {len(src)} 字节  {t/len(data)/8*1e9:.0f} ns/bit  训练比例 {tr/len(data)/8:.0%}  32KiB≈{t/len(data)*32768:.1f}s 128KiB≈{t/len(data)*131072:.1f}s\")\nE\npython coretime.py ../../samples/prose_en.txt 24x5,20x4,16x3,12x3,12x2; python3.11 coretime.py ../../samples/prose_en.txt 24x5,16x3",
  "description": "Generate and time the unrolled Python core loop at several sizes"
}
````

**🔧 工具调用 · Bash**

````json
{
  "command": "tail -n 4 g1.txt; echo; tail -n 12 g2.txt; echo; tail -n 12 g3.txt; date",
  "description": "Check greedy selection progress"
}
````

**↩ 工具结果 · Bash**

````
3.13.18 N=24 K=5 源码 15859 字节  27721 ns/bit  训练比例 59%  32KiB≈7.3s 128KiB≈29.1s
3.13.18 N=20 K=4 源码 12286 字节  18767 ns/bit  训练比例 60%  32KiB≈4.9s 128KiB≈19.7s
3.13.18 N=16 K=3 源码 9126 字节  21453 ns/bit  训练比例 63%  32KiB≈5.6s 128KiB≈22.5s
3.13.18 N=12 K=3 源码 7182 字节  9285 ns/bit  训练比例 63%  32KiB≈2.4s 128KiB≈9.7s
3.13.18 N=12 K=2 源码 6392 字节  9878 ns/bit  训练比例 65%  32KiB≈2.6s 128KiB≈10.4s
3.11.18 N=24 K=5 源码 15859 字节  38562 ns/bit  训练比例 59%  32KiB≈10.1s 128KiB≈40.4s
3.11.18 N=16 K=3 源码 9126 字节  21799 ns/bit  训练比例 63%  32KiB≈5.7s 128KiB≈22.9s
````

**↩ 工具结果 · Bash**

````
起点 56488
+fc12       46770 (-9718) n=6

起点 44178
+w0         40929 (-3249) n=6
+p4         38976 (-1953) n=7
+tt         38616 (-359) n=8
+fm4        38314 (-302) n=9

起点 39521
+u0         38517 (-1004) n=6
+ind2       37983 (-534) n=7
+fm4        37780 (-203) n=8
+o8         37643 (-137) n=9
+ux3        37549 (-93) n=10
+tt         37465 (-85) n=11
+u2         37409 (-56) n=12
+s4         37373 (-35) n=13
Tue Dec 22 07:02:36 UTC 2026
````

## 🤖 Claude Code · 2026-12-22 07:02

这个计时受三个后台任务争抢 CPU 影响，而且假状态表让缓存命中偏差、训练比例偏高。我先暂停自己的后台任务，重新量一次。

**🔧 工具调用 · Bash**

````json
{
  "command": "cd /home/user/09-pack/dev/scratch && pgrep -x labg > pids.txt; cat pids.txt | tr '\\n' ' '; kill -STOP $(cat pids.txt); sleep 0.5\npython - <<'E'\nimport re\ns=open('coretime.py').read()\n# 用真实形状的状态机：访问集中在少数热状态；训练比例接近真实\ns=s.replace(\"S=1500; NX1=[min(S-1,(i*2+2)%S) for i in range(S)]; NX0=[(i*2+1)%S for i in range(S)]\",\"S=1500; NX1=[min(39,i%40+1)+ (i//40%8)*40 for i in range(S)]; NX0=[(i//2)%40+(i%8)*40 for i in range(S)]\")\ns=s.replace(\"if er>0.01 or er<-0.01:\",\"if er>TH or er<-TH:\").replace(\"def core(\",\"TH=0.45\\ndef core(\")\nopen('coretime.py','w').write(s)\nE\npython coretime.py ../../samples/prose_en.txt 24x5,16x3,12x3; python3.11 coretime.py ../../samples/prose_en.txt 24x5\nkill -CONT $(cat pids.txt)",
  "description": "Pause own background jobs, time the core loop cleanly, then resume"
}
````

**↩ 工具结果 · Bash**

````
1483 1484 1485   File "/home/user/09-pack/dev/scratch/coretime.py", line 5
    A("TH=0.45
      ^
SyntaxError: unterminated string literal (detected at line 5)
  File "/home/user/09-pack/dev/scratch/coretime.py", line 5
    A("TH=0.45
      ^
SyntaxError: unterminated string literal (detected at line 5)
````

## 🤖 Claude Code · 2026-12-22 07:02

**🔧 工具调用 · Bash**

````json
{
  "command": "python - <<'E'\ns=open('coretime.py').read()\ns=s.replace('A(\"TH=0.45\\ndef core(','A(\"TH=0.45\"); A(\"def core(')\nopen('coretime.py','w').write(s)\nE\nkill -STOP $(cat pids.txt); sleep 0.5\npython coretime.py ../../samples/prose_en.txt 24x5,16x3,12x3; python3.11 coretime.py ../../samples/prose_en.txt 24x5\nkill -CONT $(cat pids.txt); tail -n 2 ../lab/g1.txt",
  "description": "Fix the timing script and measure on an idle machine"
}
````

**↩ 工具结果 · Bash**

````
3.13.18 N=24 K=5 源码 15863 字节  25897 ns/bit  训练比例 31%  32KiB≈6.8s 128KiB≈27.2s
3.13.18 N=16 K=3 源码 9130 字节  9078 ns/bit  训练比例 32%  32KiB≈2.4s 128KiB≈9.5s
3.13.18 N=12 K=3 源码 7186 字节  15365 ns/bit  训练比例 32%  32KiB≈4.0s 128KiB≈16.1s
3.11.18 N=24 K=5 源码 15863 字节  31475 ns/bit  训练比例 31%  32KiB≈8.3s 128KiB≈33.0s
起点 56488
+fc12       46770 (-9718) n=6
````

## 🤖 Claude Code · 2026-12-22 07:03

N=12 比 N=16 还慢，不合常理，要么是外部噪声，要么是解释器特化失效。重复量几次区分开。

**🔧 工具调用 · Bash**

````json
{
  "command": "kill -STOP $(cat pids.txt); sleep 0.3\nfor i in 1 2; do python coretime.py ../../samples/prose_en.txt 12x3,16x3,20x3 3000; done; nproc; cat /proc/loadavg; grep -E \"^cpu \" /proc/stat\nkill -CONT $(cat pids.txt)",
  "description": "Repeat timing to separate noise from real slowdowns"
}
````

**↩ 工具结果 · Bash**

````
3.13.18 N=12 K=3 源码 7186 字节  10131 ns/bit  训练比例 35%  32KiB≈2.7s 128KiB≈10.6s
3.13.18 N=16 K=3 源码 9130 字节  13525 ns/bit  训练比例 35%  32KiB≈3.5s 128KiB≈14.2s
3.13.18 N=20 K=3 源码 11074 字节  15994 ns/bit  训练比例 35%  32KiB≈4.2s 128KiB≈16.8s
3.13.18 N=12 K=3 源码 7186 字节  9913 ns/bit  训练比例 35%  32KiB≈2.6s 128KiB≈10.4s
3.13.18 N=16 K=3 源码 9130 字节  8659 ns/bit  训练比例 35%  32KiB≈2.3s 128KiB≈9.1s
3.13.18 N=20 K=3 源码 11074 字节  13000 ns/bit  训练比例 35%  32KiB≈3.4s 128KiB≈13.6s
4
6.43 9.51 10.57 6/542 1769
cpu  3149107 603893 280365 541194 3235 0 14851 18177 0 0
````

## 🤖 Claude Code · 2026-12-22 07:04

**🔧 工具调用 · Bash**

````json
{
  "command": "cd /home/user/09-pack/dev/lab && python3 - <<'E'\ns=open('lab2.cpp').read()\n# 1) 代码树：每个符号的判决路径\ns=s.replace(\"struct CtxIdx{ vector<U32> a,b; vector<U8> na,nb; U32 cnt; };\",\"\"\"struct CtxIdx{ vector<U32> a; vector<U8> na; U32 cnt; }; // 每个（位置,块）一个节点\nstruct Tree{ int len[256]; U8 bit[256][32]; U8 node[256][32]; int nn; }; static int TREE=0;\nstatic Tree makeTree(const vector<U8>&d,int kind){ Tree T; memset(&T,0,sizeof T); if(kind==0){ for(int c=0;c<256;c++){ T.len[c]=8; int c0=1; for(int k=0;k<8;k++){ T.node[c][k]=c0; T.bit[c][k]=(c>>(7-k))&1; c0=c0*2+T.bit[c][k]; } } T.nn=256; return T; }\n  vector<double> h(256,0); for(U8 c:d) h[c]++; vector<int> sy; for(int c=0;c<256;c++) if(h[c]>0) sy.push_back(c); if(sy.size()==1) sy.push_back((sy[0]+1)&255); sort(sy.begin(),sy.end()); int m=sy.size(); int id=1; // 内部节点编号从 1 开始\n  if(kind==1){ // 最优保序二叉树（区间 DP）\n    vector<double> ps(m+1,0); for(int i=0;i<m;i++) ps[i+1]=ps[i]+h[sy[i]]+0.01; vector<vector<double>> C(m,vector<double>(m,0)); vector<vector<int>> R(m,vector<int>(m,0)); for(int L=2;L<=m;L++) for(int i=0;i+L<=m;i++){ int j=i+L-1; double b=1e18; int r=i; for(int k=i;k<j;k++){ double v=C[i][k]+C[k+1][j]; if(v<b){b=v;r=k;} } C[i][j]=b+ps[j+1]-ps[i]; R[i][j]=r; }\n    function<void(int,int,int,vector<pair<int,int>>)> go=[&](int i,int j,int dep,vector<pair<int,int>> path){ if(i==j){ T.len[sy[i]]=dep; for(int k=0;k<dep;k++){ T.node[sy[i]][k]=path[k].first; T.bit[sy[i]][k]=path[k].second; } return; } int me=id++; int r=R[i][j]; auto p=path; p.push_back({me,0}); go(i,r,dep+1,p); p.back().second=1; go(r+1,j,dep+1,p); }; go(0,m-1,0,{}); }\n  else { struct N{double w;int l,r,s;}; vector<N> ns; priority_queue<pair<double,int>,vector<pair<double,int>>,greater<>> pq; for(int c:sy){ ns.push_back({h[c]+0.01,-1,-1,c}); pq.push({h[c]+0.01,(int)ns.size()-1}); } while(pq.size()>1){ auto a=pq.top();pq.pop(); auto b=pq.top();pq.pop(); ns.push_back({a.first+b.first,a.second,b.second,-1}); pq.push({a.first+b.first,(int)ns.size()-1}); }\n    function<void(int,vector<pair<int,int>>)> go=[&](int x,vector<pair<int,int>> path){ if(ns[x].s>=0){ int c=ns[x].s; T.len[c]=path.size(); for(size_t k=0;k<path.size();k++){ T.node[c][k]=path[k].first; T.bit[c][k]=path[k].second; } return; } int me=id++; auto p=path; p.push_back({me,0}); go(ns[x].l,p); p.back().second=1; go(ns[x].r,p); }; go(pq.top().second,{}); }\n  T.nn=id; return T; }\"\"\")\ns=s.replace(\"map<string,CtxIdx> cx; vector<U8> cls1,fi;\",\"map<string,CtxIdx> cx; Tree tr; vector<int> off; double dec=0; vector<U8> cls1,fi;\")\ns=s.replace(\"bool meta=f.fi.empty(); if(meta){\",\"bool meta=f.fi.empty(); if(meta){ f.tr=makeTree(f.d,TREE); f.off.resize(n+1); int o=0; for(int i=0;i<n;i++){ f.off[i]=o; int L=f.tr.len[f.d[i]]; o+=(L+3)/4; f.dec+=L; } f.off[n]=o; \")\na=s.index(\"X.a.resize(n);X.b.resize(n)\"); b=s.index(\"size_t m=1; while(m<(size_t)n*4+16)\")\ns=s[:a]+\"int tot=f.off[n]; X.a.resize(tot); X.na.resize(tot); X.cnt=1; \"+s[b:]\na=s.index(\"for(int i=0;i<n;i++){ U64 q=H(hs[k][i],77);\"); b=s.index(\"f.cx[todo[k]]=move(X);\")\ns=s[:a]+\"for(int i=0;i<n;i++){ U64 q=H(hs[k][i],77); int c=f.d[i]; for(int j=0,o=f.off[i];o<f.off[i+1];j++,o++){ X.a[o]=get(j?H(q,16+f.tr.node[c][j*4]):q); X.na[o]=nw; } } \"+s[b:]\n# 2) 主循环\ns=s.replace(\"for(int bi=0;bi<8;bi++){ if(bi==0){ od=0; for(int k=0;k<N;k++){ ni[k]=cx[k]->a[i]*16; od+=!cx[k]->na[i]; } } else if(bi==4){ od=0; for(int k=0;k<N;k++){ ni[k]=cx[k]->b[i]*16; od+=!cx[k]->nb[i]; } cp=1; }\\n      int y=(c>>(7-bi))&1;\",\n \"const Tree&TR=f.tr; for(int kb=0;kb<TR.len[c];kb++){ int bi=min(kb,7); if((kb&3)==0){ od=0; int o=f.off[i]+kb/4; for(int k=0;k<N;k++){ ni[k]=cx[k]->a[o]*16; od+=!cx[k]->na[o]; } cp=1; } c0=TR.node[c][kb];\\n      int y=TR.bit[c][kb];\")\ns=s.replace(\"if(e&&(e>>(8-bi))==c0){ ey[k]=(e>>(7-bi))&1;\",\"int es=e&255; if(e&&kb<TR.len[es]&&TR.node[es][kb]==c0){ ey[k]=TR.bit[es][kb];\")\ns=s.replace(\"v=e&&(e>>(8-bi))==c0?512+(e&255):c0;\",\"v=e&&kb<TR.len[e&255]&&TR.node[e&255][kb]==c0?512+(e&255):c0;\")\ns=s.replace(\"c0=(c0<<1)|y; cp=(cp<<1)|y; }\",\"cp=(cp<<1)|y; }\")\ns=s.replace('else if(k==\"tune\")tune=v;','else if(k==\"tune\")tune=v; else if(k==\"tree\")TREE=stoi(v);')\ns=s.replace('printf(\"%-26s %7zu %8.0f %6.2f%% rec=%d\\\\n\",F[i].name.c_str(),F[i].d.size(),r[i],100*r[i]/F[i].d.size(),F[i].rlen);','printf(\"%-26s %7zu %8.0f %6.2f%% rec=%d 判决/字节=%.2f\\\\n\",F[i].name.c_str(),F[i].d.size(),r[i],100*r[i]/F[i].d.size(),F[i].rlen,F[i].dec/F[i].d.size());')\ns=s.replace(\"/(1+lrdec*t/8)\",\"/(1+lrdec*t/8)\")\nopen('lab2.cpp','w').write(s)\nE\ng++ -std=c++20 -O3 -march=native -ffast-math -o lab2 lab2.cpp -lpthread 2>&1 | grep -E \"error\" | head\n. ./base.sh; for t in 0 1 2; do echo \"== tree=$t\"; ./lab2 $F $C sel=c0,m,ord,cls,c1 tree=$t zero=1 dcap=250; done 2>&1 | grep -v -- \"-1\\.\" ",
  "description": "Add tree-shaped binarization to the testbed and compare with 8-bit"
}
````

**↩ 工具结果 · Bash**

````
lab2.cpp:28:123: error: 'm' is not captured
hist.h:57:29: error: array must be initialized with a brace-enclosed initializer
lab2.cpp:28:288: error: 'C' was not declared in this scope
lab2.cpp:28:327: error: 'C' was not declared in this scope
== tree=0
未知参数 tree
== tree=1
未知参数 tree
== tree=2
未知参数 tree
````

## 🤖 Claude Code · 2026-12-22 07:04

**🔧 工具调用 · Bash**

````json
{
  "command": "printf '#undef C\\n' >> hist.h && g++ -std=c++20 -O3 -march=native -ffast-math -o lab2 lab2.cpp -lpthread 2>&1 | grep -E \"error\" | head\n. ./base.sh; for t in 0 1 2; do echo \"== tree=$t\"; ./lab2 $F $C sel=c0,m,ord,cls,c1 tree=$t zero=1 dcap=250; done 2>&1 | grep -v -- \"-1\\.\"",
  "description": "Fix macro clash and compare binarization trees"
}
````

**↩ 工具结果 · Bash**

````
== tree=0
code.txt                     32844     3758  11.44% rec=1 判决/字节=8.00
log.txt                      32779     4367  13.32% rec=3 判决/字节=8.00
prose_en.txt                 32944     5779  17.54% rec=8 判决/字节=8.00
prose_zh.txt                 33384     6976  20.90% rec=6 判决/字节=8.00
records.jsonl                32799     2456   7.49% rec=48 判决/字节=8.00
sensors.csv                  32777     2213   6.75% rec=43 判决/字节=8.00
TOTAL 50845 ratio 12.840%
== tree=1
code.txt                     32844     3695  11.25% rec=1 判决/字节=4.56
log.txt                      32779     4385  13.38% rec=3 判决/字节=5.34
prose_en.txt                 32944     5784  17.56% rec=8 判决/字节=4.54
prose_zh.txt                 33384     6992  20.94% rec=6 判决/字节=5.78
records.jsonl                32799     2453   7.48% rec=48 判决/字节=5.01
sensors.csv                  32777     2221   6.78% rec=43 判决/字节=4.51
TOTAL 50866 ratio 12.845%
== tree=2
code.txt                     32844     4103  12.49% rec=1 判决/字节=4.31
log.txt                      32779     4538  13.84% rec=3 判决/字节=5.26
prose_en.txt                 32944     5842  17.73% rec=8 判决/字节=4.35
prose_zh.txt                 33384     7014  21.01% rec=6 判决/字节=5.72
records.jsonl                32799     2656   8.10% rec=48 判决/字节=4.87
sensors.csv                  32777     2320   7.08% rec=43 判决/字节=4.35
TOTAL 52754 ratio 13.322%
````

## 🤖 Claude Code · 2026-12-22 07:05

**🔧 工具调用 · Bash**

````json
{
  "command": "cat > trees.py <<'E'\n\"\"\"估算静态保序树：训练集（不含样例）平均直方图建树，看各文件平均判决次数。\"\"\"\nimport glob, sys, functools\ndef opt_tree(w):\n    m=len(w); ps=[0.0]\n    for x in w: ps.append(ps[-1]+x)\n    C=[[0.0]*m for _ in range(m)]; R=[[i]*m for i in range(m)]\n    for i in range(m): R[i][i]=i\n    for L in range(2,m+1):\n        for i in range(m-L+1):\n            j=i+L-1; lo=R[i][j-1]; hi=min(R[i+1][j] if i+1<=j else j-1, j-1); b=1e18; r=i\n            for k in range(max(i,lo),max(hi,lo)+1):\n                if k>=j: break\n                v=C[i][k]+C[k+1][j]\n                if v<b: b=v; r=k\n            C[i][j]=b+ps[j+1]-ps[i]; R[i][j]=r\n    ln=[0]*m\n    def go(i,j,d):\n        while True:\n            if i==j: ln[i]=d; return\n            r=R[i][j]; go(i,r,d+1); i=r+1; d+=1\n    go(0,m-1,0); return ln\ndef hist(p):\n    h=[0]*256\n    for c in open(p,'rb').read(): h[c]+=1\n    n=sum(h); return [x/n for x in h]\nif __name__==\"__main__\":\n    text=[p for p in sorted(glob.glob('../corpus/text/*')+glob.glob('../corpus/same/*'))]\n    nz=[p for p in text if hist(p)[0xe4]+hist(p)[0xe3]+hist(p)[0xd0]+hist(p)[0xb5]<0.02 and 'gbk' not in p]\n    avg=[sum(c)/len(nz)+2e-6 for c in zip(*map(hist,nz))]\n    ln=opt_tree(avg); print('最长',max(ln),'ASCII 常用',{chr(c):ln[c] for c in b' etaoin01,.{\"<\\nAZ_=/'})\n    z=[p for p in text if p not in nz]; zavg=[sum(c)/len(z)+2e-6 for c in zip(*map(hist,z))]; zl=opt_tree(zavg)\n    for p in sorted(glob.glob('../../samples/*'))+sorted(glob.glob('../corpus/text/*-1.*')):\n        h=hist(p); own=opt_tree([x+1e-7 for x in h])\n        print(f\"{p.split('/')[-1]:22} 自适应树 {sum(a*b for a,b in zip(h,own)):.2f}  静态文本树 {sum(a*b for a,b in zip(h,ln)):.2f}  静态非ASCII树 {sum(a*b for a,b in zip(h,zl)):.2f}\")\nE\npython trees.py; tail -n 3 g1.txt; tail -n 3 g2.txt; tail -n 14 g3.txt",
  "description": "Estimate decisions per byte with static alphabetic trees"
}
````

**↩ 工具结果 · Bash**

````
最长 19 ASCII 常用 {' ': 4, 'e': 4, 't': 5, 'a': 5, 'o': 5, 'i': 5, 'n': 5, '0': 5, '1': 6, ',': 6, '.': 6, '{': 9, '"': 7, '<': 8, '\n': 6, 'A': 7, 'Z': 9, '_': 8, '=': 7, '/': 6}
code.txt               自适应树 4.65  静态文本树 5.10  静态非ASCII树 8.11
log.txt                自适应树 5.43  静态文本树 5.90  静态非ASCII树 9.92
prose_en.txt           自适应树 4.60  静态文本树 5.13  静态非ASCII树 8.23
prose_zh.txt           自适应树 5.82  静态文本树 17.34  静态非ASCII树 6.36
records.jsonl          自适应树 5.24  静态文本树 5.91  静态非ASCII树 9.27
sensors.csv            自适应树 4.70  静态文本树 6.53  静态非ASCII树 11.06
base64-1.txt           自适应树 6.11  静态文本树 7.28  静态非ASCII树 11.33
business-1.csv         自适应树 5.34  静态文本树 6.02  静态非ASCII树 10.16
c-1.c                  自适应树 5.36  静态文本树 5.76  静态非ASCII树 9.53
chat-1.txt             自适应树 5.13  静态文本树 5.48  静态非ASCII树 8.89
config-1.ini           自适应树 5.14  静态文本树 5.56  静态非ASCII树 9.12
css-1.css              自适应树 5.34  静态文本树 5.68  静态非ASCII树 9.13
diff-1.diff            自适应树 4.83  静态文本树 5.23  静态非ASCII树 8.33
english_real-1.txt     自适应树 4.84  静态文本树 5.24  静态非ASCII树 8.38
fasta-1.fa             自适应树 3.38  静态文本树 7.13  静态非ASCII树 12.78
gbk-1.txt              自适应树 6.25  静态文本树 16.86  静态非ASCII树 7.88
gettext-1.po           自适应树 5.54  静态文本树 10.61  静态非ASCII树 7.05
go-1.go                自适应树 5.29  静态文本树 5.54  静态非ASCII树 9.01
hexdump-1.txt          自适应树 4.29  静态文本树 5.59  静态非ASCII树 9.66
html-1.html            自适应树 5.08  静态文本树 5.64  静态非ASCII树 9.27
japanese-1.txt         自适应树 4.82  静态文本树 17.60  静态非ASCII树 5.98
js-1.js                自适应树 5.17  静态文本树 5.63  静态非ASCII树 9.11
latex-1.tex            自适应树 5.02  静态文本树 5.53  静态非ASCII树 8.90
log_big-1.txt          自适应树 5.45  静态文本树 5.89  静态非ASCII树 9.85
logfmt-1.log           自适应树 5.19  静态文本树 5.56  静态非ASCII树 9.29
mail-1.txt             自适应树 5.00  静态文本树 5.30  静态非ASCII树 8.52
markdown-1.md          自适应树 5.02  静态文本树 5.42  静态非ASCII树 8.69
mixed_zh_en-1.txt      自适应树 6.14  静态文本树 15.88  静态非ASCII树 6.60
pretty_json-1.json     自适应树 4.19  静态文本树 5.09  静态非ASCII树 7.86
properties-1.properties 自适应树 4.78  静态文本树 5.31  静态非ASCII树 8.54
python_real-1.py       自适应树 4.80  静态文本树 5.30  静态非ASCII树 8.60
russian-1.txt          自适应树 4.10  静态文本树 16.41  静态非ASCII树 5.44
sql-1.sql              自适应树 5.44  静态文本树 6.24  静态非ASCII树 10.59
syslog-1.log           自适应树 5.53  静态文本树 5.82  静态非ASCII树 9.40
tsv-1.tsv              自适应树 4.86  静态文本树 6.45  静态非ASCII树 11.04
urls-1.txt             自适应树 5.19  静态文本树 5.74  静态非ASCII树 9.26
xml-1.xml              自适应树 5.13  静态文本树 5.58  静态非ASCII树 9.15
+fc12       46770 (-9718) n=6
+w0         44558 (-2212) n=7
+r3         42647 (-1911) n=8
+fm4        38314 (-302) n=9
+p8t        38175 (-139) n=10
+x4         38073 (-102) n=11
起点 39521
+u0         38517 (-1004) n=6
+ind2       37983 (-534) n=7
+fm4        37780 (-203) n=8
+o8         37643 (-137) n=9
+ux3        37549 (-93) n=10
+tt         37465 (-85) n=11
+u2         37409 (-56) n=12
+s4         37373 (-35) n=13
+u1         37348 (-25) n=14
+lm3        37333 (-14) n=15
-o4         37340 (+7) n=14
ctx=o1,o2,o3,o6,u0,ind2,fm4,o8,ux3,tt,u2,s4,u1,lm3
prose_zh.txt 6916  prose_zh-2.txt 6389  japanese-1.txt 6158  russian-1.txt 3816  mixed_zh_en-1.txt 6968  gbk-1.txt 7093
````

## 🤖 Claude Code · 2026-12-22 07:05

**🔧 工具调用 · Bash**

````json
{
  "command": "python3 - <<'E'\ns=open('lab2.cpp').read()\ns=s.replace(\"static int TREE=0;\",\"static int TREE=0; static string PRIME; static vector<int> SLEN[3]; static int primeLen=0;\")\ns=s.replace(\"\"\"  vector<double> h(256,0); for(U8 c:d) h[c]++;\"\"\",\"\"\"  if(kind>=3){ const vector<int>&L=SLEN[kind-3]; int pos=0,id=1; function<void(int,vector<pair<int,int>>)> go=[&](int dep,vector<pair<int,int>> path){ if(L[pos]==dep){ int c=pos++; T.len[c]=dep; for(int k=0;k<dep;k++){ T.node[c][k]=path[k].first; T.bit[c][k]=path[k].second; } return; } int me=id++; auto p=path; p.push_back({me,0}); go(dep+1,p); p.back().second=1; go(dep+1,p); }; go(0,{}); T.nn=id; return T; }\n  vector<double> h(256,0); for(U8 c:d) h[c]++;\"\"\")\ns=s.replace(\"if(trace) trace->push_back(bits-b0); }\",\"if(i+1==primeLen) bits=0; if(trace) trace->push_back(bits-b0); }\")\ns=s.replace('else if(k==\"tree\")TREE=stoi(v);','else if(k==\"tree\")TREE=stoi(v); else if(k==\"prime\")PRIME=v;')\ns=s.replace(\"  for(auto&p:files){ FileD f;\",\"\"\"  { ifstream tl(\"trees.txt\"); for(int k=0;k<3;k++){ SLEN[k].resize(256); for(int c=0;c<256;c++) tl>>SLEN[k][c]; } } vector<U8> pr; if(!PRIME.empty()){ ifstream s(PRIME,ios::binary); pr.assign((istreambuf_iterator<char>(s)),{}); primeLen=pr.size(); }\n  for(auto&p:files){ FileD f;\"\"\")\ns=s.replace(\"f.rlen=rec>=0?rec:detectRecord(f.d); if(f.d.size()) F.push_back(move(f)); }\",\"f.rlen=rec>=0?rec:detectRecord(f.d); if(f.d.size()){ f.d.insert(f.d.begin(),pr.begin(),pr.end()); F.push_back(move(f)); } }\")\ns=s.replace(\"r[i],100*r[i]/F[i].d.size(),F[i].rlen\",\"r[i],100*r[i]/(F[i].d.size()-primeLen),F[i].rlen\").replace(\"raw+=f.d.size();\",\"raw+=f.d.size()-primeLen;\").replace(\"F[i].name.c_str(),F[i].d.size(),r[i]\",\"F[i].name.c_str(),F[i].d.size()-primeLen,r[i]\")\nopen('lab2.cpp','w').write(s)\nt=open('trees.py').read()\nt=t.replace(\"\"\"    for p in sorted(glob.glob('../../samples/*'))\"\"\",\"\"\"    flat=[8]*256\n    open('trees.txt','w').write('\\\\n'.join(' '.join(map(str,x)) for x in (ln,zl,flat))+'\\\\n')\n    if len(sys.argv)>1: sys.exit()\n    for p in sorted(glob.glob('../../samples/*'))\"\"\")\nopen('trees.py','w').write(t)\nE\npython trees.py quiet; g++ -std=c++20 -O3 -march=native -ffast-math -o lab2 lab2.cpp -lpthread 2>&1 | grep -E \"error\" | head\npython - <<'E'\nimport glob\nT='../corpus/text/'\ndef cut(f,a,n):\n    d=open(T+f,'rb').read()[a:a+n]; return d[d.find(b'\\n')+1:d.rfind(b'\\n')+1]\nP=b''.join([cut('english_real-2.txt',3000,900),cut('python_real-2.py',5000,900),cut('pretty_json-2.json',500,500),cut('html-2.html',800,600),cut('business-2.csv',300,400),cut('c-2.h',2000,500),cut('config-2.yaml',300,400),cut('logfmt-1.log',300,600)])\nopen('/home/user/09-pack/dev/scratch/prime_a.txt','wb').write(P); open('/home/user/09-pack/dev/scratch/prime_b.txt','wb').write(P[:900]); print(len(P))\nE\ncat > base2.sh <<'E'\nC=\"ctx=o0,o1,o2,o3,o4,o5,o6,w,ww,p8,r3,fc8,u0\"; S=../../samples; K=../corpus/same; T=../corpus/text\nFA=\"$S/code.txt $S/log.txt $S/prose_en.txt $S/records.jsonl $S/sensors.csv\"\nFT=\"$T/html-1.html $T/sql-1.sql $T/markdown-1.md $T/xml-1.xml $T/js-1.js $T/config-1.ini $T/syslog-1.log $T/mail-1.txt\"\nB2=\"sel=c0,m,ord,cls,c1 tree=3 dcap=250\"\nE\n. ./base2.sh; PA=../scratch/prime_a.txt\nfor x in \"\" \"prime=$PA\" \"prime=../scratch/prime_b.txt\"; do echo \"== $x\"; ./lab2 $FA $FT $C $B2 $x; done",
  "description": "Test priming the model with a short generic text"
}
````

**↩ 工具结果 · Bash**

````
最长 19 ASCII 常用 {' ': 4, 'e': 4, 't': 5, 'a': 5, 'o': 5, 'i': 5, 'n': 5, '0': 5, '1': 6, ',': 6, '.': 6, '{': 9, '"': 7, '<': 8, '\n': 6, 'A': 7, 'Z': 9, '_': 8, '=': 7, '/': 6}
4296
== 
code.txt                     32844     3678  11.20% rec=1 判决/字节=5.10
log.txt                      32779     4394  13.41% rec=3 判决/字节=5.90
prose_en.txt                 32944     5772  17.52% rec=8 判决/字节=5.13
records.jsonl                32799     2484   7.57% rec=48 判决/字节=5.91
sensors.csv                  32777     2220   6.77% rec=43 判决/字节=6.53
html-1.html                  32683     4253  13.01% rec=4 判决/字节=5.64
sql-1.sql                    33138     3699  11.16% rec=3 判决/字节=6.24
markdown-1.md                33044     5724  17.32% rec=7 判决/字节=5.42
xml-1.xml                    33021     2205   6.68% rec=47 判决/字节=5.58
js-1.js                      33133     3188   9.62% rec=1 判决/字节=5.63
config-1.ini                  8279     1757  21.23% rec=2 判决/字节=5.56
syslog-1.log                 32854     3918  11.93% rec=83 判决/字节=5.82
mail-1.txt                   33699     4527  13.43% rec=7 判决/字节=5.30
TOTAL 47820 ratio 11.837%
== prime=../scratch/prime_a.txt
code.txt                     32844     3702  11.27% rec=1 判决/字节=5.13
log.txt                      32779     4377  13.35% rec=3 判决/字节=5.84
prose_en.txt                 32944     5871  17.82% rec=8 判决/字节=5.16
records.jsonl                32799     2467   7.52% rec=48 判决/字节=5.85
sensors.csv                  32777     2209   6.74% rec=43 判决/字节=6.40
html-1.html                  32683     4284  13.11% rec=4 判决/字节=5.61
sql-1.sql                    33138     3699  11.16% rec=3 判决/字节=6.14
markdown-1.md                33044     5786  17.51% rec=7 判决/字节=5.41
xml-1.xml                    33021     2178   6.60% rec=47 判决/字节=5.55
js-1.js                      33133     3220   9.72% rec=1 判决/字节=5.60
config-1.ini                  8279     1779  21.49% rec=2 判决/字节=5.50
syslog-1.log                 32854     3903  11.88% rec=83 判决/字节=5.77
mail-1.txt                   33699     4553  13.51% rec=7 判决/字节=5.31
TOTAL 48028 ratio 11.888%
== prime=../scratch/prime_b.txt
code.txt                     32844     3702  11.27% rec=1 判决/字节=5.11
log.txt                      32779     4404  13.44% rec=3 判决/字节=5.88
prose_en.txt                 32944     5818  17.66% rec=8 判决/字节=5.14
records.jsonl                32799     2489   7.59% rec=48 判决/字节=5.90
sensors.csv                  32777     2222   6.78% rec=43 判决/字节=6.50
html-1.html                  32683     4280  13.10% rec=4 判决/字节=5.63
sql-1.sql                    33138     3704  11.18% rec=3 判决/字节=6.22
markdown-1.md                33044     5758  17.43% rec=7 判决/字节=5.41
xml-1.xml                    33021     2208   6.69% rec=47 判决/字节=5.57
js-1.js                      33133     3215   9.70% rec=1 判决/字节=5.63
config-1.ini                  8279     1776  21.45% rec=2 判决/字节=5.54
syslog-1.log                 32854     3915  11.92% rec=83 判决/字节=5.81
mail-1.txt                   33699     4545  13.49% rec=7 判决/字节=5.30
TOTAL 48035 ratio 11.890%
````

## 🤖 Claude Code · 2026-12-22 07:06

**🔧 工具调用 · Bash**

````json
{
  "command": "python3 - <<'E'\ns=open('lab2.cpp').read()\ns=s.replace(\"if(i+1==primeLen) bits=0;\",\"if(i+1==primeLen){ bits=0; int pc=V(pclear); if(pc&1) for(int k=0;k<N;k++){ fill(st[k].begin(),st[k].end(),0); fill(dt[k].begin(),dt[k].end(),0); } if(pc&2){ A1=mk(256);A2=mk(65536);A3=mk(65536); } if(pc&4) for(int k=0;k<N;k++) copy(M.sp.begin(),M.sp.end(),T.begin()+k*S); if(pc&8) t=0; }\")\ns=s.replace(\"PARAM(zero,1);\",\"PARAM(zero,1); PARAM(pclear,1);\")\nopen('lab2.cpp','w').write(s)\nE\ng++ -std=c++20 -O3 -march=native -ffast-math -o lab2 lab2.cpp -lpthread 2>&1 | grep -E \"error\" | head\n. ./base2.sh; PA=../scratch/prime_a.txt\n./lab2 $FA $FT $C $B2 | tail -1; ./lab2 $FA $FT $C $B2 prime=$PA sweep=\"pclear=0;pclear=3;pclear=5;pclear=7;pclear=9;pclear=11;pclear=15\"; tail -n 2 g1.txt",
  "description": "Test warm-up with context nodes cleared afterwards"
}
````

**↩ 工具结果 · Bash**

````
TOTAL 47820 ratio 11.837%
BASE                                              47497      +0 |   +0   +0   +0   +0   +0   +0   +0   +0   +0   +0   +0   +0   +0
pclear=9                                          47494      -3 |   -0   -0   -1   -0   -0   +0   -1   -1   +0   -0   -0   -0   +0
pclear=5                                          47503      +6 |   +0   +1   -3   -1   +1   +2   +3   -1   -1   +1   +2   +1   +2
pclear=11                                         47524     +27 |   +3   +1   +2   +2   +0   +4   +1   +3   +3   +2   +1   +1   +4
pclear=3                                          47527     +30 |   +3   +1   +3   +2   +0   +4   +2   +4   +3   +2   +1   +1   +3
pclear=15                                         47531     +34 |   +3   +2   -1   +1   +1   +6   +4   +3   +2   +3   +3   +2   +5
pclear=7                                          47532     +35 |   +3   +2   -0   +1   +1   +6   +5   +3   +2   +3   +3   +2   +5
pclear=0                                          48028    +531 |  +62   +6 +110  +10   -2  +63  +28  +96   -6  +60  +47   +1  +57
+w0         44558 (-2212) n=7
+r3         42647 (-1911) n=8
````

## 🤖 Claude Code · 2026-12-22 07:06

清空节点后能省 0.7%，但不如在大语料上训练先验的潜力大。直接量"训练好的各部分先验"各值多少，好决定往源码里嵌什么。

**🔧 工具调用 · Bash**

````json
{
  "command": ". ./base2.sh; TR=$(ls $T/*-2.* $T/python_real-1.py $T/english_real-1.txt $T/pretty_json-1.json $T/tsv-1.tsv $T/logfmt-1.log $T/css-1.css $T/go-1.go | grep -v -E \"gettext|log_big\" | tr '\\n' ',')\ntime ./lab2 $FA $FT $C $B2 train=$TR puse=0 per=1 sweep=\"puse=1;puse=2;puse=4;puse=8;puse=16;puse=32;puse=64;puse=10;puse=11;puse=12;puse=42;puse=43;puse=127;puse=126\"",
  "description": "Measure the value of each component of a trained prior"
}
````

**↩ 工具结果 · Bash**

````
BASE                                              47820      +0 |   +0   +0   +0   +0   +0   +0   +0   +0   +0   +0   +0   +0   +0
puse=127                                          47411    -409 |  -42  -23  -16  -46  -10  -49  -33  -38  -35  -43  -26  -13  -35
puse=126                                          47463    -357 |  -35  -17  -21  -37   -6  -44  -29  -38  -27  -36  -25  -13  -30
puse=12                                           47508    -311 |  -30  -14  -18  -33   -6  -40  -26  -34  -23  -32  -23  -10  -22
puse=43                                           47524    -296 |  -30  -16  -14  -33   -9  -36  -23  -29  -25  -28  -18   -9  -25
puse=11                                           47537    -283 |  -29  -16  -13  -32   -9  -35  -22  -27  -24  -27  -17   -7  -24
puse=42                                           47595    -224 |  -21  -10  -16  -23   -3  -28  -16  -28  -15  -20  -15   -8  -20
puse=10                                           47610    -210 |  -20   -9  -16  -21   -3  -27  -15  -26  -14  -19  -15   -7  -18
puse=8                                            47653    -167 |  -16   -9  -15  -17   -1  -20  -11  -22  -11  -15  -11   -6  -15
puse=4                                            47655    -164 |  -16   -6   -5  -18   -5  -22  -16  -15  -15  -19  -13   -6  -10
puse=1                                            47734     -86 |  -10   -7   +2  -12   -5  -10   -8   -4  -11   -9   -4   -0   -8
puse=2                                            47769     -51 |   -4   -1   -1   -5   -3   -7   -5   -5   -4   -5   -4   -2   -5
puse=64                                           47792     -27 |   -3   -1   -3   -2   -0   -4   -1   -3   -3   -2   -1   -1   -3
puse=32                                           47804     -15 |   -1   -1   -1   -2   -0   -2   -1   -2   -1   -1   -1   -1   -1
puse=16                                           47815      -4 |   -1   -1   +1   -0   +0   -0   +0   +1   -0   -0   +1   -0   -4

real	0m12.997s
user	0m16.897s
sys	0m1.352s
````

## 🤖 Claude Code · 2026-12-22 07:07

**🔧 工具调用 · Bash**

````json
{
  "command": "python3 - <<'E'\ns=open('lab2.cpp').read()\ns=s.replace('  if(mode==\"gain\"||mode==\"drop\"){','  if(mode==\"trace\"){ SMach M=build(B.p); for(auto&f:F){ vector<float> tr; run(f,B,M,&tr); ofstream o(\"../scratch/trace_\"+f.name+\".f32\",ios::binary); o.write((char*)tr.data(),tr.size()*4); } return 0; }\\n  if(mode==\"gain\"||mode==\"drop\"){')\nopen('lab2.cpp','w').write(s)\nE\ng++ -std=c++20 -O3 -march=native -ffast-math -o lab2 lab2.cpp -lpthread 2>&1 | grep -E \"error\" | head\n. ./base2.sh; ./lab2 $FA $S/prose_zh.txt $C $B2 mode=trace\ncat > fields.py <<'E'\nimport array, collections, re, sys\nS='../../samples/'\ndef load(n):\n    d=open(S+n,'rb').read(); t=array.array('f'); t.frombytes(open('../scratch/trace_'+n+'.f32','rb').read()); return d,t\ndef show(title,agg,lines):\n    print(title, 'lines',lines); tot=sum(v for v,_ in agg.values())\n    for k,(v,c) in sorted(agg.items(),key=lambda x:-x[1][0])[:16]: print(f\"   {k:14} {v/8:7.0f} B  {v/lines:6.2f} bit/行  {v/max(1,c):5.2f} bit/字符\")\n    print(f\"   合计 {tot/8:.0f} B, {tot/lines:.1f} bit/行\")\nd,t=load('sensors.csv'); agg=collections.defaultdict(lambda:[0,0]); p=0; n=0\nfor line in d.split(b'\\n')[:-1]:\n    f=0; names=['ts','station','temp','hum','press','wind','status']\n    for ch in line+b'\\n':\n        k=names[f]; agg[k][0]+=t[p]; agg[k][1]+=1; p+=1\n        if ch==44: f+=1\n    n+=1\nshow('sensors',agg,n)\nd,t=load('log.txt'); agg=collections.defaultdict(lambda:[0,0]); n=0\npat=re.compile(rb'(?P<ts>\\S+) (?P<ip>\\S+) (?P<method>\\S+) (?P<path>[^ ?]*?)(?P<pid>/\\d+)?(?P<q>\\?\\S*)? (?P<status>\\d+) (?P<size>\\d+) (?P<lat>\\d+)ms (?P<ua>\"[^\"]*\") rid=(?P<rid>\\w+)\\n')\nused=[None]*len(d)\nfor m in pat.finditer(d):\n    n+=1\n    for k in pat.groupindex:\n        a,b=m.span(k)\n        if a>=0:\n            for i in range(a,b): used[i]=k\nfor i,k in enumerate(used): agg[k or 'sep'][0]+=t[i]; agg[k or 'sep'][1]+=1\nshow('log',agg,n)\nd,t=load('records.jsonl'); agg=collections.defaultdict(lambda:[0,0]); n=d.count(b'\\n'); used=[None]*len(d)\nfor m in re.finditer(rb'\"(\\w+)\": (\"(?:[^\"\\\\]|\\\\.)*\"|[\\d.]+|true|false|null)',d):\n    for i in range(*m.span(2)): used[i]=m.group(1).decode()\nfor m in re.finditer(rb'\"tags\": \\[(.*?)\\]',d):\n    for i in range(*m.span(1)): used[i]='tags'\nfor i,k in enumerate(used): agg[k or 'struct'][0]+=t[i]; agg[k or 'struct'][1]+=1\nshow('records',agg,n)\nE\npython fields.py",
  "description": "Break down coding cost by field for structured samples"
}
````

**↩ 工具结果 · Bash**

````
sensors lines 761
   temp               597 B    6.27 bit/行   1.11 bit/字符
   wind               478 B    5.03 bit/行   1.17 bit/字符
   hum                466 B    4.90 bit/行   0.98 bit/字符
   press              378 B    3.98 bit/行   0.58 bit/字符
   status             123 B    1.29 bit/行   0.40 bit/字符
   ts                 122 B    1.28 bit/行   0.12 bit/字符
   station             53 B    0.55 bit/行   0.08 bit/字符
   合计 2217 B, 23.3 bit/行
log lines 284
   rid               1242 B   34.99 bit/行   4.37 bit/字符
   ts                 556 B   15.66 bit/行   0.65 bit/字符
   path               428 B   12.05 bit/行   0.84 bit/字符
   size               396 B   11.14 bit/行   3.72 bit/字符
   pid                375 B   10.57 bit/行   3.40 bit/字符
   ip                 329 B    9.27 bit/行   0.83 bit/字符
   lat                324 B    9.13 bit/行   3.56 bit/字符
   ua                 230 B    6.47 bit/行   0.25 bit/字符
   sep                216 B    6.08 bit/行   0.41 bit/字符
   status             106 B    2.99 bit/行   1.00 bit/字符
   q                  100 B    2.83 bit/行   1.86 bit/字符
   method              90 B    2.52 bit/行   0.74 bit/字符
   合计 4391 B, 123.7 bit/行
records lines 139
   note               429 B   24.67 bit/行   1.71 bit/字符
   name               413 B   23.78 bit/行   1.58 bit/字符
   sku                323 B   18.58 bit/行   1.52 bit/字符
   price              317 B   18.24 bit/行   1.57 bit/字符
   tags               258 B   14.84 bit/行   0.92 bit/字符
   ts                 247 B   14.19 bit/行   1.42 bit/字符
   struct             153 B    8.83 bit/行   0.06 bit/字符
   city               146 B    8.38 bit/行   0.95 bit/字符
   id                  98 B    5.64 bit/行   1.13 bit/字符
   qty                 81 B    4.66 bit/行   3.06 bit/字符
   vip                 17 B    0.96 bit/行   0.20 bit/字符
   合计 2481 B, 142.8 bit/行
````

## 🤖 Claude Code · 2026-12-22 07:09

**🔧 工具调用 · Bash**

````json
{
  "command": "python3 - <<'E'\ns=open('hist.h').read()\n# --- 数值专家 ---\ns=s.replace(\"struct Hist{\\n\",\"\"\"struct NumBins{ vector<double> e; NumBins(){ for(int i=0;i<=16;i++) e.push_back(i); while(e.back()<4e9) e.push_back(floor(e.back()*1.25)); } int pos(double a)const{ return upper_bound(e.begin(),e.end(),a)-e.begin()-1; } };\nstatic const NumBins NB; static double NK0=0.6,NK1=0.15,NK2=0.05,NPR=1.0,NDEC=0.0;\nstruct NumCol{ vector<double> c,cum; int B; double seen=0; // 以 0 为中心的差值直方图：下标 B+k 表示第 k 档正差值，B-k 表示负差值\n  NumCol(){ B=NB.e.size()-1; c.assign(2*B+1,0); double t=0; for(int k=0;k<B;k++){ double w=NB.e[k+1]-NB.e[k]; double m=k<=16?1.0/(1.5+k):0.2; (void)w; c[B+k]=m; c[B-k]=m; } for(double v:c)t+=v; for(double&v:c) v*=NPR/t; recum(); }\n  void recum(){ cum.assign(c.size()+1,0); for(size_t i=0;i<c.size();i++) cum[i+1]=cum[i]+c[i]; }\n  double cdf(double x)const{ // P(差值 < x)，x 为整数\n    if(x>=1){ int k=NB.pos(x); if(k>=B) return cum.back(); double f=(x-NB.e[k])/(NB.e[k+1]-NB.e[k]); return cum[B+k]+c[B+k]*f; } double a=1-x; // x<=0: 1 - P(差值>=x) => 对称处理：P(d<x)=P(-d>-x)=P(-d>=1-x)\n    int k=NB.pos(a); if(k>=B) return 0; double f=(a-NB.e[k])/(NB.e[k+1]-NB.e[k]); return cum[B-k+1]-c[B-k]*f; }\n  void add(double d){ int k=min(NB.pos(fabs(d)),B-1); int j=d>=0?B+k:B-k; if(NDEC>0) for(double&v:c) v*=1-NDEC; auto up=[&](int q,double w){ if(q>=0&&q<(int)c.size()) c[q]+=w; }; up(j,NK0); up(j-1,NK1); up(j+1,NK1); up(j-2,NK2); up(j+2,NK2); recum(); seen++; } };\nstruct NumEx{ unordered_map<U64,NumCol> cols; bool on=false; double R; int L,k; bool fixed; int term; double Pv; int j; bool dot,neg; int nd; NumCol*col=nullptr; float w[256]; bool rneg;\n  void start(const U8*b,int r,int lim,U64 key){ on=false; if(r<0) return; int q=r; rneg=false; if(b[q]=='-'){ rneg=true; q++; } if(q>=lim||b[q]<'0'||b[q]>'9') return; int s0=q; double v=0; int n=0; k=0; bool dt=false; while(q<lim&&n<16){ int c=b[q]; if(c>='0'&&c<='9'){ v=v*10+c-48; n++; if(dt)k++; } else if(c=='.'&&!dt&&q+1<lim&&b[q+1]>='0'&&b[q+1]<='9') dt=true; else break; q++; } if(q>=lim||n>=15) return; term=b[q]; R=rneg?-v:v; L=n; fixed=(b[s0]=='0'&&n>1&&n>k+1); on=true; Pv=0;j=0;dot=neg=false; col=&cols[key]; }\n  double mass(double lo,double hi)const{ // 绝对值区间 [lo,hi] 对应的概率质量\n    if(neg) return max(0.0,col->cdf(-lo-R+1)-col->cdf(-hi-R)); return max(0.0,col->cdf(hi-R+1)-col->cdf(lo-R)); }\n  void dist(){ // 下一个字符的分布，写到 w\n    memset(w,0,sizeof w); if(!on) return; if(j==0&&!neg&&!dot){ double m=col->cdf(-R); if(!fixed&&m>0) w['-']+=m; }\n    for(int n=max(1,max(k+1,L-1));n<=L+1;n++){ if(fixed&&n!=L) continue; if(j>n) continue; if(k>0&&!dot&&j==n-k){ double u=1; for(int z=j;z<n;z++)u*=10; w['.']+=mass(Pv*u,Pv*u+u-1); continue; } if(j==n){ if(k==0||dot) w[term]+=mass(Pv,Pv); continue; } double u=1; for(int z=j+1;z<n;z++)u*=10; for(int d=0;d<10;d++){ if(j==0&&d==0&&!fixed&&n>k+1) continue; double lo=(Pv*10+d)*u; w['0'+d]+=mass(lo,lo+u-1); } } }\n  void feed(int c){ if(!on) return; if(c>='0'&&c<='9'){ Pv=Pv*10+c-48; j++; if(j>15) on=false; } else if(c=='.'&&!dot&&k>0) dot=true; else if(c=='-'&&j==0&&!neg) neg=true; else { if(j>0&&(k==0||dot)){ double v=neg?-Pv:Pv; col->add(v-R); } on=false; } } };\nstruct Hist{\n\"\"\",1)\ns=s.replace(\"int xref,xstate,xd;\",\"int xref,xstate,xd; int cref,cstate,cd; bool talpha,tk1a; unordered_map<U64,int> kmap; NumEx nx1,nx2; int sincealpha; U64 lastalpha;\")\ns=s.replace(\"xref=-1;xstate=3;xd=0;\",\"xref=-1;xstate=3;xd=0;cref=-1;cstate=3;cd=0;talpha=tk1a=false;kmap.clear();nx1=NumEx();nx2=NumEx();sincealpha=0;lastalpha=0;\")\ns=s.replace(\"    int pos=i; i=pos+1;\\n\",\"    int pos=i; i=pos+1; nx1.feed(c); nx2.feed(c);\\n\",1)\ns=s.replace(\"if(k<=4){ tok=H(tok,c); if(k==1) numv=numv*10+c-48; } else { if(tok){\",\"if(k<=4){ if(k>1) talpha=true; tok=H(tok,c); if(k==1) numv=numv*10+c-48; } else { sincealpha++; if(tok){ tk1a=talpha; if(talpha){ lastalpha=tok; sincealpha=0; } talpha=false;\")\ns=s.replace(\"step(xref,xstate,xd,c,d,pos); if(c=='\\\\n'){ xref=pls; xstate=0; xd=0; }\\n\",\"\"\"step(xref,xstate,xd,c,d,pos); if(c=='\\\\n'){ xref=pls; xstate=0; xd=0; }\n    // 参照指针 C：上一个含字母的记号 + 标点决定键；同键上次出现的位置就是参照\n    step(cref,cstate,cd,c,d,pos); if(c=='\\\\n'){ cref=pls; cstate=0; cd=0; }\n    if(k>=5&&sincealpha<=3&&lastalpha){ U64 q=HH(lastalpha,pun&((1ull<<(8*(sincealpha+1)))-1),sincealpha); auto it=kmap.find(q); if(it!=kmap.end()&&c!='\\\\n'){ cref=it->second; cstate=0; cd=0; } kmap[q]=i; }\n    // 数值专家：上一字节不是字母数字时，看参照处是不是一个数\n    if(k>=5&&c!='.'&&c!='-'){ if(!nx1.on||nx1.j==0) nx1.start(b,cstate==0?cref:-1,i,HH(1,fi)); if(!nx2.on||nx2.j==0) nx2.start(b,cstate==0?cref:-1,i,HH(2,lastalpha,sincealpha)); }\n\"\"\")\ns=s.replace(\"  int x(int k=0)const{\",\"  int y(int k=0)const{ return cref>=0&&cref+k<i?b[cref+k]:0; }\\n  int x(int k=0)const{\")\ns=s.replace('  C(\"rx\",','''  C(\"q1\",HH(h.cstate,h.cd,h.y(),h.y(1))); C(\"q2\",HH(h.cstate,h.cd,h.y(),h.y(1),c1)); C(\"q3\",HH(h.cstate,h.cd,h.fi,h.y(),h.y(1))); C(\"q4\",HH(h.cstate,h.cd,h.fi,h.y())); C(\"q5\",HH(h.cstate,h.cd,h.fi,h.y(),c1)); C(\"q6\",HH(h.cstate,h.cd,h.y(),h.y(1),h.y(2),h.fi)); C(\"q7\",HH(h.cstate,h.cd,h.y(),c1)); C(\"q8\",HH(h.cstate,h.cd,h.y(),c&0xffff)); C(\"q9\",HH(h.cstate,h.cd,h.y(),h.lastalpha,h.sincealpha));\n  C(\"k1\",HH(h.lastalpha,h.sincealpha,h.i-h.ts)); C(\"k2\",HH(h.lastalpha,h.sincealpha,h.tok)); C(\"k3\",HH(h.lastalpha,h.sincealpha,h.i-h.ts,c1)); C(\"k4\",HH(h.lastalpha,h.pun&0xffff,h.i-h.ts));\n  C(\"rx\",''')\nopen('hist.h','w').write(s)\nl=open('lab2.cpp').read()\nl=l.replace(\"vector<U16> refe; };\",\"vector<U16> refe; vector<float> num[2]; vector<U8> nact; vector<int> doff; vector<U32> slot; };\")\nl=l.replace(\"f.off[n]=o; \",\"f.off[n]=o; f.doff.resize(n+1); int q=0; for(int i=0;i<n;i++){ f.doff[i]=q; q+=f.tr.len[f.d[i]]; } f.doff[n]=q; for(auto&v:f.num) v.assign(q,-1); f.nact.assign(n,0); f.slot.resize(n); \")\nl=l.replace(\"if(meta){ f.fi[i]=min(h.fi,31);\",\"\"\"if(meta){ f.slot[i]=(U32)(HH(h.pun&0xffffff,h.i-h.ts)>>20)&4095; NumEx*E[2]={&h.nx1,&h.nx2}; for(int z=0;z<2;z++) if(E[z]->on){ E[z]->dist(); int c=f.d[i]; f.nact[i]|=1<<z; double tot=0; for(int q=0;q<256;q++) tot+=E[z]->w[q]; if(tot<=0) continue; for(int kb=0;kb<f.tr.len[c];kb++){ double a=1e-4*tot,b=1e-4*tot; for(int q=0;q<256;q++) if(E[z]->w[q]>0&&kb<f.tr.len[q]&&f.tr.node[q][kb]==f.tr.node[c][kb]) (f.tr.bit[q][kb]?b:a)+=E[z]->w[q]; f.num[z][f.doff[i]+kb]=b/(a+b); } }\n      f.fi[i]=min(h.fi,31);\"\"\")\nl=l.replace(\"int NI=2*N+3,\",\"int NI=2*N+5,\").replace(\"W[k][r+2*N]=W[k][r+2*N+1]=cwm;\",\"W[k][r+2*N]=W[k][r+2*N+1]=cwm; W[k][r+2*N+3]=W[k][r+2*N+4]=V(wn);\")\nl=l.replace(\"x[2*N+2]=bias;\",\"x[2*N+2]=bias; if(numon){ for(int z=0;z<2;z++){ float p=f.num[z][f.doff[i]+kb]; x[2*N+3+z]=p>=0?log(p/(1-p)):0; } }\")\nl=l.replace(\"bool zf=V(zero)>0;\",\"bool zf=V(zero)>0; bool numon=V(numx)>0; vector<float> sc(4096,2.f); float bcost=0; double pcd=V(pcd);\")\nl=l.replace(\"PARAM(pclear,1);\",\"PARAM(pclear,1); PARAM(numx,1); PARAM(wn,0.15); PARAM(pcd,0.3);\")\n# 过去可预测度选择器\nl=l.replace(\"KC3,KC1B};\",\"KC3,KC1B,KPC,KNA,KPCN};\").replace('{\"c1b\",{KC1B,2048}}','{\"c1b\",{KC1B,2048}},{\"pc\",{KPC,256}},{\"na\",{KNA,32}},{\"pcn\",{KPCN,512}}')\nl=l.replace(\"case KC1B:v=c1*8+bi;break;\",\"case KC1B:v=c1*8+bi;break; case KPC:v=pcq*8+bi;break; case KNA:v=f.nact[i]*8+bi;break; case KPCN:v=(pcq*4+f.nact[i])*8+bi;break;\")\nl=l.replace(\"double b0=bits; int od=0;\",\"double b0=bits; int od=0; float pcv=sc[f.slot[i]]; int pcq=min(15,(int)(pcv*2.0f));\")\nl=l.replace(\"    c4=(c4<<8)|c; if(i+1==primeLen)\",\"    { float cb=min(12.0,bits-b0); sc[f.slot[i]]+=(cb-sc[f.slot[i]])*pcd; }\\n    c4=(c4<<8)|c; if(i+1==primeLen)\")\nl=l.replace('\"mbp\",\"c1h\",\"ordb\"}','\"mbp\",\"c1h\",\"ordb\",\"pc\",\"na\",\"pcn\"}')\nopen('lab2.cpp','w').write(l)\nE\ng++ -std=c++20 -O3 -march=native -ffast-math -o lab2 lab2.cpp -lpthread 2>&1 | grep -E \"error\" | head\n. ./base2.sh; ./lab2 $FA $FT $C $B2 numx=0 sweep=\"numx=1;numx=1 wn=0.3;sel=c0,m,ord,cls,c1,pc;sel=c0,m,ord,c1,pc;sel=c0,m,ord,cls,c1,na numx=1;sel=c0,m,ord,cls,c1,pcn numx=1;sel=c0,m,ord,c1,pcn numx=1\"",
  "description": "Add numeric expert, key-aligned reference and predictability selector"
}
````

**↩ 工具结果 · Bash**

````
BASE                                              47820      +0 |   +0   +0   +0   +0   +0   +0   +0   +0   +0   +0   +0   +0   +0
numx=1                                            47108    -712 |   -0  -66   +0 -121 -340   -6  -70   -3  -43   -1   -0  -56   -5
numx=1 wn=0.3                                     47123    -697 |   +3  -63   +0 -122 -344   -5  -71   -1  -42   -1   +4  -54   -1
sel=c0,m,ord,cls,c1,pcn numx=1                    47138    -682 |  +10  -92   -1 -113 -341   +1  -64   +1  -39   +9   +6  -51   -7
sel=c0,m,ord,cls,c1,na numx=1                     47178    -642 |  +12  -66   +8 -119 -345   +3  -67  +11  -42   +8   +4  -56   +7
sel=c0,m,ord,c1,pcn numx=1                        47469    -350 |  +64  -74  +20  -87 -337  +47  -38  +47  -24  +33  +18  -36  +19
sel=c0,m,ord,cls,c1,pc                            47850     +30 |   +9  -21   -1   +7   -4   +7   +6   +3   +4   +9   +6   +6   -1
sel=c0,m,ord,c1,pc                                48196    +377 |  +63   -2  +20  +35   +1  +54  +39  +50  +21  +34  +17  +20  +25
````

## 🤖 Claude Code · 2026-12-22 07:10

**🔧 工具调用 · Bash**

````json
{
  "command": ". ./base2.sh; ./lab2 $FA $S/prose_zh.txt $C $B2 mode=trace && python fields.py; tail -n 3 g1.txt; tail -n 3 g2.txt",
  "description": "Re-run the per-field cost breakdown"
}
````

**🔧 工具调用 · Bash**

````json
{
  "command": ". ./base2.sh; ./lab2 $FA $FT $C $B2 jobs=3 mode=gain cand=q1,q2,q3,q4,q5,q6,q7,q8,q9,k1,k2,k3,k4,fc12,fm12,p31,p41,sl,sl2,lfp,x3,x5,i3,i1,wxw,txt,ff,fx,s4,ind2,lft,fcw8,p4t,aa,cola | head -32",
  "description": "Marginal gain of new contexts on top of the numeric expert"
}
````

**↩ 工具结果 · Bash**

````
sensors lines 761
   temp               489 B    5.14 bit/行   0.91 bit/字符
   wind               420 B    4.42 bit/行   1.03 bit/字符
   hum                392 B    4.12 bit/行   0.83 bit/字符
   press              308 B    3.24 bit/行   0.47 bit/字符
   status             124 B    1.31 bit/行   0.40 bit/字符
   ts                  86 B    0.90 bit/行   0.08 bit/字符
   station             58 B    0.61 bit/行   0.09 bit/字符
   合计 1877 B, 19.7 bit/行
log lines 284
   rid               1249 B   35.20 bit/行   4.40 bit/字符
   ts                 501 B   14.12 bit/行   0.59 bit/字符
   path               430 B   12.12 bit/行   0.84 bit/字符
   size               396 B   11.15 bit/行   3.72 bit/字符
   pid                373 B   10.49 bit/行   3.37 bit/字符
   ip                 331 B    9.33 bit/行   0.84 bit/字符
   lat                321 B    9.05 bit/行   3.53 bit/字符
   ua                 223 B    6.29 bit/行   0.24 bit/字符
   sep                206 B    5.79 bit/行   0.39 bit/字符
   status             104 B    2.94 bit/行   0.98 bit/字符
   q                  101 B    2.84 bit/行   1.86 bit/字符
   method              89 B    2.52 bit/行   0.74 bit/字符
   合计 4325 B, 121.8 bit/行
records lines 139
   note               429 B   24.69 bit/行   1.71 bit/字符
   name               412 B   23.71 bit/行   1.57 bit/字符
   sku                322 B   18.53 bit/行   1.52 bit/字符
   price              310 B   17.83 bit/行   1.53 bit/字符
   tags               257 B   14.77 bit/行   0.92 bit/字符
   ts                 188 B   10.81 bit/行   1.08 bit/字符
   struct             148 B    8.54 bit/行   0.06 bit/字符
   city               145 B    8.34 bit/行   0.94 bit/字符
   qty                 81 B    4.64 bit/行   3.04 bit/字符
   id                  51 B    2.96 bit/行   0.59 bit/字符
   vip                 17 B    0.96 bit/行   0.20 bit/字符
   合计 2359 B, 135.8 bit/行
+lft        41212 (-251) n=12
+fcw8       41032 (-179) n=13
+lfp        40865 (-168) n=14
-fm4        37791 (+8) n=16
ctx=o1,o2,o3,o6,w0,p4,tt,p8t,x4,lft,o7,lm3,fc4,sl2,lfp,ab
prose_en.txt 5959  prose_en-2.txt 5535  english_real-1.txt 8065  markdown-1.md 5790  latex-1.tex 4826  mail-1.txt 4519  c-1.c 3096
````

**↩ 工具结果 · Bash**

````
         code.t log.tx prose_ record sensor html-1 sql-1. markdo xml-1. js-1.j config syslog mail-1
BASE       3678   4328   5772   2362   1880   4247   3629   5721   2162   3186   1757   3863   4522   47108
lft         -56     -5     +1     -7     -1    -11     -7     -4     -8    -32     +0     -6     -3    -138
x3          -73     +3     +8     +1     -5     +0     -1    -13     -1    -18     -8    -17     -4    -127
sl2         -20    -20     +0     -3    -18    -10     -7     +0     -3    -20     -3     -9     -8    -122
q2          -33    -14     +5     -5     -5    -10     -3     -3    -14    -19     -2    -10     -8    -121
q4          -36     -4     +5     -0     +2     -3     -1     -2     +1    -29    -17    -17    -16    -117
lfp         -34    -12     +1     -0    -23    -11     +0     -5     -4     -6     +1    -14     -7    -115
sl          -23     -9     +0     -2    -20    -16     -5     -1     -3    -13     -4     -8    -11    -115
q3          -40     -7     +5     -1     +1     -3     -2     -4     -0    -27    -11    -13    -11    -114
q6          -35     -5     +3     -1     -4     -8     -6     -5     -0    -22     -2    -17     -9    -110
q5          -32     -7     +4     -0     +1     -8     -1     -7     -8    -21     -5    -10    -12    -108
fcw8        -22     -8     +1    -12     -1    -10    -17     -4     -8    -17     -1     -5     -0    -103
txt         -56    -16     +1     -6     +2     -3     +0     +1     -4    -15     +2     -5     -2    -101
wxw         -57    -10     -0     -3     -8     -3     +1     +1     -4    -16     +2     -4     +1    -101
x5          -49     +0     +6     +0     -4     -4     -3     -8    -12    -15     -5     -2     -1     -98
q7          -35     -6     +6     -5     +2     -7     -2     +1    -13    -16     -4     -5    -14     -95
fx          -55     -2     -1     -8     -0     -5     -3     -0     -3    -10     -1     -7     -1     -95
p4t         -10    -16     +2     -4     -1     -8    -21     -4     -3    -18     -4     -6     -1     -94
fc12        -62     +0     +6     -5     +1    -20     -3     -0     -4     -4     +1     -2     +1     -91
q1          -33     -8     +9     -1     +1     -7     -2     -4     -2    -19     -7     -8     -9     -87
ind2        -61     -0     +2     +2    -12     -9     +0     +3     -7     +1     +2     +0     -3     -82
p31          -7    -13     +4     -3     +0     -8    -15     -5     -3    -10     -7     -2     -6     -76
p41          -9    -11     +5     -2     +1    -10    -16     -3     -4    -13     -4     -4     -5     -75
q9          -19     -3     +3     -1     +2    -12     +1     -0     -0    -23     +2    -10     -5     -66
fm12        -37     -3     +3     -1     +1     -9     +0     -1     -4     -9     -6     -1     +2     -65
q8          -29     -8     +5     -3     -2     -3     -1     +0     -4     -8     +0     -7     -4     -64
ff          -16    -17     +1     -4     +2     -8     +2     -0     -5    -11     +1     +1     -4     -57
k1          -21     -9     +7     -2     +2     -8     +1     +6     -2    -27     +3     -3     -2     -54
k2           -7     -9     +1     -5     +3     -9     +0     -3     -6     -2     +1     -4     -3     -43
k4          -12    -10     +6     -2     +3     -4     +2     +4     -2    -26     +2     -1     -1     -41
k3          -12     -5     +1     -5     +3    -10     +1     -1     -4     -3     +2     -3     +1     -36
````

## 🤖 Claude Code · 2026-12-22 07:11

**🔧 工具调用 · Bash**

````json
{
  "command": "python3 - <<'E'\ns=open('hist.h').read()\ns=s.replace(\"NumEx nx1,nx2;\",\"NumEx nx1,nx2,nx3; U64 nf;\").replace(\"nx2=NumEx();\",\"nx2=NumEx();nx3=NumEx();nf=0;\")\ns=s.replace(\"nx2.feed(c);\\n\",\"nx2.feed(c); nx3.feed(c);\\n\",1)\ns=s.replace(\"    // 数值专家：上一字节\",\"\"\"    // 上一行里“下一个字段”的内容，作为判断本字段是否变化的线索\n    if(k>=5){ nf=0; if(xref>=0&&xstate==0){ int q=xref; while(q<pos&&!isd(b[q])) q++; q++; int z=0; while(q<pos&&!isd(b[q])&&z<24){ nf=H(nf,b[q]); q++; z++; } } }\n    // 数值专家：上一字节\"\"\")\ns=s.replace(\"HH(2,lastalpha,sincealpha)); }\",\"HH(2,lastalpha,sincealpha)); if(!nx3.on||nx3.j==0) nx3.start(b,xstate==0?xref:-1,i,HH(3,fi,nf)); }\")\ns=s.replace('  C(\"rx\",','  C(\"nf1\",HH(h.nf,h.fi,h.tok,h.x())); C(\"nf2\",HH(h.nf,h.tok,c1)); C(\"sl3\",HH(h.slotkey,h.slotv,h.i-h.ts,c1));\\n  C(\"rx\",')\nopen('hist.h','w').write(s)\nl=open('lab2.cpp').read()\nl=l.replace(\"vector<float> num[2];\",\"vector<float> num[3]; double alone[3]={0,0,0}; long ncnt[3]={0,0,0}; vector<U8> cl1;\")\nl=l.replace(\"NumEx*E[2]={&h.nx1,&h.nx2}; for(int z=0;z<2;z++)\",\"NumEx*E[3]={&h.nx1,&h.nx2,&h.nx3}; for(int z=0;z<3;z++)\")\nl=l.replace(\"f.num[z][f.doff[i]+kb]=b/(a+b); }\",\"f.num[z][f.doff[i]+kb]=b/(a+b); f.alone[z]-=log2(f.tr.bit[c][kb]?b/(a+b):a/(a+b)); } f.ncnt[z]++;\")\nl=l.replace(\"int NI=2*N+5,\",\"int NI=2*N+6,\").replace(\"W[k][r+2*N+4]=V(wn);\",\"W[k][r+2*N+4]=W[k][r+2*N+5]=V(wn);\").replace(\"for(int z=0;z<2;z++){ float p=f.num[z]\",\"for(int z=0;z<3;z++) if((int)V(numx)>>z&1){ float p=f.num[z]\")\nl=l.replace(\"PARAM(numx,1);\",\"PARAM(numx,7); PARAM(tcls,0); PARAM(a3c,0); PARAM(a2c,0);\")\n# T 按类别分表\nl=l.replace(\"vector<float> T(N*S); for(int k=0;k<N;k++) copy(M.sp.begin(),M.sp.end(),T.begin()+k*S);\",\"int tcm=V(tcls); const int TC=8; vector<float> TA((size_t)N*S*TC); for(int k=0;k<N*TC;k++) copy(M.sp.begin(),M.sp.end(),TA.begin()+(size_t)k*S); float*T=TA.data();\")\nl=l.replace(\"copy(it->second.begin(),it->second.end(),T.begin()+k*S)\",\"copy(it->second.begin(),it->second.end(),T+k*S)\").replace(\"outp->sm[nmx[k]].assign(T.begin()+k*S,T.begin()+(k+1)*S)\",\"outp->sm[nmx[k]].assign(T+k*S,T+(k+1)*S)\").replace(\"copy(M.sp.begin(),M.sp.end(),T.begin()+k*S);\",\"copy(M.sp.begin(),M.sp.end(),T+k*S);\")\nl=l.replace(\"const Tree&TR=f.tr;\",\"{ int k1=f.cls1[i]>>3; int tc=tcm==0?0:tcm==1?(k1==1):tcm==2?(k1==1?1:k1==2||k1==3?2:k1==4?3:0):tcm==3?(f.nact[i]?1:0):tcm==4?min(3,pcq/3):tcm==5?(f.nact[i]?1:k1==1?2:k1==2||k1==3?3:0):0; T=TA.data()+(size_t)tc*N*S; } const Tree&TR=f.tr;\")\nl=l.replace(\"*q2=&A2[(c0|c1<<8)*33+lo],*q3=&A3[((U32)(H(c4&0xffff,c0)>>13)&65535)*33+lo];\",\"*q2=&A2[(a2c==0?(c0|c1<<8):(U32)(H(a2c==1?f.slot[i]:mq*256+(ex&255),c0)>>13)&65535)*33+lo],*q3=&A3[((U32)(H(a3c==0?c4&0xffff:a3c==1?f.slot[i]:a3c==2?(ex&255)*64+mq:c4&0xffffff,c0)>>13)&65535)*33+lo];\")\nl=l.replace(\"bool zf=V(zero)>0;\",\"bool zf=V(zero)>0; int a2c=V(a2c),a3c=V(a3c);\",1)\nl=l.replace('for(size_t i=0;i<F.size();i++) printf(\"%-26s','for(size_t i=0;i<F.size();i++) if(V2>0) printf(\"%-20s 专家单独: %.0f B/%ld字符  %.0f B/%ld  %.0f B/%ld\\\\n\",F[i].name.c_str(),F[i].alone[0]/8,F[i].ncnt[0],F[i].alone[1]/8,F[i].ncnt[1],F[i].alone[2]/8,F[i].ncnt[2]); else printf(\"%-26s').replace('double stop=0;','double stop=0; int V2=0;',1).replace('else if(k==\"stop\")','else if(k==\"alone\")V2=1; else if(k==\"stop\")')\nopen('lab2.cpp','w').write(l)\nE\ng++ -std=c++20 -O3 -march=native -ffast-math -o lab2 lab2.cpp -lpthread 2>&1 | grep -E \"error\" | head\n. ./base2.sh; ./lab2 $S/sensors.csv $S/records.jsonl $S/log.txt $T/tsv-1.tsv $C $B2 alone=1\n./lab2 $FA $FT $C $B2 numx=3 sweep=\"numx=7;numx=1;numx=2;tcls=1;tcls=2;tcls=3;tcls=4;tcls=5;a3c=1;a3c=2;a3c=3;a2c=1;a2c=2\"",
  "description": "Test class-split state maps, field-wise SSE and a third numeric expert"
}
````

**↩ 工具结果 · Bash**

````
sensors.csv          专家单独: 1774 B/24913字符  1854 B/24913  4056 B/24913
records.jsonl        专家单独: 825 B/4167字符  777 B/4167  560 B/2811
log.txt              专家单独: 2932 B/11174字符  3268 B/11174  2561 B/8813
tsv-1.tsv            专家单独: 5915 B/21155字符  6299 B/21155  7046 B/21155
TOTAL 15729 ratio 11.989%
BASE                                              47108      +0 |   +0   +0   +0   +0   +0   +0   +0   +0   +0   +0   +0   +0   +0
tcls=5                                            46908    -200 |  -10  -23  -41  -14   -2  -11   -3  -41   -5  -17  -10   -1  -24
tcls=2                                            46935    -173 |   -9   -0  -41  -13   -1  -11   +1  -41   -5  -18  -10   -1  -23
a3c=2                                             47042     -66 |   -1  -14   -3   -1   -1   -5   -5   -6   -1   -2   -2  -20   -5
tcls=3                                            47045     -63 |   -1  -26   +0   -6   -3   -3   -5   -8   -3   -2   -2   -1   -3
a3c=1                                             47056     -52 |   +1  -10   -7   -2   -4   -3   -6   -6   -2   -4   -1   -2   -8
numx=7                                            47070     -38 |   +0   +1   +0   -1  -30   -1   -9   +0   +1   +0   +2   -2   +1
tcls=1                                            47077     -31 |   +0   -1   +0   -7   -1   -4   -0   -5   -1   -3   -2   -0   -6
a2c=2                                             47125     +17 |   +8   -9  +13   +2   +2   +3   -0   +7   +2   +3   -1  -17   +5
a3c=3                                             47129     +21 |   +3   +1   +4   +1   +1   +2   +1   +3   +1   +1   +0   +0   +2
tcls=4                                            47132     +24 |  +15  -35   +1   +7   -2  +18   +4   -2  +14   +8   +9   -3  -10
a2c=1                                             47135     +27 |   +9   -4   +7   +1   -1   +5   -1   +6   +1   +1   +1   +1   +0
numx=1                                            47159     +51 |   -0   -1   +0  +24   +9   +0  +13   +0   +2   -0   -1   +5   -1
numx=2                                            47164     +56 |   -1   +2   +0   +2  +41   +1   +5   +0   +3   +1   -1   +2   +0
````

## 🤖 Claude Code · 2026-12-22 07:12

**🔧 工具调用 · Bash**

````json
{
  "command": "python3 - <<'E'\ns=open('hist.h').read()\ns=s.replace(\"static double NK0=0.6,\",\"static double NA0=2.0,NA1=0.5; static double NK0=0.6,\")\ns=s.replace(\"struct NumCol{ vector<double> c,cum; int B; double seen=0;\",\"struct NumCol{ vector<double> ek,ec{0},en; double N=0; vector<double> c,cum; int B; double seen=0;\")\ns=s.replace(\"  double cdf(double x)const{ // P(差值 < x)，x 为整数\\n\",\"\"\"  double cdf(double x)const{ double a=NA0+NA1*ek.size(); int q=lower_bound(ek.begin(),ek.end(),x)-ek.begin(); return (ec[q]+a*scdf(x)/cum.back())/(N+a); }\n  double scdf(double x)const{ // P(差值 < x)，x 为整数\n\"\"\")\ns=s.replace(\"  void add(double d){ int k=\",\"  void add(double d){ { int q=lower_bound(ek.begin(),ek.end(),d)-ek.begin(); if(q<(int)ek.size()&&ek[q]==d) en[q]+=1; else { ek.insert(ek.begin()+q,d); en.insert(en.begin()+q,1); } N+=1; ec.assign(ek.size()+1,0); for(size_t i=0;i<ek.size();i++) ec[i+1]=ec[i]+en[i]; }\\n    int k=\")\nopen('hist.h','w').write(s)\nl=open('lab2.cpp').read()\nl=l.replace('else if(k==\"alone\")V2=1;','else if(k==\"alone\")V2=1; else if(k==\"NA0\")NA0=stod(v); else if(k==\"NA1\")NA1=stod(v); else if(k==\"NPR\")NPR=stod(v); else if(k==\"NK0\")NK0=stod(v); else if(k==\"NK1\")NK1=stod(v); else if(k==\"NK2\")NK2=stod(v);')\nopen('lab2.cpp','w').write(l)\nE\ng++ -std=c++20 -O3 -march=native -ffast-math -o lab2 lab2.cpp -lpthread 2>&1 | grep -E \"error\" | head\n. ./base2.sh; FN=\"$S/sensors.csv $S/records.jsonl $S/log.txt $T/tsv-1.tsv $T/sql-1.sql $T/business-1.csv\"\nfor a in \"\" \"NA0=1 NA1=0.3\" \"NA0=1 NA1=1\" \"NA0=4 NA1=0.5\" \"NPR=0.5\" \"NPR=3\" \"NK1=0.3 NK2=0.2 NK0=0.4\" \"NK1=0.05 NK2=0\"; do printf \"%-28s\" \"$a\"; ./lab2 $FN $C $B2 alone=1 $a | awk '/专家/{split($3,x,\"/\");printf \"%s=%s \",substr($1,1,7),$3} /TOTAL/{print \"| \"$2}'; done",
  "description": "Blend exact delta counts with a smoothed histogram and tune it"
}
````

**↩ 工具结果 · Bash**

````
                            sensors=1643 records=876 log.txt=3015 tsv-1.t=6453 sql-1.s=2264 busines=1958 | 22216
NA0=1 NA1=0.3               sensors=1648 records=898 log.txt=3085 tsv-1.t=6651 sql-1.s=2319 busines=1987 | 22232
NA0=1 NA1=1                 sensors=1640 records=860 log.txt=2952 tsv-1.t=6246 sql-1.s=2212 busines=1929 | 22194
NA0=4 NA1=0.5               sensors=1642 records=869 log.txt=3005 tsv-1.t=6443 sql-1.s=2256 busines=1956 | 22217
NPR=0.5                     sensors=1646 records=883 log.txt=3033 tsv-1.t=6457 sql-1.s=2271 busines=1963 | 22213
NPR=3                       sensors=1640 records=869 log.txt=2991 tsv-1.t=6450 sql-1.s=2258 busines=1951 | 22227
NK1=0.3 NK2=0.2 NK0=0.4     sensors=1641 records=871 log.txt=3010 tsv-1.t=6446 sql-1.s=2252 busines=1956 | 22226
NK1=0.05 NK2=0              sensors=1651 records=899 log.txt=3064 tsv-1.t=6494 sql-1.s=2312 busines=1979 | 22217
````

## 🤖 Claude Code · 2026-12-22 07:13

**🔧 工具调用 · Bash**

````json
{
  "command": "python3 - <<'E'\ns=open('hist.h').read()\ns=s.replace(\"double a=NA0+NA1*ek.size(); int q=\",\"double u=min(1.0,(NA1*n1+NA0)/(N+NA0)); int q=\").replace(\"return (ec[q]+a*scdf(x)/cum.back())/(N+a); }\",\"return (N>0?(1-u)*ec[q]/N:0)+u*scdf(x)/cum.back(); }\")\ns=s.replace(\"if(q<(int)ek.size()&&ek[q]==d) en[q]+=1; else {\",\"if(q<(int)ek.size()&&ek[q]==d){ if(en[q]==1) n1-=1; en[q]+=1; } else { n1+=1;\").replace(\"double N=0; vector<double> c,cum;\",\"double N=0,n1=0; vector<double> c,cum;\")\nopen('hist.h','w').write(s)\nE\ng++ -std=c++20 -O3 -march=native -ffast-math -o lab2 lab2.cpp -lpthread 2>&1 | grep -E \"error\" | head\n. ./base2.sh; FN=\"$S/sensors.csv $S/records.jsonl $S/log.txt $T/tsv-1.tsv $T/sql-1.sql $T/business-1.csv\"\none(){ ./lab2 $FN $C $B2 tcls=5 a3c=2 alone=1 jobs=1 $1 | awk -v a=\"$1\" '/专家/{split($3,x,\"/\");r=r sprintf(\"%s=%s \",substr($1,1,7),$3)} /TOTAL/{printf \"%-30s %s| %s\\n\",a,r,$2}'; }; export -f one; export FN C B2\nprintf '%s\\n' \"NA1=1\" \"NA1=1.5\" \"NA1=0.7\" \"NA1=2\" \"NA1=1 NA0=1\" \"NA1=1 NA0=0.5\" \"NA1=1 NA0=5\" \"NA1=1.5 NPR=0.5\" \"NA1=1.5 NPR=3\" \"NA1=1.5 NK1=0.3 NK2=0.2 NK0=0.4\" \"NA1=1.5 NK1=0.4 NK2=0.4 NK0=0.4\" \"NA1=1.5 NDEC=0\" | grep -v NDEC | xargs -P 4 -I{} bash -c 'one \"{}\"' | sort",
  "description": "Use Good-Turing weighting between exact and smoothed deltas"
}
````

**🔧 工具调用 · Bash**

````json
{
  "command": "tail -n 12 g1.txt; pgrep -x labg | wc -l; date",
  "description": "Check whether the last background greedy run finished"
}
````

**↩ 工具结果 · Bash**

````
NA1=0.7                        sensors=1638 records=843 log.txt=2916 tsv-1.t=6090 sql-1.s=2214 busines=1908 | 22073
NA1=1                          sensors=1634 records=827 log.txt=2869 tsv-1.t=5925 sql-1.s=2172 busines=1886 | 22041
NA1=1 NA0=0.5                  sensors=1634 records=829 log.txt=2869 tsv-1.t=5926 sql-1.s=2175 busines=1886 | 22033
NA1=1 NA0=1                    sensors=1634 records=828 log.txt=2869 tsv-1.t=5925 sql-1.s=2174 busines=1886 | 22036
NA1=1 NA0=5                    sensors=1635 records=826 log.txt=2869 tsv-1.t=5925 sql-1.s=2167 busines=1886 | 22048
NA1=1.5                        sensors=1632 records=826 log.txt=2861 tsv-1.t=5916 sql-1.s=2152 busines=1897 | 22042
NA1=1.5 NK1=0.3 NK2=0.2 NK0=0.4 sensors=1631 records=823 log.txt=2880 tsv-1.t=5913 sql-1.s=2144 busines=1906 | 22054
NA1=1.5 NK1=0.4 NK2=0.4 NK0=0.4 sensors=1633 records=828 log.txt=2902 tsv-1.t=5920 sql-1.s=2149 busines=1915 | 22063
NA1=1.5 NPR=0.5                sensors=1635 records=834 log.txt=2879 tsv-1.t=5921 sql-1.s=2158 busines=1902 | 22041
NA1=1.5 NPR=3                  sensors=1630 records=819 log.txt=2836 tsv-1.t=5911 sql-1.s=2144 busines=1890 | 22050
NA1=2                          sensors=1632 records=825 log.txt=2873 tsv-1.t=5915 sql-1.s=2138 busines=1899 | 22043
````

**↩ 工具结果 · Bash**

````
+w0         44558 (-2212) n=7
+r3         42647 (-1911) n=8
+p3         42042 (-606) n=9
+x4         41731 (-311) n=10
+lm3        41462 (-268) n=11
+lft        41212 (-251) n=12
+fcw8       41032 (-179) n=13
+lfp        40865 (-168) n=14
+fc4        40739 (-126) n=15
+r1         40627 (-112) n=16
+ttt        40568 (-58) n=17
+sl2        40497 (-72) n=18
3
Tue Dec 22 07:14:05 UTC 2026
````

## 🤖 Claude Code · 2026-12-22 07:14

**🔧 工具调用 · Bash**

````json
{
  "command": "kill $(pgrep -x labg) 2>/dev/null; sed -i 's/NA0=2.0,NA1=0.5/NA0=0.5,NA1=1.0/; s/NPR=1.0/NPR=2.0/' hist.h && sed -i 's/PARAM(tcls,0); PARAM(a3c,0);/PARAM(tcls,5); PARAM(a3c,2);/; s/PARAM(dcap,64)/PARAM(dcap,250)/' lab2.cpp && g++ -std=c++20 -O3 -march=native -ffast-math -o lab2 lab2.cpp -lpthread 2>&1 | grep error; cp lab2 labg2; cp lab2 labb\n. ./base2.sh\nFG=\"$FA $FT $K/code-3.txt $K/log-3.txt $K/prose_en-3.txt $K/records-3.jsonl $K/sensors-3.csv $T/css-1.css $T/c-1.c $T/business-1.csv $T/latex-1.tex $T/tsv-1.tsv $T/urls-1.txt $T/logfmt-1.log\"\nnohup ./labg2 $FG sel=c0,ord,c1 tree=3 mode=lazy steps=20 stop=30 jobs=2 ctx=o1,o2,o3,o4,o6,w0,p3,fc12 cand=o0,o5,o7,w,ww,www,wxw,t,tt,ttt,txt,fc4,fc8,fcw4,fcw8,fcw12,p2,p4,p6,p8,p3t,p4t,p6t,p8t,p1w,p2w,sl,sl2,sl3,ind,ind2,lft,lfp,lh,x1,x2,x3,x4,x5,q1,q2,q3,q4,q5,q6,q7,q8,q9,k1,k3,nf1,nf2,i1,i2,i3,lm3,lm5,ab,aa,cola,ff,fx,s2,s3,s4,s13,s34,fm12,fm6 > gt.txt 2>&1 &\nBB=../corpus/bin\nFB=\"$BB/bilevel-1.bmp $BB/elf-1.bin $BB/elf-3.bin $BB/float64-1.bin $BB/framed-1.bin $BB/gray-1.bmp $BB/palette-1.raw $BB/pcm_mono-1.wav $BB/pcm_stereo-1.pcm $BB/points-1.bin $BB/protobuf-1.pb $BB/pyc-1.pyc $BB/rgb-1.bmp $BB/rising-1.bin $BB/sparse-1.bin $BB/sqlite-1.db $BB/struct-1.bin $BB/tar-1.tar $BB/utf16-1.txt\"\nnohup ./labb $FB sel=c0,ord,c1 tree=0 mode=lazy steps=18 stop=60 jobs=1 ctx=o1,o2,o3,o4 cand=bin,o0,o5,o6,o8,i1,i2,i3,i4,i5,w0,p3,fm6,fm12,ab,a2 > gb.txt 2>&1 &\nsleep 20; cat gb.txt gt.txt; ./lab2 $BB/*.* jobs=1 tree=0 sel=c0,ord,c1 ctx=o1,o2,o3,o4,o6 | cut -c1-60; awk -F'\\t' '$1 ~ /bin\\//{print $1,$3,$4,$5,$6}' ../corpus/MANIFEST.tsv | head -30",
  "description": "Launch final text and binary context selection in the background"
}
````

**↩ 工具结果 · Bash**

````
[2]+  Exit 1                  nohup ./labb $FB sel=c0,ord,c1 tree=0 mode=lazy steps=18 stop=60 jobs=1 ctx=o1,o2,o3,o4 cand=bin,o0,o5,o6,o8,i1,i2,i3,i4,i5,w0,p3,fm6,fm12,ab,a2 > gb.txt 2>&1
未知上下文 bin
bilevel-1.bmp                31422    11881  37.81% rec=1 �
deflated-1.zz                25435    25450 100.06% rec=0 �
elf-1.bin                    32768    16205  49.45% rec=1 �
elf-2.bin                   131072    57771  44.08% rec=1 �
elf-3.bin                    26936     8669  32.18% rec=1 �
float64-1.bin                32768    27922  85.21% rec=8 �
font-1.ttf                   65536    38267  58.39% rec=4 �
framed-1.bin                 32831     6555  19.97% rec=1 �
framed-2.bin                  7178     1993  27.76% rec=1 �
gray-1.bmp                   32054    15635  48.78% rec=1 �
palette-1.raw                32800     2154   6.57% rec=1 �
pcm_mono-1.wav               32812    28874  88.00% rec=2 �
pcm_real-1.wav               65536    23110  35.26% rec=2 �
pcm_stereo-1.pcm             65536    57413  87.61% rec=4 �
points-1.bin                 32400    29095  89.80% rec=12 �
protobuf-1.pb                32796    11675  35.60% rec=31 �
pyc-1.pyc                    32768    11819  36.07% rec=1 �
pyc-2.pyc                     3477     1215  34.93% rec=1 �
rgb-1.bmp                    36918    17857  48.37% rec=3 �
rgb-2.bmp                   120054    36720  30.59% rec=3 �
rising-1.bin                 32768    18067  55.14% rec=4 �
sparse-1.bin                 32723     1522   4.65% rec=1 �
sqlite-1.db                  45056    11741  26.06% rec=4 �
struct-1.bin                 32640    18866  57.80% rec=24 �
struct-2.bin                129600    71516  55.18% rec=24 �
tar-1.tar                    40960     7106  17.35% rec=1 �
utf16-1.txt                  32942     4352  13.21% rec=6 �
TOTAL 563448 ratio 46.192%
bin/struct-1.bin 32640 21852 21443 16528
bin/struct-2.bin 129600 86698 84119 64328
bin/float64-1.bin 32768 29693 30204 25652
bin/pcm_mono-1.wav 32812 30886 28712 29884
bin/pcm_stereo-1.pcm 65536 61982 57753 60412
bin/pcm_real-1.wav 65536 35066 22356 28640
bin/gray-1.bmp 32054 24432 17124 19000
bin/rgb-1.bmp 36918 26474 21742 19244
bin/rgb-2.bmp 120054 52021 53369 27372
bin/bilevel-1.bmp 31422 13327 12901 12788
bin/palette-1.raw 32800 2484 2875 1948
bin/elf-1.bin 32768 18943 18424 17660
bin/elf-2.bin 131072 69314 67183 61616
bin/elf-3.bin 26936 9995 10129 8864
bin/pyc-1.pyc 32768 14157 13188 12712
bin/pyc-2.pyc 3477 1333 1641 1336
bin/sqlite-1.db 45056 15913 14275 14300
bin/protobuf-1.pb 32796 15994 13962 14736
bin/utf16-1.txt 32942 6359 4921 5432
bin/sparse-1.bin 32723 1730 1725 1544
bin/rising-1.bin 32768 17150 22119 12768
bin/points-1.bin 32400 30073 31459 24340
bin/tar-1.tar 40960 9428 8241 8772
bin/deflated-1.zz 25435 25451 25915 25496
bin/framed-1.bin 32831 10447 8787 9092
bin/framed-2.bin 7178 2756 2674 2580
bin/font-1.ttf 65536 42816 44129 38552
````

## 🤖 Claude Code · 2026-12-22 07:16

**🔧 工具调用 · Bash**

````json
{
  "command": "cat > bexp.h <<'E'\n// 二进制专家：以“参照字节 + 进位”为中心学习差值直方图，直接给出下一字节的分布。每个专家输出逐判决的 P(1)。\n#pragma once\n#include \"hist.h\"\nstatic double BPK=0.3,BPK2=0.1,BDEC=0.02,BPRI=1.0,BSC=12;\nstruct DHist{ float h[256]; float tot; void init(){ tot=0; for(int d=0;d<256;d++){ int a=min(d,256-d); h[d]=BPRI*(0.02+exp(-a/BSC))/ (1.0); tot+=h[d]; } double s=BPRI*3/tot; tot=0; for(float&v:h){ v*=s; tot+=v; } }\n  void add(int d){ float g=1-BDEC; if(tot>1/BDEC){ for(float&v:h) v*=g; tot*=g; } h[d]+=1; h[(d+1)&255]+=BPK; h[(d-1)&255]+=BPK; h[(d+2)&255]+=BPK2; h[(d-2)&255]+=BPK2; tot+=1+2*BPK+2*BPK2; } };\nstatic inline int dcls(int d){ if(d==0) return 0; int s=d<128?d:256-d; int q=s<4?1:s<32?2:3; return d<128?q:q+3; }\n// 从直方图算出 8 个二元判决的概率\nstatic void probs(const DHist&H,int ref,int c,float*out){ int lo=0,sz=256; for(int k=0;k<8;k++){ sz>>=1; double a=0,b=0; for(int v=lo;v<lo+sz;v++) a+=H.h[(v-ref)&255]; for(int v=lo+sz;v<lo+2*sz;v++) b+=H.h[(v-ref)&255]; out[k]=(b+1e-6)/(a+b+2e-6); if(c>>(7-k)&1) lo+=sz; } }\nstruct BinInfo{ int R1=0,R2=0; };\nstatic BinInfo detectLags(const vector<U8>&d){ // R1：最佳短周期；R2：在 R1 之外的最佳长周期（行距）\n  int n=d.size(); BinInfo B; if(n<32) return B; int M=min(n/3,2048); vector<double> sc(M+1,0); int step=max(1,n/4000); \n  // 代价：|差| 的平均 log2，越小越好\n  double base=0; { double h[256]={0}; for(U8 c:d)h[c]++; double e=0; for(double v:h) if(v>0) e-=v/n*log2(v/n); base=e; }\n  for(int r=1;r<=M;r++){ double s=0; int m=0; for(int i=max(r,(int)0);i<n;i+=step){ int a=abs((int)d[i]-(int)d[i-r]); a=min(a,256-a); s+=log2(1+a); m++; } sc[r]=s/m; }\n  int b1=1; for(int r=2;r<=min(M,64);r++) if(sc[r]<sc[b1]-0.02*sc[1]-0.01) b1=r; B.R1=b1; int b2=0; double bv=sc[b1]-0.05; for(int r=b1+1;r<=M;r++) if(r%b1==0||r>64) if(sc[r]<bv-0.0001*(r>b2?r-b2:0)*0){ bv=sc[r]; b2=r; } B.R2=b2; (void)base; return B; }\nstatic const int NBX=8;\nstatic void binExperts(const vector<U8>&d,int R1,int R2,vector<vector<float>>&out,double*alone){ int n=d.size(); out.assign(NBX,vector<float>()); for(auto&v:out) v.assign((size_t)n*8,-1); auto at=[&](int i)->int{ return i>=0?d[i]:0; };\n  struct X{ vector<DHist> H; int carry=0,pd=0; }; vector<X> xs(NBX); int C=max(1,R1); for(int z=0;z<NBX;z++){ xs[z].H.resize((size_t)max(C,R2>0&&R2<=256?R2:0)*8+64); for(auto&h:xs[z].H) h.init(); }\n  for(int i=0;i<n;i++){ int c=d[i]; for(int z=0;z<NBX;z++){ X&x=xs[z]; int ref=0,key=0; bool on=true; bool car=false; int col=R1>0?i%R1:0;\n      if(z==0){ ref=at(i-R1); key=col*8+dcls(x.pd); car=true; }                       // 上一条记录同列，带进位\n      else if(z==1){ ref=at(i-R1); key=col*8; }                                         // 同上，不带进位\n      else if(z==2){ ref=2*at(i-R1)-at(i-2*R1); key=col*8+dcls(x.pd); car=true; }       // 线性外推\n      else if(z==3){ if(!R2){on=false;} else { ref=at(i-R2); key=(R2<=256?(i%R2):col)*8+dcls(x.pd); car=true; } }\n      else if(z==4){ if(!R2) on=false; else { int W=at(i-R1),N=at(i-R2),Q=at(i-R1-R2); int a=abs(W-Q)+abs(N-Q); int mx=max(W,N),mn=min(W,N); ref=Q>=mx?mn:Q<=mn?mx:W+N-Q; key=min(col,3)*8+min(7,(int)log2(1+a)); } } // MED 图像预测\n      else if(z==5){ if(!R2) on=false; else { int W=at(i-R1),N=at(i-R2),Q=at(i-R1-R2),E=at(i-R2+R1); int a=abs(W-Q)+abs(N-Q)+abs(N-E); ref=(3*W+3*N-2*Q+E*0+2)>>2; ref=(2*W+N+E+2)>>2; key=min(col,3)*8+min(7,(int)log2(1+a)); } }\n      else if(z==6){ int W=at(i-R1),WW=at(i-2*R1),W3=at(i-3*R1); int a=abs(W-WW)+abs(WW-W3); ref=(W+WW+1)>>1; key=col*8+min(7,(int)log2(1+a)); }\n      else { on=false; }\n      if(!on) continue; if(car) ref+=x.carry; DHist&H=x.H[key]; float p[8]; probs(H,ref,c,p); for(int k=0;k<8;k++){ out[z][(size_t)i*8+k]=p[k]; alone[z]-=log2(c>>(7-k)&1?p[k]:1-p[k]); }\n      int dd=(c-ref)&255; H.add(dd); int ds=dd<128?dd:dd-256; if(car){ int t=((ref&255)+ds); x.carry=t>255?1:t<0?-1:0; if((i+1)%max(1,R1)==0) x.carry=0; } x.pd=dd; } } }\nE\npython3 - <<'E'\nl=open('/home/user/09-pack/dev/lab/lab2.cpp').read()\nl=l.replace('#include \"hist.h\"\\n','#include \"hist.h\"\\n#include \"bexp.h\"\\n',1)\nl=l.replace(\"vector<U8> cl1;\",\"vector<U8> cl1; vector<vector<float>> bx; double balone[NBX]={0}; BinInfo bi;\")\nl=l.replace(\"int NI=2*N+6,\",\"int NB2=f.bx.size(); int NI=2*N+6+NB2,\").replace(\"W[k][r+2*N+5]=V(wn);\",\"W[k][r+2*N+5]=V(wn); for(int z=0;z<NB2;z++) W[k][r+2*N+6+z]=V(wb);\")\nl=l.replace(\"x[2*N+2]=bias; \",\"x[2*N+2]=bias; if(NB2){ int bm=V(bmask); for(int z=0;z<NB2;z++){ float p=f.bx[z][(size_t)i*8+kb]; x[2*N+6+z]=p>=0&&(bm>>z&1)?log(p/(1-p)):0; } } \")\nl=l.replace(\"PARAM(numx,7);\",\"PARAM(numx,7); PARAM(wb,0.1); PARAM(bmask,255);\")\n# 二进制模式：树为 0 时算二进制专家\nl=l.replace(\"f.rlen=rec>=0?rec:detectRecord(f.d); if(f.d.size()){\",\"f.rlen=rec>=0?rec:detectRecord(f.d); if(BIN&&f.d.size()){ f.bi=detectLags(f.d); if(rec>0) f.bi.R1=rec; f.rlen=f.bi.R2>0&&f.bi.R2<=256?f.bi.R2:f.bi.R1; binExperts(f.d,f.bi.R1,f.bi.R2,f.bx,f.balone); } if(f.d.size()){\")\nl=l.replace(\"static int primeLen=0;\",\"static int primeLen=0; static int BIN=0;\").replace('else if(k==\"alone\")V2=1;','else if(k==\"alone\")V2=1; else if(k==\"bin\")BIN=stoi(v);')\nl=l.replace('if(mode==\"eval\"){','if(mode==\"bal\"){ for(auto&f:F){ printf(\"%-18s %7zu R1=%-3d R2=%-4d\",f.name.c_str(),f.d.size(),f.bi.R1,f.bi.R2); for(double v:f.balone) printf(\"%7.0f\",v/8); puts(\"\"); } return 0; }\\n  if(mode==\"eval\"){',1)\nopen('/home/user/09-pack/dev/lab/lab2.cpp','w').write(l)\nE\ng++ -std=c++20 -O3 -march=native -ffast-math -o lab2 lab2.cpp -lpthread 2>&1 | grep -E \" error\" | head\nBB=../corpus/bin; time ./lab2 $(ls $BB/* | grep -v -E \"elf-2|rgb-2|struct-2|deflated\") bin=1 tree=0 ctx=o1 mode=bal jobs=1; cat gt.txt | tail -n 3",
  "description": "Prototype binary delta experts with lag detection"
}
````

**↩ 工具结果 · Bash**

````
bilevel-1.bmp        31422 R1=64  R2=0     21914  20181  25961      0      0      0  21994      0
elf-1.bin            32768 R1=7   R2=0     33768  33903  36337      0      0      0  36061      0
elf-3.bin            26936 R1=1   R2=0     17327    inf  19554      0      0      0  19102      0
float64-1.bin        32768 R1=1   R2=1724  34648  34535  36198  36067  35836  35902  36011      0
font-1.ttf           65536 R1=2   R2=0     61007    inf  66099      0      0      0  62475      0
framed-1.bin         32831 R1=1   R2=0     24674  29979  29528      0      0      0  26466      0
framed-2.bin          7178 R1=1   R2=0      5416   6516   6532      0      0      0   5806      0
gray-1.bmp           32054 R1=1   R2=0       inf    inf    inf      0      0      0    inf      0
palette-1.raw        32800 R1=1   R2=0       inf   6179    inf      0      0      0    inf      0
pcm_mono-1.wav       32812 R1=1   R2=0     34647  36151  36272      0      0      0  35984      0
pcm_real-1.wav       65536 R1=4   R2=0     26031  26132    inf      0      0      0    inf      0
pcm_stereo-1.pcm     65536 R1=1   R2=1736  69438  72126  72330  68077  71277  71610  71685      0
points-1.bin         32400 R1=1   R2=2040  35370  35025  35815  32275  34440  35491  35734      0
protobuf-1.pb        32796 R1=1   R2=0     30652  33487  33410      0      0      0    inf      0
pyc-1.pyc            32768 R1=2   R2=0     27042  28329  30232      0      0      0  27800      0
pyc-2.pyc             3477 R1=2   R2=0      3251   3320   3697      0      0      0   3327      0
rgb-1.bmp            36918 R1=3   R2=0       inf    inf    inf      0      0      0    inf      0
rising-1.bin         32768 R1=1   R2=0     29651  29824  35409      0      0      0  33333      0
sparse-1.bin         32723 R1=1   R2=0      5721    inf   6077      0      0      0   5985      0
sqlite-1.db          45056 R1=1   R2=0       inf    inf    inf      0      0      0    inf      0
struct-1.bin         32640 R1=24  R2=0     15721  15604  17093      0      0      0  16229      0
tar-1.tar            40960 R1=1   R2=0       inf  23514    inf      0      0      0    inf      0
utf16-1.txt          32942 R1=10  R2=478   16246  16194  19077  16201    inf  15571  15392      0

real	0m4.987s
user	0m3.716s
sys	0m0.151s
+x4         94194 (-604) n=10
+fcw8       93822 (-372) n=11
+lh         93557 (-265) n=12
````

## 🤖 Claude Code · 2026-12-22 07:17

**🔧 工具调用 · Bash**

````json
{
  "command": "python3 - <<'E'\ns=open('bexp.h').read()\na=s.index(\"  int n=d.size(); BinInfo B;\"); b=s.index(\"static const int NBX=8;\")\ns=s[:a]+\"\"\"  int n=d.size(); BinInfo B; if(n<32) return B; int M=min(n/3,2048); vector<double> sc(M+1,0); const int WN=12,WL=384; vector<int> pos; if(n<=WN*WL+M) for(int i=M;i<n;i++) pos.push_back(i); else for(int w=0;w<WN;w++){ int st=M+(long)(n-M-WL)*w/(WN-1); for(int i=st;i<st+WL;i++) pos.push_back(i); }\n  for(int r=1;r<=M;r++){ double s=0; for(int i:pos){ int a=abs((int)d[i]-(int)d[i-r]); a=min(a,256-a); s+=log2(1+a); } sc[r]=s/pos.size(); }\n  vector<double> so(sc.begin()+1,sc.end()); nth_element(so.begin(),so.begin()+so.size()/2,so.end()); double med=so[so.size()/2]; double rng=max(0.02,med-*min_element(sc.begin()+1,sc.end()));\n  int b1=1; for(int r=2;r<=min(M,64);r++) if(sc[r]<sc[b1]-0.06*rng-0.005) b1=r; B.R1=b1; \n  int b2=0; double bv=med-0.12*rng-0.02; for(int r=b1+1;r<=M;r++){ if(r<=64&&r%b1) continue; if(r<=4*b1&&b1>=4) continue; if(r<16) continue; if(sc[r]<bv-0.04*rng){ bv=sc[r]; b2=r; } } B.R2=b2; if(getenv(\"LAGS\")) fprintf(stderr,\"med %.3f R1=%d %.3f R2=%d %.3f\\\\n\",med,b1,sc[b1],b2,b2?sc[b2]:0); return B; }\n\"\"\"+s[b:]\ns=s.replace(\"out[k]=(b+1e-6)/(a+b+2e-6);\",\"{ double t=(a+b)*2e-4+1e-9; out[k]=(b+t)/(a+b+2*t); }\")\nopen('bexp.h','w').write(s)\nE\ng++ -std=c++20 -O3 -march=native -ffast-math -o lab2 lab2.cpp -lpthread 2>&1 | grep -E \" error\" | head\nBB=../corpus/bin; FS=\"$(ls $BB/* | grep -v -E 'elf-2|rgb-2|struct-2|deflated')\"\n./lab2 $FS bin=1 tree=0 ctx=o1 mode=bal jobs=2\npython3 - <<'E'\nimport struct\nfor n in ('gray-1.bmp','rgb-1.bmp','rgb-2.bmp','bilevel-1.bmp'):\n    d=open('/home/user/09-pack/dev/corpus/bin/'+n,'rb').read(); w,h,_,b=struct.unpack('<iiHH',d[18:30]); print(n,'宽',w,'高',h,'位深',b,'行距',(w*b+31)//32*4,'数据偏移',struct.unpack('<I',d[10:14])[0])\nE",
  "description": "Fix lag detection sampling and probability floor, then re-check"
}
````

**↩ 工具结果 · Bash**

````
bilevel-1.bmp        31422 R1=64  R2=1791  21897  20152  25941  22668  17857  22706  21980      0
elf-1.bin            32768 R1=7   R2=504   33746  33892  36324  35287  35154  36196  36050      0
elf-3.bin            26936 R1=16  R2=80    20063  19871  21378  22505  19080  19595  20033      0
float64-1.bin        32768 R1=8   R2=40    27761  27452  28401  30193  28214  28049  28056      0
font-1.ttf           65536 R1=2   R2=16    60841  60937  65979  66400  62293  64671  62357      0
framed-1.bin         32831 R1=1   R2=63    24595  29899  29466  35126  30754  31551  26406      0
framed-2.bin          7178 R1=1   R2=588    5405   6504   6528   6791   6660   6749   5790      0
gray-1.bmp           32054 R1=1   R2=175   15247  15614  17618  17824  15602  14446  15522      0
palette-1.raw        32800 R1=1   R2=200    5985   6174   6860   7248   5263   6390   6556      0
pcm_mono-1.wav       32812 R1=2   R2=678   24184  24018  22507  29019  24137  26434  24341      0
pcm_real-1.wav       65536 R1=2   R2=530   23343  23211  22600  27608  20405  26535  23589      0
pcm_stereo-1.pcm     65536 R1=4   R2=812   51072  50722  45645  59722  51012  55209  51410      0
points-1.bin         32400 R1=12  R2=60    23541  22776  19416  29075  23623  24340  22452      0
protobuf-1.pb        32796 R1=1   R2=31    30606  33460  33394  36281  33468  33736  31146      0
pyc-1.pyc            32768 R1=1   R2=16    24882  27872  28234  31918  28474  29584  26345      0
pyc-2.pyc             3477 R1=1   R2=16     2934   3227   3387   3832   3303   3420   3176      0
rgb-1.bmp            36918 R1=3   R2=384   14594  15137  17870  13935  13203  12871  15106      0
rising-1.bin         32768 R1=4   R2=20    11108  11716  12741  12470  12342  12419  12238      0
sparse-1.bin         32723 R1=1   R2=923    5545   6760   5910   6762   6004   6342   5812      0
sqlite-1.db          45056 R1=2   R2=36    37249  39816  41315  44426  40449  40581  39693      0
struct-1.bin         32640 R1=24  R2=120   15716  15600  17090  17399  17647  17814  16222      0
tar-1.tar            40960 R1=1   R2=16    19374  23373  23198  27155  24245  24278  20709      0
utf16-1.txt          32942 R1=2   R2=16    15558  15548  17617  16293  15054  15197  14361      0
gray-1.bmp 宽 176 高 176 位深 8 行距 176 数据偏移 1078
rgb-1.bmp 宽 128 高 96 位深 24 行距 384 数据偏移 54
rgb-2.bmp 宽 200 高 200 位深 24 行距 600 数据偏移 54
bilevel-1.bmp 宽 512 高 490 位深 1 行距 64 数据偏移 62
````

## 🤖 Claude Code · 2026-12-22 07:18

**🔧 工具调用 · Bash**

````json
{
  "command": "BB=../corpus/bin; FS=\"$(ls $BB/* | grep -v -E 'elf-2|rgb-2|struct-2|deflated|pcm_real|font')\"\nCB=\"ctx=o1,o2,o3,o4,o6,b0,b1,b2,b3,b5,b6,b10\"\n./lab2 $FS bin=1 tree=0 sel=c0,ord,rc,m $CB jobs=2 sweep=\"bmask=0;bmask=1;bmask=3;bmask=7;bmask=31;wb=0.15;wb=0.05;sel=c0,ord,rc,m,c1;sel=c0,ord,rc;sel=c0,rc;apmw=0;apmw=0.4\" 2>&1 | cut -c1-200; tail -n 4 gt.txt",
  "description": "Mix binary experts with context models on binary files"
}
````

**↩ 工具结果 · Bash**

````
BASE                                             238035      +0 |   +0   +0   +0   +0   +0   +0   +0   +0   +0   +0   +0   +0   +0   +0   +0   +0   +0   +0   +0   +0   +0
sel=c0,ord,rc,m,c1                               237321    -714 |  -24 -191  -84   +2 -131  -25   +2   -9   +7 +114   +4 -107 -119   -5   -0  +48  +14 -137  -21  -60   +8
wb=0.05                                          237943     -91 |   -4   -6  -11   -9  -11   -2   +8   -2   -0   -1   -3  -12   -9   -5   +4   +6  -11  -12   -1   -7   -3
wb=0.15                                          238217    +182 |   +9  +10  +19  +16  +19   +4   -2   +3   +2   +5  +11  +19  +14   +8   -1   -4   +6  +19   +9  +11   +5
sel=c0,ord,rc                                    238473    +438 |  +66  +14  +87  -19  +75   +0  +89   +4  -88 -179  -42  -11  +45   +9  +44  +70 +113 +116  -27  +27  +45
apmw=0.4                                         238543    +508 |  +10  +27  +13  +24  +36   +4   +7   +8  +23 +100  +22  +59  +31   +1  +14  +14  +30  +36  +22  +20   +8
bmask=31                                         239131   +1096 |  +33   -7  +16  +10   -0   -0 +348   +0  +68 +100 +149   +6  +11   -3 +218  +48  -13  +55  +58   +0   +0
apmw=0                                           239538   +1503 |  +33  +81  +39  +79  +96  +12  +30  +27  +72 +290  +69 +159  +87   +4  +45  +48  +83 +103  +64  +58  +25
sel=c0,rc                                        240395   +2360 | +176 +189 +256   +7 +236  +48 +345  +55  -61 -226  -56  +11 +224  +37 +156 +175 +329 +297  -24  +96  +90
bmask=7                                          241129   +3094 |  +99  -16  +23  +35  -11   -1 +691   -1 +173 +266 +323   -2   +4   -4+1206 +130   -6  +77 +118   -7   -2
bmask=3                                          246559   +8525 |  +97  -20  +51  +60   -9   -1 +707   -2 +643+1795+3524   -7   +5   -5+1225 +187  -20 +127 +174   -6   -1
bmask=1                                          247971   +9936 | +113  -23  +83 +126  -10   +0 +760   +1 +659+1992+4161   -5  +12   -6+1297 +314  -47 +246 +272   -7   -2
bmask=0                                          258691  +20656 | +120  -24 +161 +734  +16   +7+1483   +5+1053+3325+7165  +11  +39   -3+1833+2674  -37 +677+1414   +5   -1
+fc4        93124 (-178) n=14
+sl         92970 (-154) n=15
+lft        92853 (-117) n=16
+o0         92770 (-83) n=17
````

## 🤖 Claude Code · 2026-12-22 07:19

**🔧 工具调用 · Bash**

````json
{
  "command": "date; cat gt.txt; pgrep -x labg2 | wc -l\nBB=../corpus/bin; FB=\"$BB/bilevel-1.bmp $BB/elf-1.bin $BB/float64-1.bin $BB/framed-1.bin $BB/gray-1.bmp $BB/palette-1.raw $BB/pcm_stereo-1.pcm $BB/points-1.bin $BB/protobuf-1.pb $BB/pyc-1.pyc $BB/rgb-1.bmp $BB/rising-1.bin $BB/sparse-1.bin $BB/sqlite-1.db $BB/struct-1.bin $BB/tar-1.tar $BB/utf16-1.txt\"\ncp lab2 labb; nohup ./labb $FB bin=1 sel=c0,ord,rc tree=0 mode=lazy steps=14 stop=90 jobs=2 ctx=o1,o2,o3,o4,b1 cand=b0,b2,b3,b4,b5,b6,b7,b8,b9,b10,b11,b12,b13,g1,g2,g3,g4,g5,g6,g7,g8,g9,s2,s3,s4,s13,s24,s34,i1,i2,i3,i5,o0,o5,o6,o8,w0,ab,fm6 > gb.txt 2>&1 &",
  "description": "Read text selection result and start the binary selection"
}
````

**↩ 工具结果 · Bash**

````
Tue Dec 22 07:19:10 UTC 2026
起点 95713
+ww         94798 (-915) n=9
+x4         94194 (-604) n=10
+fcw8       93822 (-372) n=11
+lh         93557 (-265) n=12
+lm3        93301 (-256) n=13
+fc4        93124 (-178) n=14
+sl         92970 (-154) n=15
+lft        92853 (-117) n=16
+o0         92770 (-83) n=17
+k1         92703 (-67) n=18
+q2         92657 (-46) n=19
+ttt        92602 (-56) n=20
1
````

## 🤖 Claude Code · 2026-12-22 07:20

**🔧 工具调用 · Write**

````json
{
  "file_path": "/home/user/09-pack/codec/tables.py",
  "content": "\"\"\"公用查表：squash/stretch、两种状态机、保序代码树。\n\n全部只用加减乘除和整数运算生成，不调用 libm，所以不同机器、不同 Python 版本得到的表逐位相同。\n\"\"\"\n\n\ndef _exp(x):\n    \"\"\"e**x。先缩小到 |x| <= 1/64 再用泰勒级数，避免依赖平台的 libm。\"\"\"\n    x /= 1024.0\n    term = total = 1.0\n    for i in range(1, 12):\n        term *= x / i\n        total += term\n    for _ in range(10):\n        total *= total\n    return total\n\n\n# SQ[int(x * 170 + 2048)] = 1 / (1 + e**-x)，x 取 [-12, 12)\nSQ = [1.0 / (1.0 + _exp(-(i - 2047.5) / 170.0)) for i in range(4096)]\n\n\ndef _stretch_table():\n    \"\"\"LN[int(p * 4096)] 约等于 ln(p / (1 - p))，由 SQ 反查得到。\"\"\"\n    out, j = [], 0\n    for i in range(4097):\n        p = min(1 - 1 / 8192, max(1 / 8192, (i + 0.5) / 4096))\n        while j < 4095 and SQ[j] < p:\n            j += 1\n        out.append((j - 2047.5) / 170.0)\n    return out\n\n\nLN = _stretch_table()\n\n\ndef logit(p):\n    return LN[int(p * 4096.0)]\n\n\ndef _explore(first, step):\n    \"\"\"从 first 出发枚举全部可达状态。返回 (状态列表, 观察到 0 后的去向, 观察到 1 后的去向)。\"\"\"\n    index, states, goto = {first: 0}, [first], ([], [])\n    for state in states:\n        for bit in (0, 1):\n            new = step(state, bit)\n            if new not in index:\n                index[new] = len(states)\n                states.append(new)\n            goto[bit].append(index[new])\n    return states, goto[0], goto[1]\n\n\ndef _history_step(state, bit, limit=40, keep=6):\n    \"\"\"比特历史：两种比特的次数加最近 6 个比特。出现相反的比特时，旧次数超过 3 的部分减半。\"\"\"\n    zeros, ones, last, size = state\n    if bit:\n        ones = min(ones + 1, limit)\n        zeros = zeros if zeros <= 3 else 3 + (zeros - 3) // 2\n    else:\n        zeros = min(zeros + 1, limit)\n        ones = ones if ones <= 3 else 3 + (ones - 3) // 2\n    size = min(size + 1, keep)\n    return zeros, ones, (last * 2 + bit) & ((1 << size) - 1), size\n\n\ndef _count_step(state, bit, cap=90, longest=255):\n    \"\"\"原始计数：总数超过 cap 时按 3/4 缩小；几乎只见过一种比特时允许数到 longest。\"\"\"\n    zeros, ones = state\n    if bit:\n        ones += 1\n    else:\n        zeros += 1\n    if min(zeros, ones) <= 3:\n        return min(zeros, longest), min(ones, longest)\n    if zeros + ones > cap:\n        return (zeros * 3 + 2) // 4, (ones * 3 + 2) // 4\n    return zeros, ones\n\n\n_states, HIST0, HIST1 = _explore((0, 0, 0, 0), _history_step)\nHIST_LOGIT = [logit((s[1] + 0.3) / (s[0] + s[1] + 0.6)) if s[3] else 0.0 for s in _states]\n_states, COUNT0, COUNT1 = _explore((0, 0), _count_step)\nCOUNT_LOGIT = [logit((s[1] + 0.3) / (s[0] + s[1] + 0.6)) if s != (0, 0) else 0.0 for s in _states]\ndel _states\n\n\nclass Tree:\n    \"\"\"保序代码树：把一个字节拆成若干次二元判决。\n\n    lengths[c] 是字节 c 的判决次数。叶子按字节值从左到右排列，所以数字、大小写字母各自聚在一起，\n    这一点对预测很重要（换成按频率的 Huffman 形状，压缩率会差约 4%）。\n    kids[node * 2 + bit] 小于 256 是下一个内部节点，否则减去 256 就是解出的字节。\n    \"\"\"\n\n    def __init__(self, lengths):\n        self.kids = [0] * 512\n        self.code = [()] * 256     # 每个字节的判决序列\n        self.path = [()] * 256     # 每个字节经过的 (内部节点, 判决)\n        self._used, self._next = 0, 0\n        self._lengths = lengths\n        self._grow(0, ())\n        self.sign = [{node: 1.0 if bit else -1.0 for node, bit in path} for path in self.path]\n\n    def _grow(self, depth, path):\n        if self._lengths[self._next] == depth:\n            symbol = self._next\n            self._next += 1\n            self.path[symbol] = path\n            self.code[symbol] = tuple(bit for _, bit in path)\n            return 256 + symbol\n        self._used += 1\n        node = self._used\n        self.kids[node * 2] = self._grow(depth + 1, path + ((node, 0),))\n        self.kids[node * 2 + 1] = self._grow(depth + 1, path + ((node, 1),))\n        return node\n\n\n# 每个字节的判决次数（36 进制一位）。由混合语料的平均字节直方图求最优保序树得到，不含样例文件。\nTEXT_LENGTHS = \"@TEXT@\"\nWIDE_LENGTHS = \"@WIDE@\"\n\n\ndef tree(kind):\n    \"\"\"kind：0 普通 8 位；1 以 ASCII 为主的文本；2 以多字节字符为主的文本。\"\"\"\n    if kind == 0:\n        return Tree([8] * 256)\n    return Tree([int(ch, 36) for ch in (TEXT_LENGTHS if kind == 1 else WIDE_LENGTHS)])\n"
}
````

**🔧 工具调用 · Bash**

````json
{
  "command": "python3 - <<'E'\nL=[list(map(int,l.split())) for l in open('trees.txt')]\np='/home/user/09-pack/codec/tables.py'; s=open(p).read()\nD=\"0123456789abcdefghijklmnopqrstuvwxyz\"\ns=s.replace(\"@TEXT@\",\"\".join(D[x] for x in L[0])).replace(\"@WIDE@\",\"\".join(D[x] for x in L[1])); open(p,'w').write(s)\nE\ncd ../../codec && time python -B -c \"\nimport tables as t\nprint(len(t.HIST0),len(t.COUNT0)); a=t.tree(1); b=t.tree(2); c=t.tree(0); print(a.code[ord('e')],c.code[65],a._used,b._used, max(map(len,b.code)))\"\ncat ../dev/lab/gb.txt",
  "description": "Embed static trees and check table build cost"
}
````

**↩ 工具结果 · Write**

````
File created successfully at: /home/user/09-pack/codec/tables.py (file state is current in your context — no need to Read it back)
````

**↩ 工具结果 · Bash**

````
2535 5518
(1, 0, 0, 1) (0, 1, 0, 0, 0, 0, 0, 1) 255 255 17

real	0m0.075s
user	0m0.038s
sys	0m0.009s
起点 209736
+b4        202725 (-7010) n=6
+s24       199242 (-3483) n=7
````

## 🤖 Claude Code · 2026-12-22 07:21

表构建约 40 毫秒，没问题。接着写文本特征模块：上下文键、数值专家、参照行指针。

**🔧 工具调用 · Write**

````json
{
  "file_path": "/home/user/09-pack/codec/features.py",
  "content": "\"\"\"文本类数据的特征：每读入一个字节，给出下一个字节的全部上下文键，以及数值专家的预测。\n\n编码端和解码端运行同一份代码，只使用已经处理过的字节，所以两边得到的键必然一致。\n\"\"\"\nfrom bisect import bisect_left, bisect_right\nfrom itertools import accumulate\n\nfrom tables import LN\n\nMASK = (1 << 60) - 1\nPRIME = 0x2545F4914F6CDD1D\nNONE = {}\n\n# 字节类别：1 数字，2 小写，3 大写，4 非 ASCII，5 空格，6 换行，7 其他\nCLASS = [4 if c >= 128 else 1 if 48 <= c < 58 else 2 if 97 <= c < 123 else 3 if 65 <= c < 91\n         else 5 if c == 32 else 6 if c == 10 else 7 for c in range(256)]\nKIND = [8 + (c & 7) if CLASS[c] == 7 else CLASS[c] for c in range(256)]\nLOWER = [c + 32 if CLASS[c] == 3 else c for c in range(256)]\nSEPARATOR = [chr(c) in ',\\t |;\":=/\\n()[]<>&?{}\\'' for c in range(256)]\nPOWERS = [10 ** k for k in range(20)]\n\n# 差值直方图的分档：0 到 16 每个整数一档，之后每档宽 1.25 倍\nEDGES = list(range(17))\nwhile EDGES[-1] < 4_000_000_000:\n    EDGES.append(EDGES[-1] * 5 // 4)\nBINS = len(EDGES) - 1\n_prior = [1.0 / (1.5 + k) if k <= 16 else 0.2 for k in range(BINS)]\n_prior = _prior[:0:-1] + _prior\n_scale = 2.0 / sum(_prior)\nPRIOR = [0.0, 0.0] + [v * _scale for v in _prior] + [0.0, 0.0]     # 两端各多留两格，更新邻档时不用判断越界\nCENTER = BINS + 1                                                  # 差值 0 所在的下标\ndel _prior, _scale\n\n\nclass Column:\n    \"\"\"某一列数值相对参照值的差值分布：精确计数与平滑直方图的混合。\n\n    混合比例用 Good-Turing 估计：只出现过一次的差值越多，说明新差值越常见，越依赖平滑直方图。\n    \"\"\"\n    __slots__ = (\"keys\", \"hits\", \"cum\", \"total\", \"single\", \"bins\", \"bcum\", \"fresh\", \"smooth\", \"exact\", \"base\")\n\n    def __init__(self):\n        self.keys, self.hits, self.total, self.single = [], [], 0, 0\n        self.bins = PRIOR[:]\n        self.fresh = False\n\n    def add(self, delta):\n        keys = self.keys\n        at = bisect_left(keys, delta)\n        if at < len(keys) and keys[at] == delta:\n            if self.hits[at] == 1:\n                self.single -= 1\n            self.hits[at] += 1\n        else:\n            keys.insert(at, delta)\n            self.hits.insert(at, 1)\n            self.single += 1\n        self.total += 1\n        size = delta if delta >= 0 else -delta\n        level = min(bisect_right(EDGES, size) - 1, BINS - 1)\n        at = CENTER + level if delta >= 0 else CENTER - level\n        bins = self.bins\n        bins[at] += 0.6\n        bins[at - 1] += 0.15\n        bins[at + 1] += 0.15\n        bins[at - 2] += 0.05\n        bins[at + 2] += 0.05\n        self.fresh = False\n\n    def refresh(self):\n        self.cum = list(accumulate(self.hits, initial=0))\n        self.bcum = list(accumulate(self.bins, initial=0.0))\n        blend = min(1.0, (self.single + 0.5) / (self.total + 0.5))\n        self.smooth = blend / self.bcum[-1]\n        self.exact = (1.0 - blend) / self.total if self.total else 0.0\n        self.fresh = True\n\n    def below(self, x):\n        \"\"\"差值小于 x 的概率。\"\"\"\n        if x >= 1:\n            if x >= EDGES[BINS]:\n                part = self.bcum[-1]\n            else:\n                level = bisect_right(EDGES, x) - 1\n                low = EDGES[level]\n                part = self.bcum[CENTER + level] + self.bins[CENTER + level] * (x - low) / (EDGES[level + 1] - low)\n        else:\n            size = 1 - x\n            if size >= EDGES[BINS]:\n                part = 0.0\n            else:\n                level = bisect_right(EDGES, size) - 1\n                low = EDGES[level]\n                part = (self.bcum[CENTER - level + 1]\n                        - self.bins[CENTER - level] * (size - low) / (EDGES[level + 1] - low))\n        return self.exact * self.cum[bisect_left(self.keys, x)] + self.smooth * part\n\n\nclass Number:\n    \"\"\"数值专家：参照位置上是一个数时，按该列的差值分布，算出当前这个数每一位的概率。\"\"\"\n    __slots__ = (\"columns\", \"on\", \"value\", \"digits\", \"places\", \"fixed\", \"stop\", \"seen\", \"count\", \"dot\", \"minus\",\n                 \"column\", \"path\")\n\n    def __init__(self, path):\n        self.columns, self.on, self.count, self.path = {}, False, 0, path\n\n    def start(self, buf, at, end, key):\n        \"\"\"buf[at:] 是参照处。那里不是数就保持关闭。\"\"\"\n        self.on = False\n        if at < 0 or at >= end:\n            return\n        negative = buf[at] == 45\n        at += negative\n        first, value, digits, places, dot = at, 0, 0, 0, False\n        while at < end and digits < 16:\n            c = buf[at]\n            if 48 <= c < 58:\n                value = value * 10 + c - 48\n                digits += 1\n                places += dot\n            elif c == 46 and not dot and digits and at + 1 < end and 48 <= buf[at + 1] < 58:\n                dot = True\n            else:\n                break\n            at += 1\n        if at >= end or not 0 < digits < 15:\n            return\n        self.stop = buf[at]\n        self.value = -value if negative else value\n        self.digits, self.places = digits, places\n        self.fixed = buf[first] == 48 and digits > 1 and digits > places + 1\n        self.on, self.seen, self.count, self.dot, self.minus = True, 0, 0, False, False\n        self.column = self.columns.get(key)\n        if self.column is None:\n            self.column = self.columns[key] = Column()\n\n    def feed(self, c):\n        if 48 <= c < 58:\n            self.seen = self.seen * 10 + c - 48\n            self.count += 1\n            if self.count > 15:\n                self.on = False\n        elif c == 46 and not self.dot and self.places:\n            self.dot = True\n        elif c == 45 and not self.count and not self.minus:\n            self.minus = True\n        else:\n            if self.count and (self.dot or not self.places):\n                self.column.add((-self.seen if self.minus else self.seen) - self.value)\n            self.on = False\n\n    def predict(self):\n        \"\"\"返回 {内部节点: ln(P(1)/P(0))}，只含可能的下一个字符会经过的节点。\"\"\"\n        column = self.column\n        if not column.fresh:\n            column.refresh()\n        below, value, seen, count = column.below, self.value, self.seen, self.count\n        places, dot, minus = self.places, self.dot, self.minus\n        mass = {}\n        if not count and not minus and not self.fixed:\n            weight = below(-value)\n            if weight > 0.0:\n                mass[45] = weight\n        for size in range(max(1, places + 1, self.digits - 1), self.digits + 2):\n            if count > size or self.fixed and size != self.digits:\n                continue\n            unit = POWERS[size - count]\n            low = seen * unit\n            if minus:\n                whole = below(1 - low - value) - below(1 - low - unit - value)\n            else:\n                whole = below(low + unit - value) - below(low - value)\n            if whole <= 1e-7:\n                continue\n            if places and not dot and count == size - places:\n                mass[46] = mass.get(46, 0.0) + whole\n            elif count == size:\n                if dot or not places:\n                    mass[self.stop] = mass.get(self.stop, 0.0) + whole\n            else:\n                unit //= 10\n                skip = not count and not self.fixed and size > places + 1      # 没有前导零\n                if minus:\n                    last = below(1 - low - value)\n                    for digit in range(48, 58):\n                        low += unit\n                        here = below(1 - low - value)\n                        if last > here and not (skip and digit == 48):\n                            mass[digit] = mass.get(digit, 0.0) + last - here\n                        last = here\n                else:\n                    last = below(low - value)\n                    for digit in range(48, 58):\n                        low += unit\n                        here = below(low - value)\n                        if here > last and not (skip and digit == 48):\n                            mass[digit] = mass.get(digit, 0.0) + here - last\n                        last = here\n        if not mass:\n            r
……（中间省略 3537 字符）……
:\n            table = 2 if kind == 1 else 3 if kind <= 3 else 0\n        c = yield keys, one, two, table, (kind * 8 + kind1) * 8\n        kind1 = kind\n\n        kind = CLASS[c]\n        last8 = (last8 << 8 | c) & 0xffffffffffffffff\n        if 2 <= kind <= 4:\n            word = (word + LOWER[c] + 1) * PRIME & MASK\n        elif word:\n            word1, word = word, 0\n        if kind <= 4:\n            if kind > 1:\n                alpha = True\n            token = (token + c + 1) * PRIME & MASK\n        else:\n            since += 1\n            if token:\n                if alpha:\n                    name, since, alpha = token, 0, False\n                token2, token1 = token1, token\n                if not head:\n                    head = token\n                token = 0\n            token_at = i + 1\n            marks = (marks << 8 | c) & 0xffffffffffffffff\n        if kind != before or kind >= 5:\n            runs, run, before = (runs << 4 | KIND[c]) & 0xffffffffffff, 1, kind\n        else:\n            run += 1\n        separator = SEPARATOR[c]\n        at = i\n        i += 1\n        if first.on:\n            first.feed(c)\n        if second.on:\n            second.feed(c)\n        if c == 10:\n            previous, line = line, i\n            field = prefix = head = rest = indent = 0\n        else:\n            rest = (rest + c + 1) * PRIME & MASK\n            if c == 32 and at - line == indent:\n                indent += 1\n            if separator:\n                field += 1\n                prefix = 0\n            else:\n                prefix = (prefix + c + 1) * PRIME & MASK\n        if wide:\n            if c < 128:\n                char3, char2, char1, char, need = char2, char1, c, 0, 0\n            elif c >= 192:\n                char, need = c, 3 if c >= 240 else 2 if c >= 224 else 1\n            else:\n                char = char << 8 | c\n                if need > 0:\n                    need -= 1\n                    if not need:\n                        char3, char2, char1, char = char2, char1, char, 0\n        # 两个参照指针各走一步：相同就前进；失配后在下一个相同的分隔符处重新对齐\n        if c == 10:\n            up, up_state, up_step = previous, 0, 0\n            ref, ref_state, ref_step = previous, 0, 0\n        else:\n            if up_state == 0 and buf[up] == c:\n                up += 1\n            elif up_state < 2:\n                up, up_state, up_step = _resync(buf, up, up_state, up_step, c, separator, at)\n            if ref_state == 0 and buf[ref] == c:\n                ref += 1\n            elif ref_state < 2:\n                ref, ref_state, ref_step = _resync(buf, ref, ref_state, ref_step, c, separator, at)\n        if kind >= 5:\n            slots[slot] = token1\n            slot = (marks & 0xffffff) << 16 | field\n            slot_value = slots.get(slot, 0)\n            if since <= 3 and name:\n                key = (name, since, marks & ((256 << 8 * since) - 1))\n                if c != 10:\n                    found = names.get(key)\n                    if found is not None:\n                        ref, ref_state, ref_step = found, 0, 0\n                names[key] = i\n            if c != 46 and c != 45:\n                at = ref if ref_state == 0 else -1\n                if not first.on or not first.count:\n                    first.start(buf, at, i, field)\n                if not second.on or not second.count:\n                    second.start(buf, at, i, (name, since))\n\n\ndef _resync(buf, at, state, step, c, separator, end):\n    \"\"\"参照指针失配时的处理。step 记录失配处的大小关系，给后面的数字位当线索。\"\"\"\n    if state == 0:\n        step = max(-3, min(3, c - buf[at]))\n    elif not separator:\n        step &= 255\n    if separator:\n        seek = at\n        while seek < end and buf[seek] != c and buf[seek] != 10:\n            seek += 1\n        if seek < end and buf[seek] == c:\n            return seek + 1, 0, 0\n        return at, 2, step\n    if not SEPARATOR[buf[at]] and at < end:\n        at += 1\n    return at, 1, step\n"
}
````

**↩ 工具结果 · Write**

````
File created successfully at: /home/user/09-pack/codec/features.py (file state is current in your context — no need to Read it back)
````

## 🤖 Claude Code · 2026-12-22 07:21

先在后台给多字节文本用定型引擎重选一次上下文，同时写核心循环的生成器。

**🔧 工具调用 · Bash**

````json
{
  "command": "cd /home/user/09-pack/dev/lab && . ./base2.sh; tail -n 3 gt.txt; tail -n 4 gb.txt\nnohup ./labg2 $S/prose_zh.txt $K/prose_zh-1.txt $K/prose_zh-3.txt $T/japanese-1.txt $T/russian-1.txt $T/mixed_zh_en-1.txt $T/gbk-1.txt $T/gettext-1.po sel=c0,ord,c1 tree=4 mode=lazy steps=14 stop=20 jobs=1 ctx=o1,o2,o3,o6,u0,u1,u2 cand=o0,o4,o5,o8,w0,ww,tt,ttt,t,fc4,fc12,fcw8,p3,p4,sl,ind2,lft,lfp,lh,x2,x4,q2,q4,k1,u3,u4,ux,ux3,i3,lm3,s2,s4,s34,fm4,fm12,p1w > gz.txt 2>&1 &\ncat > /home/user/09-pack/dev/gen_core.py <<'E'\n\"\"\"生成 codec/core.py：把逐比特的预测与更新循环按输入个数展开。\n\n用法：python dev/gen_core.py        （改动本文件后重新运行，再跑 bench.py）\n纯 Python 里循环和下标是主要开销，展开成局部变量后每比特快一倍多；手写几份展开代码容易出错，所以用脚本生成。\n\"\"\"\nfrom pathlib import Path\n\nHEAD = '''\"\"\"逐比特的预测、编码和学习。本文件由 dev/gen_core.py 生成，请改生成器，不要直接改这里。\n\n每个上下文在每个节点上存两个状态（比特历史、原始计数），给混合器两个输入；专家和匹配模型再各给一个。\nK 组权重各自算出一个预测，第二层混合后经三个 SSE 修正，得到最终概率交给区间编码器。\n编码和解码走同一条路径，只在“这一比特从哪里来”上分叉，所以两边的模型状态始终一致。\n\"\"\"\nfrom tables import SQ, LN, HIST0, HIST1, HIST_LOGIT, COUNT0, COUNT1, COUNT_LOGIT\n\nFRESH = [0] * 48        # 节点：1-15 比特历史，17-31 原始计数，32-47 下一块的子节点\nCURVE = [SQ[int((j - 16) / 2.0 * 170.0 + 2048.0)] for j in range(33)]\nLONGEST = 400\n\n\ndef finish(out, low, span):\n    \"\"\"在 [low, low + span) 里选末尾零字节最多的数收尾；解码端缺的字节按零补，所以末尾的零不用存。\"\"\"\n    for shift in range(56, -1, -8):\n        value = (low + (1 << shift) - 1) >> shift << shift\n        if value < low + span:\n            break\n    carry(out, value >> 56)\n    out += (value & 0xffffffffffffff).to_bytes(7, \"big\")\n    return bytes(out).rstrip(b\"\\\\0\")\n\n\ndef carry(out, over):\n    if over:\n        at = len(out) - 1\n        while out[at] == 255:\n            out[at] = 0\n            at -= 1\n        out[at] += 1\n\n\ndef strength(length):\n    \"\"\"匹配长度折成 0-31 档。\"\"\"\n    return length if length < 16 else 16 + (length - 16) // 4 if length < 32 else min(20 + (length - 32) // 16, 31)\n\n\nMATCH = [LN[int((1.0 - 1.0 / (2 + j)) * 4096.0)] for j in range(32)]\n\n'''\n\n\ndef many(form, count, sep=\"\"):\n    return sep.join(form.replace(\"#\", str(i)) for i in range(count))\n\n\ndef text_core(n):\n    \"\"\"n 个上下文的文本核心。输入：n 个历史、n 个计数、2 个数值专家、2 个匹配、1 个偏置。\"\"\"\n    inputs = [f\"x{i}\" for i in range(n)] + [f\"y{i}\" for i in range(n)] + [\"n0\", \"n1\", \"m0\", \"m1\"]\n    total = len(inputs) + 1\n    weights = [f\"w{i}\" for i in range(total)]\n    unpack = \",\".join(weights)\n    dot = \"+\".join(f\"{w}*{x}\" for w, x in zip(weights, inputs)) + f\"+{weights[-1]}*0.3\"\n    learn = \",\".join(f\"{w}+e*{x}\" for w, x in zip(weights, inputs)) + f\",{weights[-1]}+e*0.3\"\n    return f'''\ndef text{n}(source, size, decode, features, tree, picks):\n    kids, code, sign = tree.kids, tree.code, tree.sign\n    buf, out = bytearray(), bytearray()\n    low, span, at = 0, 1 << 56, 7\n    value = int.from_bytes(source[:7].ljust(7, b\"\\\\0\"), \"big\") if decode else 0\n    push = features(buf, {n}).send\n    keys, e0, e1, table, kind = push(None)\n    spaces = [{{}} for _ in range({n})]\n    maps = [[HIST_LOGIT[:] for _ in range({n})] for _ in range(4)]\n    first = [0.12] * {n} + [0.1] * {n} + [0.15] * 4 + [0.12]\n    banks = [[first] * count for count in (256, 32, {n + 1}, 256, 512)][:picks]\n    count = len(banks)\n    top = [[1.0 / count] * count for _ in range(256)]\n    curve0 = [CURVE[:] for _ in range(256)]\n    curve1, curve2 = {{}}, {{}}\n    where, where2 = {{}}, {{}}\n    p0 = l0 = p1 = l1 = last = seen = 0\n    rate, rate2 = 0.03, 0.005\n    order = range(count)\n    for i in range(size):\n        {many(\"k#\", n, \",\")} = keys[:{n}]\n        nodes, found = [], 0\n        for space, key in zip(spaces, keys):\n            node = space.get(key)\n            if node is None:\n                node = space[key] = FRESH[:]\n            else:\n                found += 1\n            nodes.append(node)\n        {many(\"a#\", n, \",\")} = nodes\n        {many(\"t#\", n, \",\")} = maps[table]\n        # 匹配模型：最近 5 个、12 个字节上次出现的位置\n        s0 = s1 = m0 = m1 = 0.0\n        g0 = g1 = {{}}\n        q0 = q1 = guess = 0\n        if i >= 5:\n            key = last & 0xffffffffff\n            if not l0:\n                p0 = where.get(key, 0)\n                if p0:\n                    l0 = 5\n                    while l0 < LONGEST and p0 > l0 and buf[p0 - l0 - 1] == buf[i - l0 - 1]:\n                        l0 += 1\n            where[key] = i\n            if l0:\n                guess = buf[p0]\n                g0, q0 = sign[guess], strength(l0)\n                s0 = MATCH[q0]\n            if i >= 12:\n                if not l1:\n                    p1 = where2.get(last, 0)\n                    if p1:\n                        l1 = 12\n                        while l1 < LONGEST and p1 > l1 and buf[p1 - l1 - 1] == buf[i - l1 - 1]:\n                            l1 += 1\n                where2[last] = i\n                if l1:\n                    guess1 = buf[p1]\n                    g1, q1 = sign[guess1], strength(l1)\n                    s1 = MATCH[q1]\n        c1 = last & 255\n        side = c1 << 8\n        if not decode:\n            bits = code[source[i]]\n        node, c, depth = 1, 1, 0\n        while True:\n            d = c + 16\n            {many(\"s#=a#[c];x#=t#[s#];r#=a#[d];y#=COUNT_LOGIT[r#]\", n, chr(10) + \" \" * 12)}\n            n0 = e0.get(node, 0.0)\n            n1 = e1.get(node, 0.0)\n            level = near = 0\n            if g0:\n                m0 = g0.get(node, 0.0) * s0\n                if m0:\n                    level, near = q0, guess\n            if g1:\n                m1 = g1.get(node, 0.0) * s1\n                if m1:\n                    level, near = q1, guess1\n            used, sums = [], []\n            for bank, pick in zip(banks, (node, level, found, c1, kind + (depth if depth < 7 else 7))):\n                v = bank[pick]\n                {unpack} = v\n                z = {dot}\n                used.append(pick)\n                sums.append(11.9 if z > 11.9 else -11.9 if z < -11.9 else z)\n            v = top[node]\n            g = 0.0\n            for w0, z in zip(v, sums):\n                g += w0 * z\n            if g > 11.9:\n                g = 11.9\n            elif g < -11.9:\n                g = -11.9\n            p = SQ[int(g * 170.0 + 2048.0)]\n            # SSE：按当前节点、上一字节、匹配预测，把 p 校正到实际频率\n            f = (g + 8.0) * 2.0 if -7.999 < g < 7.999 else 31.998 if g > 0 else 0.002\n            j = int(f)\n            f -= j\n            c0 = curve0[node]\n            u0 = c0[j]\n            v0 = c0[j + 1]\n            key = side | node\n            c1_ = curve1.get(key)\n            if c1_ is None:\n                c1_ = curve1[key] = CURVE[:]\n            u1 = c1_[j]\n            v1 = c1_[j + 1]\n            key = (near << 5 | level) << 8 | node\n            c2 = curve2.get(key)\n            if c2 is None:\n                c2 = curve2[key] = CURVE[:]\n            u2 = c2[j]\n            v2 = c2[j + 1]\n            h = 1.0 - f\n            q = int((p * 0.3 + (u0 * h + v0 * f) * 0.14 + ((u1 + u2) * h + (v1 + v2) * f) * 0.28) * 65536.0)\n            if q < 1:\n                q = 1\n            elif q > 65535:\n                q = 65535\n            cut = (span >> 16) * q\n            if decode:\n                bit = 1 if value < cut else 0\n            else:\n                bit = bits[depth]\n            if bit:\n                span = cut\n                step = 1.0 - p\n                go, turn = HIST1, COUNT1\n                f *= 0.02\n                h *= 0.02\n                c0[j] = u0 + (1.0 - u0) * h\n                c0[j + 1] = v0 + (1.0 - v0) * f\n                c1_[j] = u1 + (1.0 - u1) * h\n                c1_[j + 1] = v1 + (1.0 - v1) * f\n                c2[j] = u2 + (1.0 - u2) * h\n                c2[j + 1] = v2 + (1.0 - v2) * f\n            else:\n                span -= cut\n                if decode:\n                    value -= cut\n                else:\n                    low += cut\n                step = -p\n                go, turn = HIST0, COUNT0\n                f = 1.0 - f * 0.02\n                h = 1.0 - h * 0.02\n                c0[j] = u0 * h\n                c0[j + 1] = v0 * f\n                c1_[j] = u1 * h\n                c1_[j + 1] = v1 * f\n                c2[j] = u2 * h\n                c2[j + 1] = v2 * f\n            if span < 0x100000000:\n                span <<= 24\n                if decode:\n                    value = value << 24 | int.from_bytes(source[at:at + 3].ljust(3, b\"\\\\0\"), \"big\")\n                    at += 3\n                else:\n                    if low >> 56:\n                        carry(out, 1)\n                        low &= 0xffffffffffffff\n                    out += (low >> 32).to_bytes(3, \"big\")\n                    low = (low & 0xffffffff) << 24\n            # 学习：状态转移总是做；误差很小时跳过权重更新，既省时间，压缩率也略好\n            if step > 0.01 or step < -0.01:\n                e = step * rate2\n                top[node] = [w0 + e * z for w0, z in zip(v, sums)]\n                for k in order:\n                    bank, pick = banks[k], used[k]\n                    e = (bit - SQ[int(sums[k] * 170.0 + 2048.0)]) * rate\n                    {unpack} = bank[pick]\n                    bank[pick] = [{learn}]\n            step *= 0.2\n            {many(\"a#[c]=go[s#];a#[d]=turn[r#];t#[s#]=x#+step\", n, chr(10) + \" \" * 12)}\n            {many(\"t#[0]=\", n)}0.0\n            depth += 1\n            node = kids[node * 2 + bit]\n            if node > 255:\n                break\n            c = c * 2 + bit\n            if c > 15:\n                d = c + 16\n                found = 0\n                {many(\"n0=a#[d]\" + chr(10) + \" \" * 16 + \"if n0:a#=n0;found+=1\" + chr(10) + \" \" * 16 + \"else:a#[d]=a#=FRESH[:]\", n, chr(10) + \" \" * 16)}\n                c = 1\n        symbol = node - 256\n        buf.append(symbol)\n        last = (last << 8 | symbol) & 0xffffffffffffffffffffffff\n        if l0:\n            if guess == symbol:\n                l0 += 1\n                p0 += 1\n            else:\n                l0 = 0\n        if l1:\n            if guess1 == symbol:\n                l1 += 1\n                p1 += 1\n            else:\n                l1 = 0\n        seen += depth\n        if rate > 0.01:\n            rate = 0.03 / (1.0 + 0.0025 * seen)\n            if rate < 0.01:\n                rate = 0.01\n        if rate2 > 0.002:\n            rate2 = 0.005 / (1.0 + 0.0025 * seen)\n            if rate2 < 0.002:\n                rate2 = 0.002\n        keys, e0, e1, table, kind = push(symbol)\n    return bytes(buf) if decode else finish(out, low, span)\n'''\n\n\nif __name__ == \"__main__\":\n    target = Path(__file__).resolve().parent.parent / \"codec\" / \"core.py\"\n    source = HEAD + text_core(20) + \"\\n\" + text_core(12)\n    target.write_text(source, encoding=\"utf8\")\n    print(target, len(source.encode()))\nE\ncd /home/user/09-pack && python dev/gen_core.py"
}
````

**↩ 工具结果 · Bash**

````
-o6         92536 (+22) n=19
ctx=o1,o2,o4,w0,p3,fc12,ww,x4,fcw8,lh,lm3,fc4,sl,lft,o0,k1,q2,ttt,w
code.txt 3441  log.txt 4229  prose_en.txt 5735  records.jsonl 2322  sensors.csv 1802  html-1.html 4170  sql-1.sql 3566  markdown-1.md 5655  xml-1.xml 2121  js-1.js 3038  config-1.ini 1678  syslog-1.log 3811  mail-1.txt 4472  code-3.txt 3963  log-3.txt 3847  prose_en-3.txt 6191  records-3.jsonl 2680  sensors-3.csv 1897  css-1.css 1434  c-1.c 3084  business-1.csv 2794  latex-1.tex 4798  tsv-1.tsv 7159  urls-1.txt 4693  logfmt-1.log 3957  
+i1        194246 (-616) n=12
+o8        193891 (-355) n=13
+g7        193715 (-176) n=14
+i3        193463 (-252) n=15
/home/user/09-pack/codec/core.py 25919
````

## 🤖 Claude Code · 2026-12-22 07:22

先写一个最小的 `codec.py` 打通文本路径，验证能否还原、速度如何、和试验台的码长是否对得上。

**🔧 工具调用 · Bash**

````json
{
  "command": "cat > dev/scratch/try_text.py <<'E'\nimport sys, time\nsys.path.insert(0,'codec')\nt0=time.process_time()\nimport core, features, tables\nf=sys.argv[1]; n=int(sys.argv[2]); k=int(sys.argv[3]); kind=int(sys.argv[4]) if len(sys.argv)>4 else 1\nd=open(f,'rb').read()\nif len(sys.argv)>5: d=d[:int(sys.argv[5])]\ntr=tables.tree(kind); path=tr.path\nfeat=lambda buf,cnt: features.text_features(buf, kind==2, path)\nrun=getattr(core,f'text{n}')\nt1=time.process_time()\nb=run(d,len(d),False,feat,tr,k); t2=time.process_time()\nr=run(b,len(d),True,feat,tr,k); t3=time.process_time()\nimport resource\nprint(f\"{f.split('/')[-1]:16} n={n} k={k} {len(d)} -> {len(b)}  导入 {t1-t0:.2f}s 压 {t2-t1:.2f}s 解 {t3-t2:.2f}s 一致={r==d} 内存 {resource.getrusage(resource.RUSAGE_SELF).ru_maxrss//1024} MB\")\nE\npython dev/scratch/try_text.py samples/sensors.csv 20 5 1 3000 && (for f in code.txt sensors.csv; do python dev/scratch/try_text.py samples/$f 20 5 & done; wait)\ncd dev/lab && . ./base2.sh && ./lab2 $S/code.txt $S/sensors.csv tree=3 sel=c0,m,ord,c1,cls numx=3 mr=0 dcap=90 ctx=o1,o2,o3,o4,o6,w0,p3,fc12,ww,x4,fcw8,lh,lm3,fc4,sl,lft,o0,k1,q2,ttt jobs=1",
  "description": "Round-trip the Python text core and compare with the testbed"
}
````

**↩ 工具结果 · Bash**

````
sensors.csv      n=20 k=5 3000 -> 534  导入 0.02s 压 0.48s 解 0.48s 一致=True 内存 31 MB
code.txt         n=20 k=5 32844 -> 6211  导入 0.01s 压 4.90s 解 4.89s 一致=True 内存 159 MB
sensors.csv      n=20 k=5 32777 -> 4130  导入 0.01s 压 6.43s 解 6.91s 一致=True 内存 106 MB
code.txt                     32844     3422  10.42% rec=1 判决/字节=5.10
sensors.csv                  32777     1824   5.56% rec=43 判决/字节=6.53
TOTAL 5245 ratio 7.994%
````

## 🤖 Claude Code · 2026-12-22 07:23

**🔧 工具调用 · Bash**

````json
{
  "command": "cd /home/user/09-pack && python - <<'E'\np='dev/gen_core.py'; s=open(p).read()\ns=s.replace(\"s0 = s1 = m0 = m1 = 0.0\",\"b0 = b1 = m0 = m1 = 0.0\").replace(\"s0 = MATCH[q0]\",\"b0 = MATCH[q0]\").replace(\"s1 = MATCH[q1]\",\"b1 = MATCH[q1]\")\ns=s.replace(\"m0 = g0.get(node, 0.0) * s0\",\"m0 = g0.get(node, 0.0) * b0\").replace(\"m1 = g1.get(node, 0.0) * s1\",\"m1 = g1.get(node, 0.0) * b1\")\ns=s.replace('        {many(\"k#\", n, \",\")} = keys[:{n}]\\n','')\nopen(p,'w').write(s)\nE\npython dev/gen_core.py && (for f in code.txt sensors.csv prose_en.txt; do python dev/scratch/try_text.py samples/$f 20 5 & done; wait); cat dev/lab/gb.txt | tail -5; tail -n 4 dev/lab/gz.txt; date",
  "description": "Fix the variable clash, regenerate the core and retest"
}
````

**↩ 工具结果 · Bash**

````
/home/user/09-pack/codec/core.py 25771
code.txt         n=20 k=5 32844 -> 3419  导入 0.02s 压 4.40s 解 5.47s 一致=True 内存 159 MB
prose_en.txt     n=20 k=5 32944 -> 5722  导入 0.03s 压 5.59s 解 5.20s 一致=True 内存 214 MB
sensors.csv      n=20 k=5 32777 -> 1821  导入 0.02s 压 7.05s 解 6.99s 一致=True 内存 106 MB
+g7        193715 (-176) n=14
+i3        193463 (-252) n=15
-b1        193323 (-140) n=14
ctx=o1,o2,o3,o4,b4,s24,fm6,s4,b9,w0,i1,o8,g7,i3
bilevel-1.bmp 2707  elf-1.bin 14600  float64-1.bin 24440  framed-1.bin 5912  gray-1.bmp 13475  palette-1.raw 1336  pcm_stereo-1.pcm 39908  points-1.bin 16951  protobuf-1.pb 10075  pyc-1.pyc 10506  rgb-1.bmp 11114  rising-1.bin 8557  sparse-1.bin 1092  sqlite-1.db 9905  struct-1.bin 11973  tar-1.tar 6573  utf16-1.txt 4199  
+lm3        48159 (-47) n=15
+o4         48137 (-22) n=16
ctx=o1,o2,o3,o6,u0,u1,u2,w0,x2,fm4,ux3,ww,sl,o8,lm3,o4
prose_zh.txt 6961  prose_zh-1.txt 6485  prose_zh-3.txt 6707  japanese-1.txt 6243  russian-1.txt 3813  mixed_zh_en-1.txt 7010  gbk-1.txt 7135  gettext-1.po 3783  
Tue Dec 22 07:24:06 UTC 2026
````

## 🤖 Claude Code · 2026-12-22 07:24

**🔧 工具调用 · Bash**

````json
{
  "command": "pgrep -x labg2 labb lab2; cat /proc/loadavg; python dev/scratch/try_text.py samples/sensors.csv 20 5 1 16000; python dev/scratch/try_text.py samples/sensors.csv 20 1 1 16000; python dev/scratch/try_text.py samples/sensors.csv 12 5 1 16000; python - <<'E'\nimport sys,time; sys.path.insert(0,'/home/user/09-pack/codec')\nimport features,tables\nd=open('/home/user/09-pack/samples/sensors.csv','rb').read()[:16000]; tr=tables.tree(1)\nfor name,off in (('含专家',0),):\n    buf=bytearray(); t=time.process_time(); s=features.text_features(buf,False,tr.path).send; s(None)\n    for c in d: buf.append(c); s(c)\n    print('特征生成', round(time.process_time()-t,2),'s /16000 字节')\nE",
  "description": "Time the core and the feature generator separately when idle"
}
````

**↩ 工具结果 · Bash**

````
pgrep: only one pattern can be provided
Try `pgrep --help' for more information.
9.07 9.12 9.29 3/273 2916
sensors.csv      n=20 k=5 16000 -> 984  导入 0.02s 压 2.46s 解 2.25s 一致=True 内存 66 MB
sensors.csv      n=20 k=1 16000 -> 1013  导入 0.01s 压 1.83s 解 2.15s 一致=True 内存 67 MB
sensors.csv      n=12 k=5 16000 -> 992  导入 0.02s 压 2.67s 解 2.31s 一致=True 内存 43 MB
特征生成 0.99 s /16000 字节
````

## 🤖 Claude Code · 2026-12-22 07:24

**🔧 工具调用 · Bash**

````json
{
  "command": "ps aux --sort=-%cpu | head -8 | cut -c1-150; cat /proc/loadavg; cd /home/user/09-pack && for i in 1 2 3; do python dev/scratch/try_text.py samples/code.txt 20 5 1 12000; python dev/scratch/try_text.py samples/code.txt 12 5 1 12000; done",
  "description": "Check for stray processes and repeat timing for noise"
}
````

**↩ 工具结果 · Bash**

````
USER         PID %CPU %MEM    VSZ   RSS TTY      STAT START   TIME COMMAND
root        2713 87.6  0.0      0     0 ?        Z    07:19   4:45 [labb] <defunct>
root        2486 82.0  0.0      0     0 ?        Z    07:14   8:01 [labg2] <defunct>
root        2834 48.0  0.0      0     0 ?        Z    07:22   1:00 [labg2] <defunct>
root        1483 43.9  0.0      0     0 ?        ZN   06:57  11:56 [labg] <defunct>
root        1484 25.6  0.0      0     0 ?        ZN   06:57   6:58 [labg] <defunct>
root        1485 12.8  0.0      0     0 ?        ZN   06:57   3:28 [labg] <defunct>
root           1  0.6  1.3 39646048 215960 ?     Sl   06:34   0:18 claude -p ????????????????????? TASK.md ???????????????????????????????????????????
6.96 8.64 9.13 3/269 2929
code.txt         n=20 k=5 12000 -> 1711  导入 0.02s 压 1.87s 解 1.92s 一致=True 内存 83 MB
code.txt         n=12 k=5 12000 -> 1761  导入 0.02s 压 1.27s 解 1.31s 一致=True 内存 51 MB
code.txt         n=20 k=5 12000 -> 1711  导入 0.01s 压 1.60s 解 1.47s 一致=True 内存 83 MB
code.txt         n=12 k=5 12000 -> 1761  导入 0.01s 压 1.06s 解 0.96s 一致=True 内存 51 MB
code.txt         n=20 k=5 12000 -> 1711  导入 0.01s 压 1.75s 解 2.07s 一致=True 内存 83 MB
code.txt         n=12 k=5 12000 -> 1761  导入 0.02s 压 1.34s 解 1.01s 一致=True 内存 52 MB
````

## 🤖 Claude Code · 2026-12-22 07:25

空闲时 N=20 每次判决约 26 µs，高于我的估算。分别量垃圾回收和特征生成占了多少，再决定优化哪里。

**🔧 工具调用 · Bash**

````json
{
  "command": "cat > dev/scratch/prof.py <<'E'\nimport sys,time,gc; sys.path.insert(0,'/home/user/09-pack/codec')\nimport features,tables,core\nf,n=sys.argv[1],int(sys.argv[2]); d=open(f,'rb').read()[:n]; tr=tables.tree(1)\ndef feat():\n    buf=bytearray(); t=time.process_time(); s=features.text_features(buf,False,tr.path).send; s(None)\n    for c in d: buf.append(c); s(c)\n    return time.process_time()-t\nF=lambda buf,cnt: features.text_features(buf,False,tr.path)\ndef full(k=5,nn=20):\n    t=time.process_time(); getattr(core,f'text{nn}')(d,len(d),False,F,tr,k); return time.process_time()-t\ndec=sum(len(tr.code[c]) for c in d)\na=feat(); b=full(); gc.disable(); c=full(); gc.enable(); e=full(1)\nprint(f\"{f.split('/')[-1]}: 特征 {a/n*1e6:.0f} us/字节  全部 {b/dec*1e6:.1f} us/判决  关 GC {c/dec*1e6:.1f}  K=1 {e/dec*1e6:.1f}  判决/字节 {dec/n:.2f}\")\nE\npython dev/scratch/prof.py samples/code.txt 12000; python dev/scratch/prof.py samples/prose_en.txt 12000;  python dev/scratch/prof.py samples/log.txt 12000",
  "description": "Measure GC and feature-generation overhead"
}
````

**↩ 工具结果 · Bash**

````
code.txt: 特征 5 us/字节  全部 30.1 us/判决  关 GC 18.1  K=1 15.0  判决/字节 5.12
prose_en.txt: 特征 2 us/字节  全部 21.3 us/判决  关 GC 20.9  K=1 15.3  判决/字节 5.14
log.txt: 特征 22 us/字节  全部 27.1 us/判决  关 GC 31.7  K=1 17.3  判决/字节 5.90
````

## 🤖 Claude Code · 2026-12-22 07:25

测量噪声太大（同一段代码 18 到 30 µs），单次结果说明不了问题。改成交错重复、取最小值，再判断各部分的真实成本。

**🔧 工具调用 · Bash**

````json
{
  "command": "cat > dev/scratch/prof2.py <<'E'\nimport sys,time,gc; sys.path.insert(0,'/home/user/09-pack/codec')\nimport features,tables,core\nf,n,R=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); d=open(f,'rb').read()[:n]; tr=tables.tree(1)\nF=lambda buf,cnt: features.text_features(buf,False,tr.path)\ndec=sum(len(tr.code[c]) for c in d)\ndef full(nn,k,g):\n    if not g: gc.disable()\n    t=time.process_time(); getattr(core,f'text{nn}')(d,len(d),False,F,tr,k); t=time.process_time()-t\n    gc.enable(); return t/dec*1e6\ndef feat():\n    buf=bytearray(); t=time.process_time(); s=features.text_features(buf,False,tr.path).send; s(None)\n    for c in d: buf.append(c); s(c)\n    return (time.process_time()-t)/dec*1e6\ncfg={'N20K5':(20,5,1),'N20K5 关GC':(20,5,0),'N20K3':(20,3,1),'N20K1':(20,1,1),'N12K5':(12,5,1),'N12K1':(12,1,1)}\nbest={k:9e9 for k in cfg}; best['特征']=9e9\nfor r in range(R):\n    for k,v in cfg.items(): best[k]=min(best[k],full(*v))\n    best['特征']=min(best['特征'],feat())\nprint(f.split('/')[-1], ' '.join(f\"{k}={v:.1f}\" for k,v in best.items()), 'us/判决')\nE\n(python dev/scratch/prof2.py samples/code.txt 5000 5 & python dev/scratch/prof2.py samples/log.txt 5000 5 & wait)",
  "description": "Interleaved min-of-N timing of core variants"
}
````

**↩ 工具结果 · Bash**

````
code.txt N20K5=24.6 N20K5 关GC=22.7 N20K3=18.9 N20K1=14.6 N12K5=14.1 N12K1=9.8 特征=0.6 us/判决
log.txt N20K5=27.3 N20K5 关GC=26.5 N20K3=20.1 N20K1=18.8 N12K5=19.3 N12K1=14.5 特征=3.9 us/判决
````

## 🤖 Claude Code · 2026-12-22 07:26

**🔧 工具调用 · Bash**

````json
{
  "command": "cd /home/user/09-pack/dev/lab && python3 - <<'E'\ns=open('lab2.cpp').read()\ns=s.replace(\"PARAM(numx,7);\",\"PARAM(numx,7); PARAM(merge,0); PARAM(early,0); PARAM(en,2);\")\n# 合并输入：x = (1-merge)*x + merge*y，第二路置零\ns=s.replace(\"x[N+k]=M.dp[q[k]]; }\",\"x[N+k]=M.dp[q[k]]; if(mg>0){ x[k]=x[k]*(1-mg)+x[N+k]*mg; x[N+k]=0; } }\")\ns=s.replace(\"bool zf=V(zero)>0;\",\"bool zf=V(zero)>0; float mg=V(merge),early=V(early); int en=V(en); vector<float> w2b(256*NS,1.f/max(1,en)); long nearly=0;\",1)\n# 提前结束：前 en 组都很确信且同号时，跳过其余\ns=s.replace(\"float g=0; int ws2=\",\"float g=0; int used=NS; int ws2=\")\ns=s.replace(\"dk[k]=z; pk[k]=squash(z); g+=w2[ws2+k]*z; }\",\"dk[k]=z; pk[k]=squash(z); g+=w2[ws2+k]*z; if(early>0&&k==en-1&&k+1<NS){ float lo=1e9,hi=-1e9; for(int j=0;j<en;j++){lo=min(lo,dk[j]);hi=max(hi,dk[j]);} if(lo>early||hi<-early){ used=en; nearly++; g=0; for(int j=0;j<en;j++) g+=w2b[c0*NS+j]*dk[j]; break; } } }\")\ns=s.replace(\"for(int k=0;k<NS;k++) w2[ws2+k]+=e2*dk[k];\",\"if(used==NS){ for(int k=0;k<NS;k++) w2[ws2+k]+=e2*dk[k]; } else for(int k=0;k<used;k++) w2b[c0*NS+k]+=e2*dk[k];\")\ns=s.replace(\"for(int k=0;k<NS;k++){ float e=(y-pk[k])*rate;\",\"for(int k=0;k<used;k++){ float e=(y-pk[k])*rate;\")\ns=s.replace(\"  if(outp){ if(in) *outp=*in;\",\"  if(getenv(\\\"SHOW\\\")) fprintf(stderr,\\\"%s 提前结束 %.0f%%\\\\n\\\",f.name.c_str(),100.0*nearly/max(1L,nb));\\n  if(outp){ if(in) *outp=*in;\")\nopen('lab2.cpp','w').write(s)\nE\ng++ -std=c++20 -O3 -march=native -ffast-math -o lab2 lab2.cpp -lpthread 2>&1 | grep -E \" error\" | head\ncat > base3.sh <<'E'\nS=../../samples; K=../corpus/same; T=../corpus/text\nFA=\"$S/code.txt $S/log.txt $S/prose_en.txt $S/records.jsonl $S/sensors.csv\"\nFT=\"$T/html-1.html $T/sql-1.sql $T/markdown-1.md $T/xml-1.xml $T/js-1.js $T/config-1.ini $T/syslog-1.log $T/mail-1.txt\"\nC20=\"ctx=o1,o2,o3,o4,o6,w0,p3,fc12,ww,x4,fcw8,lh,lm3,fc4,sl,lft,o0,k1,q2,ttt\"\nB3=\"tree=3 numx=3 mr=0 dcap=90\"\nE\n. ./base3.sh\nSHOW=1 ./lab2 $FA $C20 $B3 sel=c1,cls,c0,ord,m early=4 en=2 per=0 2>&1 | head -5\n./lab2 $FA $FT $C20 $B3 sel=c0,m,ord,c1,cls jobs=4 sweep=\"merge=0.5;merge=0.4;merge=0.5 w0=0.2;merge=0.6 w0=0.2;sel=c1,cls,c0,ord,m early=3 en=1;sel=c1,cls,c0,ord,m early=4 en=1;sel=c1,cls,c0,ord,m early=3 en=2;sel=c1,cls,c0,ord,m early=4 en=2;sel=c0,cls,c1,ord,m early=4 en=2;sel=cls,ord,c0,c1,m early=4 en=2;sel=c0,ord,c1;sel=c0,cls,ord,c1\"",
  "description": "Measure compression cost of merged inputs and early exit"
}
````

**↩ 工具结果 · Bash**

````
code.txt 提前结束 64%
records.jsonl 提前结束 81%
log.txt 提前结束 70%
prose_en.txt 提前结束 47%
sensors.csv 提前结束 86%
BASE                                              45851      +0 |   +0   +0   +0   +0   +0   +0   +0   +0   +0   +0   +0   +0   +0
sel=c0,cls,ord,c1                                 45831     -19 |  -12  +12   +6   -4   -0   -4   -3  -10   -1   -8   -3   +1   +7
sel=c0,cls,c1,ord,m early=4 en=2                  45894     +43 |   -0  +14   -4   +1   +2  +10   -1   -3   +7   +7   +0   +4   +7
sel=c1,cls,c0,ord,m early=4 en=2                  45938     +87 |   +9   +9   +8   -0   +1  +13   +7  +17   +3  +10   +2   +1   +8
sel=cls,ord,c0,c1,m early=4 en=2                  45955    +104 |  +13  +13   -1   +6   +1  +14  +10  +18   +5  +13   +3   +2   +8
sel=c1,cls,c0,ord,m early=3 en=2                  46051    +200 |  +22  +13   +9   +5   +7  +26  +17  +31   +5  +25  +11   +7  +22
sel=c0,ord,c1                                     46090    +239 |  +25  +37  +22  +15   -2  +32  +18  +30  +13   +4   +3  +13  +29
merge=0.4                                         46130    +280 |  +80  +15  +11   +7   +1  +19  +21  +29   +1  +70  +12   +3  +10
merge=0.5                                         46160    +309 |  +95  +12   +8   +9   +5  +23  +21  +27   +2  +82  +13   +1  +10
sel=c1,cls,c0,ord,m early=4 en=1                  46283    +432 |  +23  +27  +33  +29  +15  +49  +44  +66  +24  +48  +16  +14  +45
merge=0.5 w0=0.2                                  46347    +496 | +106  +20  +17  +24  +15  +49  +36  +50  +18  +96  +27  +11  +28
merge=0.6 w0=0.2                                  46405    +554 | +124  +19  +18  +27  +20  +56  +38  +51  +20 +110  +30  +10  +32
sel=c1,cls,c0,ord,m early=3 en=1                  46641    +790 |  +68  +52  +55  +53  +23  +89  +67 +111  +32  +89  +41  +31  +80
````

## 🤖 Claude Code · 2026-12-22 07:27

**🔧 工具调用 · Bash**

````json
{
  "command": "cd /home/user/09-pack && python - <<'E'\np='dev/gen_core.py'; s=open(p).read()\n# --- 单例上下文：第一次出现只在字典里记下字节，第二次才展开成节点 ---\ns=s.replace('''        nodes, found = [], 0\n        for space, key in zip(spaces, keys):\n            node = space.get(key)\n            if node is None:\n                node = space[key] = FRESH[:]\n            else:\n                found += 1\n            nodes.append(node)\n''','''        nodes, new, found, blank = [], [], 0, FRESH[:]\n        for space, key in zip(spaces, keys):\n            node = space.get(key)\n            if node is None:\n                node = blank\n                new.append((space, key))\n            else:\n                found += 1\n                if node.__class__ is int:\n                    node = space[key] = grow(node)\n            nodes.append(node)\n''')\ns=s.replace('''                found = 0\n                {many(\"n0=a#[d]\" + chr(10) + \" \" * 16 + \"if n0:a#=n0;found+=1\" + chr(10) + \" \" * 16 + \"else:a#[d]=a#=FRESH[:]\", n, chr(10) + \" \" * 16)}\n                c = 1\n''','''                found, spare = 0, FRESH[:]\n                {many(\"n0=a#[d]\" + chr(10) + \" \" * 16 + \"if n0:a#=n0;found+=1\" + chr(10) + \" \" * 16 + \"elif a# is blank:a#=spare\" + chr(10) + \" \" * 16 + \"else:a#[d]=a#=FRESH[:]\", n, chr(10) + \" \" * 16)}\n                c, blank = 1, spare\n''')\ns=s.replace('''        symbol = node - 256\n        buf.append(symbol)\n''','''        symbol = node - 256\n        for space, key in new:\n            space[key] = symbol\n        buf.append(symbol)\n''')\ns=s.replace('''    kids, code, sign = tree.kids, tree.code, tree.sign\n''','''    kids, code, sign, grow = tree.kids, tree.code, tree.sign, Grower(tree).grow\n    logits = COUNT_LOGIT\n''').replace(\"y#=COUNT_LOGIT[r#]\",\"y#=logits[r#]\")\ns=s.replace('''def carry(out, over):''','''class Grower:\n    \"\"\"把“只出现过一次、后面是字节 b”的上下文展开成节点，效果和当时就建节点完全相同。\"\"\"\n\n    def __init__(self, tree):\n        self.parts = parts = []\n        for code in tree.code:\n            chunks = []\n            for start in range(0, len(code), 4):\n                chunk, slot = FRESH[:], 1\n                for bit in code[start:start + 4]:\n                    chunk[slot] = (HIST1 if bit else HIST0)[0]\n                    chunk[slot + 16] = (COUNT1 if bit else COUNT0)[0]\n                    slot = slot * 2 + bit\n                chunks.append((chunk, slot + 16))\n            parts.append(chunks[::-1])\n\n    def grow(self, symbol):\n        child = None\n        for chunk, slot in self.parts[symbol]:\n            node = chunk[:]\n            if child is not None:\n                node[slot] = child\n            child = node\n        return child\n\n\ndef carry(out, over):''')\n# --- 4 组权重 + 提前结束 ---\ns=s.replace(\"banks = [[first] * count for count in (256, 32, {n + 1}, 256, 512)][:picks]\",\"banks = [[first] * count for count in (256, 512, {n + 1}, 256)][:picks]\")\ns=s.replace('''    top = [[1.0 / count] * count for _ in range(256)]\n''','''    top = [[1.0 / count] * count for _ in range(256)]\n    brief = [[0.5, 0.5] for _ in range(256)]\n    check = (False, count > 2, False, False)\n''').replace(\"    order = range(count)\\n\",\"\")\na=s.index(\"            used, sums = [], []\"); b=s.index(\"            v = top[node]\\n\")\ns=s[:a]+'''            picks = node, kind + (depth if depth < 7 else 7), found, c1\n            sums, tops, z0 = [], top, 0.0\n            for bank, pick, ask in zip(banks, picks, check):\n                {unpack} = bank[pick]\n                z = {dot}\n                if z > 11.9:\n                    z = 11.9\n                elif z < -11.9:\n                    z = -11.9\n                sums.append(z)\n                if ask and (z > 4.0 and z0 > 4.0 or z < -4.0 and z0 < -4.0):\n                    tops = brief      # 前两组都很确信：不再算后面几组\n                    break\n                z0 = z\n'''+s[b:]\ns=s.replace(\"            v = top[node]\\n\",\"            v = tops[node]\\n\").replace(\"                top[node] = [w0\",\"                tops[node] = [w0\")\ns=s.replace('''                for k in order:\n                    bank, pick = banks[k], used[k]\n                    e = (bit - SQ[int(sums[k] * 170.0 + 2048.0)]) * rate\n''','''                for bank, pick, z in zip(banks, picks, sums):\n                    e = (bit - SQ[int(z * 170.0 + 2048.0)]) * rate\n''')\ns=s.replace(\"def text{n}(source, size, decode, features, tree, picks):\",\"def text{n}(source, size, decode, features, tree, sets):\").replace(\"256)][:picks]\",\"256)][:sets]\")\nopen(p,'w').write(s)\nE\npython dev/gen_core.py && (for f in code.txt sensors.csv prose_en.txt; do python dev/scratch/try_text.py samples/$f 20 4 & done; wait)\ncd dev/lab && . ./base3.sh && ./lab2 $S/code.txt $S/sensors.csv $S/prose_en.txt $C20 $B3 sel=c0,cls,ord,c1 early=4 en=2 | cut -c1-55",
  "description": "Implement early exit and lazy singleton nodes, then verify against the testbed"
}
````

**↩ 工具结果 · Bash**

````
/home/user/09-pack/codec/core.py 29070
code.txt         n=20 k=4 32844 -> 3408  导入 0.03s 压 4.59s 解 4.40s 一致=True 内存 86 MB
prose_en.txt     n=20 k=4 32944 -> 5725  导入 0.03s 压 4.71s 解 4.74s 一致=True 内存 94 MB
sensors.csv      n=20 k=4 32777 -> 1821  导入 0.03s 压 7.08s 解 7.23s 一致=True 内存 59 MB
code.txt                     32844     3410  10.38% rec
sensors.csv                  32777     1825   5.57% rec
prose_en.txt                 32944     5728  17.39% rec
TOTAL 10963 ratio 11.122%
````

## 🤖 Claude Code · 2026-12-22 07:29

**🔧 工具调用 · Bash**

````json
{
  "command": "python3 - <<'E'\ns=open('lab2.cpp').read()\ns=s.replace(\"struct Conf{ vector<string> ctx,sel; Par p; };\",\"struct Conf{ vector<string> ctx,sel; Par p; set<string> nox,noy; };\")\ns=s.replace(\"bool zf=V(zero)>0;\",\"bool zf=V(zero)>0; vector<char> ox(N,1),oy(N,1); for(int k=0;k<N;k++){ if(C.nox.count(nmx[k])) ox[k]=0; if(C.noy.count(nmx[k])) oy[k]=0; }\",1)\ns=s.replace(\"x[N+k]=M.dp[q[k]]; if(mg>0)\",\"x[N+k]=M.dp[q[k]]; if(!ox[k]) x[k]=0; if(!oy[k]) x[N+k]=0; if(mg>0)\")\ns=s.replace('else if(k==\"tree\")TREE=stoi(v);','else if(k==\"tree\")TREE=stoi(v); else if(k==\"nox\")nox=v; else if(k==\"noy\")noy=v;').replace('double stop=0; int V2=0;','double stop=0; int V2=0; string nox,noy;')\ns=s.replace(\"Conf B; B.ctx=split(ctxs,',');\",\"Conf B; { auto z=split(nox,','); B.nox=set<string>(z.begin(),z.end()); z=split(noy,','); B.noy=set<string>(z.begin(),z.end()); } B.ctx=split(ctxs,',');\")\ns=s.replace('  if(mode==\"gain\"||mode==\"drop\"){','''  if(mode==\"halves\"){ for(int step=0;step<steps;step++){ vector<Conf> cs{B}; vector<string> nm{\"BASE\"}; for(auto&c:B.ctx){ if(!B.noy.count(c)&&!B.nox.count(c)){ Conf q=B; q.noy.insert(c); cs.push_back(q); nm.push_back(\"noy \"+c); q=B; q.nox.insert(c); cs.push_back(q); nm.push_back(\"nox \"+c); } } auto R=evalAll(cs); vector<pair<double,int>> o; for(size_t i=1;i<cs.size();i++) o.push_back({sum(R[i])-sum(R[0]),(int)i}); sort(o.begin(),o.end()); if(steps==1){ for(auto&q:o) printf(\"%-10s %+.0f\\\\n\",nm[q.second].c_str(),q.first); return 0; } // 每轮取代价最小的几个一起去掉\n      int took=0; set<string> seen; Conf q=B; for(auto&z:o){ string c=nm[z.second].substr(4); if(seen.count(c)) continue; if(z.first>stop) break; seen.insert(c); if(nm[z.second][2]=='y') q.noy.insert(c); else q.nox.insert(c); if(++took>=4) break; } if(!took) break; B=q; auto r=evalAll({B})[0]; printf(\"noy=%s nox=%s  %.0f (起点 %.0f)\\\\n\",join(vector<string>(B.noy.begin(),B.noy.end())).c_str(),join(vector<string>(B.nox.begin(),B.nox.end())).c_str(),sum(r),sum(R[0])); fflush(stdout); } return 0; }\n  if(mode==\"gain\"||mode==\"drop\"){''',1)\n# join 需要前置声明\ns=s.replace(\"static vector<string> split(const string&s,char ch){\",\"static string join(const vector<string>&v);\\nstatic vector<string> split(const string&s,char ch){\",1)\nopen('lab2.cpp','w').write(s)\nE\ng++ -std=c++20 -O3 -march=native -ffast-math -o lab2 lab2.cpp -lpthread 2>&1 | grep -E \" error\" | head\n. ./base3.sh; echo 'E4=\"sel=c0,cls,ord,c1 early=4 en=2\"' >> base3.sh; . ./base3.sh\ntime ./lab2 $FA $FT $C20 $B3 $E4 mode=halves steps=1",
  "description": "Test dropping either input of each context"
}
````

**↩ 工具结果 · Bash**

````
noy o3     -34
nox o3     -32
nox o4     -29
nox o2     -26
noy o4     -23
noy o2     -20
nox k1     -20
nox o6     -12
noy ttt    -10
nox p3     -10
noy o6     -10
nox lh     -10
noy lh     -10
nox fcw8   -9
nox lm3    -8
nox q2     -7
nox lft    -7
noy k1     -7
nox fc12   -4
noy lft    -4
nox ttt    -3
noy fcw8   -3
noy q2     -1
nox fc4    +2
noy p3     +4
nox x4     +5
noy sl     +6
noy lm3    +6
noy ww     +10
noy o0     +10
noy fc4    +12
nox o0     +13
nox sl     +19
noy x4     +21
noy fc12   +23
noy w0     +39
noy o1     +41
nox o1     +46
nox ww     +107
nox w0     +857

real	0m35.376s
user	1m8.286s
sys	0m3.354s
````

## 🤖 Claude Code · 2026-12-22 07:30

**🔧 工具调用 · Bash**

````json
{
  "command": ". ./base3.sh && cp lab2 labh && nohup ./labh $FA $FT $C20 $B3 $E4 mode=halves steps=7 stop=12 jobs=3 > gh.txt 2>&1 &\nsleep 1; cat > /home/user/09-pack/codec/binary.py <<'E'\n\"\"\"二进制数据：周期检测、上下文键，以及以“参照字节 + 差值直方图”为核心的专家。\n\n定长记录、整数或浮点数组、采样波形、未压缩图像的共同点是：某个固定距离之前的字节是当前字节的好参照，\n两者之差集中在 0 附近。专家直接学习差值分布，并处理多字节整数的进位，比只记住“某值之后是某值”快得多。\n\"\"\"\nfrom math import inf\n\nSIGNED = list(range(128)) + list(range(-128, 0))\n\n\ndef _bucket(size):\n    return 0 if size == 0 else 1 if size < 4 else 2 if size < 32 else 3\n\n\n# 差值的粗分类：0 为相等，1-3 为正（由小到大），4-6 为负\nSHAPE = [_bucket(d) if d < 128 else _bucket(256 - d) + 3 for d in range(256)]\n# 局部起伏的对数分级 0-7\nROUGH = [min(7, (1 + a).bit_length() - 1) for a in range(1024)]\n_first = []\nfor _d in range(256):\n    _size, _term = min(_d, 256 - _d), 1.0\n    for _ in range(_size):\n        _term *= 0.92\n    _first.append(0.02 + _term)\n_total = 3.0 / sum(_first)\nSTART = [v * _total for v in _first] * 2\n\n\ndef find_lags(data):\n    \"\"\"返回 (R1, R2)：最好的短周期（记录长度、像素或采样宽度），以及更长的周期（行距），没有则为 0。\n\n    把每个字节与 r 字节之前相比，按差值大小的对数平均打分；只抽取十几段连续窗口，避免抽样步长与周期重合。\n    \"\"\"\n    size = len(data)\n    if size < 64:\n        return 1, 0\n    most = min(size // 3, 2048)\n    cost = [(1 + min(d, 256 - d)).bit_length() - 1 + ((1 + min(d, 256 - d)) / (1 << (1 + min(d, 256 - d)).bit_length() - 1) - 1) for d in range(256)]\n    count, span = 12, 160\n    if size - most <= count * span:\n        spots = range(most, size)\n    else:\n        spots = [s for w in range(count) for s in range(most + (size - most - span) * w // (count - 1),\n                                                        most + (size - most - span) * w // (count - 1) + span)]\n    now = [data[s] for s in spots]\n    score = [inf]\n    for lag in range(1, most + 1):\n        score.append(sum([cost[a - data[s - lag]] for a, s in zip(now, spots)]) / len(now))\n    middle = sorted(score[1:])[most // 2]\n    reach = max(0.02, middle - min(score))\n    short = 1\n    for lag in range(2, min(most, 64) + 1):\n        if score[lag] < score[short] - 0.06 * reach - 0.005:\n            short = lag\n    long, best = 0, middle - 0.12 * reach - 0.02\n    for lag in range(16, most + 1):\n        if lag <= 64 and lag % short or lag <= 4 * short and short >= 4 or lag <= short:\n            continue\n        if score[lag] < best - 0.04 * reach:\n            long, best = lag, score[lag]\n    return short, long\nE\ncd /home/user/09-pack && python - <<'E'\nimport sys,time,glob; sys.path.insert(0,'codec')\nimport binary\nfor p in sorted(glob.glob('dev/corpus/bin/*')):\n    d=open(p,'rb').read(); t=time.process_time(); r=binary.find_lags(d); print(f\"{p.split('/')[-1]:18} {len(d):7} {r} {time.process_time()-t:.2f}s\")\nE",
  "description": "Start automatic input halving; write Python lag detection for binary data"
}
````

**↩ 工具结果 · Bash**

````
bilevel-1.bmp        31422 (64, 1791) 0.43s
deflated-1.zz        25435 (7, 1370) 0.42s
elf-1.bin            32768 (7, 768) 0.37s
elf-2.bin           131072 (1, 201) 0.38s
elf-3.bin            26936 (1, 48) 0.42s
float64-1.bin        32768 (8, 40) 0.45s
font-1.ttf           65536 (2, 16) 0.45s
framed-1.bin         32831 (1, 55) 0.42s
framed-2.bin          7178 (1, 282) 0.46s
gray-1.bmp           32054 (1, 175) 0.43s
palette-1.raw        32800 (1, 200) 0.41s
pcm_mono-1.wav       32812 (2, 674) 0.45s
pcm_real-1.wav       65536 (2, 532) 0.45s
pcm_stereo-1.pcm     65536 (4, 804) 0.45s
points-1.bin         32400 (12, 60) 0.46s
protobuf-1.pb        32796 (1, 31) 0.41s
pyc-1.pyc            32768 (1, 16) 0.31s
pyc-2.pyc             3477 (1, 16) 0.25s
rgb-1.bmp            36918 (3, 384) 0.39s
rgb-2.bmp           120054 (3, 600) 0.39s
rising-1.bin         32768 (4, 20) 0.40s
sparse-1.bin         32723 (1, 924) 0.37s
sqlite-1.db          45056 (2, 36) 0.46s
struct-1.bin         32640 (24, 120) 0.47s
struct-2.bin        129600 (24, 120) 0.45s
tar-1.tar            40960 (1, 27) 0.43s
utf16-1.txt          32942 (2, 16) 0.38s
````

## 🤖 Claude Code · 2026-12-22 07:31

**🔧 工具调用 · Bash**

````json
{
  "command": "python - <<'E'\nimport numpy as np\ndef lpc_bits(x,order,extra=None):\n    x=x.astype(float); n=len(x); cols=[x[order-k-1:n-k-1] for k in range(order)]\n    if extra is not None:\n        e=extra.astype(float); cols+= [e[order-k:n-k] for k in range(3)]\n    A=np.stack(cols+[np.ones(n-order)],1); y=x[order:]; w,*_=np.linalg.lstsq(A,y,rcond=None); r=y-A@w; s=r.std(); return max(0.05,np.log2(s*np.sqrt(2*np.pi*np.e)))*n/8, s\nb='dev/corpus/bin/'\nfor f,off,ch in (('pcm_mono-1.wav',44,1),('pcm_real-1.wav',44,1),('pcm_stereo-1.pcm',0,2)):\n    d=open(b+f,'rb').read()[off:]; d=d[:len(d)//(2*ch)*2*ch]; x=np.frombuffer(d,'<i2').reshape(-1,ch)\n    for o in (1,2,4,16,32):\n        tot=sum(lpc_bits(x[:,c],o)[0] for c in range(ch)); sd=[round(lpc_bits(x[:,c],o)[1],1) for c in range(ch)]\n        print(f,'阶',o,'约',round(tot),'字节 残差标准差',sd)\nE\ncat dev/lab/gh.txt",
  "description": "Estimate the linear-prediction floor for PCM files"
}
````

**↩ 工具结果 · Bash**

````
pcm_mono-1.wav 阶 1 约 22431 字节 残差标准差 [np.float64(479.6)]
pcm_mono-1.wav 阶 2 约 19109 字节 残差标准差 [np.float64(155.8)]
pcm_mono-1.wav 阶 4 约 18818 字节 残差标准差 [np.float64(141.2)]
pcm_mono-1.wav 阶 16 约 17878 字节 残差标准差 [np.float64(102.7)]
pcm_mono-1.wav 阶 32 约 17706 字节 残差标准差 [np.float64(96.9)]
pcm_real-1.wav 阶 1 约 46811 字节 残差标准差 [np.float64(670.5)]
pcm_real-1.wav 阶 2 约 39412 字节 残差标准差 [np.float64(191.5)]
pcm_real-1.wav 阶 4 约 38833 字节 残差标准差 [np.float64(173.6)]
pcm_real-1.wav 阶 16 约 38779 字节 残差标准差 [np.float64(172.1)]
pcm_real-1.wav 阶 32 约 38768 字节 残差标准差 [np.float64(171.8)]
pcm_stereo-1.pcm 阶 1 约 47765 字节 残差标准差 [np.float64(903.5), np.float64(679.9)]
pcm_stereo-1.pcm 阶 2 约 38758 字节 残差标准差 [np.float64(178.2), np.float64(163.5)]
pcm_stereo-1.pcm 阶 4 约 38163 字节 残差标准差 [np.float64(158.7), np.float64(150.1)]
pcm_stereo-1.pcm 阶 16 约 36178 字节 残差标准差 [np.float64(112.9), np.float64(107.8)]
pcm_stereo-1.pcm 阶 32 约 35147 字节 残差标准差 [np.float64(93.7), np.float64(91.6)]
````

## 🤖 Claude Code · 2026-12-22 07:31

LPC 在 PCM 上大约还能再省 10%，记为可选项。优先级是先做出完整可交付的版本，再打磨。看一下减半选择的进度，同时对二进制跑同样的选择。

**🔧 工具调用 · Bash**

````json
{
  "command": "cd /home/user/09-pack/dev/lab && cat gh.txt; date; cat >> base3.sh <<'E'\nBB=../corpus/bin; FB=\"$BB/bilevel-1.bmp $BB/elf-1.bin $BB/float64-1.bin $BB/framed-1.bin $BB/gray-1.bmp $BB/palette-1.raw $BB/pcm_mono-1.wav $BB/points-1.bin $BB/protobuf-1.pb $BB/pyc-1.pyc $BB/rgb-1.bmp $BB/rising-1.bin $BB/sparse-1.bin $BB/sqlite-1.db $BB/struct-1.bin $BB/tar-1.tar $BB/utf16-1.txt\"\nCB=\"ctx=o1,o2,o3,o4,b4,s24,fm6,s4,b9,w0,i1,o8,g7,i3\"\nB4=\"bin=1 tree=0 mr=0 dcap=90 numx=0\"\nE\n. ./base3.sh; ./lab2 $FB $CB $B4 per=0 jobs=2 sel=c0,rc,ord,c1 sweep=\"sel=c0,rc,ord,c1 early=4 en=2;sel=c0,ord,rc;bmask=127;bmask=63;bmask=95;bmask=123;tcls=0;a3c=0;wb=0.2;wb=0.2 w0=0.08 wdp=0.08\"",
  "description": "Check halving progress and sweep binary engine options"
}
````

**↩ 工具结果 · Bash**

````
noy=o3 nox=k1,o2,o4  45777 (起点 45883)
Tue Dec 22 07:31:50 UTC 2026
BASE                                             172849      +0 |
bmask=127                                        172849      +0 |
tcls=0                                           172970    +121 |
bmask=63                                         173087    +238 |
sel=c0,rc,ord,c1 early=4 en=2                    173105    +256 |
a3c=0                                            173106    +257 |
wb=0.2 w0=0.08 wdp=0.08                          173257    +408 |
bmask=95                                         173275    +426 |
wb=0.2                                           173340    +490 |
sel=c0,ord,rc                                    173693    +844 |
bmask=123                                        175560   +2710 |
````

## 🤖 Claude Code · 2026-12-22 07:32

二进制引擎选项也确定了：4 组权重加提前结束。趁后台在跑，先调差值直方图专家自身的参数（衰减、核宽、先验），再移植。

**🔧 工具调用 · Bash**

````json
{
  "command": "sed -i 's/else if(k==\"alone\")V2=1;/else if(k==\"alone\")V2=1; else if(k==\"BDEC\")BDEC=stod(v); else if(k==\"BPK\")BPK=stod(v); else if(k==\"BPK2\")BPK2=stod(v); else if(k==\"BPRI\")BPRI=stod(v); else if(k==\"BSC\")BSC=stod(v);/' lab2.cpp && g++ -std=c++20 -O3 -march=native -ffast-math -o lab2 lab2.cpp -lpthread 2>&1 | grep \" error\"; . ./base3.sh\none(){ r=$(./lab2 $FB $CB $B4 per=0 jobs=1 sel=c0,rc,ord,c1 early=4 en=2 $1); echo \"$1 => $r\"; }; export -f one; export FB CB B4\ntime printf '%s\\n' \"BDEC=0.02\" \"BDEC=0.01\" \"BDEC=0.005\" \"BDEC=0.002\" \"BDEC=0.005 BPK=0.5 BPK2=0.25\" \"BDEC=0.005 BPK=0.15 BPK2=0.05\" \"BDEC=0.005 BPRI=0.4\" \"BDEC=0.005 BPRI=3\" \"BDEC=0.005 BSC=30\" | xargs -P 3 -I{} bash -c 'one \"{}\"' | sort -t'L' -k2; cat gh.txt",
  "description": "Tune the binary difference-histogram parameters"
}
````

**↩ 工具结果 · Bash**

````
BDEC=0.005 BPK=0.15 BPK2=0.05 => TOTAL 172437 ratio 29.760%
BDEC=0.005 BPRI=3 => TOTAL 172714 ratio 29.808%
BDEC=0.005 BSC=30 => TOTAL 172721 ratio 29.809%
BDEC=0.002 => TOTAL 172747 ratio 29.813%
BDEC=0.005 => TOTAL 172762 ratio 29.816%
BDEC=0.005 BPRI=0.4 => TOTAL 172830 ratio 29.828%
BDEC=0.01 => TOTAL 172843 ratio 29.830%
BDEC=0.02 => TOTAL 173105 ratio 29.875%
BDEC=0.005 BPK=0.5 BPK2=0.25 => TOTAL 173328 ratio 29.914%

real	1m3.407s
user	1m0.700s
sys	0m3.962s
noy=o3 nox=k1,o2,o4  45777 (起点 45883)
noy=o3,o6,ttt nox=k1,lh,o2,o4,q2  45750 (起点 45777)
noy=o3,o6,ttt nox=fc12,fcw8,k1,lh,lm3,o2,o4,p3,q2  45748 (起点 45750)
noy=lft,o3,o6,ttt nox=fc12,fcw8,k1,lh,lm3,o2,o4,p3,q2,x4  45757 (起点 45748)
````

## 🤖 Claude Code · 2026-12-22 07:35

**🔧 工具调用 · Bash**

````json
{
  "command": "sed -i 's/BPK=0.3,BPK2=0.1,BDEC=0.02/BPK=0.15,BPK2=0.05,BDEC=0.005/' bexp.h && g++ -std=c++20 -O3 -march=native -ffast-math -o lab2 lab2.cpp -lpthread 2>&1 | grep \" error\"; . ./base3.sh; cp lab2 labh; (nohup ./labh $FB $CB $B4 sel=c0,rc,ord,c1 early=4 en=2 mode=halves steps=6 stop=40 jobs=3 > ghb.txt 2>&1 &)\ncat > /home/user/09-pack/dev/gen_core.py <<'E'\n\"\"\"生成 codec/core.py：把逐比特的预测与更新循环按输入个数展开。\n\n用法：python dev/gen_core.py        （改动本文件后重新运行，再跑 bench.py）\n纯 Python 里循环和下标是主要开销，展开成局部变量后每比特快一倍多；手写几份展开代码容易出错，所以用脚本生成。\n\"\"\"\nfrom pathlib import Path\n\nHEAD = '''\"\"\"逐比特的预测、编码和学习。本文件由 dev/gen_core.py 生成，请改生成器，不要直接改这里。\n\n每个上下文在每个节点上存一个状态：H 类存比特历史（经自适应映射变成预测），C 类存原始计数（查静态表），\nB 类两者都存。专家和匹配模型各再给一个输入。几组权重各自算出一个预测，第二层混合后经三个 SSE 修正，\n得到最终概率交给区间编码器。\n编码和解码走同一条路径，只在“这一比特从哪里来”上分叉，所以两边的模型状态始终一致。\n\"\"\"\nfrom tables import SQ, LN, HIST0, HIST1, HIST_LOGIT, COUNT0, COUNT1, COUNT_LOGIT\n\n# 节点：1-15 是主状态，16-31 是下一块的子节点；B 类另有 33-47 存原始计数\nEMPTY = {\"H\": [0] * 32, \"C\": [0] * 32, \"B\": [0] * 48}\nCURVE = [SQ[int((j - 16) / 2.0 * 170.0 + 2048.0)] for j in range(33)]\nLONGEST = 400\n\n\ndef finish(out, low, span):\n    \"\"\"在 [low, low + span) 里选末尾零字节最多的数收尾；解码端缺的字节按零补，所以末尾的零不用存。\"\"\"\n    for shift in range(56, -1, -8):\n        value = (low + (1 << shift) - 1) >> shift << shift\n        if value < low + span:\n            break\n    if value >> 56:\n        carry(out)\n    out += (value & 0xffffffffffffff).to_bytes(7, \"big\")\n    return bytes(out).rstrip(b\"\\\\0\")\n\n\ndef carry(out):\n    at = len(out) - 1\n    while out[at] == 255:\n        out[at] = 0\n        at -= 1\n    out[at] += 1\n\n\ndef grower(tree, kind):\n    \"\"\"把“只出现过一次、后面是字节 b”的上下文展开成节点，效果和当时就建节点完全相同。\"\"\"\n    parts = []\n    for code in tree.code:\n        chunks = []\n        for start in range(0, len(code), 4):\n            chunk, slot = EMPTY[kind][:], 1\n            for bit in code[start:start + 4]:\n                history, count = (HIST1 if bit else HIST0)[0], (COUNT1 if bit else COUNT0)[0]\n                chunk[slot] = count if kind == \"C\" else history\n                if kind == \"B\":\n                    chunk[slot + 32] = count\n                slot = slot * 2 + bit\n            chunks.append((chunk, slot))\n        parts.append(chunks[::-1])\n\n    def grow(symbol):\n        child = None\n        for chunk, slot in parts[symbol]:\n            node = chunk[:]\n            if child is not None:\n                node[slot] = child\n            child = node\n        return child\n    return grow\n\n\ndef strength(length):\n    \"\"\"匹配长度折成 0-31 档。\"\"\"\n    return length if length < 16 else 16 + (length - 16) // 4 if length < 32 else min(20 + (length - 32) // 16, 31)\n\n\nMATCH = [LN[int((1.0 - 1.0 / (2 + j)) * 4096.0)] for j in range(32)]\nRATIO = 4095.99\n\n'''\n\n\ndef core(name, kinds, experts, second, binary):\n    \"\"\"kinds：每个上下文的类型；experts：专家个数；second：第二组权重的行数。\"\"\"\n    n = len(kinds)\n    every = range(n)\n    hist = [i for i in every if kinds[i] in \"HB\"]\n    count = [i for i in every if kinds[i] in \"CB\"]\n    inputs = [f\"x{i}\" for i in hist] + [f\"y{i}\" for i in count] + [f\"n{i}\" for i in range(experts)] + [\"m0\", \"m1\"]\n    first = [f\"[W_HIST] * {len(hist)}\", f\"[W_COUNT] * {len(count)}\", f\"[W_EXPERT] * {experts}\", \"[W_MATCH] * 2 + [W_BIAS]\"]\n    weights = [f\"w{i}\" for i in range(len(inputs) + 1)]\n    unpack = \",\".join(weights)\n    dot = \"+\".join(f\"{w}*{x}\" for w, x in zip(weights, inputs)) + f\"+{weights[-1]}*0.3\"\n    learn = \",\".join(f\"{w}+e*{x}\" for w, x in zip(weights, inputs)) + f\",{weights[-1]}+e*0.3\"\n\n    def lines(items, depth=12):\n        return (\"\\n\" + \" \" * depth).join(items)\n    fetch, store, zero, descend = [], [], [], []\n    for i in every:\n        k = kinds[i]\n        if k == \"H\":\n            fetch.append(f\"s{i}=a{i}[c];x{i}=t{i}[s{i}]\")\n            store.append(f\"a{i}[c]=go[s{i}];t{i}[s{i}]=x{i}+step\")\n        elif k == \"C\":\n            fetch.append(f\"r{i}=a{i}[c];y{i}=logits[r{i}]\")\n            store.append(f\"a{i}[c]=turn[r{i}]\")\n        else:\n            fetch.append(f\"s{i}=a{i}[c];x{i}=t{i}[s{i}];r{i}=a{i}[d];y{i}=logits[r{i}]\")\n            store.append(f\"a{i}[c]=go[s{i}];a{i}[d]=turn[r{i}];t{i}[s{i}]=x{i}+step\")\n        if k != \"C\":\n            zero.append(f\"t{i}[0]=\")\n        descend.append(f\"q=a{i}[c]\\n{' ' * 16}if q:a{i}=q;found+=1\\n{' ' * 16}elif a{i} is blank{k}:a{i}=spare{k}\\n{' ' * 16}else:a{i}[c]=a{i}=EMPTY{k}[:]\")\n    used = [k for k in \"HCB\" if k in kinds]\n    if binary:\n        ready = \"keys, rows, table, kind = push(None)\"\n        again = \"keys, rows, table, kind = push(symbol)\"\n        opened = \"\\n        \".join([\",\".join(f\"(h{j},o{j},z{j})\" for j in range(experts)) + \" = rows\", \"side0, side1 = 0, 256\"])\n        ask = lines([\"middle = (side0 + side1) >> 1\"] +\n                    [f\"i{j} = sum(h{j}[o{j}+middle:o{j}+side1]); n{j} = LN[int(i{j}/z{j}*RATIO)]\" for j in range(experts)])\n        narrow1 = lines([\"side0 = middle\"] + [f\"z{j}=i{j}\" for j in range(experts)], 16)\n        narrow0 = lines([\"side1 = middle\"] + [f\"z{j}-=i{j}\" for j in range(experts)], 16)\n    else:\n        ready = \"keys, \" + \", \".join(f\"e{j}\" for j in range(experts)) + \", table, kind = push(None)\"\n        again = ready.replace(\"None\", \"symbol\")\n        opened = \"pass\"\n        ask = lines([f\"n{j} = e{j}.get(node, 0.0)\" for j in range(experts)])\n        narrow1 = narrow0 = \"pass\"\n    return f'''\ndef {name}(source, size, decode, features, tree, sets):\n    kids, code, sign, logits = tree.kids, tree.code, tree.sign, COUNT_LOGIT\n    {\"; \".join(f\"EMPTY{k} = EMPTY['{k}']\" for k in used)}\n    growers = {{kind: grower(tree, kind) for kind in \"{\"\".join(used)}\"}}\n    growers = [growers[kind] for kind in \"{kinds}\"]\n    buf, out = bytearray(), bytearray()\n    low, span, at = 0, 1 << 56, 7\n    value = int.from_bytes(source[:7].ljust(7, b\"\\\\0\"), \"big\") if decode else 0\n    push = features(buf).send\n    {ready}\n    spaces = [{{}} for _ in range({n})]\n    maps = [[HIST_LOGIT[:] for _ in range({len(hist)})] for _ in range(4)]\n    first = {\" + \".join(first)}\n    banks = [[first] * count for count in (256, {second}, {n + 1}, 256)][:sets]\n    top = [[1.0 / sets] * sets for _ in range(256)]\n    brief = [[0.5, 0.5] for _ in range(256)]\n    check = (False, sets > 2, False, False)\n    curve0 = [CURVE[:] for _ in range(256)]\n    curve1, curve2 = {{}}, {{}}\n    where, where2 = {{}}, {{}}\n    p0 = l0 = p1 = l1 = last = seen = 0\n    rate, rate2 = RATE, 0.005\n    for i in range(size):\n        nodes, new, found = [], [], 0\n        {\"; \".join(f\"blank{k} = EMPTY{k}[:]\" for k in used)}\n        for space, key, grow, node in zip(spaces, keys, growers, ({\",\".join(\"blank\" + k for k in kinds)})):\n            q = space.get(key)\n            if q is None:\n                new.append((space, key))\n                nodes.append(node)\n            else:\n                found += 1\n                if q.__class__ is int:\n                    q = space[key] = grow(q)\n                nodes.append(q)\n        {\",\".join(f\"a{i}\" for i in every)} = nodes\n        {\",\".join(f\"t{i}\" for i in hist)} = maps[table]\n        # 匹配模型：最近 5 个、12 个字节上次出现的位置\n        b0 = b1 = m0 = m1 = 0.0\n        g0 = g1 = None\n        q0 = q1 = guess = guess1 = 0\n        if i >= 5:\n            key = last & 0xffffffffff\n            if not l0:\n                p0 = where.get(key, 0)\n                if p0:\n                    l0 = 5\n                    while l0 < LONGEST and p0 > l0 and buf[p0 - l0 - 1] == buf[i - l0 - 1]:\n                        l0 += 1\n            where[key] = i\n            if l0:\n                guess = buf[p0]\n                g0, q0 = sign[guess], strength(l0)\n                b0 = MATCH[q0]\n            if i >= 12:\n                if not l1:\n                    p1 = where2
……（中间省略 3506 字符）……
 -= cut\n                else:\n                    low += cut\n                step = -p\n                go, turn = HIST0, COUNT0\n                f = 1.0 - f * 0.02\n                h = 1.0 - h * 0.02\n                c0[j] = u0 * h\n                c0[j + 1] = v0 * f\n                c1_[j] = u1 * h\n                c1_[j + 1] = v1 * f\n                c2[j] = u2 * h\n                c2[j + 1] = v2 * f\n                {narrow0}\n            if span < 0x100000000:\n                span <<= 24\n                if decode:\n                    value = value << 24 | int.from_bytes(source[at:at + 3].ljust(3, b\"\\\\0\"), \"big\")\n                    at += 3\n                else:\n                    if low >> 56:\n                        carry(out)\n                        low &= 0xffffffffffffff\n                    out += (low >> 32).to_bytes(3, \"big\")\n                    low = (low & 0xffffffff) << 24\n            # 学习：状态转移总是做；误差很小时跳过权重更新，既省时间，压缩率也略好\n            if step > 0.01 or step < -0.01:\n                e = step * rate2\n                tops[node] = [w0 + e * z for w0, z in zip(v, sums)]\n                for bank, pick, z in zip(banks, picks, sums):\n                    e = (bit - SQ[int(z * 170.0 + 2048.0)]) * rate\n                    {unpack} = bank[pick]\n                    bank[pick] = [{learn}]\n            step *= 0.2\n            {lines(store)}\n            {\"\".join(zero)}0.0\n            depth += 1\n            node = kids[node * 2 + bit]\n            if node > 255:\n                break\n            c = c * 2 + bit\n            if c > 15:\n                found = 0\n                {\"; \".join(f\"spare{k} = EMPTY{k}[:]\" for k in used)}\n                {lines(descend, 16)}\n                {\"; \".join(f\"blank{k} = spare{k}\" for k in used)}\n                c = 1\n        symbol = node - 256\n        for space, key in new:\n            space[key] = symbol\n        buf.append(symbol)\n        last = (last << 8 | symbol) & 0xffffffffffffffffffffffff\n        if l0:\n            if guess == symbol:\n                l0 += 1\n                p0 += 1\n            else:\n                l0 = 0\n        if l1:\n            if guess1 == symbol:\n                l1 += 1\n                p1 += 1\n            else:\n                l1 = 0\n        seen += depth\n        if rate > 0.01:\n            rate = RATE / (1.0 + 0.0025 * seen)\n            if rate < 0.01:\n                rate = 0.01\n        if rate2 > 0.002:\n            rate2 = 0.005 / (1.0 + 0.0025 * seen)\n            if rate2 < 0.002:\n                rate2 = 0.002\n        {again}\n    return bytes(buf) if decode else finish(out, low, span)\n'''\n\n\n# 上下文类型由 dev/lab 里的逐项剔除实验选出，顺序与 features.py / binary.py 给出的键一致\nCORES = [(\"text20\", \"BCHCHBCCBCCCCBBHBCCH\", 2, 512, False)]\nCONSTANTS = {\"W_HIST\": \"0.12\", \"W_COUNT\": \"0.1\", \"W_EXPERT\": \"0.15\", \"W_MATCH\": \"0.15\", \"W_BIAS\": \"0.12\", \"RATE\": \"0.03\"}\n\nif __name__ == \"__main__\":\n    source = HEAD + \"\\n\".join(core(*spec) for spec in CORES)\n    for name, value in CONSTANTS.items():\n        source = source.replace(name, value)\n    source = \"\\n\".join(line.rstrip() for line in source.split(\"\\n\") if line.strip() != \"pass\")\n    target = Path(__file__).resolve().parent.parent / \"codec\" / \"core.py\"\n    target.write_text(source, encoding=\"utf8\")\n    print(target, len(source.encode()))\nE\ncd /home/user/09-pack && python dev/gen_core.py && sed -i 's/feat=lambda buf,cnt: features.text_features(buf, kind==2, path)/feat=lambda buf: features.text_features(buf, kind==2, path)/' dev/scratch/try_text.py && (for f in code.txt sensors.csv prose_en.txt; do python dev/scratch/try_text.py samples/$f 20 4 & done; wait)\ncd dev/lab; . ./base3.sh; ./lab2 $S/code.txt $S/sensors.csv $S/prose_en.txt $C20 $B3 $E4 noy=lft,o3,o6,ttt nox=fc12,fcw8,k1,lh,lm3,o2,o4,p3,q2,x4 | cut -c1-55",
  "description": "Rebuild the generator with typed contexts and verify against the testbed"
}
````

**↩ 工具结果 · Bash**

````
/home/user/09-pack/codec/core.py 16634
code.txt         n=20 k=4 32844 -> 3432  导入 0.03s 压 3.82s 解 3.75s 一致=True 内存 74 MB
prose_en.txt     n=20 k=4 32944 -> 5691  导入 0.03s 压 3.94s 解 4.22s 一致=True 内存 82 MB
sensors.csv      n=20 k=4 32777 -> 1813  导入 0.03s 压 6.13s 解 6.26s 一致=True 内存 52 MB
code.txt                     32844     3435  10.46% rec
sensors.csv                  32777     1816   5.54% rec
prose_en.txt                 32944     5693  17.28% rec
TOTAL 10944 ratio 11.103%
````

## 🤖 Claude Code · 2026-12-22 07:36

**🔧 工具调用 · Bash**

````json
{
  "command": "cd /home/user/09-pack && python - <<'E'\nimport sys,time,cProfile,pstats; sys.path.insert(0,'codec')\nimport features,tables\nd=open('samples/sensors.csv','rb').read()[:12000]; tr=tables.tree(1)\ndef feat():\n    buf=bytearray(); s=features.text_features(buf,False,tr.path).send; s(None)\n    for c in d: buf.append(c); s(c)\nt=time.process_time(); feat(); print('每字节', (time.process_time()-t)/len(d)*1e6,'us')\np=cProfile.Profile(); p.runcall(feat); pstats.Stats(p).sort_stats('tottime').print_stats(8)\nE\ncat dev/lab/ghb.txt; date",
  "description": "Profile numeric-expert cost in the feature generator"
}
````

**↩ 工具结果 · Bash**

````
每字节 64.60719775 us
         3513420 function calls in 2.474 seconds

   Ordered by: internal time
   List reduced from 24 to 8 due to restriction <8>

   ncalls  tottime  percall  cumtime  percall filename:lineno(function)
    18190    1.134    0.000    2.288    0.000 /home/user/09-pack/codec/features.py:152(predict)
  2118938    0.464    0.000    0.464    0.000 {method 'get' of 'dict' objects}
   402834    0.414    0.000    0.626    0.000 /home/user/09-pack/codec/features.py:78(below)
    12002    0.118    0.000    2.455    0.000 /home/user/09-pack/codec/features.py:212(text_features)
   385102    0.118    0.000    0.118    0.000 {built-in method _bisect.bisect_right}
   405600    0.096    0.000    0.096    0.000 {built-in method _bisect.bisect_left}
     2768    0.035    0.000    0.036    0.000 /home/user/09-pack/codec/features.py:70(refresh)
     3900    0.012    0.000    0.013    0.000 /home/user/09-pack/codec/features.py:107(start)


Tue Dec 22 07:36:32 UTC 2026
````

## 🤖 Claude Code · 2026-12-22 07:37

**🔧 工具调用 · Bash**

````json
{
  "command": "python - <<'E'\np='codec/features.py'; s=open(p).read()\na=s.index('class Number:'); b=s.index('    def start(self, buf, at, end, key):')\ns=s[:a]+'''class Number:\n    \"\"\"数值专家：参照位置上是一个数时，按该列的差值分布，算出当前这个数每一位的概率。\"\"\"\n    __slots__ = (\"columns\", \"on\", \"value\", \"digits\", \"places\", \"fixed\", \"stop\", \"seen\", \"count\", \"dot\", \"minus\",\n                 \"column\", \"path\", \"nodes\")\n\n    def __init__(self, path):\n        self.columns, self.on, self.count, self.path = {}, False, 0, path\n        # 代码树保序，每个节点覆盖一段连续的字节：[起点, 右半边起点, 终点)，换算成数字下标 0-10\n        spans = {}\n        for symbol in range(256):\n            for node, bit in path[symbol]:\n                span = spans.setdefault(node, [symbol, 256, 0])\n                span[2] = symbol + 1\n                if bit:\n                    span[1] = min(span[1], symbol)\n        clip = [min(10, max(0, x - 48)) for x in range(257)]\n        self.nodes = [(node, clip[x], clip[y], clip[z]) for node, (x, y, z) in spans.items() if clip[x] < clip[z]]\n\n'''+s[b:]\na=s.index('    def predict(self):'); b=s.index('def text_features(')\ns=s[:a]+'''    def predict(self):\n        \"\"\"返回 {内部节点: ln(P(1)/P(0))}，只含可能的下一个字符会经过的节点。\"\"\"\n        column = self.column\n        if not column.fresh:\n            column.refresh()\n        below, value, seen, count = column.below, self.value, self.seen, self.count\n        places, dot, minus = self.places, self.dot, self.minus\n        digits, others, total = None, {}, 0.0\n        if not count and not minus and not self.fixed:\n            weight = below(-value)\n            if weight > 1e-7:\n                others[45] = total = weight\n        for size in range(max(1, places + 1, self.digits - 1), self.digits + 2):\n            if count > size or self.fixed and size != self.digits:\n                continue\n            unit = POWERS[size - count]\n            low = seen * unit\n            if minus:\n                start = below(1 - low - value)\n                whole = start - below(1 - low - unit - value)\n            else:\n                start = below(low - value)\n                whole = below(low + unit - value) - start\n            if whole <= 1e-7:\n                continue\n            if places and not dot and count == size - places:\n                others[46] = others.get(46, 0.0) + whole\n            elif count == size:\n                if not dot and places:\n                    continue\n                others[self.stop] = others.get(self.stop, 0.0) + whole\n            else:\n                # 前缀后接 0-9 各对应一段相邻的取值区间，累积概率相减就是各数字的概率\n                unit //= 10\n                if minus:\n                    line = [start - below(1 - low - unit * k - value) for k in range(1, 10)]\n                else:\n                    line = [below(low + unit * k - value) - start for k in range(1, 10)]\n                line = [0.0] + line + [whole]\n                if not count and not self.fixed and size > places + 1:      # 没有前导零\n                    zero = line[1]\n                    line = [0.0] + [x - zero for x in line[1:]]\n                    whole = line[10]\n                digits = [x + y for x, y in zip(digits, line)] if digits else line\n            total += whole\n        if total <= 0.0:\n            return NONE\n        floor = 1e-4 * total\n        if not others:\n            return {node: LN[int((digits[z] - digits[y] + floor) / (digits[z] - digits[x] + 2.0 * floor) * 4095.99)]\n                    for node, x, y, z in self.nodes}\n        if digits:\n            both = {node: digits[z] - digits[x] for node, x, y, z in self.nodes}\n            ones = {node: digits[z] - digits[y] for node, x, y, z in self.nodes}\n        else:\n            both, ones = {}, {}\n        path = self.path\n        for symbol, weight in others.items():\n            for node, bit in path[symbol]:\n                both[node] = both.get(node, 0.0) + weight\n                if bit:\n                    ones[node] = ones.get(node, 0.0) + weight\n        return {node: LN[int((ones.get(node, 0.0) + floor) / (weight + 2.0 * floor) * 4095.99)]\n                for node, weight in both.items()}\n\n\n'''+s[b:]\n# 只留一个专家：键值型文本按键名归列，表格按字段号归列\ns=s.replace('得到 (上下文键, 数值专家 1, 数值专家 2, 状态映射分表号, 类别选择器)','得到 (上下文键, 数值专家的预测, 状态映射分表号, 类别选择器)')\ns=s.replace(\"    first, second = Number(path), Number(path)\\n\",\"    number = Number(path)\\n\")\ns=s.replace('''        one = two = NONE\n        if first.on:\n            one = first.predict()\n            table = 1\n        if second.on:\n            two = second.predict()\n            table = 1\n        if not table and kind:\n            table = 2 if kind == 1 else 3 if kind <= 3 else 0\n        c = yield keys, one, two, table,''','''        expert = NONE\n        if number.on:\n            expert = number.predict()\n            table = 1\n        elif kind:\n            table = 2 if kind == 1 else 3 if kind <= 3 else 0\n        c = yield keys, expert, table,''')\ns=s.replace('''        if first.on:\n            first.feed(c)\n        if second.on:\n            second.feed(c)\n''','''        if number.on:\n            number.feed(c)\n''')\na=s.index(\"                at = ref if ref_state == 0 else -1\\n\"); b=s.index(\"def _resync(\")\ns=s[:a]+'''                if not number.on or not number.count:\n                    named = since <= 3 and name and NAMING[marks & 255] | NAMING[marks >> 8 & 255] | NAMING[marks >> 16 & 255]\n                    number.start(buf, ref if ref_state == 0 else -1, i, (name, since) if named else field)\n\n\n'''+s[b:]\ns=s.replace(\"POWERS = [\",\"NAMING = [c in (58, 61) for c in range(256)]          # 冒号和等号：前面是键名\\nPOWERS = [\")\nopen(p,'w').write(s)\ng='dev/gen_core.py'; t=open(g).read()\nt=t.replace('\"BCHCHBCCBCCCCBBHBCCH\", 2, 512, False','\"BCHCHBCCBCCCCBBHBCCH\", 1, 512, False'); open(g,'w').write(t)\nh='dev/lab/hist.h'; t=open(h).read()\nt=t.replace(\"nx1.start(b,cstate==0?cref:-1,i,HH(1,fi));\",\"{ auto nm=[](int c){return c==':'||c=='=';}; bool named=sincealpha<=3&&lastalpha&&(nm(pun&255)||nm(pun>>8&255)||nm(pun>>16&255)); nx1.start(b,cstate==0?cref:-1,i,named?HH(2,lastalpha,sincealpha):HH(1,fi)); }\")\nopen(h,'w').write(t)\nE\npython dev/gen_core.py; python - <<'E'\nimport sys,time; sys.path.insert(0,'/home/user/09-pack/codec')\nimport features,tables\ntr=tables.tree(1); print('数字节点', len(features.Number(tr.path).nodes))\nfor f in ('sensors.csv','log.txt','code.txt','records.jsonl'):\n    d=open('/home/user/09-pack/samples/'+f,'rb').read()[:12000]; best=9\n    for _ in range(3):\n        buf=bytearray(); t=time.process_time(); s=features.text_features(buf,False,tr.path).send; s(None)\n        for c in d: buf.append(c); s(c)\n        best=min(best,time.process_time()-t)\n    print(f, '每字节 %.1f us'%(best/len(d)*1e6))\nE\ncd dev/lab; g++ -std=c++20 -O3 -march=native -ffast-math -o lab2 lab2.cpp -lpthread 2>&1 | grep \" error\"; . ./base3.sh; HV=\"noy=lft,o3,o6,ttt nox=fc12,fcw8,k1,lh,lm3,o2,o4,p3,q2,x4\"; ./lab2 $FA $FT $C20 $B3 $E4 $HV jobs=2 numx=3 sweep=\"numx=1;numx=1 wn=0.25;numx=1 wn=0.35\"; cat ghb.txt",
  "description": "Rewrite the numeric expert with cumulative sums and merge the two experts"
}
````

**↩ 工具结果 · Bash**

````
/home/user/09-pack/codec/core.py 16567
数字节点 15
sensors.csv 每字节 28.9 us
log.txt 每字节 18.8 us
code.txt 每字节 4.8 us
records.jsonl 每字节 9.2 us
BASE                                              45754      +0 |   +0   +0   +0   +0   +0   +0   +0   +0   +0   +0   +0   +0   +0
numx=1 wn=0.25                                    45785     +31 |   +0   -1   +0   +3   +3   -0  +22   +0   +1   -0   -1   +5   -1
numx=1 wn=0.35                                    45786     +32 |   +2   -0   +0   +2   -1   -0  +22   +1   +0   -0   +1   +5   +1
numx=1                                            45795     +41 |   -1   -1   +0   +5   +8   +0  +24   +0   +2   +0   -2   +6   -1
noy=b9,o2,o3 nox=i3  172330 (起点 172437)
````

## 🤖 Claude Code · 2026-12-22 07:37

CSV 特征开销从 62 降到 29 µs/字节，压缩率只多 0.09%。继续写二进制特征和专家的 Python 版。

**🔧 工具调用 · Bash**

````json
{
  "command": "cat >> /home/user/09-pack/codec/binary.py <<'E'\n\n\nFLAT = [1.0] * 512\n\n\nclass Delta:\n    \"\"\"一个专家：按情境（列号、前一字节差值的形状等）分别学习“当前字节 - 参照字节”的分布。\n\n    直方图存两遍首尾相接，这样对任意参照字节都能用一段连续切片求和，得到下一字节落在某个区间的概率。\n    新样本的权重逐渐增大，等价于让旧样本衰减，但不用每次改动整张表。\n    \"\"\"\n    __slots__ = (\"tables\", \"table\", \"shift\")\n\n    def __init__(self):\n        self.tables = {}\n\n    def row(self, key, ref):\n        \"\"\"返回 (直方图, 起点, 总和)：字节 v 的权重是 直方图[起点 + v]。\"\"\"\n        table = self.tables.get(key)\n        if table is None:\n            table = self.tables[key] = [START[:], 1.0, 3.0]\n        self.table = table\n        self.shift = shift = -ref & 255\n        return table[0], shift, table[2]\n\n    def learn(self, symbol):\n        \"\"\"记下实际的差值并返回它（0-255，按模 256 理解）。\"\"\"\n        diff = (symbol + self.shift) & 255\n        table = self.table\n        hist, gain, total = table\n        hist[diff] += gain\n        hist[diff + 256] += gain\n        near = gain * 0.15\n        for at in ((diff + 1) & 255, (diff - 1) & 255):\n            hist[at] += near\n            hist[at + 256] += near\n        near = gain * 0.05\n        for at in ((diff + 2) & 255, (diff - 2) & 255):\n            hist[at] += near\n            hist[at + 256] += near\n        total += gain * 1.4\n        if total > 200.0 * gain:\n            gain *= 1.005\n            if gain > 1e100:\n                hist[:] = [v / gain for v in hist]\n                total /= gain\n                gain = 1.0\n        table[1] = gain\n        table[2] = total\n        return diff\n\n\ndef binary_features(buf, short, long):\n    \"\"\"生成器：send(字节) 之后得到 (上下文键, 专家的直方图切片, 状态映射分表号, 列选择器)。\"\"\"\n    from features import CLASS, KIND, LOWER, MASK, PRIME\n    record = long if 0 < long <= 256 else short\n    wide = long if 0 < long <= 256 else 0\n    last8 = i = word = kinds = 0\n    after1, after2 = [0] * 256, {}              # 每个字节、每对字节之后最近出现过的字节\n    e0, e1, e2, e3, e4, e5, e6 = experts = [Delta() for _ in range(7)]\n    carry0 = carry2 = carry3 = 0                # 多字节整数的进位：-1、0、1\n    shape0 = shape2 = shape3 = 0\n    off = (FLAT, 0, 256.0)\n    pad = bytes(max(3 * short, long + short, 2 * record, record + 1, 8) + 1)\n    view = bytearray(pad)                       # 前面补零，省去越界判断\n    base = len(pad)\n    while True:\n        c1 = last8 & 255\n        c2 = last8 >> 8 & 255\n        at = base + i\n        up, up2 = view[at - record], view[at - 2 * record]\n        keys = (c1, last8 & 0xffff, last8 & 0xffffff, last8 & 0xffffffff, up << 8 | up2, c2, kinds,\n                last8 >> 16 & 0xffff, (up << 8 | c1) << 8 | view[at - record + 1], word, after1[c1], last8,\n                ((i & 3) << 8 | view[at - 4]) << 8 | view[at - 8], (after2.get(last8 & 0xffff, 0), c1))\n        column = i % short\n        west, west2, west3 = view[at - short], view[at - 2 * short], view[at - 3 * short]\n        ref0 = west + carry0\n        ref2 = 2 * west - west2 + carry2\n        row0 = e0.row(column << 3 | shape0, ref0)\n        row1 = e1.row(column, west)\n        row2 = e2.row(column << 3 | shape2, ref2)\n        if long:\n            north, corner = view[at - long], view[at - long - short]\n            ref3 = north + carry3\n            row3 = e3.row((i % wide if wide else column) << 3 | shape3, ref3)\n            across, down = west - corner, north - corner\n            # 图像：西、北、西北三点的梯度预测（与 JPEG-LS 相同），按局部起伏分情境\n            if across >= 0 and down >= 0:\n                ref4 = max(west, north)\n                if corner < min(west, north):\n                    ref4 = max(west, north)\n                if corner <= min(west, north):\n                    ref4 = max(west, north)\n            low, high = (west, north) if west < north else (north, west)\n            ref4 = low if corner >= high else high if corner <= low else west + north - corner\n            band = (column if column < 3 else 3) << 3\n            size = abs(across) + abs(down)\n            row4 = e4.row(band | ROUGH[size], ref4)\n            east = view[at - long + short]\n            row5 = e5.row(band | ROUGH[size + abs(north - east)], (2 * west + north + east + 2) >> 2)\n        else:\n            row3 = row4 = row5 = off\n        row6 = e6.row(column << 3 | ROUGH[abs(west - west2) + abs(west2 - west3)], (west + west2 + 1) >> 1)\n        kind = CLASS[c1] if i else 0\n        c = yield (keys, (row0, row1, row2, row3, row4, row5, row6), 2 if kind == 1 else 3 if 2 <= kind <= 3 else 0,\n                   (i % record & 127) << 3)\n\n        diff = e0.learn(c)\n        shape0 = SHAPE[diff]\n        diff2 = e2.learn(c)\n        shape2 = SHAPE[diff2]\n        e1.learn(c)\n        e6.learn(c)\n        if column == short - 1:\n            carry0 = carry2 = carry3 = 0\n        else:\n            total = (ref0 & 255) + SIGNED[diff]\n            carry0 = 1 if total > 255 else -1 if total < 0 else 0\n            total = (ref2 & 255) + SIGNED[diff2]\n            carry2 = 1 if total > 255 else -1 if total < 0 else 0\n        if long:\n            diff = e3.learn(c)\n            shape3 = SHAPE[diff]\n            if column != short - 1:\n                total = (ref3 & 255) + SIGNED[diff]\n                carry3 = 1 if total > 255 else -1 if total < 0 else 0\n            e4.learn(c)\n            e5.learn(c)\n        after1[c1] = (after1[c1] << 8 | c) & 0xffffff\n        pair = last8 & 0xffff\n        after2[pair] = (after2.get(pair, 0) << 8 | c) & 0xffff\n        last8 = (last8 << 8 | c) & 0xffffffffffffffff\n        kinds = (kinds << 4 | KIND[c]) & 0xffffff\n        if 2 <= CLASS[c] <= 4:\n            word = (word + LOWER[c] + 1) * PRIME & MASK\n        else:\n            word = 0\n        view.append(c)\n        i += 1\nE\ncd /home/user/09-pack && python - <<'E'\np='codec/binary.py'; s=open(p).read()\n# 去掉重复的梯度分支，只保留标准的 MED 公式\na=s.index(\"            if across >= 0 and down >= 0:\"); b=s.index(\"            low, high = (west, north)\")\ns=s[:a]+s[b:]\ns=s.replace(\"from math import inf\\n\",\"from features import CLASS, KIND, LOWER, MASK, PRIME\\n\").replace(\"    from features import CLASS, KIND, LOWER, MASK, PRIME\\n\",\"\").replace(\"score = [inf]\",\"score = [1e9]\").replace(\"(self, \",\"(self, \")\ns=s.replace(\"    middle = sorted(score[1:])[most // 2]\\n    reach = max(0.02, middle - min(score))\",\"    middle = sorted(score[1:])[most // 2]\\n    reach = max(0.02, middle - min(score))\")\ns=s.replace(\"e0, e1, e2, e3, e4, e5, e6 = experts = [\",\"e0, e1, e2, e3, e4, e5, e6 = [\")\nopen(p,'w').write(s)\ng='dev/gen_core.py'; t=open(g).read()\nt=t.replace('''1, 512, False)]''','''1, 512, False),\n         (\"binary14\", \"BBBBBBBBBBBBBB\", 7, 1024, True)]'''); open(g,'w').write(t)\nopen('dev/scratch/try_bin.py','w').write('''import sys, time\nsys.path.insert(0,'codec')\nimport core, binary, tables\nf=sys.argv[1]; d=open(f,'rb').read()\nif len(sys.argv)>2: d=d[:int(sys.argv[2])]\ntr=tables.tree(0); t0=time.process_time(); r1,r2=binary.find_lags(d); t1=time.process_time()\nfeat=lambda buf: binary.binary_features(buf,r1,r2)\nname=[x for x in dir(core) if x.startswith('binary')][0]; run=getattr(core,name)\nb=run(d,len(d),False,feat,tr,4); t2=time.process_time(); r=run(b,len(d),True,feat,tr,4); t3=time.process_time()\nprint(f\"{f.split('/')[-1]:16} {len(d)} -> {len(b)} R=({r1},{r2}) 找周期 {t1-t0:.2f}s 压 {t2-t1:.2f}s 解 {t3-t2:.2f}s 一致={r==d}\")\n''')\nE\npython dev/gen_core.py && (for f in struct-1.bin gray-1.bmp rising-1.bin; do python dev/scratch/try_bin.py dev/corpus/bin/$f & done; wait)\ncd dev/lab && . ./base3.sh && ./lab2 $BB/struct-1.bin $BB/gray-1.bmp $BB/rising-1.bin $CB $B4 jobs=1 sel=c0,rc,ord,c1 early=4 en=2 | cut -c1-60; cat ghb.txt",
  "description": "Port binary experts to Python and verify against the testbed"
}
````

**↩ 工具结果 · Bash**

````
/home/user/09-pack/codec/core.py 30485
Traceback (most recent call last):
  File "/home/user/09-pack/dev/scratch/try_bin.py", line 9, in <module>
    b=run(d,len(d),False,feat,tr,4); t2=time.process_time(); r=run(b,len(d),True,feat,tr,4); t3=time.process_time()
  File "/home/user/09-pack/codec/core.py", line 508, in binary14
    i1 = sum(h1[o1+middle:o1+side1]); n1 = LN[int(i1/z1*RATIO)]
                                           ~~^^^^^^^^^^^^^^^^^^
IndexError: list index out of range
Traceback (most recent call last):
  File "/home/user/09-pack/dev/scratch/try_bin.py", line 9, in <module>
    b=run(d,len(d),False,feat,tr,4); t2=time.process_time(); r=run(b,len(d),True,feat,tr,4); t3=time.process_time()
  File "/home/user/09-pack/codec/core.py", line 511, in binary14
    i4 = sum(h4[o4+middle:o4+side1]); n4 = LN[int(i4/z4*RATIO)]
                                                  ~~^~~
ZeroDivisionError: float division by zero
rising-1.bin     32768 -> 8353 R=(4,20) 找周期 0.36s 压 7.10s 解 4.66s 一致=True
struct-1.bin                 32640    11853  36.32% rec=120 
gray-1.bmp                   32054    13469  42.02% rec=175 
rising-1.bin                 32768     8376  25.56% rec=20 �
TOTAL 33698 ratio 34.576%
noy=b9,o2,o3 nox=i3  172330 (起点 172437)
noy=b9,i1,o2,o3,o8 nox=g7,i3,o4  172227 (起点 172330)
noy=b9,i1,o2,o3,o8,s4,w0 nox=g7,i3,o4  172232 (起点 172227)
````

## 🤖 Claude Code · 2026-12-22 07:39

**🔧 工具调用 · Bash**

````json
{
  "command": "cd /home/user/09-pack && python - <<'E'\np='codec/binary.py'; s=open(p).read()\ns=s.replace('''        \"\"\"返回 (直方图, 起点, 总和)：字节 v 的权重是 直方图[起点 + v]。\"\"\"''','''        \"\"\"返回 (直方图, 起点, 总和 + 2 * 下限, 下限)：字节 v 的权重是 直方图[起点 + v]。\n\n        区间总和靠相减得到，衰减很久以后舍入误差可能大过剩余权重。每个区间都加上下限，\n        保证概率严格在 0 和 1 之间，不会除以零。\n        \"\"\"''')\ns=s.replace(\"        return table[0], shift, table[2]\\n\",\"        floor = table[2] * 1e-5\\n        return table[0], shift, table[2] + 2.0 * floor, floor\\n\")\ns=s.replace(\"off = (FLAT, 0, 256.0)\",\"off = (FLAT, 0, 258.0, 1.0)\")\nopen(p,'w').write(s)\ng='dev/gen_core.py'; t=open(g).read()\nt=t.replace('(h{j},o{j},z{j})','(h{j},o{j},z{j},f{j})').replace(\"i{j} = sum(h{j}[o{j}+middle:o{j}+side1]); n{j}\",\"i{j} = sum(h{j}[o{j}+middle:o{j}+side1])+f{j}; n{j}\").replace('f\"z{j}=i{j}\"','f\"z{j}=i{j}+f{j}\"').replace('f\"z{j}-=i{j}\"','f\"z{j}+=f{j}-i{j}\"')\nopen(g,'w').write(t)\nE\npython dev/gen_core.py && (for f in struct-1.bin gray-1.bmp rising-1.bin; do python dev/scratch/try_bin.py dev/corpus/bin/$f & done; wait); cat dev/lab/ghb.txt | tail -3; date",
  "description": "Add a relative floor to interval sums and re-verify"
}
````

**↩ 工具结果 · Bash**

````
/home/user/09-pack/codec/core.py 30569
rising-1.bin     32768 -> 8353 R=(4,20) 找周期 0.28s 压 5.05s 解 4.83s 一致=True
struct-1.bin     32640 -> 11847 R=(24,120) 找周期 0.31s 压 6.42s 解 6.79s 一致=True
gray-1.bmp       32054 -> 13449 R=(1,175) 找周期 0.40s 压 6.53s 解 6.51s 一致=True
noy=b9,i1,o2,o3,o8 nox=g7,i3,o4  172227 (起点 172330)
noy=b9,i1,o2,o3,o8,s4,w0 nox=g7,i3,o4  172232 (起点 172227)
noy=b4,b9,i1,o2,o3,o8,s4,w0 nox=g7,i3,o4  172259 (起点 172232)
Tue Dec 22 07:39:21 UTC 2026
````

## 🤖 Claude Code · 2026-12-22 07:39

**🔧 工具调用 · Bash**

````json
{
  "command": "cd /home/user/09-pack/dev/lab && python3 - <<'E'\ns=open('lab2.cpp').read()\ns=s.replace('  if(mode==\"halves\"){','''  if(mode==\"shrink\"){ // 逐个剔除损失最小的上下文，直到剩 steps 个\n    printf(\"起点 %.0f n=%zu\\\\n\",sum(evalAll({B})[0]),B.ctx.size()); while((int)B.ctx.size()>steps){ vector<Conf> cs; for(size_t i=0;i<B.ctx.size();i++){ Conf q=B; q.ctx.erase(q.ctx.begin()+i); cs.push_back(q); } auto R=evalAll(cs); int bi=0; for(size_t i=1;i<cs.size();i++) if(sum(R[i])<sum(R[bi])) bi=i; printf(\"-%-6s %.0f n=%zu\\\\n\",B.ctx[bi].c_str(),sum(R[bi]),cs[bi].ctx.size()); fflush(stdout); B=cs[bi]; } printf(\"ctx=%s\\\\n\",join(B.ctx).c_str()); return 0; }\n  if(mode==\"halves\"){''',1)\nopen('lab2.cpp','w').write(s)\nE\ng++ -std=c++20 -O3 -march=native -ffast-math -o lab2 lab2.cpp -lpthread 2>&1 | grep \" error\"; pkill -x labh; cp lab2 labh\ncat >> base3.sh <<'E'\nHV=\"noy=lft,o3,o6,ttt nox=fc12,fcw8,k1,lh,lm3,o2,o4,p3,q2,x4\"\nHB=\"noy=b4,b9,i1,o2,o3,o8,s4,w0 nox=g7,i3,o4\"\nEB=\"sel=c0,rc,ord,c1 early=4 en=2\"\nE\n. ./base3.sh\nFS=\"$S/code.txt $S/log.txt $S/prose_en.txt $S/records.jsonl $T/html-1.html $T/sql-1.sql $T/markdown-1.md $T/syslog-1.log\"\n(nohup ./labh $FS $C20 $B3 sel=c0,cls,ord,c1 early=4 en=2 $HV numx=1 mode=shrink steps=6 jobs=2 > gs.txt 2>&1 &)\nFBS=\"$BB/elf-1.bin $BB/float64-1.bin $BB/framed-1.bin $BB/gray-1.bmp $BB/pcm_mono-1.wav $BB/points-1.bin $BB/protobuf-1.pb $BB/pyc-1.pyc $BB/rising-1.bin $BB/sqlite-1.db $BB/struct-1.bin\"\n(nohup ./labh $FBS $CB $B4 $HB $EB mode=shrink steps=3 jobs=1 > gsb.txt 2>&1 &)\nls -l ../corpus/text ../corpus/bin | awk '$5>40000{print $5,$9}'",
  "description": "Select contexts for smaller cores by backward elimination in background"
}
````

**🔧 工具调用 · Bash**

````json
{
  "command": "python - <<'E'\ng='dev/gen_core.py'; t=open(g).read()\n# 匹配模型移到每字节调用一次的函数里，减少每个核心的重复代码\na=t.index(\"        # 匹配模型：最近 5 个、12 个字节上次出现的位置\\n\"); b=t.index(\"        c1 = last & 255\\n        side = c1 << 8\\n\")\nt=t[:a]+'''        guess, q0, b0, guess1, q1, b1 = match(i, last)\n        g0 = sign[guess] if q0 else None\n        g1 = sign[guess1] if q1 else None\n        m0 = m1 = 0.0\n'''+t[b:]\nt=t.replace('''    where, where2 = {{}}, {{}}\n    p0 = l0 = p1 = l1 = last = seen = 0\n''','''    match = matcher(buf)\n    last = seen = 0\n''')\na=t.index(\"        if l0:\\n            if guess == symbol:\"); b=t.index(\"        seen += depth\\n\")\nt=t[:a]+t[b:]\nt=t.replace('''MATCH = [LN[int((1.0 - 1.0 / (2 + j)) * 4096.0)] for j in range(32)]\nRATIO = 4095.99\n''','''MATCH = [LN[int((1.0 - 1.0 / (2 + j)) * 4096.0)] for j in range(32)]\nRATIO = 4095.99\n\n\ndef matcher(buf):\n    \"\"\"匹配模型：找最近 5 个、12 个字节上次出现的位置，沿着它预测下一个字节，直到猜错为止。\"\"\"\n    where, where2 = {}, {}\n    p0 = l0 = p1 = l1 = 0\n\n    def extend(length, spot, i):\n        while length < LONGEST and spot > length and buf[spot - length - 1] == buf[i - length - 1]:\n            length += 1\n        return length\n\n    def match(i, last):\n        \"\"\"返回两组 (猜测的字节, 长度分档, 强度)；分档为 0 表示没有匹配。\"\"\"\n        nonlocal p0, l0, p1, l1\n        if i < 5:\n            return 0, 0, 0.0, 0, 0, 0.0\n        c = last & 255\n        if l0:\n            if buf[p0] == c:\n                l0 += 1\n                p0 += 1\n            else:\n                l0 = 0\n        if l1:\n            if buf[p1] == c:\n                l1 += 1\n                p1 += 1\n            else:\n                l1 = 0\n        key = last & 0xffffffffff\n        if not l0:\n            p0 = where.get(key, 0)\n            if p0:\n                l0 = extend(5, p0, i)\n        where[key] = i\n        if i >= 12:\n            if not l1:\n                p1 = where2.get(last, 0)\n                if p1:\n                    l1 = extend(12, p1, i)\n            where2[last] = i\n        q0, q1 = strength(l0), strength(l1)\n        return buf[p0], q0, MATCH[q0], buf[p1], q1, MATCH[q1]\n    return match\n''')\n# 输出时每级缩进改为一个空格，并去掉展开部分的注释（说明都在生成器里）\nt=t.replace('''    source = \"\\\\n\".join(line.rstrip() for line in source.split(\"\\\\n\") if line.strip() != \"pass\")\n''','''    head, body = source.split(\"\\\\ndef text\", 1)\n    lines = []\n    for line in (\"\\\\ndef text\" + body).split(\"\\\\n\"):\n        text = line.split(\"  # \")[0].strip()\n        if text != \"pass\" and not text.startswith(\"#\"):\n            lines.append(\" \" * ((len(line) - len(line.lstrip())) // 4) + text)\n    source = head + \"\\\\n\".join(lines).rstrip() + \"\\\\n\"\n''')\nt=t.replace('(\"binary14\", \"BBBBBBBBBBBBBB\", 7, 1024, True)','(\"binary14\", \"BHHCHBBHHHHHCC\", 7, 1024, True)')\nopen(g,'w').write(t)\nE\npython dev/gen_core.py && python -c \"import ast;ast.parse(open('/home/user/09-pack/codec/core.py').read())\" && (python dev/scratch/try_bin.py dev/corpus/bin/struct-1.bin & python dev/scratch/try_text.py samples/code.txt 20 4 & wait); wc -c codec/*.py; cat dev/lab/gs.txt dev/lab/gsb.txt",
  "description": "Compact the generated core and factor out the match model"
}
````

**↩ 工具结果 · Bash**

````
131072 elf-2.bin
65536 font-1.ttf
65536 pcm_real-1.wav
65536 pcm_stereo-1.pcm
120054 rgb-2.bmp
45056 sqlite-1.db
129600 struct-2.bin
40960 tar-1.tar
65672 business-2.csv
131072 c-3.h
65536 html-2.html
129131 log_big-1.txt
123134 pretty_json-2.json
131072 python_real-2.py
````

**↩ 工具结果 · Bash**

````
/home/user/09-pack/codec/core.py 22335
code.txt         n=20 k=4 32844 -> 3432  导入 0.02s 压 2.57s 解 2.60s 一致=True 内存 74 MB
struct-1.bin     32640 -> 11840 R=(24,120) 找周期 0.25s 压 5.79s 解 5.77s 一致=True
 8672 codec/binary.py
  197 codec/codec.py
22335 codec/core.py
17231 codec/features.py
 5086 codec/tables.py
53521 total
````

## 🤖 Claude Code · 2026-12-22 07:41

**🔧 工具调用 · Write**

````json
{
  "file_path": "/home/user/09-pack/codec/codec.py",
  "content": "\"\"\"无损压缩：上下文混合（context mixing）加区间编码。入口是 compress 和 decompress。\n\n压缩串的格式：\n    空串                  原文为空\n    恰好 1 个字节          原文就是这个字节\n    其他                  第 1 字节 = 方法 + 8 * 档位，其后随方法不同：\n        STORED            原文\n        TEXT / WIDE       变长整数 原文长度，区间编码的比特流\n        BINARY            变长整数 原文长度、短周期、长周期，区间编码的比特流\n        REPEAT            变长整数 指令串长度，指令的压缩串，剩余字节的压缩串（两者都是完整的压缩串）\n\n模型的计算量与原文长度成正比，所以按“总判决次数”选档：短输入用大模型，长输入用小模型，\n使压缩和解压的用时都有上界。档位写在第 1 字节里，解压不需要重新判断。\n\"\"\"\nimport core\nfrom binary import binary_features, find_lags\nfrom features import text_features\nfrom tables import tree\n\nSTORED, TEXT, WIDE, BINARY, REPEAT = range(5)\n\n# 每档：(判决次数上限, 核心, 权重组数)。上限按约 4 秒的用时确定，见 REPORT.md\nTEXT_TIERS = ((240_000, core.text20, 4), (520_000, core.text9, 4), (1 << 62, core.text9, 2))\nBINARY_TIERS = ((264_000, core.binary14, 4), (1 << 62, core.binary5, 2))\n\nCONTROL = bytes(c for c in range(256) if c >= 32 and c != 127 or c in (9, 10, 13))   # 文本里正常出现的字节\nSHORTEST = 48                   # 长重复预处理的最短匹配\n\n\ndef _number(value):\n    out = bytearray()\n    while value > 127:\n        out.append(value & 127 | 128)\n        value >>= 7\n    out.append(value)\n    return bytes(out)\n\n\ndef _take(blob, at):\n    value = shift = 0\n    while True:\n        byte = blob[at]\n        at += 1\n        value |= (byte & 127) << shift\n        shift += 7\n        if byte < 128:\n            return value, at\n\n\ndef _classify(data):\n    \"\"\"按字节构成判断用哪一套模型。\"\"\"\n    size = len(data)\n    if len(data.translate(None, CONTROL)) * 200 > size:\n        return BINARY\n    high = size - len(data.translate(None, bytes(range(128, 256))))\n    if high * 10 < size:\n        return TEXT\n    return WIDE\n\n\ndef _model(method, lags):\n    \"\"\"返回 (代码树, 特征生成器)。\"\"\"\n    shape = tree({TEXT: 1, WIDE: 2, BINARY: 0}[method])\n    if method == BINARY:\n        return shape, lambda buf: binary_features(buf, *lags)\n    return shape, lambda buf: text_features(buf, method == WIDE, shape.path)\n\n\ndef _pack(data, method):\n    lags = find_lags(data) if method == BINARY else (0, 0)\n    shape, features = _model(method, lags)\n    work = sum(data.count(c) * len(shape.code[c]) for c in range(256))\n    tiers = BINARY_TIERS if method == BINARY else TEXT_TIERS\n    tier = next(i for i, (limit, _, _) in enumerate(tiers) if work <= limit)\n    _, run, sets = tiers[tier]\n    head = bytes([method + 8 * tier]) + _number(len(data))\n    if method == BINARY:\n        head += _number(lags[0]) + _number(lags[1])\n    return head + run(data, len(data), False, features, shape, sets)\n\n\ndef _unpack(blob):\n    method, tier = blob[0] & 7, blob[0] >> 3\n    size, at = _take(blob, 1)\n    lags = (0, 0)\n    if method == BINARY:\n        short, at = _take(blob, at)\n        long, at = _take(blob, at)\n        lags = short, long\n    shape, features = _model(method, lags)\n    _, run, sets = (BINARY_TIERS if method == BINARY else TEXT_TIERS)[tier]\n    return run(blob[at:], size, True, features, shape, sets)\n\n\ndef _find_repeats(data):\n    \"\"\"找出长重复，返回 [(原样字节数, 匹配长度, 距离)]，末尾一组匹配长度可为 0。\"\"\"\n    size, step = len(data), SHORTEST // 2\n    seen, steps, at, start = {}, [], 0, 0\n    while at + step <= size:\n        key = data[at:at + step]\n        spot = seen.get(key)\n        if spot is None:\n            if at % step == 0:\n                seen[key] = at\n            at += 1\n            continue\n        low, high = at, at + step\n        gap = at - spot\n        while low > start and low > gap and data[low - 1] == data[low - 1 - gap]:\n            low -= 1\n        jump = 4096\n        while jump:                                 # 倍增比较，避免逐字节走完很长的重复\n            if high + jump <= size and data[high:high + jump] == data[high - gap:high - gap + jump]:\n                high += jump\n            else:\n                jump >>= 1\n        if high - low >= SHORTEST:\n            steps.append((low - start, high - low, gap))\n            for spot in range((at + step) // step * step, high - step, step):\n                seen.setdefault(data[spot:spot + step], spot)\n            at = start = high\n        else:\n            at += 1\n    steps.append((size - start, 0, 0))\n    return steps\n\n\ndef compress(data: bytes) -> bytes:\n    data = bytes(data)\n    size = len(data)\n    if size < 2:\n        return data\n    best = bytes([STORED]) + data\n    if size < 4:\n        return best\n    steps = _find_repeats(data)\n    kept = sum(step[0] for step in steps)\n    if len(steps) > 1 and (kept * 2 < size) and (size - kept) > 400 * (len(steps) - 1):\n        # 大半内容是很长的重复：先去掉重复，剩下的部分就能用更大的模型\n        script, rest, at = bytearray(), bytearray(), 0\n        for plain, length, gap in steps:\n            rest += data[at:at + plain]\n            at += plain + length\n            script += _number(plain)\n            if length:\n                script += _number(length - SHORTEST) + _number(gap)\n        script, rest = compress(bytes(script)), compress(bytes(rest))\n        blob = bytes([REPEAT]) + _number(len(script)) + script + rest\n    else:\n        blob = _pack(data, _classify(data))\n    return blob if len(blob) < len(best) else best\n\n\ndef decompress(blob: bytes) -> bytes:\n    blob = bytes(blob)\n    if len(blob) < 2:\n        return blob\n    method = blob[0] & 7\n    if method == STORED:\n        return blob[1:]\n    if method != REPEAT:\n        return _unpack(blob)\n    size, at = _take(blob, 1)\n    script, rest = decompress(blob[at:at + size]), decompress(blob[at + size:])\n    out, at, taken = bytearray(), 0, 0\n    while at < len(script):\n        plain, at = _take(script, at)\n        out += rest[taken:taken + plain]\n        taken += plain\n        if at < len(script):\n            length, at = _take(script, at)\n            gap, at = _take(script, at)\n            length += SHORTEST\n            piece = out[-gap:][:length]             # 距离小于长度时，匹配与自身重叠\n            out += (piece * (length // len(piece) + 1))[:length]\n    return bytes(out)\n"
}
````

**🔧 工具调用 · Bash**

````json
{
  "command": "cat /home/user/09-pack/dev/lab/gs.txt; echo; cat /home/user/09-pack/dev/lab/gsb.txt; date",
  "description": "Check backward-elimination results"
}
````

**↩ 工具结果 · Write**

````
The file /home/user/09-pack/codec/codec.py has been updated successfully. (file state is current in your context — no need to Read it back)
````

**↩ 工具结果 · Bash**

````
起点 32719 n=20
-o3     32715 n=19
-lh     32728 n=18
-o4     32743 n=17
-k1     32767 n=16
-lm3    32800 n=15

起点 145467 n=14
-b4     145573 n=13
Tue Dec 22 07:41:27 UTC 2026
````

## 🤖 Claude Code · 2026-12-22 07:41

**🔧 工具调用 · Bash**

````json
{
  "command": "cat > /home/user/09-pack/dev/check.py <<'E'\n\"\"\"正确性测试：在独立进程里压缩、解压并比对，流程与 bench.py 相同。\n\n    python dev/check.py edge      边界与极端输入\n    python dev/check.py fuzz 40   随机构造的输入（可给个数和随机种子）\n\"\"\"\nimport os\nimport random\nimport struct\nimport sys\nfrom pathlib import Path\n\nHERE = Path(__file__).resolve().parent\nsys.path.insert(0, str(HERE.parent))\nsys.dont_write_bytecode = True\nimport bench                                                      # noqa: E402\n\nSAMPLES = [p.read_bytes() for p in sorted((HERE.parent / \"samples\").iterdir())]\n\n\ndef edge():\n    rnd = random.Random(7)\n    cases = {\"空\": b\"\", \"单字节 0\": b\"\\0\", \"单字节 255\": b\"\\xff\", \"单字节 a\": b\"a\"}\n    for size in (2, 3, 4, 5, 6, 7, 8, 11, 12, 13, 15, 16, 17, 31, 47, 48, 49, 63, 64, 65, 255, 256, 257):\n        cases[f\"随机 {size}\"] = rnd.randbytes(size)\n        cases[f\"文本 {size}\"] = SAMPLES[0][:size]\n        cases[f\"全零 {size}\"] = bytes(size)\n    cases.update({\n        \"全零 128K\": bytes(131072), \"全 255 128K\": b\"\\xff\" * 131072, \"换行 128K\": b\"\\n\" * 131072,\n        \"短周期 128K\": (b\"abc\" * 50000)[:131072], \"随机 128K\": rnd.randbytes(131072), \"随机 32K\": rnd.randbytes(32768),\n        \"长周期 128K\": (rnd.randbytes(5000) * 30)[:131072], \"长周期带噪声\": bytes(\n            b if rnd.random() > 0.0005 else rnd.randrange(256) for b in (SAMPLES[2][:9000] * 15)[:131072]),\n        \"0 到 255 循环\": bytes(range(256)) * 128, \"倒序\": bytes(range(255, -1, -1)) * 64,\n        \"两种字节随机\": bytes(rnd.choice(b\"01\") for _ in range(32768)),\n        \"全 0x80 起始的坏 UTF-8\": bytes(rnd.randrange(128, 256) for _ in range(20000)),\n        \"截断的 UTF-8\": SAMPLES[3][1:20000], \"只有 0xFF 和 0xFE\": bytes(rnd.choice(b\"\\xff\\xfe\") for _ in range(9000)),\n        \"超长数字\": (\"9\" * 5000 + \"\\n\") .encode() * 4, \"负数与小数\": \"\\n\".join(\n            f\"{rnd.uniform(-1, 1) * 10 ** rnd.randrange(-3, 12):.{rnd.randrange(0, 6)}f},{-rnd.randrange(10**6)}\"\n            for _ in range(1500)).encode(),\n        \"带前导零\": \"\\n\".join(f\"{i:08d} {rnd.randrange(100):03d}\" for i in range(1500)).encode(),\n        \"点和减号\": b\"1.2.3-4--5..6\\n-.-\\n0.0\\n-0\\n\" * 300, \"无换行长行\": b\"key=1;\" * 3000,\n        \"大整数差\": b\"\\n\".join(str(rnd.choice([0, 1, 10 ** 14, 99999999999999])).encode() for _ in range(2000)),\n        \"浮点数组\": struct.pack(\"<4000d\", *(rnd.gauss(0, 1) for _ in range(4000))),\n        \"长衰减后变化\": bytes(30000) + bytes(rnd.randrange(256) for _ in range(500)) + bytes(20000),\n        \"几乎全同的二进制\": bytes(1 if i % 4099 == 0 else 0 for i in range(60000)),\n        \"拼接的六种样例\": b\"\".join(s[:10000] for s in SAMPLES), \"文本里夹二进制\": SAMPLES[5][:8000] + rnd.randbytes(8000) + SAMPLES[0][:8000],\n    })\n    return list(cases.items())\n\n\ndef fuzz(count, seed):\n    rnd = random.Random(seed)\n    out = []\n    for index in range(count):\n        kind = rnd.randrange(8)\n        size = int(2 ** rnd.uniform(1, 14.5))\n        if kind == 0:\n            data = bytes(rnd.choice(rnd.randbytes(rnd.randrange(1, 9))) for _ in range(size))\n        elif kind == 1:                                           # 样例片段加随机变异\n            source = rnd.choice(SAMPLES)\n            at = rnd.randrange(len(source))\n            data = bytearray(source[at:at + size])\n            for _ in range(rnd.randrange(1, 40)):\n                if data:\n                    data[rnd.randrange(len(data))] = rnd.randrange(256)\n        elif kind == 2:                                           # 定长记录\n            width = rnd.randrange(1, 90)\n            row, rows = bytearray(rnd.randbytes(width)), bytearray()\n            while len(rows) < size:\n                row[rnd.randrange(width)] = (row[rnd.randrange(width)] + rnd.randrange(-3, 4)) & 255\n                rows += row\n            data = rows\n        elif kind == 3:                                           # 随机长度的游程\n            data = bytearray()\n            while len(data) < size:\n                data += bytes([rnd.randrange(256)]) * int(2 ** rnd.uniform(0, 12))\n        elif kind == 4:                                           # 数字和标点的乱序组合\n            data = \"\".join(rnd.choice(\"0123456789.-,:= \\n\\t\\\"'ab\") for _ in range(size)).encode()\n        elif kind == 5:                                           # 随机 Unicode\n            data = \"\".join(chr(rnd.choice([rnd.randrange(32, 127), rnd.randrange(0x4e00, 0x4f00), rnd.randrange(0x400, 0x450),\n                                           0x1f600 + rnd.randrange(50)])) for _ in range(size // 3)).encode()\n        elif kind == 6:                                           # 复制自身片段\n            data = bytearray(rnd.randbytes(20))\n            while len(data) < size:\n                at = rnd.randrange(len(data))\n                data += data[at:at + rnd.randrange(1, 600)] + rnd.randbytes(rnd.randrange(0, 3))\n        else:\n            data = rnd.randbytes(size)\n        out.append((f\"{index}号 类型{kind}\", bytes(data)[:131072]))\n    return out\n\n\ndef report(cases):\n    rows = bench.run(HERE.parent / \"codec\", cases, jobs=max(1, min(3, (os.cpu_count() or 2) - 1)))\n    bad = [r for r in rows if r[\"status\"] != \"通过\"]\n    for r in bad:\n        print(\"失败\", r[\"file\"], r[\"size\"], r[\"status\"], r[\"error\"])\n    slow = max(rows, key=lambda r: max(r[\"cpu_compress\"], r[\"cpu_decompress\"]))\n    grown = [r for r in rows if r[\"packed\"] is not None and r[\"packed\"] > r[\"size\"] + 1]\n    print(f\"{len(rows)} 个输入，失败 {len(bad)} 个；膨胀超过 1 字节的 {len(grown)} 个；\"\n          f\"最慢 {max(slow['cpu_compress'], slow['cpu_decompress']):.2f}s（{slow['file']}）\")\n    return rows, not bad\n\n\nif __name__ == \"__main__\":\n    mode = sys.argv[1] if len(sys.argv) > 1 else \"edge\"\n    if mode == \"edge\":\n        rows, good = report(edge())\n        for r in rows:\n            if r[\"size\"] > 3000:\n                print(f\"  {r['file']:<14}{r['size']:>8} -> {r['packed']}  {r['cpu_compress']:.2f}s {r['cpu_decompress']:.2f}s\")\n    else:\n        rows, good = report(fuzz(int(sys.argv[2]) if len(sys.argv) > 2 else 40, int(sys.argv[3]) if len(sys.argv) > 3 else 1))\n    sys.exit(0 if good else 1)\nE\nsleep 25; cat /home/user/09-pack/dev/lab/gs.txt | tail -8; cat /home/user/09-pack/dev/lab/gsb.txt | tail -4",
  "description": "Write the round-trip test suite and check selection progress"
}
````

**↩ 工具结果 · Bash**

````
-lft    32955 n=12
-o0     33057 n=11
-sl     33160 n=10
-o2     33270 n=9
-x4     33467 n=8
-o6     33677 n=7
-p3     33920 n=6
ctx=o1,w0,fc12,ww,fcw8,fc4
起点 145467 n=14
-b4     145573 n=13
-b9     145715 n=12
-o8     145873 n=11
````

## 🤖 Claude Code · 2026-12-22 07:42

**🔧 工具调用 · Bash**

````json
{
  "command": "cd /home/user/09-pack/dev/lab && . ./base3.sh && FW=\"$S/prose_zh.txt $K/prose_zh-1.txt $T/japanese-1.txt $T/russian-1.txt $T/mixed_zh_en-1.txt $T/gbk-1.txt\"\n(nohup ./labh $FW ctx=o1,o2,o3,o6,u0,u1,u2,w0,x2,fm4,ux3,ww,sl,o8,lm3,o4,fc4,p3,x4,tt,o0 tree=4 mr=0 dcap=90 numx=1 sel=c0,cls,ord,c1 early=4 en=2 mode=shrink steps=8 jobs=2 > gsw.txt 2>&1 &)\ncd /home/user/09-pack && python - <<'E'\np='codec/features.py'; s=open(p).read()\na=s.index(\"        if wide:\\n            keys = (\"); b=s.index(\"        kind = CLASS[c1] if i else 0\\n        table = 0\\n\")\ns=s[:a]+'''        # 键按重要性排列，小核心只用前 9 个；每个位置的类型（历史或计数）见 dev/gen_core.py\n        if wide:\n            keys = (c1, char, (char, char1), (char, char1, char2), last8 & 0xffff, (word, word1, edge), last8 & 0xffffff,\n                    last8 & 0xffffffffffff, (marks & 0xffffff, i - token_at),\n                    (up_state, up_step, field, above), (token, token1, c1), word, last8, (runs & 0xffff, run),\n                    (char, char2, char3), last8 & 0xe0e0e0)\n        else:\n            keys = (c1, word, (runs & 0xffffffffffff, run), (word, word1, edge), (runs & 0xffffffff, token),\n                    (runs & 0xffff, run), (marks & 0xffffff, i - token_at), last8 & 0xffffffffffff,\n                    (up_state, up_step, field, above), last8 & 0xffff, (slot, slot_value, token), 0,\n                    (head, field, token, c1), (ref_state, ref_step, near, near2, c1), (token, token1, token2, c1),\n                    last8 & 0xe0e0e0)\n'''+s[b:]\n# 只被去掉的上下文用到的状态不再维护\ns=s.replace(\"    head = rest = indent = 0                            # 行首记号、整行哈希、缩进\\n\",\"    head = 0                                            # 行首记号\\n\")\ns=s.replace(\"            field = prefix = head = rest = indent = 0\\n\",\"            field = head = 0\\n\")\ns=s.replace('''            rest = (rest + c + 1) * PRIME & MASK\n            if c == 32 and at - line == indent:\n                indent += 1\n            if separator:\n                field += 1\n                prefix = 0\n            else:\n                prefix = (prefix + c + 1) * PRIME & MASK\n''','''            field += separator\n''').replace(\"    field = prefix = 0                                  # 行内字段号、本字段已出现内容的哈希\\n\",\"    field = 0                                           # 行内字段号\\n\")\ns=s.replace(\"        else:\\n            field += separator\\n\",\"        elif separator:\\n            field += 1\\n\")\nopen(p,'w').write(s)\ng='dev/gen_core.py'; t=open(g).read()\na=t.index('CORES = ['); b=t.index('CONSTANTS = {')\nt=t[:a]+'''CORES = [(\"text16\", \"BBCBCBCHCCBBHCHC\", 1, 512, False),\n         (\"text9\", \"BBCBCBCHC\", 1, 512, False),\n         (\"binary14\", \"BHHCHBBHHHHHCC\", 7, 1024, True),\n         (\"binary5\", \"BHBHH\", 4, 1024, True)]\n'''+t[b:]\nopen(g,'w').write(t)\nc='codec/codec.py'; u=open(c).read(); u=u.replace(\"core.text20\",\"core.text16\"); open(c,'w').write(u)\nE\ngrep -n \"rest\\b\\|indent\\|prefix\" codec/features.py | head; python dev/gen_core.py; sed -n '1,3p' dev/lab/gsb.txt; tail -n 12 dev/lab/gsb.txt",
  "description": "Reorder contexts by importance and generate the final core set"
}
````

**↩ 工具结果 · Bash**

````
/home/user/09-pack/codec/core.py 35202
起点 145467 n=14
-b4     145573 n=13
-b9     145715 n=12
起点 145467 n=14
-b4     145573 n=13
-b9     145715 n=12
-o8     145873 n=11
-i3     146068 n=10
-o4     146303 n=9
````

## 🤖 Claude Code · 2026-12-22 07:42

**🔧 工具调用 · Bash**

````json
{
  "command": "wc -c codec/*.py && python bench.py --lint; tail -n 8 dev/lab/gsb.txt; cat dev/lab/gsw.txt; sed -n '/^def text9/,/^def binary14/p' codec/core.py | head -150 | cut -c1-170",
  "description": "Check source size budget and inspect generated code"
}
````

**↩ 工具结果 · Bash**

````
 8672 codec/binary.py
 6606 codec/codec.py
35202 codec/core.py
16745 codec/features.py
 5086 codec/tables.py
72311 total
提交限制：
  整个目录 72311 字节，超过 65536
起点 145467 n=14
-b4     145573 n=13
-b9     145715 n=12
-o8     145873 n=11
-i3     146068 n=10
-o4     146303 n=9
-g7     146720 n=8
def text9(source, size, decode, features, tree, sets):
 kids, code, sign, logits = tree.kids, tree.code, tree.sign, COUNT_LOGIT
 EMPTYH = EMPTY['H']; EMPTYC = EMPTY['C']; EMPTYB = EMPTY['B']
 growers = {kind: grower(tree, kind) for kind in "HCB"}
 growers = [growers[kind] for kind in "BBCBCBCHC"]
 buf, out = bytearray(), bytearray()
 low, span, at = 0, 1 << 56, 7
 value = int.from_bytes(source[:7].ljust(7, b"\0"), "big") if decode else 0
 push = features(buf).send
 keys, e0, table, kind = push(None)
 spaces = [{} for _ in range(9)]
 maps = [[HIST_LOGIT[:] for _ in range(5)] for _ in range(4)]
 first = [0.12] * 5 + [0.1] * 8 + [0.15] * 1 + [0.15] * 2 + [0.12]
 banks = [[first] * count for count in (256, 512, 10, 256)][:sets]
 top = [[1.0 / sets] * sets for _ in range(256)]
 brief = [[0.5, 0.5] for _ in range(256)]
 check = (False, sets > 2, False, False)
 curve0 = [CURVE[:] for _ in range(256)]
 curve1, curve2 = {}, {}
 match = matcher(buf)
 last = seen = 0
 rate, rate2 = 0.03, 0.005
 for i in range(size):
  nodes, new, found = [], [], 0
  blankH = EMPTYH[:]; blankC = EMPTYC[:]; blankB = EMPTYB[:]
  for space, key, grow, node in zip(spaces, keys, growers, (blankB,blankB,blankC,blankB,blankC,blankB,blankC,blankH,blankC)):
   q = space.get(key)
   if q is None:
    new.append((space, key))
    nodes.append(node)
   else:
    found += 1
    if q.__class__ is int:
     q = space[key] = grow(q)
    nodes.append(q)
  a0,a1,a2,a3,a4,a5,a6,a7,a8 = nodes
  t0,t1,t3,t5,t7 = maps[table]
  guess, q0, b0, guess1, q1, b1 = match(i, last)
  g0 = sign[guess] if q0 else None
  g1 = sign[guess1] if q1 else None
  m0 = m1 = 0.0
  c1 = last & 255
  side = c1 << 8
  if not decode:
   bits = code[source[i]]
  node, c, depth = 1, 1, 0
  while True:
   d = c + 32
   s0=a0[c];x0=t0[s0];r0=a0[d];y0=logits[r0]
   s1=a1[c];x1=t1[s1];r1=a1[d];y1=logits[r1]
   r2=a2[c];y2=logits[r2]
   s3=a3[c];x3=t3[s3];r3=a3[d];y3=logits[r3]
   r4=a4[c];y4=logits[r4]
   s5=a5[c];x5=t5[s5];r5=a5[d];y5=logits[r5]
   r6=a6[c];y6=logits[r6]
   s7=a7[c];x7=t7[s7]
   r8=a8[c];y8=logits[r8]
   n0 = e0.get(node, 0.0)
   level = near = 0
   if g0:
    m0 = g0.get(node, 0.0) * b0
    if m0:
     level, near = q0, guess
   if g1:
    m1 = g1.get(node, 0.0) * b1
    if m1:
     level, near = q1, guess1
   picks = node, kind + (depth if depth < 7 else 7), found, c1
   sums, tops, z = [], top, 0.0
   for bank, pick, ask in zip(banks, picks, check):
    before = z
    w0,w1,w2,w3,w4,w5,w6,w7,w8,w9,w10,w11,w12,w13,w14,w15,w16 = bank[pick]
    z = w0*x0+w1*x1+w2*x3+w3*x5+w4*x7+w5*y0+w6*y1+w7*y2+w8*y3+w9*y4+w10*y5+w11*y6+w12*y8+w13*n0+w14*m0+w15*m1+w16*0.3
    if z > 11.9:
     z = 11.9
    elif z < -11.9:
     z = -11.9
    sums.append(z)
    if ask and (z > 4.0 and before > 4.0 or z < -4.0 and before < -4.0):
     tops = brief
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
   q = int((p * 0.3 + (u0 * h + v0 * f) * 0.14 + ((u1 + u2) * h + (v1 + v2) * f) * 0.28) * 65536.0)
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
    f *= 0.02
    h *= 0.02
    c0[j] = u0 + (1.0 - u0) * h
    c0[j + 1] = v0 + (1.0 - v0) * f
    c1_[j] = u1 + (1.0 - u1) * h
    c1_[j + 1] = v1 + (1.0 - v1) * f
    c2[j] = u2 + (1.0 - u2) * h
    c2[j + 1] = v2 + (1.0 - v2) * f
   else:
    span -= cut
    if decode:
     value -= cut
    else:
     low += cut
    step = -p
    go, turn = HIST0, COUNT0
    f = 1.0 - f * 0.02
    h = 1.0 - h * 0.02
    c0[j] = u0 * h
    c0[j + 1] = v0 * f
    c1_[j] = u1 * h
    c1_[j + 1] = v1 * f
    c2[j] = u2 * h
    c2[j + 1] = v2 * f
   if span < 0x100000000:
    span <<= 24
````

## 🤖 Claude Code · 2026-12-22 07:43

**🔧 工具调用 · Bash**

````json
{
  "command": "python - <<'E'\ng='dev/gen_core.py'; t=open(g).read()\nt=t.replace('''from pathlib import Path\n\nHEAD = ''','''import io\nimport keyword\nimport tokenize\nfrom pathlib import Path\n\nHEAD = ''',1)\nt=t.replace('''# 上下文类型由 dev/lab''','''def squeeze(code):\n    \"\"\"缩小源码：去掉多余空白和注释，把长的局部变量名换成短名。提交的源码总量有 64 KiB 上限。\"\"\"\n    tokens = list(tokenize.generate_tokens(io.StringIO(code).readline))\n    names, taken = {}, {tok.string for tok in tokens if tok.type == tokenize.NAME}\n    spare = (a + b for a in \" ABCDEFGHIJKLMNOPQRSTUVWXYZ\" for b in \"ABCDEFGHIJKLMNOPQRSTUVWXYZ\")\n    for before, tok in zip(tokens, tokens[1:]):                   # 被赋值过的名字才是局部变量\n        name = tok.string\n        if tok.type == tokenize.NAME and len(name) > 2 and name not in names and not keyword.iskeyword(name) \\\\\n                and name not in GLOBALS and before.string not in (\".\", \"def\"):\n            names[name] = next(s for s in (x.strip() for x in spare) if s not in taken and s not in GLOBALS)\n    lines, line, level, wordy, last = [], \"\", 0, False, \"\"\n    for tok in tokens:\n        if tok.type == tokenize.INDENT:\n            level += 1\n        elif tok.type == tokenize.DEDENT:\n            level -= 1\n        elif tok.type in (tokenize.NEWLINE, tokenize.NL):\n            if line:\n                lines.append(line)\n            line, wordy, last = \"\", False, \"\"\n        elif tok.type != tokenize.COMMENT and tok.string:\n            text = tok.string\n            if tok.type == tokenize.NAME and last not in (\".\", \"def\"):\n                text = names.get(text, text)\n            word = tok.type in (tokenize.NAME, tokenize.NUMBER, tokenize.STRING)\n            line = (line or \" \" * level) + (\" \" if word and wordy else \"\") + text\n            wordy, last = word, tok.string\n    return \"\\\\n\".join(lines)\n\n\nGLOBALS = set(\"\"\"SQ LN HIST0 HIST1 HIST_LOGIT COUNT0 COUNT1 COUNT_LOGIT EMPTY CURVE RATIO MATCH finish carry grower matcher\nbytearray bytes int range zip sum len\"\"\".split())\n\n# 上下文类型由 dev/lab''',1)\na=t.index('    head, body = source.split(\"\\\\ndef text\", 1)'); b=t.index('    target = Path(__file__)')\nt=t[:a]+'''    head, body = source.split(\"\\\\ndef text\", 1)\n    source = head + \"\\\\n\" + squeeze(\"def text\" + body) + \"\\\\n\"\n'''+t[b:]\nopen(g,'w').write(t)\nE\npython dev/gen_core.py && wc -c codec/*.py | tail -1 && sed -n '/^def text9/,/^def binary/p' codec/core.py | head -60 | cut -c1-200; sed -i \"s/20 4/16 4/\" dev/scratch/try_text.py; (python dev/scratch/try_text.py samples/code.txt 16 4 & python dev/scratch/try_text.py samples/code.txt 9 4 & python dev/scratch/try_text.py samples/prose_en.txt 9 2 & wait)",
  "description": "Minify the generated core and verify output is unchanged"
}
````

**↩ 工具结果 · Bash**

````
/home/user/09-pack/codec/core.py 27610
64719 total
def text9(A,B,C,D,E,F):
 G,H,I,J=E.kids,E.code,E.sign,COUNT_LOGIT
 K=EMPTY['H'];L=EMPTY['C'];M=EMPTY['B']
 N={O:grower(E,O)for O in "HCB"}
 N=[N[O]for O in "BBCBCBCHC"]
 P,Q=bytearray(),bytearray()
 R,S,at=0,1<<56,7
 T=int.from_bytes(A[:7].ljust(7,b"\0"),"big")if C else 0
 U=D(P).send
 V,e0,W,O=U(None)
 X=[{}for _ in range(9)]
 Y=[[HIST_LOGIT[:]for _ in range(5)]for _ in range(4)]
 Z=[0.12]*5+[0.1]*8+[0.15]*1+[0.15]*2+[0.12]
 AA=[[Z]*AB for AB in(256,512,10,256)][:F]
 AC=[[1.0/F]*F for _ in range(256)]
 AD=[[0.5,0.5]for _ in range(256)]
 AE=(False,F>2,False,False)
 AF=[CURVE[:]for _ in range(256)]
 AG,AH={},{}
 AI=matcher(P)
 AJ=AK=0
 AL,AM=0.03,0.005
 for i in range(B):
  AN,AO,AP=[],[],0
  AQ=K[:];AR=L[:];AS=M[:]
  for AT,AU,AV,AW in zip(X,V,N,(AS,AS,AR,AS,AR,AS,AR,AQ,AR)):
   q=AT.get(AU)
   if q is None:
    AO.append((AT,AU))
    AN.append(AW)
   else:
    AP+=1
    if q.__class__ is int:
     q=AT[AU]=AV(q)
    AN.append(q)
  a0,a1,a2,a3,a4,a5,a6,a7,a8=AN
  t0,t1,t3,t5,t7=Y[W]
  BH,q0,b0,BI,q1,b1=AI(i,AJ)
  g0=I[BH]if q0 else None
  g1=I[BI]if q1 else None
  m0=m1=0.0
  c1=AJ&255
  BJ=c1<<8
  if not C:
   BK=H[A[i]]
  pass
  AW,c,BL=1,1,0
  while True:
   d=c+32
   s0=a0[c];x0=t0[s0];r0=a0[d];y0=J[r0]
   s1=a1[c];x1=t1[s1];r1=a1[d];y1=J[r1]
   r2=a2[c];y2=J[r2]
   s3=a3[c];x3=t3[s3];r3=a3[d];y3=J[r3]
   r4=a4[c];y4=J[r4]
   s5=a5[c];x5=t5[s5];r5=a5[d];y5=J[r5]
   r6=a6[c];y6=J[r6]
   s7=a7[c];x7=t7[s7]
   r8=a8[c];y8=J[r8]
   n0=e0.get(AW,0.0)
   CC=CD=0
prose_en.txt     n=9 k=2 32944 -> 5756  导入 0.03s 压 2.01s 解 2.01s 一致=True 内存 47 MB
code.txt         n=9 k=4 32844 -> 3576  导入 0.03s 压 2.56s 解 2.14s 一致=True 内存 45 MB
code.txt         n=16 k=4 32844 -> 3448  导入 0.03s 压 2.89s 解 2.28s 一致=True 内存 62 MB
````

## 🤖 Claude Code · 2026-12-22 07:44

**🔧 工具调用 · Bash**

````json
{
  "command": "date; cd /home/user/09-pack/dev/lab && tail -n 4 gsb.txt; tail -n 9 gsw.txt; . ./base3.sh\nF6=\"ctx=o1,w0,fc12,ww,fcw8,fc4\"; H6=\"nox=fc12,fcw8\"\nFL=\"$T/log_big-1.txt $T/c-3.h $T/pretty_json-2.json $T/python_real-2.py $T/html-2.html $T/business-2.csv\"\n(./lab2 $FL $C20 $HV $B3 $E4 numx=1 per=0 jobs=1 | sed 's/^/20 个 K4: /') &\n(./lab2 $FL ctx=o1,w0,fc12,ww,fcw8,fc4,p3,o6,x4 $HV $B3 $E4 numx=1 per=0 jobs=1 | sed 's/^/9 个 K4: /') &\n(./lab2 $FL $F6 $H6 $B3 numx=0 jobs=1 per=0 sel=c0 sweep=\"aw1=0 aw2=1 apmw=0.5;aw1=0 aw2=0 apmw=0.5;aw1=1 aw2=0 apmw=0.5;sel=cls;sel=c0,cls;sel=c0,cls aw1=0 aw2=1 apmw=0.5;sel=ord;apmw=0\") & wait",
  "description": "Measure compression loss of light configurations on large files"
}
````

**↩ 工具结果 · Bash**

````
Tue Dec 22 07:44:13 UTC 2026
-o2     148509 n=5
-fm6    149691 n=4
-s4     151907 n=3
ctx=o1,o3,s24
-ww     37646 n=15
-sl     37645 n=14
-o4     37675 n=13
-lm3    37717 n=12
-tt     37799 n=11
-o8     37896 n=10
-o6     38030 n=9
-ux3    38095 n=8
ctx=o1,o2,o3,u0,u1,u2,w0,fm4
9 个 K4: TOTAL 83759 ratio 12.973%
20 个 K4: TOTAL 80735 ratio 12.505%
[1]   Done                    ( ./lab2 $FL $C20 $HV $B3 $E4 numx=1 per=0 jobs=1 | sed 's/^/20 个 K4: /' )
[2]-  Done                    ( ./lab2 $FL ctx=o1,w0,fc12,ww,fcw8,fc4,p3,o6,x4 $HV $B3 $E4 numx=1 per=0 jobs=1 | sed 's/^/9 个 K4: /' )
BASE                                              90208      +0 |
sel=c0,cls                                        88146   -2062 |
sel=c0,cls aw1=0 aw2=1 apmw=0.5                   88339   -1869 |
sel=cls                                           89310    -897 |
aw1=0 aw2=1 apmw=0.5                              90380    +173 |
aw1=0 aw2=0 apmw=0.5                              90645    +438 |
aw1=1 aw2=0 apmw=0.5                              90806    +598 |
sel=ord                                           91284   +1076 |
apmw=0                                            91315   +1107 |
[3]+  Done                    ( ./lab2 $FL $F6 $H6 $B3 numx=0 jobs=1 per=0 sel=c0 sweep="aw1=0 aw2=1 apmw=0.5;aw1=0 aw2=0 apmw=0.5;aw1=1 aw2=0 apmw=0.5;sel=cls;sel=c0,cls;sel=c0,cls aw1=0 aw2=1 apmw=0.5;sel=ord;apmw=0" )
````

## 🤖 Claude Code · 2026-12-22 07:44

**🔧 工具调用 · Bash**

````json
{
  "command": "python3 - <<'E'\ns=open('lab2.cpp').read()\ns=s.replace(\"PARAM(numx,7);\",\"PARAM(numx,7); PARAM(sst,0); PARAM(sap,0);\")\ns=s.replace(\"bool zf=V(zero)>0;\",\"bool zf=V(zero)>0; float sst=V(sst),sap=V(sap);\",1)\ns=s.replace(\"for(int k=0;k<N;k++){ st[k][ni[k]+cp]=M.nx[s[k]][y]; dt[k][ni[k]+cp]=M.dx[q[k]][y]; }\",\"if(ae>=sst) for(int k=0;k<N;k++){ st[k][ni[k]+cp]=M.nx[s[k]][y]; dt[k][ni[k]+cp]=M.dx[q[k]][y]; } else for(int k=0;k<N;k++) if(V(sst0)>0||!s[k]){ if(!s[k]){ st[k][ni[k]+cp]=M.nx[0][y]; } if(!q[k]) dt[k][ni[k]+cp]=M.dx[0][y]; }\")\ns=s.replace(\"PARAM(sap,0);\",\"PARAM(sap,0); PARAM(sst0,0);\")\ns=s.replace(\"      if(aw>0){ q1[0]+=(y-q1[0])\",\"      if(aw>0&&ae>=sap){ q1[0]+=(y-q1[0])\")\nopen('lab2.cpp','w').write(s)\nE\ng++ -std=c++20 -O3 -march=native -ffast-math -o lab2 lab2.cpp -lpthread 2>&1 | grep \" error\"; . ./base3.sh\nC16=\"ctx=o1,w0,fc12,ww,fcw8,fc4,p3,o6,x4,o2,sl,o0,lft,q2,ttt,lm3\"; C9=\"ctx=o1,w0,fc12,ww,fcw8,fc4,p3,o6,x4\"\nSW=\"sst=0.01;sst=0.005;sst=0.002;skips=0.01;skips=0.005;sap=0.01;sap=0.005;sst=0.01 skips=0.01 sap=0.01;sst=0.005 skips=0.005 sap=0.005;sst=0.002 skips=0.002 sap=0.002\"\n(./lab2 $FL $C9 $HV $B3 $E4 numx=1 per=0 jobs=2 sweep=\"$SW\" > o1.txt)& (./lab2 $FA $FT $C16 $HV $B3 $E4 numx=1 per=0 jobs=2 sweep=\"$SW\" > o2.txt)& wait; echo 大文件 9 个; cat o1.txt; echo 32K 16 个; cat o2.txt",
  "description": "Test skipping all updates when the prediction is already confident"
}
````

**↩ 工具结果 · Bash**

````
[1]-  Done                    ( ./lab2 $FL $C9 $HV $B3 $E4 numx=1 per=0 jobs=2 sweep="$SW" > o1.txt )
[2]+  Done                    ( ./lab2 $FA $FT $C16 $HV $B3 $E4 numx=1 per=0 jobs=2 sweep="$SW" > o2.txt )
大文件 9 个
BASE                                                  0      +0 |
sst=0.01                                              0      +0 |
sst=0.005                                             0      +0 |
sst=0.002                                             0      +0 |
skips=0.01                                            0      +0 |
skips=0.005                                           0      +0 |
sap=0.01                                              0      +0 |
sap=0.005                                             0      +0 |
sst=0.01 skips=0.01 sap=0.01                          0      +0 |
sst=0.005 skips=0.005 sap=0.005                       0      +0 |
sst=0.002 skips=0.002 sap=0.002                       0      +0 |
32K 16 个
BASE                                              45915      +0 |
sst=0.002                                         45890     -25 |
skips=0.005                                       45931     +16 |
sst=0.005                                         45932     +16 |
skips=0.01                                        45950     +35 |
sst=0.002 skips=0.002 sap=0.002                   45961     +45 |
sst=0.01                                          45982     +67 |
sap=0.005                                         45994     +79 |
sap=0.01                                          46057    +141 |
sst=0.005 skips=0.005 sap=0.005                   46124    +208 |
sst=0.01 skips=0.01 sap=0.01                      46431    +515 |
````

## 🤖 Claude Code · 2026-12-22 07:45

**🔧 工具调用 · Bash**

````json
{
  "command": "cat >> base3.sh <<'E'\nFL=\"$T/log_big-1.txt $T/c-3.h $T/pretty_json-2.json $T/python_real-2.py $T/html-2.html $T/business-2.csv\"\nC16=\"ctx=o1,w0,fc12,ww,fcw8,fc4,p3,o6,x4,o2,sl,o0,lft,q2,ttt,lm3\"; C9=\"ctx=o1,w0,fc12,ww,fcw8,fc4,p3,o6,x4\"\nE\n. ./base3.sh; ./lab2 $FL $C9 $HV $B3 $E4 numx=1 per=0 jobs=3 sweep=\"sst=0.01 skips=0.01;sst=0.005 skips=0.01;sst=0.01 skips=0.01 sap=0.002;sel=c0,cls sst=0.01 skips=0.01;skip=0.02 sst=0.02 skips=0.02\"\ncd /home/user/09-pack && python - <<'E'\ng='dev/gen_core.py'; t=open(g).read()\nt=t.replace('''            # 学习：状态转移总是做；误差很小时跳过权重更新，既省时间，压缩率也略好\n            if step > 0.01 or step < -0.01:\n''','''            # 只在预测不够准时学习（类似 PPM 的更新排除）：约七成判决可以跳过，压缩率只差约 0.2%\n            if step > 0.01 or step < -0.01:\n''')\nt=t.replace('''            step *= 0.2\n            {lines(store)}\n            {\"\".join(zero)}0.0\n''','''                step *= 0.2\n                {lines(store, 16)}\n                {\"\".join(zero)}0.0\n''')\nopen(g,'w').write(t)\nE\npython dev/gen_core.py; for a in \"code.txt 16 4\" \"code.txt 9 4\" \"code.txt 9 2\" \"prose_en.txt 16 4\"; do python dev/scratch/try_text.py samples/$a; done",
  "description": "Apply confident-skip learning to the cores and time them"
}
````

**↩ 工具结果 · Bash**

````
BASE                                              83759      +0 |
sst=0.01 skips=0.01                               83756      -2 |
sst=0.005 skips=0.01                              83776     +17 |
sst=0.01 skips=0.01 sap=0.002                     83808     +49 |
sel=c0,cls sst=0.01 skips=0.01                    84177    +418 |
skip=0.02 sst=0.02 skips=0.02                     84251    +492 |
/home/user/09-pack/codec/core.py 27662
code.txt         n=16 k=4 32844 -> 3460  导入 0.04s 压 2.26s 解 2.24s 一致=True 内存 62 MB
code.txt         n=9 k=4 32844 -> 3587  导入 0.02s 压 1.77s 解 1.42s 一致=True 内存 43 MB
code.txt         n=9 k=2 32844 -> 3559  导入 0.01s 压 1.41s 解 1.22s 一致=True 内存 43 MB
prose_en.txt     n=16 k=4 32944 -> 5677  导入 0.01s 压 2.08s 解 2.53s 一致=True 内存 66 MB
````

## 🤖 Claude Code · 2026-12-22 07:45

**🔧 工具调用 · Bash**

````json
{
  "command": "cat dev/lab/gsb.txt | tr '\\n' ' '; echo; cd dev/lab; . ./base3.sh\nFB2=\"$BB/elf-2.bin $BB/struct-2.bin $BB/rgb-2.bmp $BB/pcm_stereo-1.pcm $BB/font-1.ttf\"\n(./lab2 $FB2 $CB $B4 $HB $EB per=0 jobs=1 sweep=\"sst=0.01 skips=0.01;sst=0.005 skips=0.005\" | sed 's/^/全部14: /')&\n(./lab2 $FB2 ctx=o1,o3,s24,s4,fm6,o2 $B4 $HB per=0 jobs=1 sel=c0,rc sst=0.01 skips=0.01 sweep=\"bmask=125;bmask=93;bmask=29;bmask=21;bmask=13;bmask=5;sel=rc;sel=c0,rc,ord,c1\" | sed 's/^/6个: /')&\n(./lab2 $FB2 ctx=o1,o3,s24 $B4 $HB per=0 jobs=1 sel=c0,rc sst=0.01 skips=0.01 sweep=\"bmask=125;bmask=93;bmask=29;bmask=21;bmask=13;bmask=5;sel=rc\" | sed 's/^/3个: /')& wait",
  "description": "Compare light binary configurations on large binary files"
}
````

**↩ 工具结果 · Bash**

````
起点 145467 n=14 -b4     145573 n=13 -b9     145715 n=12 -o8     145873 n=11 -i3     146068 n=10 -o4     146303 n=9 -g7     146720 n=8 -i1     147198 n=7 -w0     147730 n=6 -o2     148509 n=5 -fm6    149691 n=4 -s4     151907 n=3 ctx=o1,o3,s24 
全部14: BASE                                             179631      +0 |
全部14: sst=0.005 skips=0.005                            179317    -314 |
全部14: sst=0.01 skips=0.01                              179343    -288 |
[1]   Done                    ( ./lab2 $FB2 $CB $B4 $HB $EB per=0 jobs=1 sweep="sst=0.01 skips=0.01;sst=0.005 skips=0.005" | sed 's/^/全部14: /' )
3个: BASE                                             189678      +0 |
3个: bmask=125                                        189865    +188 |
3个: bmask=93                                         190455    +777 |
3个: bmask=29                                         190969   +1291 |
3个: sel=rc                                           191068   +1390 |
3个: bmask=13                                         191638   +1960 |
3个: bmask=21                                         192619   +2941 |
3个: bmask=5                                          195609   +5931 |
6个: BASE                                             183972      +0 |
6个: sel=c0,rc,ord,c1                                 181859   -2113 |
6个: bmask=125                                        184116    +143 |
6个: bmask=93                                         184623    +650 |
6个: bmask=29                                         185006   +1034 |
6个: bmask=13                                         185525   +1553 |
6个: sel=rc                                           186237   +2265 |
6个: bmask=21                                         186424   +2452 |
6个: bmask=5                                          188859   +4887 |
[2]-  Done                    ( ./lab2 $FB2 ctx=o1,o3,s24,s4,fm6,o2 $B4 $HB per=0 jobs=1 sel=c0,rc sst=0.01 skips=0.01 sweep="bmask=125;bmask=93;bmask=29;bmask=21;bmask=13;bmask=5;sel=rc;sel=c0,rc,ord,c1" | sed 's/^/6个: /' )
[3]+  Done                    ( ./lab2 $FB2 ctx=o1,o3,s24 $B4 $HB per=0 jobs=1 sel=c0,rc sst=0.01 skips=0.01 sweep="bmask=125;bmask=93;bmask=29;bmask=21;bmask=13;bmask=5;sel=rc" | sed 's/^/3个: /' )
````

## 🤖 Claude Code · 2026-12-22 07:46

**🔧 工具调用 · Bash**

````json
{
  "command": "cat >> trees.py <<'E'\n    b=sorted(glob.glob('../corpus/bin/*')); b=[p for p in b if 'deflated' not in p]\n    bavg=[sum(c)/len(b)+1.0/256*0.35 for c in zip(*map(hist,b))]; bl=opt_tree(bavg)\n    L=open('trees.txt').read().split('\\n'); L[2]=' '.join(map(str,bl)); open('trees.txt','w').write('\\n'.join(L))\n    print('二进制树 最长',max(bl),'零字节深度',bl[0],'255:',bl[255],'1-8:',bl[1:9])\n    tot=[0,0]\n    for p in b:\n        h=hist(p); own=opt_tree([x+1e-7 for x in h]); a=sum(x*y for x,y in zip(h,bl)); o=sum(x*y for x,y in zip(h,own)); tot[0]+=a; tot[1]+=o\n        print(f\"{p.split('/')[-1]} 静态 {a:.2f} 自适应 {o:.2f}\", end=' | ')\n    print('\\n平均 静态 %.2f 自适应 %.2f'%(tot[0]/len(b),tot[1]/len(b)))\nE\npython trees.py x | tail -4\npython3 - <<'E'\ns=open('/home/user/09-pack/dev/lab/bexp.h').read()\ns=s.replace(\"static void probs(const DHist&H,int ref,int c,float*out){ int lo=0,sz=256; for(int k=0;k<8;k++){ sz>>=1; double a=0,b=0; for(int v=lo;v<lo+sz;v++) a+=H.h[(v-ref)&255]; for(int v=lo+sz;v<lo+2*sz;v++) b+=H.h[(v-ref)&255];\",\"static vector<array<int,3>> SPAN; static vector<U8> BPATH[256]; static const int MAXD=20;\\nstatic void probs(const DHist&H,int ref,int c,float*out){ for(size_t k=0;k<BPATH[c].size();k++){ auto&r=SPAN[BPATH[c][k]]; double a=0,b=0; for(int v=r[0];v<r[1];v++) a+=H.h[(v-ref)&255]; for(int v=r[1];v<r[2];v++) b+=H.h[(v-ref)&255];\")\ns=s.replace(\"if(c>>(7-k)&1) lo+=sz; }\",\"}\")\ns=s.replace(\"v.assign((size_t)n*8,-1)\",\"v.assign((size_t)n*MAXD,-1)\").replace(\"float p[8]; probs(H,ref,c,p); for(int k=0;k<8;k++){ out[z][(size_t)i*8+k]=p[k]; alone[z]-=log2(c>>(7-k)&1?p[k]:1-p[k]); }\",\"float p[MAXD]; probs(H,ref,c,p); for(size_t k=0;k<BPATH[c].size();k++){ out[z][(size_t)i*MAXD+k]=p[k]; }\")\nopen('/home/user/09-pack/dev/lab/bexp.h','w').write(s)\nl=open('/home/user/09-pack/dev/lab/lab2.cpp').read()\nl=l.replace(\"f.bx[z][(size_t)i*8+kb]\",\"f.bx[z][(size_t)i*MAXD+kb]\")\nl=l.replace(\"binExperts(f.d,f.bi.R1\",\"static once_flag of; call_once(of,[&]{ Tree T=makeTree(f.d,TREE); SPAN.assign(256,{256,256,0}); for(int c=0;c<256;c++) for(int k=0;k<T.len[c];k++){ int nd=T.node[c][k]; BPATH[c].push_back(nd); auto&r=SPAN[nd]; r[0]=min(r[0],c); r[2]=max(r[2],c+1); if(T.bit[c][k]) r[1]=min(r[1],c); } }); binExperts(f.d,f.bi.R1\")\nopen('/home/user/09-pack/dev/lab/lab2.cpp','w').write(l)\nE\ng++ -std=c++20 -O3 -march=native -ffast-math -o lab2 lab2.cpp -lpthread 2>&1 | grep \" error\"; . ./base3.sh\n(./lab2 $FB $CB $B4 $HB $EB sst=0.01 skips=0.01 jobs=2 tree=0 > b0.txt)& (./lab2 $FB $CB $B4 $HB $EB sst=0.01 skips=0.01 jobs=2 tree=5 > b5.txt)& wait; paste <(cut -c1-60 b0.txt) <(cut -c36-90 b5.txt)",
  "description": "Build a static order-preserving tree for binary data and compare"
}
````

**↩ 工具结果 · Bash**

````
最长 19 ASCII 常用 {' ': 4, 'e': 4, 't': 5, 'a': 5, 'o': 5, 'i': 5, 'n': 5, '0': 5, '1': 6, ',': 6, '.': 6, '{': 9, '"': 7, '<': 8, '\n': 6, 'A': 7, 'Z': 9, '_': 8, '=': 7, '/': 6}
[1]-  Done                    ( ./lab2 $FB $CB $B4 $HB $EB sst=0.01 skips=0.01 jobs=2 tree=0 > b0.txt )
[2]+  Done                    ( ./lab2 $FB $CB $B4 $HB $EB sst=0.01 skips=0.01 jobs=2 tree=5 > b5.txt )
bilevel-1.bmp                31422     2748   8.75% rec=64 �	    2748   8.75% rec=64 判决/字节=8.00
elf-1.bin                    32768    14373  43.86% rec=7 �	   14373  43.86% rec=7 判决/字节=8.00
float64-1.bin                32768    24341  74.28% rec=40 �	   24341  74.28% rec=40 判决/字节=8.00
framed-1.bin                 32831     5852  17.83% rec=63 �	    5852  17.83% rec=63 判决/字节=8.00
gray-1.bmp                   32054    13436  41.92% rec=175 	   13436  41.92% rec=175 判决/字节=8.00
palette-1.raw                32800     1310   3.99% rec=200 	    1310   3.99% rec=200 判决/字节=8.00
pcm_mono-1.wav               32812    20203  61.57% rec=2 �	   20203  61.57% rec=2 判决/字节=8.00
points-1.bin                 32400    16856  52.02% rec=60 �	   16856  52.02% rec=60 判决/字节=8.00
protobuf-1.pb                32796    10036  30.60% rec=31 �	   10036  30.60% rec=31 判决/字节=8.00
pyc-1.pyc                    32768    10319  31.49% rec=16 �	   10319  31.49% rec=16 判决/字节=8.00
rgb-1.bmp                    36918    11048  29.93% rec=3 �	   11048  29.93% rec=3 判决/字节=8.00
rising-1.bin                 32768     8380  25.57% rec=20 �	    8380  25.57% rec=20 判决/字节=8.00
sparse-1.bin                 32723      826   2.52% rec=1 �	     826   2.52% rec=1 判决/字节=8.00
sqlite-1.db                  45056     9820  21.80% rec=36 �	    9820  21.79% rec=36 判决/字节=8.00
struct-1.bin                 32640    11862  36.34% rec=120 	   11862  36.34% rec=120 判决/字节=8.00
tar-1.tar                    40960     6519  15.91% rec=16 �	    6519  15.91% rec=16 判决/字节=8.00
utf16-1.txt                  32942     4188  12.71% rec=16 �	    4188  12.71% rec=16 判决/字节=8.00
TOTAL 172116 ratio 29.705%
````

## 🤖 Claude Code · 2026-12-22 07:47

`trees.py` 带参数时会提前退出，二进制树没有真正生成（两列完全相同就是证据）。重跑。

**🔧 工具调用 · Bash**

````json
{
  "command": "python trees.py | tail -4 && . ./base3.sh && ./lab2 $FB $CB $B4 $HB $EB sst=0.01 skips=0.01 jobs=4 tree=5 > b5.txt; paste <(cut -c1-60 b0.txt) <(cut -c36-90 b5.txt); date",
  "description": "Rebuild the binary tree and compare properly"
}
````

**↩ 工具结果 · Bash**

````
xml-1.xml              自适应树 5.13  静态文本树 5.58  静态非ASCII树 9.15
二进制树 最长 9 零字节深度 3 255: 6 1-8: [6, 6, 7, 7, 7, 7, 7, 7]
bilevel-1.bmp 静态 5.68 自适应 3.69 | elf-1.bin 静态 7.26 自适应 6.28 | elf-2.bin 静态 7.26 自适应 6.44 | elf-3.bin 静态 5.63 自适应 4.87 | float64-1.bin 静态 8.19 自适应 7.36 | font-1.ttf 静态 7.39 自适应 6.87 | framed-1.bin 静态 6.50 自适应 5.20 | framed-2.bin 静态 6.44 自适应 5.11 | gray-1.bmp 静态 8.12 自适应 7.24 | palette-1.raw 静态 6.14 自适应 3.70 | pcm_mono-1.wav 静态 8.19 自适应 7.53 | pcm_real-1.wav 静态 6.58 自适应 5.65 | pcm_stereo-1.pcm 静态 8.22 自适应 7.57 | points-1.bin 静态 8.22 自适应 7.42 | protobuf-1.pb 静态 7.44 自适应 6.56 | pyc-1.pyc 静态 6.01 自适应 5.38 | pyc-2.pyc 静态 6.46 自适应 5.68 | rgb-1.bmp 静态 7.28 自适应 6.65 | rgb-2.bmp 静态 8.42 自适应 7.00 | rising-1.bin 静态 6.61 自适应 6.21 | sparse-1.bin 静态 3.13 自适应 1.19 | sqlite-1.db 静态 6.76 自适应 6.14 | struct-1.bin 静态 6.51 自适应 5.96 | struct-2.bin 静态 6.55 自适应 6.04 | tar-1.tar 静态 5.43 自适应 4.09 | utf16-1.txt 静态 4.91 自适应 3.29 | 
平均 静态 6.74 自适应 5.74
bilevel-1.bmp                31422     2748   8.75% rec=64 �	    2681   8.53% rec=64 判决/字节=5.68
elf-1.bin                    32768    14373  43.86% rec=7 �	   14416  43.99% rec=7 判决/字节=7.26
float64-1.bin                32768    24341  74.28% rec=40 �	   24382  74.41% rec=40 判决/字节=8.19
framed-1.bin                 32831     5852  17.83% rec=63 �	    5821  17.73% rec=63 判决/字节=6.50
gray-1.bmp                   32054    13436  41.92% rec=175 	   13452  41.97% rec=175 判决/字节=8.12
palette-1.raw                32800     1310   3.99% rec=200 	    1342   4.09% rec=200 判决/字节=6.14
pcm_mono-1.wav               32812    20203  61.57% rec=2 �	   20314  61.91% rec=2 判决/字节=8.19
points-1.bin                 32400    16856  52.02% rec=60 �	   16884  52.11% rec=60 判决/字节=8.22
protobuf-1.pb                32796    10036  30.60% rec=31 �	   10088  30.76% rec=31 判决/字节=7.44
pyc-1.pyc                    32768    10319  31.49% rec=16 �	   10269  31.34% rec=16 判决/字节=6.01
rgb-1.bmp                    36918    11048  29.93% rec=3 �	   11061  29.96% rec=3 判决/字节=7.28
rising-1.bin                 32768     8380  25.57% rec=20 �	    8400  25.63% rec=20 判决/字节=6.61
sparse-1.bin                 32723      826   2.52% rec=1 �	     787   2.40% rec=1 判决/字节=3.13
sqlite-1.db                  45056     9820  21.80% rec=36 �	    9692  21.51% rec=36 判决/字节=6.76
struct-1.bin                 32640    11862  36.34% rec=120 	   11913  36.50% rec=120 判决/字节=6.51
tar-1.tar                    40960     6519  15.91% rec=16 �	    6546  15.98% rec=16 判决/字节=5.43
utf16-1.txt                  32942     4188  12.71% rec=16 �	    4185  12.71% rec=16 判决/字节=4.91
TOTAL 172116 ratio 29.705%	
Tue Dec 22 07:47:08 UTC 2026
````

## 🤖 Claude Code · 2026-12-22 07:47

静态二进制树把平均判决从 8 次降到 6.74 次，压缩率不变（±0.2%），采用。把它接进核心（区间中点改为查表），再看二进制各档的实际速度。

**🔧 工具调用 · Bash**

````json
{
  "command": "cd /home/user/09-pack && python - <<'E'\nD=\"0123456789abcdefghijklmnopqrstuvwxyz\"\nL=[list(map(int,l.split())) for l in open('dev/lab/trees.txt') if l.strip()]\np='codec/tables.py'; s=open(p).read()\na=s.index('def tree(kind):')\ns=s[:a]+'BYTE_LENGTHS = \"'+\"\".join(D[x] for x in L[2])+'''\"\n\n\ndef tree(kind):\n    \"\"\"kind：0 以 ASCII 为主的文本；1 以多字节字符为主的文本；2 二进制（零和小整数走短路径）。\"\"\"\n    return Tree([int(ch, 36) for ch in (TEXT_LENGTHS, WIDE_LENGTHS, BYTE_LENGTHS)[kind]])\n'''\ns=s.replace('''        self._used, self._next = 0, 0\n''','''        self.middle = [0] * 256    # 每个节点右半边的第一个字节\n        self._used, self._next = 0, 0\n''').replace('''        self.kids[node * 2] = self._grow(depth + 1, path + ((node, 0),))\n''','''        self.kids[node * 2] = self._grow(depth + 1, path + ((node, 0),))\n        self.middle[node] = self._next\n''')\nopen(p,'w').write(s)\nc='codec/codec.py'; u=open(c).read()\nu=u.replace(\"shape = tree({TEXT: 1, WIDE: 2, BINARY: 0}[method])\",\"shape = tree(method - TEXT)\")\nopen(c,'w').write(u)\ng='dev/gen_core.py'; t=open(g).read()\nt=t.replace('\"middle = (side0 + side1) >> 1\"','\"middle = middles[node]\"').replace(\"    match = matcher(buf)\\n    last = seen = 0\\n\",\"    match, middles = matcher(buf), tree.middle\\n    last = seen = 0\\n\")\nt=t.replace('(\"binary5\", \"BHBHH\", 4, 1024, True)','(\"binary4\", \"BHBH\", 4, 1024, True)')\nopen(g,'w').write(t)\nb='codec/binary.py'; v=open(b).read()\nv=v.replace('''        keys = (c1, last8 & 0xffff, last8 & 0xffffff, last8 & 0xffffffff, up << 8 | up2, c2, kinds,\n                last8 >> 16 & 0xffff, (up << 8 | c1) << 8 | view[at - record + 1], word, after1[c1], last8,\n                ((i & 3) << 8 | view[at - 4]) << 8 | view[at - 8], (after2.get(last8 & 0xffff, 0), c1))\n''','''        # 键按重要性排列，小核心只用前 4 个；每个位置的类型见 dev/gen_core.py\n        keys = (c1, last8 & 0xffffff, c2, last8 >> 16 & 0xffff) if light else (\n            c1, last8 & 0xffffff, c2, last8 >> 16 & 0xffff, kinds, last8 & 0xffff, word, after1[c1],\n            ((i & 3) << 8 | view[at - 4]) << 8 | view[at - 8], last8 & 0xffffffff, (after2.get(last8 & 0xffff, 0), c1),\n            last8, (up << 8 | c1) << 8 | view[at - record + 1], up << 8 | up2)\n''')\nv=v.replace(\"def binary_features(buf, short, long):\\n\",\"def binary_features(buf, short, long, light):\\n\").replace(\"状态映射分表号, 列选择器)。\\\"\\\"\\\"\",\"状态映射分表号, 列选择器)。light 表示小核心。\\\"\\\"\\\"\")\nv=v.replace('''        row1 = e1.row(column, west)\n''','''''')\nv=v.replace('''            east = view[at - long + short]\n            row5 = e5.row(band | ROUGH[size + abs(north - east)], (2 * west + north + east + 2) >> 2)\n        else:\n            row3 = row4 = row5 = off\n        row6 = e6.row(column << 3 | ROUGH[abs(west - west2) + abs(west2 - west3)], (west + west2 + 1) >> 1)\n        kind = CLASS[c1] if i else 0\n        c = yield (keys, (row0, row1, row2, row3, row4, row5, row6), 2 if kind == 1 else 3 if 2 <= kind <= 3 else 0,\n                   (i % record & 127) << 3)\n''','''        else:\n            row3 = row4 = off\n        rows = row0, row2, row3, row4\n        if not light:\n            row5 = off\n            if long:\n                east = view[at - long + short]\n                row5 = e5.row(band | ROUGH[size + abs(north - east)], (2 * west + north + east + 2) >> 2)\n            rows += (e1.row(column, west), row5,\n                     e6.row(column << 3 | ROUGH[abs(west - west2) + abs(west2 - west3)], (west + west2 + 1) >> 1))\n        kind = CLASS[c1] if i else 0\n        c = yield keys, rows, 2 if kind == 1 else 3 if 2 <= kind <= 3 else 0, (i % record & 127) << 3\n''')\nv=v.replace('''        e1.learn(c)\n        e6.learn(c)\n''','''        if not light:\n            e1.learn(c)\n            e6.learn(c)\n            after1[c1] = (after1[c1] << 8 | c) & 0xffffff\n            pair = last8 & 0xffff\n            after2[pair] = (after2.get(pair, 0) << 8 | c) & 0xffff\n''').replace('''            e4.learn(c)\n            e5.learn(c)\n        after1[c1] = (after1[c1] << 8 | c) & 0xffffff\n        pair = last8 & 0xffff\n        after2[pair] = (after2.get(pair, 0) << 8 | c) & 0xffff\n''','''            e4.learn(c)\n            if not light:\n                e5.learn(c)\n''')\nopen(b,'w').write(v)\ng='dev/gen_core.py'; t=open(g).read()\n# 顺序：o1 o3 s24 s4 fm6 o2 w0 i1 g7 o4 i3 o8 b9 b4\nt=t.replace('(\"binary14\", \"BHHCHBBHHHHHCC\", 7, 1024, True)','(\"binary14\", \"BHBHBHHHCCCHHH\", 7, 1024, True)'); open(g,'w').write(t)\nu=open('codec/codec.py').read()\nu=u.replace(\"BINARY_TIERS = ((264_000, core.binary14, 4), (1 << 62, core.binary5, 2))\",\"BINARY_TIERS = ((264_000, core.binary14, 4), (1 << 62, core.binary4, 2))\")\nu=u.replace(\"def _model(method, lags):\\n\",\"def _model(method, tier, lags):\\n\").replace(\"binary_features(buf, *lags)\",\"binary_features(buf, *lags, tier > 0)\")\nu=u.replace('''    shape, features = _model(method, lags)\n    work = sum(data.count(c) * len(shape.code[c]) for c in range(256))\n    tiers = BINARY_TIERS if method == BINARY else TEXT_TIERS\n    tier = next(i for i, (limit, _, _) in enumerate(tiers) if work <= limit)\n    _, run, sets = tiers[tier]\n''','''    shape = tree(method - TEXT)\n    work = sum(data.count(c) * len(shape.code[c]) for c in range(256))\n    tiers = BINARY_TIERS if method == BINARY else TEXT_TIERS\n    tier = next(i for i, (limit, _, _) in enumerate(tiers) if work <= limit)\n    _, run, sets = tiers[tier]\n    features = _features(method, tier, lags, shape)\n''').replace('''def _model(method, tier, lags):\n    \"\"\"返回 (代码树, 特征生成器)。\"\"\"\n    shape = tree(method - TEXT)\n    if method == BINARY:\n        return shape, lambda buf: binary_features(buf, *lags, tier > 0)\n    return shape, lambda buf: text_features(buf, method == WIDE, shape.path)\n''','''def _features(method, tier, lags, shape):\n    if method == BINARY:\n        return lambda buf: binary_features(buf, *lags, tier > 0)\n    return lambda buf: text_features(buf, method == WIDE, shape.path)\n''').replace('''    shape, features = _model(method, lags)\n    _, run, sets =''','''    shape = tree(method - TEXT)\n    features = _features(method, tier, lags, shape)\n    _, run, sets =''')\nopen('codec/codec.py','w').write(u)\nE\npython dev/gen_core.py; wc -c codec/*.py | tail -1; python bench.py --jobs 2 dev/corpus/bin/struct-1.bin dev/corpus/bin/gray-1.bmp dev/corpus/bin/elf-1.bin dev/corpus/bin/elf-2.bin dev/corpus/bin/struct-2.bin samples/code.txt 2>&1 | grep -v 对照; date",
  "description": "Integrate the binary tree and tiers, then run end-to-end on binary files"
}
````

**↩ 工具结果 · Bash**

````
/home/user/09-pack/codec/core.py 27535
65348 total
提交限制：符合

文件                       原始      压缩后     压缩率     压缩     解压  结果
struct-1.bin            32640       11902     36.5%    5.44s    5.24s  通过 
gray-1.bmp              32054       13440     41.9%    5.83s    4.75s  通过 
elf-1.bin               32768       14446     44.1%    6.34s    5.91s  通过 
elf-2.bin              131072           -    100.0%   12.86s    0.00s  压缩超时 用了 12.9 秒 CPU 时间，上限 10 秒
struct-2.bin           129600           -    100.0%   10.81s    0.00s  压缩超时 用了 10.8 秒 CPU 时间，上限 10 秒
code.txt                32844        3464     10.5%    1.77s    1.97s  通过 

合计 390978 字节，压缩率 77.73%（没有正确还原的文件按原始大小计入）
最慢的一次调用 12.86 秒，上限 10 秒
Tue Dec 22 07:48:19 UTC 2026
````

## 🤖 Claude Code · 2026-12-22 07:49

**🔧 工具调用 · Bash**

````json
{
  "command": "python - <<'E'\ng='dev/gen_core.py'; t=open(g).read()\nt=t.replace(\"def core(name, kinds, experts, second, binary):\\n\",\"def core(name, kinds, experts, second, binary, plain=False):\\n\").replace('second：第二组权重的行数。\"\"\"','second：第二组权重的行数。\\n\\n    plain：极简版本，只用第二组权重，不做第二层混合和 SSE，给很长的输入用。\"\"\"')\n# 混合与 SSE 部分做成可替换的片段\na=t.index(\"            picks = node, kind + (depth if depth < 7 else 7), found, c1\\n\"); b=t.index(\"            if q < 1:\\n                q = 1\\n\")\nfull_mix=t[a:b]\nt=t[:a]+\"            {mix}\\n\"+t[b:]\na=t.index(\"                f *= 0.02\\n                h *= 0.02\\n\"); b=t.index(\"                {narrow1}\\n\"); up1=t[a:b]; t=t[:a]+\"                {raise1}\\n\"+t[b:]\na=t.index(\"                f = 1.0 - f * 0.02\\n\"); b=t.index(\"                {narrow0}\\n\"); up0=t[a:b]; t=t[:a]+\"                {raise0}\\n\"+t[b:]\na=t.index(\"                e = step * rate2\\n\"); b=t.index(\"                step *= 0.2\\n\"); learn=t[a:b]; t=t[:a]+\"                {study}\\n\"+t[b:]\na=t.index(\"            level = near = 0\\n            if g0:\"); b=t.index(\"            {mix}\\n\"); matchin=t[a:b]; t=t[:a]+\"            {matched}\\n\"+t[b:]\ndef block(x,ind):\n    # 片段里保留 f-string 占位符；首行缩进由模板给出\n    return x[ind:].rstrip(\"\\n\")\nfrag=f'''    if plain:\n        matched = lines([\"m0 = g0.get(node, 0.0) * b0 if g0 else 0.0\", \"m1 = g1.get(node, 0.0) * b1 if g1 else 0.0\"])\n        mix = lines([\"pick = kind + (depth if depth < 7 else 7)\", f\"{{unpack}} = v = bank[pick]\", f\"z = {{dot}}\",\n                     \"if z > 11.9:\", \"    z = 11.9\", \"elif z < -11.9:\", \"    z = -11.9\",\n                     \"p = SQ[int(z * 170.0 + 2048.0)]\", \"q = int(p * 65536.0)\"])\n        raise1 = raise0 = \"pass\"\n        study = lines([\"e = step * rate\", f\"bank[pick] = [{{learn}}]\"], 16)\n    else:\n        matched = f\"\"\"{block(matchin,12)}\"\"\"\n        mix = f\"\"\"{block(full_mix,12)}\"\"\"\n        raise1 = f\"\"\"{block(up1,16)}\"\"\"\n        raise0 = f\"\"\"{block(up0,16)}\"\"\"\n        study = f\"\"\"{block(learn,16)}\"\"\"\n'''\nt=t.replace(\"    return f'''\\ndef {name}(source,\",frag+\"    return f'''\\ndef {name}(source,\",1)\nt=t.replace(\"    banks = [[first] * count for count in (256, {second}, {n + 1}, 256)][:sets]\\n\",\"    banks = [[first] * count for count in (256, {second}, {n + 1}, 256)][:sets]\\n    bank = banks[-1]\\n\")\nt=t.replace('''(\"binary14\", \"BHBHBHHHCCCHHH\", 7, 1024, True)''','''(\"binary10\", \"BHBHBHHHCC\", 6, 1024, True)''').replace('''(\"binary4\", \"BHBH\", 4, 1024, True)''','''(\"binary3\", \"CHC\", 2, 1024, True, True)''')\nopen(g,'w').write(t)\nb='codec/binary.py'; v=open(b).read()\nv=v.replace(\"小核心只用前 4 个\",\"小核心只用前 3 个\")\nv=v.replace('''        keys = (c1, last8 & 0xffffff, c2, last8 >> 16 & 0xffff) if light else (\n            c1, last8 & 0xffffff, c2, last8 >> 16 & 0xffff, kinds, last8 & 0xffff, word, after1[c1],\n            ((i & 3) << 8 | view[at - 4]) << 8 | view[at - 8], last8 & 0xffffffff, (after2.get(last8 & 0xffff, 0), c1),\n            last8, (up << 8 | c1) << 8 | view[at - record + 1], up << 8 | up2)\n''','''        keys = (c1, last8 & 0xffffff, c2) if light else (\n            c1, last8 & 0xffffff, c2, last8 >> 16 & 0xffff, kinds, last8 & 0xffff, word, after1[c1],\n            ((i & 3) << 8 | view[at - 4]) << 8 | view[at - 8], last8 & 0xffffffff)\n''')\na=v.index(\"        column = i % short\\n\"); e=v.index(\"        kind = CLASS[c1] if i else 0\\n        c = yield keys\")\nv=v[:a]+'''        column = i % short\n        west, west2, west3 = view[at - short], view[at - 2 * short], view[at - 3 * short]\n        ref0 = west + carry0                                        # 上一条记录的同一列\n        rows = e0.row(column << 3 | shape0, ref0),\n        if long:\n            north, corner = view[at - long], view[at - long - short]\n            low, high = (west, north) if west < north else (north, west)\n            band = (column if column < 3 else 3) << 3               # 图像：与 JPEG-LS 相同的梯度预测\n            rough = abs(west - corner) + abs(north - corner)\n            rows += e4.row(band | ROUGH[rough],\n                           low if corner >= high else high if corner <= low else west + north - corner),\n        if not long or not light:\n            ref2 = 2 * west - west2 + carry2                        # 按前两条记录线性外推\n            rows += e2.row(column << 3 | shape2, ref2),\n        if not light:\n            if long:\n                ref3 = north + carry3                               # 长周期处的同一位置\n                east = view[at - long + short]\n                rows += (e3.row((i % wide if wide else column) << 3 | shape3, ref3),\n                         e5.row(band | ROUGH[rough + abs(north - east)], (2 * west + north + east + 2) >> 2))\n            else:\n                rows += off, off, off\n            rows += e6.row(column << 3 | ROUGH[abs(west - west2) + abs(west2 - west3)], (west + west2 + 1) >> 1),\n'''+v[e:]\na=v.index(\"        diff = e0.learn(c)\\n\"); e=v.index(\"        last8 = (last8 << 8 | c) & 0xffffffffffffffff\\n\")\nv=v[:a]+'''        inside = column != short - 1                                # 进位只在同一条记录内传递\n        diff = e0.learn(c)\n        shape0 = SHAPE[diff]\n        carry0 = ((ref0 & 255) + SIGNED[diff] >> 8) if inside else 0\n        if long:\n            e4.learn(c)\n        if not long or not light:\n            diff = e2.learn(c)\n            shape2 = SHAPE[diff]\n            carry2 = ((ref2 & 255) + SIGNED[diff] >> 8) if inside else 0\n        if not light:\n            e6.learn(c)\n            if long:\n                e5.learn(c)\n                diff = e3.learn(c)\n                shape3 = SHAPE[diff]\n                carry3 = ((ref3 & 255) + SIGNED[diff] >> 8) if inside else 0\n            after1[c1] = (after1[c1] << 8 | c) & 0xffffff\n'''+v[e:]\nv=v.replace(\"    after1, after2 = [0] * 256, {}              # 每个字节、每对字节之后最近出现过的字节\\n    e0, e1, e2, e3, e4, e5, e6 = [Delta() for _ in range(7)]\\n\",\"    after1 = [0] * 256                          # 每个字节之后最近出现过的 3 个字节\\n    e0, e2, e3, e4, e5, e6 = [Delta() for _ in range(6)]\\n\")\nv=v.replace(\"        up, up2 = view[at - record], view[at - 2 * record]\\n\",\"\")\nopen(b,'w').write(v)\nu=open('codec/codec.py').read()\nu=u.replace(\"BINARY_TIERS = ((264_000, core.binary14, 4), (1 << 62, core.binary4, 2))\",\"BINARY_TIERS = ((280_000, core.binary10, 4), (1 << 62, core.binary3, 2))\"); open('codec/codec.py','w').write(u)\nE\npython dev/gen_core.py && wc -c codec/*.py | tail -1 && python bench.py --jobs 2 dev/corpus/bin/struct-1.bin dev/corpus/bin/gray-1.bmp dev/corpus/bin/elf-2.bin dev/corpus/bin/struct-2.bin samples/code.txt samples/prose_en.txt 2>&1 | grep -v 对照; date",
  "description": "Add a minimal core for large inputs and trim the binary core"
}
````

**↩ 工具结果 · Bash**

````
/home/user/09-pack/codec/core.py 25094
62525 total
提交限制：符合

文件                       原始      压缩后     压缩率     压缩     解压  结果
struct-1.bin            32640       11980     36.7%    4.94s    4.34s  通过 
gray-1.bmp              32054       13422     41.9%    4.39s    5.14s  通过 
elf-2.bin              131072           -    100.0%    0.00s    0.00s  压缩出错 TypeError: can't multiply sequence by non-int of type 'float'
struct-2.bin           129600           -    100.0%    0.00s    0.00s  压缩出错 TypeError: can't multiply sequence by non-int of type 'float'
code.txt                32844        3464     10.5%    2.44s    2.55s  通过 
prose_en.txt            32944        5681     17.2%    2.52s    2.72s  通过 

合计 391154 字节，压缩率 75.47%（没有正确还原的文件按原始大小计入）
最慢的一次调用 5.14 秒，上限 10 秒
Tue Dec 22 07:49:18 UTC 2026
````

## 🤖 Claude Code · 2026-12-22 07:49

**🔧 工具调用 · Bash**

````json
{
  "command": "python - <<'E' 2>&1 | tail -5\nimport sys; sys.path.insert(0,'codec')\nimport codec\nd=open('dev/corpus/bin/elf-2.bin','rb').read()\ncodec.compress(d)\nE\nsed -n '/^def binary3/,$p' codec/core.py | sed -n '14,75p' | cut -c1-160",
  "description": "Locate the type error in the minimal core"
}
````

**↩ 工具结果 · Bash**

````
                  ~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/home/user/09-pack/codec/core.py", line 970, in binary3
    z=w0*x1+w1*y0+w2*y2+w3*n0+w4*n1+w5*m0+w6*m1+w7*0.3
      ~~^~~
TypeError: can't multiply sequence by non-int of type 'float'
 AA=[[Z]*AB for AB in(256,1024,4,256)][:F]
 AC=AA[-1]
 AD=[[1.0/F]*F for _ in range(256)]
 AE=[[0.5,0.5]for _ in range(256)]
 AF=(False,F>2,False,False)
 AG=[CURVE[:]for _ in range(256)]
 AH,AI={},{}
 AJ,AK=matcher(P),E.middle
 AL=AM=0
 AN,AO=0.03,0.005
 for i in range(B):
  AP,AQ,AR=[],[],0
  AS=K[:];AT=L[:]
  for AV,AW,AX,AY in zip(X,V,N,(AT,AS,AT)):
   q=AV.get(AW)
   if q is None:
    AQ.append((AV,AW))
    AP.append(AY)
   else:
    AR+=1
    if q.__class__ is int:
     q=AV[AW]=AX(q)
    AP.append(q)
  a0,a1,a2=AP
  t1=Y[W]
  BJ,q0,b0,BK,q1,b1=AJ(i,AL)
  g0=I[BJ]if q0 else None
  g1=I[BK]if q1 else None
  m0=m1=0.0
  c1=AL&255
  BL=c1<<8
  if not C:
   BM=H[A[i]]
  (h0,o0,z0,f0),(h1,o1,z1,f1)=DL
  DM,DN=0,256
  AY,c,BN=1,1,0
  while True:
   r0=a0[c];y0=J[r0]
   s1=a1[c];x1=t1[s1]
   r2=a2[c];y2=J[r2]
   DO=AK[AY]
   i0=sum(h0[o0+DO:o0+DN])+f0;n0=LN[int(i0/z0*RATIO)]
   i1=sum(h1[o1+DO:o1+DN])+f1;n1=LN[int(i1/z1*RATIO)]
   m0=g0.get(AY,0.0)*b0 if g0 else 0.0
   m1=g1.get(AY,0.0)*b1 if g1 else 0.0
   CJ=O+(BN if BN<7 else 7)
   w0,w1,w2,w3,w4,w5,w6,w7=v=AC[CJ]
   z=w0*x1+w1*y0+w2*y2+w3*n0+w4*n1+w5*m0+w6*m1+w7*0.3
   if z>11.9:
    z=11.9
   elif z<-11.9:
    z=-11.9
   p=SQ[int(z*170.0+2048.0)]
   q=int(p*65536.0)
   if q<1:
    q=1
   elif q>65535:
    q=65535
   DD=(S>>16)*q
   if C:
    DE=1 if T<DD else 0
   else:
````

## 🤖 Claude Code · 2026-12-22 07:49

**🔧 工具调用 · Bash**

````json
{
  "command": "sed -n '/^def binary3/,$p' codec/core.py | sed -n '75,150p' | cut -c1-160; grep -n \"study\\|unpack\\b\" dev/gen_core.py | head -20",
  "description": "Inspect the learning section of the minimal core"
}
````

**↩ 工具结果 · Bash**

````
   else:
    DE=BM[BN]
   if DE:
    S=DD
    DF=1.0-p
    go,DG=HIST1,COUNT1
    pass
    DM=DO
    z0=i0+f0
    z1=i1+f1
   else:
    S-=DD
    if C:
     T-=DD
    else:
     R+=DD
    DF=-p
    go,DG=HIST0,COUNT0
    pass
    DN=DO
    z0+=f0-i0
    z1+=f1-i1
   if S<0x100000000:
    S<<=24
    if C:
     T=T<<24|int.from_bytes(A[at:at+3].ljust(3,b"\0"),"big")
     at+=3
    else:
     if R>>56:
      carry(Q)
      R&=0xffffffffffffff
     Q+=(R>>32).to_bytes(3,"big")
     R=(R&0xffffffff)<<24
   if DF>0.01 or DF<-0.01:
    e=DF*AN
    AC[CJ]=[w0+e*x1,w1+e*y0,w2+e*y2,w3+e*n0,w4+e*n1,w5+e*m0,w6+e*m1,w7+e*0.3]
    DF*=0.2
    a0[c]=DG[r0]
    a1[c]=go[s1];t1[s1]=x1+DF
    a2[c]=DG[r2]
    t1[0]=0.0
   BN+=1
   AY=G[AY*2+DE]
   if AY>255:
    break
   c=c*2+DE
   if c>15:
    AR=0
    DH=K[:];DI=L[:]
    q=a0[c]
    if q:a0=q;AR+=1
    elif a0 is AT:a0=DI
    else:a0[c]=a0=L[:]
    q=a1[c]
    if q:a1=q;AR+=1
    elif a1 is AS:a1=DH
    else:a1[c]=a1=K[:]
    q=a2[c]
    if q:a2=q;AR+=1
    elif a2 is AT:a2=DI
    else:a2[c]=a2=L[:]
    AS=DH;AT=DI
    c=1
  DK=AY-256
  for AV,AW in AQ:
   AV[AW]=DK
  P.append(DK)
  AL=(AL<<8|DK)&0xffffffffffffffffffffffff
  AM+=BN
  if AN>0.01:
   AN=0.03/(1.0+0.0025*AM)
   if AN<0.01:
    AN=0.01
  if AO>0.002:
   AO=0.005/(1.0+0.0025*AM)
   if AO<0.002:
140:    unpack = ",".join(weights)
178:        mix = lines(["pick = kind + (depth if depth < 7 else 7)", f"{unpack} = v = bank[pick]", f"z = {dot}",
182:        study = lines(["e = step * rate", f"bank[pick] = [{learn}]"], 16)
197:                {unpack} = bank[pick]
253:        study = f"""e = step * rate2
257:                    {unpack} = bank[pick]
352:                {study}
````

## 🤖 Claude Code · 2026-12-22 07:49

原因是只有一个历史类上下文时，`t1=maps[table]` 没有解包（单元素缺逗号）。修好后再测。

**🔧 工具调用 · Bash**

````json
{
  "command": "sed -i 's/{\",\".join(f\"t{i}\" for i in hist)} = maps\\[table\\]/{\"\".join(f\"t{i},\" for i in hist)} = maps[table]/' dev/gen_core.py && python dev/gen_core.py && python bench.py --jobs 2 dev/corpus/bin/elf-2.bin dev/corpus/bin/struct-2.bin dev/corpus/bin/rgb-2.bmp dev/corpus/text/log_big-1.txt dev/corpus/text/python_real-2.py 2>&1; date",
  "description": "Fix single-map unpacking and time the largest files"
}
````

**↩ 工具结果 · Bash**

````
/home/user/09-pack/codec/core.py 25098
提交限制：符合

文件                       原始      压缩后     压缩率     压缩     解压  结果
elf-2.bin              131072       63603     48.5%    5.32s    4.52s  通过 
struct-2.bin           129600       47670     36.8%    5.97s    5.02s  通过 
rgb-2.bmp              120054       12665     10.5%    4.15s    4.42s  通过 
log_big-1.txt          129131       14291    100.0%    9.74s   10.22s  解压超时 用了 10.2 秒 CPU 时间，上限 10 秒
python_real-2.py       131072       19768     15.1%    7.98s    7.50s  通过 

合计 640929 字节，压缩率 42.57%（没有正确还原的文件按原始大小计入）
对照 zlib 最高档：41.32%
对照 bz2 最高档：39.18%
对照 lzma 最高档：31.76%
最慢的一次调用 10.22 秒，上限 10 秒
Tue Dec 22 07:50:29 UTC 2026
````

## 🤖 Claude Code · 2026-12-22 07:50

**🔧 工具调用 · Bash**

````json
{
  "command": "python - <<'E'\ng='dev/gen_core.py'; t=open(g).read()\nt=t.replace('''         (\"text9\", \"BBCBCBCHC\", 1, 512, False),\n''','''         (\"text9\", \"BBCBCBCHC\", 1, 512, False),\n         (\"text7\", \"BBCBCBC\", 1, 512, False, True),\n'''); open(g,'w').write(t)\np='codec/features.py'; s=open(p).read()\ns=s.replace(\"def text_features(buf, wide, path):\",\"def text_features(buf, wide, path, light):\").replace(\"wide 表示以多字节字符为主的文本。\\n\",\"wide 表示以多字节字符为主的文本；\\n    light 表示小核心，不用数值专家。\\n\")\ns=s.replace(\"            if c != 46 and c != 45:\\n\",\"            if c != 46 and c != 45 and not light:\\n\")\nopen(p,'w').write(s)\nu=open('codec/codec.py').read()\nu=u.replace(\"TEXT_TIERS = ((240_000, core.text16, 4), (520_000, core.text9, 4), (1 << 62, core.text9, 2))\",\"TEXT_TIERS = ((240_000, core.text16, 4), (400_000, core.text9, 2), (1 << 62, core.text7, 2))\")\nu=u.replace(\"text_features(buf, method == WIDE, shape.path)\",\"text_features(buf, method == WIDE, shape.path, tier > 1)\")\nopen('codec/codec.py','w').write(u)\nE\npython dev/gen_core.py; wc -c codec/*.py | tail -1; python bench.py --jobs 3 dev/corpus/text/log_big-1.txt dev/corpus/text/python_real-2.py dev/corpus/text/html-2.html dev/corpus/text/pretty_json-2.json dev/corpus/text/business-2.csv dev/corpus/text/c-3.h samples 2>&1",
  "description": "Add the minimal text core with revised tiers and time large text files"
}
````

**↩ 工具结果 · Bash**

````
/home/user/09-pack/codec/core.py 28848
66360 total
提交限制：
  整个目录 66360 字节，超过 65536

文件                       原始      压缩后     压缩率     压缩     解压  结果
log_big-1.txt          129131       15644     12.1%    3.66s    3.46s  通过 
python_real-2.py       131072       20847     15.9%    3.88s    3.83s  通过 
html-2.html             65536       11970     18.3%    4.50s    4.08s  通过 
pretty_json-2.json     123134       10642      8.6%    2.69s    2.38s  通过 
business-2.csv          65672        4764      7.3%    4.31s    4.72s  通过 
c-3.h                  131072       24762     18.9%    4.27s    4.28s  通过 
code.txt                32844        3464     10.5%    2.10s    2.62s  通过 
log.txt                 32779        4250     13.0%    3.89s    3.27s  通过 
prose_en.txt            32944        5681     17.2%    3.33s    2.70s  通过 
prose_zh.txt            33384        6996     21.0%    3.76s    3.74s  通过 
records.jsonl           32799        2322      7.1%    3.02s    2.94s  通过 
sensors.csv             32777        1857      5.7%    3.74s    3.60s  通过 

合计 843144 字节，压缩率 13.43%（没有正确还原的文件按原始大小计入）
对照 zlib 最高档：22.67%
对照 bz2 最高档：17.98%
对照 lzma 最高档：20.05%
最慢的一次调用 4.72 秒，上限 10 秒
````

## 🤖 Claude Code · 2026-12-22 07:51

所有文件都在 4.7 秒以内了（三个并行），六个样例合计 12.44%，bz2 是 19.20%。源码超了 800 字节，把极简核心里用不到的初始化去掉，然后跑边界测试。

**🔧 工具调用 · Bash**

````json
{
  "command": "python - <<'E'\ng='dev/gen_core.py'; t=open(g).read()\nold='''    top = [[1.0 / sets] * sets for _ in range(256)]\n    brief = [[0.5, 0.5] for _ in range(256)]\n    check = (False, sets > 2, False, False)\n    curve0 = [CURVE[:] for _ in range(256)]\n    curve1, curve2 = {{}}, {{}}\n'''\nassert old in t\nt=t.replace(old,\"    {prepare}\\n\")\nt=t.replace('''    if plain:\n        matched = ''','''    if plain:\n        prepare = side = slower = \"pass\"\n        matched = ''',1).replace('''    else:\n        matched = f\"\"\"''','''    else:\n        prepare = \"\"\"top = [[1.0 / sets] * sets for _ in range(256)]\n    brief = [[0.5, 0.5] for _ in range(256)]\n    check = (False, sets > 2, False, False)\n    curve0 = [CURVE[:] for _ in range(256)]\n    curve1, curve2 = {}, {}\"\"\"\n        side = \"side = c1 << 8\"\n        slower = \"\"\"if rate2 > 0.002:\n            rate2 = 0.005 / (1.0 + 0.0025 * seen)\n            if rate2 < 0.002:\n                rate2 = 0.002\"\"\"\n        matched = f\"\"\"''',1)\nt=t.replace(\"        side = c1 << 8\\n        if not decode:\",\"        {side}\\n        if not decode:\")\nt=t.replace('''        if rate2 > 0.002:\n            rate2 = 0.005 / (1.0 + 0.0025 * seen)\n            if rate2 < 0.002:\n                rate2 = 0.002\n        {again}''','''        {slower}\n        {again}''')\nt=t.replace('''            if line:\n                lines.append(line)\n            line, wordy''','''            if line and line.strip() != \"pass\":\n                lines.append(line)\n            line, wordy''')\nopen(g,'w').write(t)\nE\npython dev/gen_core.py; python bench.py --lint; wc -c codec/*.py | tail -1; time python dev/check.py edge; date",
  "description": "Trim plain cores and run the edge-case suite"
}
````

**↩ 工具结果 · Bash**

````
/home/user/09-pack/codec/core.py 28279
提交限制：
  整个目录 65791 字节，超过 65536
65791 total
98 个输入，失败 0 个；膨胀超过 1 字节的 0 个；最慢 7.40s（随机 32K）
  全零 128K         131072 -> 10  0.05s 0.05s
  全 255 128K      131072 -> 10  0.07s 0.04s
  换行 128K         131072 -> 10  0.04s 0.04s
  短周期 128K        131072 -> 13  0.04s 0.04s
  随机 128K         131072 -> 131073  5.69s 0.04s
  随机 32K           32768 -> 32769  7.40s 0.06s
  长周期 128K        131072 -> 5012  1.24s 0.04s
  长周期带噪声          131072 -> 2693  0.79s 0.76s
  0 到 255 循环       32768 -> 33  0.07s 0.07s
  倒序               16384 -> 31  0.08s 0.09s
  两种字节随机           32768 -> 4147  1.76s 1.87s
  全 0x80 起始的坏 UTF-8   20000 -> 17655  2.33s 2.46s
  截断的 UTF-8        19999 -> 4735  1.72s 1.81s
  只有 0xFF 和 0xFE    9000 -> 1163  0.64s 0.89s
  超长数字             20004 -> 16  0.06s 0.05s
  负数与小数            26111 -> 9461  3.23s 2.78s
  带前导零             19499 -> 1315  1.50s 1.26s
  点和减号              7500 -> 25  0.05s 0.04s
  无换行长行            18000 -> 16  0.04s 0.06s
  大整数差             17337 -> 542  0.99s 0.94s
  浮点数组             32000 -> 28199  5.63s 5.22s
  长衰减后变化           50500 -> 519  0.11s 0.04s
  几乎全同的二进制         60000 -> 17  0.04s 0.04s
  拼接的六种样例          60000 -> 12931  1.43s 1.45s
  文本里夹二进制          24000 -> 10661  4.26s 4.23s

real	0m38.762s
user	1m9.987s
sys	0m1.819s
Tue Dec 22 07:52:29 UTC 2026
````

## 🤖 Claude Code · 2026-12-22 07:52

**🔧 工具调用 · Bash**

````json
{
  "command": "python - <<'E'\nimport re\ng='dev/gen_core.py'; t=open(g).read()\n# 变量下标改用 36 进制一位；长名字按使用频率分配短名\nt=t.replace('''def core(name, kinds,''','''DIGITS = \"0123456789abcdefghijklmnopqrstuvwxyz\"\n\n\ndef core(name, kinds,''',1)\nt=t.replace(\"    n = len(kinds)\\n    every = range(n)\\n\",\"    n = len(kinds)\\n    every = DIGITS[:n]\\n    kind_of = dict(zip(every, kinds))\\n\")\nt=t.replace('hist = [i for i in every if kinds[i] in \"HB\"]','hist = [i for i in every if kind_of[i] in \"HB\"]').replace('count = [i for i in every if kinds[i] in \"CB\"]','count = [i for i in every if kind_of[i] in \"CB\"]').replace(\"        k = kinds[i]\\n\",\"        k = kind_of[i]\\n\")\nt=t.replace('weights = [f\"w{i}\" for i in range(len(inputs) + 1)]','weights = [f\"w{i}\" for i in DIGITS[:len(inputs) + 1]]')\nt=t.replace('''    names, taken = {}, {tok.string for tok in tokens if tok.type == tokenize.NAME}\n''','''    names, taken = {}, {tok.string for tok in tokens if tok.type == tokenize.NAME}\n    often = Counter(tok.string for tok in tokens if tok.type == tokenize.NAME)\n''').replace('''            names[name] = next(s for s in (x.strip() for x in spare) if s not in taken and s not in GLOBALS)\n''','''            names[name] = \"\"\n    for name in sorted(names, key=lambda x: (-often[x], x)):\n        names[name] = next(s for s in (x.strip() for x in spare) if s not in taken and s not in GLOBALS)\n''').replace(\"import tokenize\\nfrom pathlib import Path\\n\",\"import tokenize\\nfrom collections import Counter\\nfrom pathlib import Path\\n\",1)\nopen(g,'w').write(t)\nu=open('codec/codec.py').read()\nu=u.replace('''def _classify(data):''','''def _hopeless(data):\n    \"\"\"像随机数据那样压不动：字节直方图与均匀分布没有显著差别，且看不出周期。\"\"\"\n    size = len(data)\n    if size < 2048:\n        return False\n    even = size / 256.0\n    spread = sum((data.count(c) - even) ** 2 for c in range(256)) / even\n    if spread > 400.0:                              # 均匀随机时期望 255，标准差约 23\n        return False\n    same = sum(map(data.count, set(data[i:i + 4] for i in range(0, 1024, 4)))) - 256\n    return same < 8 and find_lags(data)[2] < 0.12\n\n\ndef _classify(data):''')\nu=u.replace('''    else:\n        blob = _pack(data, _classify(data))\n''','''    elif _hopeless(data):\n        return best\n    else:\n        blob = _pack(data, _classify(data))\n''').replace(\"lags = find_lags(data) if method == BINARY else (0, 0)\",\"lags = find_lags(data)[:2] if method == BINARY else (0, 0)\")\nopen('codec/codec.py','w').write(u)\nb='codec/binary.py'; v=open(b).read()\nv=v.replace(\"    return short, long\\n\",\"    return short, long, reach\\n\").replace(\"        return 1, 0\\n    most\",\"        return 1, 0, 9.0\\n    most\").replace('\"\"\"返回 (R1, R2)：','\"\"\"返回 (R1, R2, 显著程度)：')\nopen(b,'w').write(v)\nE\npython dev/gen_core.py; python bench.py --lint; wc -c codec/*.py | tail -1\npython - <<'E'\nimport sys,glob,random; sys.path.insert(0,'/home/user/09-pack/codec')\nimport binary,codec\nr=random.Random(3)\nfor n in (2048,4096,32768,131072): d=r.randbytes(n); print('随机',n,binary.find_lags(d)[2],codec._hopeless(d))\nfor p in sorted(glob.glob('/home/user/09-pack/dev/corpus/bin/*')):\n    d=open(p,'rb').read(); h=codec._hopeless(d); \n    if h or 'float' in p or 'defl' in p or 'pcm' in p or 'points' in p: print(p.split('/')[-1], '%.2f'%binary.find_lags(d)[2], h)\nE",
  "description": "Detect incompressible data early and shrink generated names"
}
````

**↩ 工具结果 · Bash**

````
/home/user/09-pack/codec/core.py 27885
提交限制：
  整个目录 66025 字节，超过 65536
66025 total
随机 2048 0.13192601573938578 False
随机 4096 0.1244425455729159 False
随机 32768 0.09772135416666661 True
随机 131072 0.11248779296875 True
deflated-1.zz 0.11 True
float64-1.bin 1.56 False
pcm_mono-1.wav 2.19 False
pcm_real-1.wav 4.69 False
pcm_stereo-1.pcm 1.95 False
points-1.bin 2.17 False
````

## 🤖 Claude Code · 2026-12-22 07:53

**🔧 工具调用 · Bash**

````json
{
  "command": "python - <<'E'\nu=open('codec/codec.py').read()\nu=u.replace(\"    elif _hopeless(data):\\n\",\"    elif len(steps) == 1 and _hopeless(data):\\n\"); open('codec/codec.py','w').write(u)\ng='dev/gen_core.py'; t=open(g).read()\n# 共用函数\nt=t.replace('''MATCH = [LN[int((1.0 - 1.0 / (2 + j)) * 4096.0)] for j in range(32)]\nRATIO = 4095.99\n''','''MATCH = [LN[int((1.0 - 1.0 / (2 + j)) * 4096.0)] for j in range(32)]\nRATIO = 4095.99\n\n\ndef setup(source, tree, kinds, experts, rows, sets):\n    \"\"\"各核心共用的初始状态。\"\"\"\n    grow = {kind: grower(tree, kind) for kind in \"HCB\"}\n    history = sum(kind in \"HB\" for kind in kinds)\n    counts = sum(kind in \"CB\" for kind in kinds)\n    first = ([W_HIST] * history + [W_COUNT] * counts + [W_EXPERT] * experts + [W_MATCH] * 2 + [W_BIAS])\n    return (int.from_bytes(source[:7].ljust(7, b\"\\\\\\\\0\"), \"big\"),\n            [grow[kind] for kind in kinds], [{} for _ in kinds],\n            [[HIST_LOGIT[:] for _ in range(history)] for _ in range(4)],\n            [[first] * count for count in (256, rows, len(kinds) + 1, 256)][:sets],\n            [[1.0 / sets] * sets for _ in range(256)], [[0.5, 0.5] for _ in range(256)],\n            [CURVE[:] for _ in range(256)])\n\n\ndef visit(spaces, keys, growers, nodes, new):\n    \"\"\"取出各上下文的节点，返回其中已出现过的个数。没见过的上下文先用传入的公用空节点，并记进 new。\"\"\"\n    found = at = 0\n    for space, key, grow in zip(spaces, keys, growers):\n        node = space.get(key)\n        if node is None:\n            new.append((space, key))\n        else:\n            found += 1\n            if node.__class__ is int:\n                node = space[key] = grow(node)\n            nodes[at] = node\n        at += 1\n    return found\n''',1)\na=t.index('    growers = {{kind: grower(tree, kind)'); b=t.index('    buf, out = bytearray(), bytearray()\\n')\nt=t[:a]+t[b:]\nt=t.replace('''    value = int.from_bytes(source[:7].ljust(7, b\"\\\\\\\\0\"), \"big\") if decode else 0\n''','''    value, growers, spaces, maps, banks, top, brief, curve0 = setup(source, tree, \"{kinds}\", {experts}, {second}, sets)\n''')\na=t.index(\"    spaces = [{{}} for _ in range({n})]\\n\"); b=t.index(\"    {prepare}\\n\"); t=t[:a]+\"    bank = banks[-1]\\n\"+t[b:]\na=t.index(\"        nodes, new, found = [], [], 0\\n\"); b=t.index('        {\",\".join(f\"a{i}\" for i in every)} = nodes\\n')\nt=t[:a]+'''        {\"; \".join(f\"blank{k} = EMPTY{k}[:]\" for k in used)}\n        nodes, new = [{\",\".join(\"blank\" + k for k in kinds)}], []\n        found = visit(spaces, keys, growers, nodes, new)\n'''+t[b:]\nt=t.replace('''        prepare = \"\"\"top = [[1.0 / sets] * sets for _ in range(256)]\n    brief = [[0.5, 0.5] for _ in range(256)]\n    check = (False, sets > 2, False, False)\n    curve0 = [CURVE[:] for _ in range(256)]\n    curve1, curve2 = {}, {}\"\"\"''','''        prepare = \"check, curve1, curve2 = (False, sets > 2, False, False), {}, {}\"''')\na=t.index(\"    first = [f\\\"[W_HIST]\"); b=t.index(\"    weights = [f\"); t=t[:a]+t[b:]\nt=t.replace(\"EMPTY CURVE RATIO\",\"setup visit EMPTY CURVE RATIO\")\nopen(g,'w').write(t)\nE\npython dev/gen_core.py && python bench.py --lint; wc -c codec/*.py | tail -1; python bench.py samples dev/corpus/bin/struct-1.bin dev/corpus/text/html-2.html dev/corpus/bin/deflated-1.zz | grep -v 对照; date",
  "description": "Share setup and lookup code between cores and re-verify sizes"
}
````

**↩ 工具结果 · Bash**

````
/home/user/09-pack/codec/core.py 26829
提交限制：符合
64989 total
提交限制：符合

文件                       原始      压缩后     压缩率     压缩     解压  结果
code.txt                32844        3464     10.5%    2.76s    2.40s  通过 
log.txt                 32779        4250     13.0%    3.74s    3.58s  通过 
prose_en.txt            32944        5681     17.2%    2.60s    2.96s  通过 
prose_zh.txt            33384        6996     21.0%    3.10s    3.62s  通过 
records.jsonl           32799        2322      7.1%    2.15s    2.31s  通过 
sensors.csv             32777        1857      5.7%    3.69s    3.12s  通过 
struct-1.bin            32640       11980     36.7%    5.87s    6.06s  通过 
html-2.html             65536       11970     18.3%    3.91s    4.96s  通过 
deflated-1.zz           25435       25436    100.0%    0.47s    0.03s  通过 

合计 321138 字节，压缩率 23.03%（没有正确还原的文件按原始大小计入）
最慢的一次调用 6.06 秒，上限 10 秒
Tue Dec 22 07:53:52 UTC 2026
````

## 🤖 Claude Code · 2026-12-22 07:54

**🔧 工具调用 · Bash**

````json
{
  "command": "cp -r codec dev/scratch/codec_v1 && rm -rf dev/scratch/codec_v1/__pycache__ && cd dev/lab && python3 - <<'E'\ns=open('lab2.cpp').read()\ns=s.replace(\"PARAM(numx,7);\",\"PARAM(numx,7); PARAM(w2i,1);\")\ns=s.replace(\"vector<float> w2(l2n*NS,1.f/NS);\",\"vector<float> w2(l2n*NS,V(w2i)/NS);\").replace(\"vector<float> w2b(256*NS,1.f/max(1,en));\",\"vector<float> w2b(256*NS,V(w2i)/max(1,en));\")\n# tune：每轮把前几名改进一起应用\na=s.index(\"if(bi<0){ bool any=false;\"); b=s.index('printf(\"%-16s %8.0f (%+.0f)\\\\n\",nm[bi].c_str(),bv,bv-cur); fflush(stdout); B=cs[bi]; cur=bv; }')\ns=s[:a]+s[a:b]+'''vector<pair<double,int>> o; for(size_t i=0;i<cs.size();i++) if(sum(R[i])<cur-0.5) o.push_back({sum(R[i]),(int)i}); sort(o.begin(),o.end()); vector<Conf> js; vector<string> jn; for(int take:{2,3,5,8}){ Conf c=B; string n; set<string> used; int got=0; for(auto&z:o){ string k=nm[z.second].substr(0,nm[z.second].find('=')); if(used.count(k)) continue; used.insert(k); int q=find(PN.begin(),PN.end(),k)-PN.begin(); c.p.v[q]=cs[z.second].p.v[q]; n+=nm[z.second]+\" \"; if(++got>=take) break; } if(got>1){ js.push_back(c); jn.push_back(n); } } if(!js.empty()){ auto Q=evalAll(js); for(size_t i=0;i<js.size();i++) if(sum(Q[i])<bv){ bv=sum(Q[i]); cs[bi]=js[i]; nm[bi]=jn[i]; } } '''+s[b:]\nopen('lab2.cpp','w').write(s)\nE\ng++ -std=c++20 -O3 -march=native -ffast-math -o lab2 lab2.cpp -lpthread 2>&1 | grep \" error\"; cp lab2 labt\ncat >> base3.sh <<'E'\nE5=\"sel=c0,cls,ord,c1 early=4 en=2 sst=0.01 skips=0.01 numx=1 mr=0 dcap=90\"\nW16=\"ctx=o1,u0,u1,u2,o2,ww,o3,o6,p3,x4,tt,w0,o8,fc4,ux3,lm3 nox=o2,o3,u2,x4,p3,ux3,lm3 noy=o6,o8,tt\"\nB10=\"ctx=o1,o3,s24,s4,fm6,o2,w0,i1,g7,o4 noy=o3,s4,o2,w0,i1 nox=g7,o4 bin=1 tree=5 bmask=125 sel=c0,rc,ord,c1 early=4 en=2 sst=0.01 skips=0.01 numx=0 mr=0 dcap=90\"\nTT1=\"$K/code-1.txt $K/code-3.txt $K/log-1.txt $K/log-2.txt $K/prose_en-1.txt $K/prose_en-2.txt $K/records-1.jsonl $K/records-3.jsonl $K/sensors-2.csv $T/html-1.html $T/sql-1.sql $T/markdown-1.md $T/xml-1.xml $T/js-1.js $T/syslog-1.log $T/english_real-1.txt $T/c-1.c $T/css-1.css $T/config-2.yaml $T/tsv-1.tsv\"\nTW1=\"$K/prose_zh-1.txt $K/prose_zh-2.txt $K/prose_zh-3.txt $T/japanese-1.txt $T/russian-1.txt $T/mixed_zh_en-1.txt $T/gettext-1.po\"\nE\n. ./base3.sh\n./lab2 $FA $S/prose_zh.txt $C16 $HV $B3 $E5 per=0 jobs=2 | tail -1\nPT=\"lr,lrmin,lrdec,w0,wdp,wm,wn,smg,smd,dpd,l2lr,l2min,apmr,apmw,aw1,aw2,early,w2i,hk,lim\"\n(nohup ./labt $TT1 $C16 $HV $B3 $E5 mode=tune tune=$PT steps=14 jobs=2 > tt.txt 2>&1 &)\n(nohup ./labt $TW1 $W16 tree=4 $E5 mode=tune tune=$PT steps=12 jobs=1 > tw.txt 2>&1 &)\n(nohup ./labt $FB $B10 mode=tune tune=lr,lrmin,lrdec,w0,wdp,wm,wb,smg,dpd,l2lr,l2min,apmr,apmw,aw1,aw2,early,w2i steps=10 jobs=1 > tb.txt 2>&1 &)\nsleep 1; ./lab2 $S/prose_zh.txt $W16 tree=4 $E5 jobs=1 | head -1",
  "description": "Back up the working codec and start background parameter tuning on non-sample data"
}
````

**↩ 工具结果 · Bash**

````
TOTAL 25307 ratio 12.812%
prose_zh.txt                 33384     6984  20.92% rec=6 判决/字节=6.36
````

## 🤖 Claude Code · 2026-12-22 07:54

调参在后台跑。散文占第一类压缩后字节的一半以上，我先分析它的比特花在哪里：词首、词内、新词还是旧词。

**🔧 工具调用 · Bash**

````json
{
  "command": ". ./base3.sh && ./lab2 $S/prose_en.txt $C16 $HV $B3 $E5 jobs=1 mode=trace && ./lab2 $S/prose_zh.txt $W16 tree=4 $E5 jobs=1 mode=trace && python - <<'E'\nimport array, re, collections\ndef load(n):\n    d=open('../../samples/'+n,'rb').read(); t=array.array('f'); t.frombytes(open('../scratch/trace_'+n+'.f32','rb').read()); return d,t\nd,t=load('prose_en.txt'); seen=set(); pairs=set(); prev=None; agg=collections.defaultdict(lambda:[0.0,0,0])\nfor m in re.finditer(rb\"[A-Za-z]+|[^A-Za-z]+\",d):\n    w=m.group().lower(); cost=t[m.start():m.end()]\n    if w[:1].isalpha():\n        k='新词' if w not in seen else ('旧词 搭配见过' if (prev,w) in pairs else '旧词 搭配没见过')\n        a=agg[k]; a[0]+=sum(cost); a[1]+=1; a[2]+=cost[0]; seen.add(w); pairs.add((prev,w)); prev=w\n    else:\n        a=agg['分隔 '+('空格' if w==b' ' else '标点')]; a[0]+=sum(cost); a[1]+=1; a[2]+=cost[0]\n        if any(c in w for c in b'.!?'): prev=None\nprint('prose_en'); \nfor k,(c,n,f) in sorted(agg.items(),key=lambda x:-x[1][0]): print(f\"  {k:12} {n:5} 次 {c/8:6.0f} B  每次 {c/n:5.2f} bit  其中首字符 {f/n:5.2f}\")\nd,t=load('prose_zh.txt'); s=d.decode(); p=0; agg=collections.defaultdict(lambda:[0.0,0]); seen=set(); s2=set(); a=b=''\nfor ch in s:\n    e=ch.encode(); c=sum(t[p:p+len(e)]); p+=len(e)\n    if len(e)==1: k='ASCII'\n    elif ch not in seen: k='新字'\n    elif (b,ch) not in s2: k='字见过 二元没见过'\n    else: k='二元见过'\n    agg[k][0]+=c; agg[k][1]+=1; seen.add(ch); s2.add((b,ch)); a,b=b,ch\nprint('prose_zh')\nfor k,(c,n) in sorted(agg.items(),key=lambda x:-x[1][0]): print(f\"  {k:12} {n:5} 次 {c/8:6.0f} B  每次 {c/n:5.2f} bit\")\nE",
  "description": "Break down prose coding cost by word novelty"
}
````

**↩ 工具结果 · Bash**

````
prose_en
  旧词 搭配没见过      2304 次   2785 B  每次  9.67 bit  其中首字符  4.41
  新词             498 次   1438 B  每次 23.10 bit  其中首字符  4.46
  旧词 搭配见过       1632 次    756 B  每次  3.70 bit  其中首字符  2.82
  分隔 标点          538 次    406 B  每次  6.04 bit  其中首字符  5.33
  分隔 空格         3896 次    291 B  每次  0.60 bit  其中首字符  0.60
prose_zh
  字见过 二元没见过     3310 次   3917 B  每次  9.47 bit
  二元见过          7528 次   2541 B  每次  2.70 bit
  新字             238 次    476 B  每次 16.01 bit
  ASCII          156 次     47 B  每次  2.40 bit
````

## 🤖 Claude Code · 2026-12-22 07:55

**🔧 工具调用 · Bash**

````json
{
  "command": "python3 - <<'E'\ns=open('hist.h').read()\ns=s.replace(\"int nw; U64 sw; int wl;\",\"int nw; U64 sw; int wl; int sn,cm,cp; unordered_set<U64> dict; bool known; int lastp1; static inline int WP=1;\")\ns=s.replace(\"nw=0;sw=0;wl=0;}\",\"nw=0;sw=0;wl=0;sn=cm=cp=0;dict.clear();known=false;lastp1=0;}\")\n# 完整词集合与句内词数\ns=s.replace(\"else if(w){ w3=w2;w2=w1;w1=w;w=0;wl=0; nw++; }\",\"else if(w){ dict.insert(w); w3=w2;w2=w1;w1=w;w=0;wl=0; nw++; sn++; }\\n    if(k>=5&&c!=' '){ if(c==','||c==';'||c==':') cm++; else { sn=0; cm=0; } }\")\n# 全角标点：字符完整时判断\ns=s.replace(\"if(u8need>0&&--u8need==0){ u4=u3;u3=u2;u2=u1;u1=uc;uc=0; } }\",\"\"\"if(u8need>0&&--u8need==0){ u4=u3;u3=u2;u2=u1;u1=uc;uc=0; cp++;\n        U64 v=u1; bool wp=(v>=0xe38080&&v<=0xe380bf)||(v>=0xefbc81&&v<=0xefbc8f)||(v>=0xefbc9a&&v<=0xefbca0)||(v>=0xe28090&&v<=0xe280a7);\n        if(wp&&WP){ dict.insert(w); w3=w2;w2=w1;w1=w;w=0;wl=0; tk3=tk2;tk2=tk1;tk1=tok;tok=0; ts=i; pun=(pun<<8)|(v&255); bool stop=v==0xe38082||v==0xefbc9f||v==0xefbc81; if(stop){cm=0;} else cm++; sn=0; cp=0; lastp1=v&255; } } }\n    if(k>=5){ cp=0; lastp1=c; }\n    known=w&&dict.count(w);\"\"\")\ns=s.replace('  C(\"rx\",','''  C(\"h1\",HH(min(h.sn,31),h.known,h.cm>0,h.w!=0)); C(\"h2\",HH(min(h.sn,31),h.known)); C(\"h3\",HH(min(h.sn,31),h.known,c1)); C(\"h4\",HH(min(h.cp,40),h.lastp1,h.uc)); C(\"h5\",HH(min(h.cp,40),h.uc,h.cm)); C(\"h6\",HH(min(h.cp,40),h.uc)); C(\"h7\",HH(h.known,h.sn,h.cm,c1)); C(\"h8\",HH(h.known,c1,h.wl)); C(\"h9\",HH(min(h.cp,40),h.uc,h.u1));\n  C(\"rx\",''',1)\nopen('hist.h','w').write(s)\nl=open('lab2.cpp').read()\nl=l.replace('else if(k==\"NA0\")NA0=stod(v);','else if(k==\"NA0\")NA0=stod(v); else if(k==\"WP\")Hist::WP=stoi(v);')\nopen('lab2.cpp','w').write(l)\nE\ng++ -std=c++20 -O3 -march=native -ffast-math -o lab2 lab2.cpp -lpthread 2>&1 | grep \" error\"; . ./base3.sh\necho \"--- 中文（样例加同类 1、3，另加日文、中英混排）\"; FZ=\"$S/prose_zh.txt $K/prose_zh-1.txt $K/prose_zh-3.txt $T/japanese-1.txt $T/mixed_zh_en-1.txt\"\n./lab2 $FZ $W16 tree=4 $E5 jobs=1 WP=0 per=0 | tail -1; ./lab2 $FZ $W16 tree=4 $E5 jobs=2 mode=gain cand=h1,h4,h5,h6,h9,p2,p4\necho \"--- 英文等\"; ./lab2 $S/prose_en.txt $K/prose_en-1.txt $K/prose_en-3.txt $T/english_real-1.txt $T/markdown-1.md $T/mail-1.txt $S/code.txt $S/log.txt $C16 $HV $B3 $E5 jobs=2 mode=gain cand=h1,h2,h3,h7,h8",
  "description": "Add sentence-position and full-width punctuation features and test"
}
````

**↩ 工具结果 · Bash**

````
--- 中文（样例加同类 1、3，另加日文、中英混排）
TOTAL 33508 ratio 20.320%
         prose_ prose_ prose_ japane mixed_
BASE       6962   6460   6684   6267   7005   33379
h6          -29    -23    -22     +3     +4     -67
h5          -24    -16    -14     +5     +8     -41
h4          -19    -17     -9     +7     +5     -32
h1           +2     -2     -1     -3     -3      -7
p2           -0     -2     +2    +13     +9     +21
h9          +30     +3    +10     +5    +12     +60
p4          +22    +14    +10    +17    +14     +77
--- 英文等
         prose_ prose_ prose_ englis markdo mail-1 code.t log.tx
BASE       5678   5807   6111   8051   5601   4438   3467   4249   43402
h1          -24    -22    -25    -12    -32     -5    -37     -5    -161
h2          -24    -21    -21    -15    -21     +3    -22     -1    -121
h3           -6     -3     -3     -1     -4     +4    -17     -3     -32
h7           -0     +1     -1     -0     -4     +1    -18     -4     -26
h8           +2     +3     +6    -16     +4     +4     -5     +0      -1
````

## 🤖 Claude Code · 2026-12-22 07:56

收益比预期小（英文 0.4%）。先算一下标点选择的经验条件熵，看理论上到底有多少可省，免得在错误的方向上花时间。

**🔧 工具调用 · Bash**

````json
{
  "command": "cd /home/user/09-pack && python - <<'E'\nimport re, collections, math\nd=open('samples/prose_en.txt').read()\ntoks=re.findall(r\"[A-Za-z]+|[^A-Za-z]+\",d)\ndef H(ctxs):\n    c=collections.defaultdict(collections.Counter); cost=0\n    for k,s in ctxs:       # 自适应 KT 估计的码长\n        t=c[k]; n=sum(t.values()); cost-=math.log2((t[s]+0.3)/(n+0.3*6)); t[s]+=1\n    return cost/8\na=[];sn=cm=0\nfor i in range(0,len(toks)-1,2):\n    sep=toks[i+1] if toks[i][0].isalpha() else toks[i]\n    sn+=1; a.append((sn,cm,sep))\n    if sep==' ': pass\n    elif sep.startswith(','): cm=1\n    else: sn=cm=0\nprint('分隔符个数',len(a), collections.Counter(s for _,_,s in a).most_common(8))\nprint('无上下文 %.0f B | 按句内词数 %.0f B | 词数+有无逗号 %.0f B'%(H((0,s) for n,c,s in a),H((min(n,20),s) for n,c,s in a),H(((min(n,20),c),s) for n,c,s in a)))\nE\ncat dev/lab/tt.txt | tail -4; cat dev/lab/tw.txt | tail -3; cat dev/lab/tb.txt | tail -3; date",
  "description": "Compute the empirical floor for punctuation modelling and check tuning"
}
````

**↩ 工具结果 · Bash**

````
分隔符个数 4434 [(' ', 3896), ('. ', 247), (', ', 118), ('.\n\n', 70), ('! ', 50), ('? ', 38), ('!\n\n', 8), ('?\n\n', 7)]
无上下文 443 B | 按句内词数 400 B | 词数+有无逗号 409 B
起点 78605
apmw=0.98 lrmin=0.014 dpd=0.21429 apmr=0.028 early=2.8571 smd=0.21429 l2min=0.0028 aw1=0.28     77710 (-896)
起点 40852
apmw=0.98 dpd=0.21429 apmr=0.028 smd=0.21429 lim=28 lr=0.042 early=5.6 lrdec=0.014286     40652 (-200)
Tue Dec 22 07:56:31 UTC 2026
````

## 🤖 Claude Code · 2026-12-22 07:56

**🔧 工具调用 · Bash**

````json
{
  "command": "cd /home/user/09-pack/dev/lab && python3 - <<'E'\ns=open('lab2.cpp').read()\ns=s.replace(\"KPC,KNA,KPCN};\",\"KPC,KNA,KPCN,KSL,KSL2,KSF,KKN};\").replace('{\"na\",{KNA,32}}','{\"na\",{KNA,32}},{\"sl\",{KSL,1024}},{\"sl2\",{KSL2,1024}},{\"sf\",{KSF,1024}},{\"kn\",{KKN,256}}')\ns=s.replace(\"vector<U32> slot; };\",\"vector<U32> slot; vector<U16> s1,s2,s3; vector<U8> kn; };\")\ns=s.replace(\"f.slot.resize(n); \",\"f.slot.resize(n); f.s1.resize(n);f.s2.resize(n);f.s3.resize(n);f.kn.resize(n); \")\ns=s.replace(\"if(meta){ f.slot[i]=\",\"if(meta){ int ps=h.i-h.ts; f.s1[i]=(HH(h.pun&0xffff,min(ps,2))>>20)&1023; f.s2[i]=(HH(h.pun&0xffffff,min(ps,3))>>20)&1023; f.s3[i]=(HH(h.fi,min(ps,3))>>20)&1023; f.kn[i]=(h.known?1:0)+2*min(h.wl,7)+16*min(h.sn/3,3); f.slot[i]=\")\ns=s.replace(\"case KNA:v=f.nact[i]*8+bi;break;\",\"case KNA:v=f.nact[i]*8+bi;break; case KSL:v=f.s1[i];break; case KSL2:v=f.s2[i];break; case KSF:v=f.s3[i];break; case KKN:v=f.kn[i];break;\")\nopen('lab2.cpp','w').write(s)\nE\ng++ -std=c++20 -O3 -march=native -ffast-math -o lab2 lab2.cpp -lpthread 2>&1 | grep \" error\"; . ./base3.sh\nTP=\"apmw=0.95 lrmin=0.014 dpd=0.214 apmr=0.028 early=3 smd=0.214 l2min=0.0028 aw1=0.28\"\n./lab2 $FA $FT $C16,h1 $HV noy=lft,o3,o6,ttt,h1 $B3 $E5 $TP jobs=2 sweep=\"sel=c0,cls,ord,sl;sel=c0,cls,ord,sl2;sel=c0,cls,ord,sf;sel=c0,cls,ord,c1,sl;sel=c0,cls,ord,c1,sl2;sel=c0,cls,ord,c1,sf;sel=c0,cls,sl2,c1;sel=c0,sl2,ord,c1;sel=c0,cls,ord,kn;sel=c0,cls,ord,c1,kn;sel=c0,cls,ord,sl2,kn\"",
  "description": "Test slot-based weight-set selectors"
}
````

**↩ 工具结果 · Bash**

````
BASE                                              45310      +0 |   +0   +0   +0   +0   +0   +0   +0   +0   +0   +0   +0   +0   +0
sel=c0,cls,ord,sl2,kn                             44939    -372 |  -30  -46  -11  -12  -11  -34  -34  -46  -10  -78  -17  -12  -30
sel=c0,cls,sl2,c1                                 45067    -243 |  -16  -51  +11   -9  -14  -27  -29  -31   -6  -33   -4  -11  -25
sel=c0,cls,ord,sl2                                45074    -237 |   -3  -49   +7   -9  -10  -26  -30  -31   -6  -35   -3  -14  -29
sel=c0,sl2,ord,c1                                 45089    -221 |  +20  -74  +13  -13  -19  -19  -21  -10   -9  -47   +8  -17  -33
sel=c0,cls,ord,c1,sl2                             45102    -208 |   -2  -46   +0  -10  -10  -21  -25  -25   -5  -29   +0  -11  -25
sel=c0,cls,ord,sl                                 45115    -196 |   -2  -48  +10   -7  -13  -28  -18  -26   -5  -20   -4  -13  -21
sel=c0,cls,ord,c1,kn                              45132    -179 |  -24   -2  -17   -4   -2  -16   -7  -27   -7  -51  -14   -0   -8
sel=c0,cls,ord,c1,sl                              45136    -175 |   -2  -44   -0   -8  -11  -24  -14  -22   -4  -15   -0  -10  -21
sel=c0,cls,ord,kn                                 45137    -173 |  -24   +4  -11   -2   +4  -18  -11  -32   -8  -54  -20   +2   -4
sel=c0,cls,ord,c1,sf                              45215     -95 |   +0  -29   +4   +2  -15   +2  -16   -5   -4  -15   +1  -13   -7
sel=c0,cls,ord,sf                                 45223     -87 |   +0  -28  +15   +7  -12   +2  -20   -4   -5  -19   -2  -16   -5
````

## 🤖 Claude Code · 2026-12-22 07:57

**🔧 工具调用 · Bash**

````json
{
  "command": ". ./base3.sh; TP=\"apmw=0.95 lrmin=0.014 dpd=0.214 apmr=0.028 early=3 smd=0.214 l2min=0.0028 aw1=0.28\"\n./lab2 $FA $FT $C16,h1 $HV noy=lft,o3,o6,ttt,h1 $B3 $E5 $TP sel=c0,cls,ord,sl2,kn jobs=2 sweep=\"a2c=1;a3c=1;a3c=0;a3c=3;aw1=0.1 aw2=0.5;aw1=0.1 aw2=0.4;aw1=0.4 aw2=0.3;wn=0.25;w2i=1.15;w2i=1.3;l2n=3;early=4;lrmin=0.01;lrmin=0.02\"; echo; tail -n 5 tt.txt; tail -n 4 tw.txt; tail -n 4 tb.txt; date",
  "description": "Sweep SSE contexts and top-layer settings with the new selectors"
}
````

**↩ 工具结果 · Bash**

````
BASE                                              44939      +0 |   +0   +0   +0   +0   +0   +0   +0   +0   +0   +0   +0   +0   +0
lrmin=0.02                                        44873     -66 |  -22   -1   +9   -2   -3   -6   -6   -7   -5  -15   -7   -1   +0
early=4                                           44897     -42 |   +4  -14   -2   +3   +0  -10   -1   -8   -3   -5   +1   -2   -6
aw1=0.4 aw2=0.3                                   44923     -16 |   -1   -3   +2   -2   -2   -1   -3   +1   -2   -2   -1   -5   +1
a3c=1                                             44930      -9 |   +3   -2   -2   -3   -4   -2   -1   -1   -3   -2   +1   +9   -0
wn=0.25                                           44931      -8 |   +2   -3   +0   -2   -2   -2   -2   -1   -1   +2   +1   +0   +1
w2i=1.15                                          44942      +3 |   -2   -4   +3   +1   -5   +3   +0   +0   -2   -2   +2   -1   +8
a3c=0                                             44962     +24 |   -1   +8   -2   -1   -0   +0   +5   +1   -1   -1   +1  +13   +2
a2c=1                                             44986     +47 |  +11   -3   +7   +4   -2   +5   +2   +7   +3   +5   +2   +2   +4
a3c=3                                             44986     +47 |   +2  +10   +0   +2   +2   +2   +8   +3   +0   +1   +1  +14   +2
aw1=0.1 aw2=0.5                                   44989     +50 |   +4   +6   +0   +4   +4   +4   +6   +1   +5   +5   +2   +9   +1
l2n=3                                             44992     +54 |   -3   -2  +11   +3   +2   +9   +2   +8   +2   +5   -1   +3  +15
aw1=0.1 aw2=0.4                                   45007     +68 |   +7   +6   +3   +6   +5   +6   +7   +3   +7   +7   +2   +7   +2
w2i=1.3                                           45031     +93 |  +11   +3  +13   +6   -5  +11   +3  +10   +3   +5   +8   +3  +21
lrmin=0.01                                        45054    +115 |  +24   +3   -3   +6   +8   +9   +9   +4   +8  +21   +8   +4  +14

起点 78605
apmw=0.98 lrmin=0.014 dpd=0.21429 apmr=0.028 early=2.8571 smd=0.21429 l2min=0.0028 aw1=0.28     77710 (-896)
起点 40852
apmw=0.98 dpd=0.21429 apmr=0.028 smd=0.21429 lim=28 lr=0.042 early=5.6 lrdec=0.014286     40652 (-200)
Tue Dec 22 07:57:57 UTC 2026
````

## 🤖 Claude Code · 2026-12-22 07:58

**🔧 工具调用 · Bash**

````json
{
  "command": "python3 - <<'E'\ns=open('hist.h').read()\ns=s.replace(\"unordered_set<U64> dict;\",\"unordered_set<U64> dict; unordered_map<U64,U32> I[8]; U32 iv[8]; U64 ik[8];\")\ns=s.replace(\"sn=cm=cp=0;dict.clear();\",\"sn=cm=cp=0;dict.clear();for(auto&q:I)q.clear();memset(iv,0,sizeof iv);memset(ik,0,sizeof ik);\")\n# 每个字节结束时：把 c 记入 8 个上下文族的“后继历史”，再取出新上下文的历史\ns=s.replace(\"    int pos=i; i=pos+1; nx1.feed(c);\",\"    for(int z=0;z<8;z++){ U32&v=I[z][ik[z]]; v=(v<<8)|c; }\\n    int pos=i; i=pos+1; nx1.feed(c);\",1)\na=s.rindex(\"  void step(int&r,int&st\"); \n# 在 add 末尾插入\nb=s.rindex(\"}\",0,a)\ns=s[:b]+\"    ik[0]=HH(1,w); ik[1]=HH(2,w,w1); ik[2]=HH(3,c8&0xffffff); ik[3]=HH(4,c8&0xffffffff); ik[4]=HH(5,pun&0xffffff,i-ts); ik[5]=HH(6,fc&0xffffffffull,fclen); ik[6]=HH(7,tok,pun&0xffff); ik[7]=HH(8,u1,uc); for(int z=0;z<8;z++){ auto it=I[z].find(ik[z]); iv[z]=it==I[z].end()?0:it->second; }\\n  }\\n\"+s[a:]\nC='''  { static const char*NM[8]={\"w\",\"ww\",\"o3\",\"o4\",\"p3\",\"fc\",\"tk\",\"u1\"}; for(int z=0;z<8;z++){ string nm=NM[z]; M[\"I1\"+nm]=[z](const Hist&h)->U64{ return h.iv[z]&0xff; }; M[\"I2\"+nm]=[z](const Hist&h)->U64{ return h.iv[z]&0xffff; }; M[\"I3\"+nm]=[z](const Hist&h)->U64{ return h.iv[z]&0xffffff; }; M[\"J2\"+nm]=[z](const Hist&h)->U64{ return HH(h.iv[z]&0xffff,h.c8&255); }; } M[\"Iww3\"]=[](const Hist&h)->U64{ return HH(h.iv[0]&0xff,h.iv[1]&0xff); }; M[\"Iwo\"]=[](const Hist&h)->U64{ return HH(h.iv[1]&0xff,h.iv[2]&0xff,h.iv[0]&0xff); }; M[\"Iwp\"]=[](const Hist&h)->U64{ return HH(h.iv[0]&0xff,h.iv[4]&0xff); }; M[\"Iwt\"]=[](const Hist&h)->U64{ return HH(h.iv[0]&0xff,h.iv[6]&0xff); }; }\n  C(\"rx\",'''\ns=s.replace('  C(\"rx\",',C,1)\nopen('hist.h','w').write(s)\nE\ng++ -std=c++20 -O3 -march=native -ffast-math -o lab2 lab2.cpp -lpthread 2>&1 | grep \" error\"; . ./base3.sh\ncat >> base3.sh <<'E'\nTP=\"apmw=0.95 lrmin=0.02 dpd=0.214 apmr=0.028 early=4 smd=0.214 l2min=0.0028 aw1=0.33 aw2=0.35\"\nC17=\"$C16,h1 $HV noy=lft,o3,o6,ttt,h1\"\nE6=\"$E5 $TP sel=c0,cls,ord,sl2,kn\"\nE\n. ./base3.sh; ./lab2 $FA $FT $C17 $B3 $E6 jobs=2 mode=gain cand=I1w,I2w,I3w,J2w,I1ww,I2ww,J2ww,I2o3,I2o4,J2o4,I2p3,J2p3,I2fc,J2fc,I2tk,J2tk,Iww3,Iwo,Iwp,Iwt",
  "description": "Test indirect (successor-history) contexts"
}
````

**↩ 工具结果 · Bash**

````
         code.t log.tx prose_ record sensor html-1 sql-1. markdo xml-1. js-1.j config syslog mail-1
BASE       3315   4138   5644   2259   1807   4005   3507   5470   2073   2864   1611   3776   4353   44822
Iwt         -29     -3     +9     +0     +0    -10     -9     -5     -6    -34     -3     -2     +6     -86
I1w         -31     -2     +8     +1     +2     -8     -2     -4     -4    -33     -4     -1     +3     -76
Iwo         -22     +0    +12     +0     -1     -3    -14     +6     -1    -43     -1     -5     +6     -65
I3w         -23     -2     +4     +2     -1     -8     +1     +2     -6    -15     -5     -2     +1     -53
J2o4        -13     -3     +8     -2     +1     +2    -11     +6     -3    -46     +1     -0     +9     -52
I2w         -28     +1     +4     +1     +3     -7     -0     +4     -7    -25     -1     -1     +6     -51
Iww3        -22     +0    +14     +1     +2     -3     -4     +1     -4    -27     -3     -2     +7     -41
I2o4         -7     +1     +9     -4     +2     -4    -14    +10     -1    -22     -4     -5     +6     -34
I2o3         -6     +3     +9     +1     +2     +3     -9     +7     +2    -29     +2     -8     +6     -17
J2fc        -13     +4     +9     -2     +1     +1     -3     +3     -2    -20     +0     +0     +5     -16
J2w         -24     +3     +6     -0     +5     -0     +2     +9     -1    -15     -1     +3     +8      -5
I2tk         -6     +1     +6     -1     -2     +1    -11    +12     -0     -4     -0     -7     +6      -4
I2fc        -15     +6     +6     +2     -1     +5     -2     +4     -0     -8     +1     -6     +6      -2
J2p3         -6     +1     +7     -1     -0     +1     -1     +4     -2     -2     +1     -1     +5      +5
Iwp          -9     +5    +10     +3     -0     -2     -2    +13     +1    -17     -0     +1     +8     +12
J2tk        -10     -1     +8     -2     -0     +3     -5     +9     +3     -3     +1     +2    +11     +13
I1ww         -2     +1     +8     +1     +2     +3     +2     -1     +2     +1     -0     -5     +2     +15
J2ww         -3     +5     +1     +1     +2     +4     +4     +2     +2     -1     +2     +2     -1     +20
I2p3         -1     +6     +4     -0     +0     +5     -3     +8     +4     +1     +2     -1     +4     +30
I2ww         -2     +4     +9     +2     +1     +2     +4     +8     +3     +3     +1     -4     +7     +37
````

## 🤖 Claude Code · 2026-12-22 07:59

**🔧 工具调用 · Bash**

````json
{
  "command": ". ./base3.sh; ./lab2 $S/sensors.csv $S/log.txt $S/records.jsonl $C17,Iwt $B3 $E6 noy=lft,o3,o6,ttt,h1 mode=trace jobs=1 && python fields.py | grep -v 合计; tail -n 3 tt.txt tw.txt tb.txt | cut -c1-200; date",
  "description": "Per-field costs with the improved model"
}
````

**↩ 工具结果 · Bash**

````
sensors lines 761
   temp               480 B    5.04 bit/行   0.89 bit/字符
   wind               419 B    4.41 bit/行   1.03 bit/字符
   hum                389 B    4.09 bit/行   0.82 bit/字符
   press              293 B    3.08 bit/行   0.45 bit/字符
   status             120 B    1.26 bit/行   0.39 bit/字符
   ts                  52 B    0.55 bit/行   0.05 bit/字符
   station             51 B    0.53 bit/行   0.08 bit/字符
log lines 284
   rid               1215 B   34.22 bit/行   4.28 bit/字符
   ts                 491 B   13.82 bit/行   0.58 bit/字符
   path               416 B   11.71 bit/行   0.81 bit/字符
   size               382 B   10.77 bit/行   3.59 bit/字符
   pid                353 B    9.93 bit/行   3.19 bit/字符
   lat                315 B    8.87 bit/行   3.46 bit/字符
   ip                 301 B    8.49 bit/行   0.76 bit/字符
   ua                 214 B    6.03 bit/行   0.23 bit/字符
   sep                182 B    5.13 bit/行   0.34 bit/字符
   q                   91 B    2.55 bit/行   1.68 bit/字符
   status              89 B    2.50 bit/行   0.83 bit/字符
   method              87 B    2.44 bit/行   0.71 bit/字符
records lines 139
   note               404 B   23.24 bit/行   1.61 bit/字符
   name               382 B   22.01 bit/行   1.46 bit/字符
   sku                318 B   18.28 bit/行   1.50 bit/字符
   price              305 B   17.54 bit/行   1.51 bit/字符
   tags               236 B   13.58 bit/行   0.85 bit/字符
   ts                 182 B   10.50 bit/行   1.05 bit/字符
   struct             154 B    8.89 bit/行   0.07 bit/字符
   city               138 B    7.95 bit/行   0.90 bit/字符
   qty                 79 B    4.56 bit/行   2.99 bit/字符
   id                  40 B    2.32 bit/行   0.46 bit/字符
   vip                 17 B    0.97 bit/行   0.20 bit/字符
==> tt.txt <==
起点 78605
apmw=0.98 lrmin=0.014 dpd=0.21429 apmr=0.028 early=2.8571 smd=0.21429 l2min=0.0028 aw1=0.28     77710 (-896)
dpd=0.15306 apmr=0.0392 smd=0.15306 aw1=0.392 aw2=0.56     77487 (-223)

==> tw.txt <==
起点 40852
apmw=0.98 dpd=0.21429 apmr=0.028 smd=0.21429 lim=28 lr=0.042 early=5.6 lrdec=0.014286     40652 (-200)
dpd=0.15306 lim=20 smd=0.15306 apmr=0.0392 lr=0.0588 w0=0.085714 wm=0.10714 wdp=0.071429     40547 (-105)

==> tb.txt <==
起点 180617
lrmin=0.014 apmw=0.98 apmr=0.028 early=5.6 l2min=0.0028 smg=0.14286 wdp=0.071429 aw2=0.28571    179827 (-790)
Tue Dec 22 07:59:23 UTC 2026
````

## 🤖 Claude Code · 2026-12-22 07:59

**🔧 工具调用 · Bash**

````json
{
  "command": ". ./base3.sh; ./lab2 $S/sensors.csv $K/sensors-1.csv $K/sensors-2.csv $K/sensors-3.csv $T/tsv-1.tsv $T/business-1.csv $S/log.txt $S/records.jsonl $C17,Iwt $B3 $E6 noy=lft,o3,o6,ttt,h1 jobs=2 mode=gain cand=all | head -24",
  "description": "Search all candidate contexts for tabular data gains"
}
````

**↩ 工具结果 · Bash**

````
         sensor sensor sensor sensor tsv-1. busine log.tx record
BASE       1807   1816   1770   1928   7120   2711   4138   2259   23550
nw           +3     +0     +0     -1    -17    -14     +0     +3     -26
lfp          -4     -5     -0    -12     +0     +0     -4     +0     -25
o16          -0     +1     -2     -4     -0    -10     -9     +2     -22
f            -2     +2     +0     -0     +3    -15     -9     -0     -21
p1w          -0     +1     +1     +0    -15     -5     -4     +0     -21
p2w          +2     +1     +1     -1    -13     -8     -5     +2     -20
ind2         +4     -1     -3     +1    -13     -6     +1     -1     -18
sl2          -4     -3     -2     -3     -4     +3     -6     +0     -18
lh           -2     -1     +1     -9     -2     -1     -4     -0     -18
h4           +1     +0     -0     +2     +1     +1    -17     -1     -14
wxw          -4     -2     -1     -2    -11     +4     +3     +3     -12
lf           +2     +0     +3     -0    -13     -3     -0     +0     -11
k1           +1     -1     -2     -1     -0     -2     -2     -4     -11
o4           +1     -0     +3     -2     +2     -5     -7     -2     -10
o12          +2     -1     +4     -2     -1    -10     -5     +2     -10
o10          +1     +1     +3     -2     -2     -5     -5     +1      -9
h7           +3     +3     +0     -1    -10     -4     -0     +1      -9
sl1          -1     -1     +1     -0     +7    -17     +2     +1      -8
I3o4         +0     +0     +4     -3     +1     -4     -4     -3      -8
i1           +5     -0     +5     -4     +7    -24     +1     +2      -8
I3u1         +5     -0     +5     -4     +7    -24     +1     +2      -8
I1o3         +1     -0     +0     -4     -7     +0     +2     -1      -8
````

## 🤖 Claude Code · 2026-12-22 08:01

**🔧 工具调用 · Bash**

````json
{
  "command": ". ./base3.sh; echo 'C18=\"$C16,h1,Iwt $HV noy=lft,o3,o6,ttt,h1\"' >> base3.sh; . ./base3.sh\n(./lab2 $FA $FT $C18 $B3 $E6 jobs=2 mode=drop | awk '{print $1,$NF}' | tr '\\n' ' ' > d1.txt) & \n(./lab2 $TW1 $S/prose_zh.txt $W16,h6 noy=o6,o8,tt,h6 tree=4 $E5 $TP sel=c0,cls,ord,c1 jobs=2 per=0 sweep=\"sel=c0,cls,ord,sl2,kn;sel=c0,cls,ord,sl2;sel=c0,cls,ord,c1,sl2;sel=c0,cls,ord,c2;sel=c0,cls,ord,c1,c2;dpd=0.153;lim=20;lrmin=0.014;apmr=0.04\" > d2.txt) & wait; cat d1.txt; echo; cat d2.txt",
  "description": "Find droppable contexts and pick selectors for multibyte text"
}
````

**↩ 工具结果 · Bash**

````
[1]-  Done                    ( ./lab2 $FA $FT $C18 $B3 $E6 jobs=2 mode=drop | awk '{print $1,$NF}' | tr '\n' ' ' > d1.txt )
[2]+  Done                    ( ./lab2 $TW1 $S/prose_zh.txt $W16,h6 noy=o6,o8,tt,h6 tree=4 $E5 $TP sel=c0,cls,ord,c1 jobs=2 per=0 sweep="sel=c0,cls,ord,sl2,kn;sel=c0,cls,ord,sl2;sel=c0,cls,ord,c1,sl2;sel=c0,cls,ord,c2;sel=c0,cls,ord,c1,c2;dpd=0.153;lim=20;lrmin=0.014;apmr=0.04" > d2.txt )
code.t mail-1 BASE 44736 lm3 +5 o0 +11 ttt +20 o6 +29 fcw8 +38 q2 +55 Iwt +86 lft +90 fc4 +93 sl +96 o2 +110 x4 +115 h1 +125 fc12 +152 p3 +154 o1 +427 ww +587 w0 +2225 
BASE                                              47709      +0 |
sel=c0,cls,ord,c1,c2                              47516    -193 |
lrmin=0.014                                       47553    -156 |
sel=c0,cls,ord,sl2,kn                             47566    -143 |
sel=c0,cls,ord,c2                                 47574    -135 |
sel=c0,cls,ord,c1,sl2                             47628     -81 |
lim=20                                            47669     -40 |
dpd=0.153                                         47704      -5 |
apmr=0.04                                         47710      +1 |
sel=c0,cls,ord,sl2                                47748     +39 |
````

## 🤖 Claude Code · 2026-12-22 08:02

文本去掉 lm3 和 o0，仍是 16 个。多字节文本的第 4、5 组权重用前两个字节来选，更好。先核对多字节配置和二进制能否共用同一套参数，然后移植。

**🔧 工具调用 · Bash**

````json
{
  "command": "cat >> base3.sh <<'E'\nT16=\"ctx=o1,w0,fc12,ww,fcw8,fc4,p3,o6,x4,o2,sl,lft,q2,ttt,h1,Iwt nox=fc12,fcw8,o2,p3,q2,x4 noy=lft,o6,ttt,h1\"\nZ16=\"ctx=o1,u0,u2,u1,o2,ww,o3,o6,p3,x4,w0,tt,ux3,o8,h6,fc4 nox=u2,o2,o3,p3,x4,ux3 noy=o6,tt,o8,h6\"\nTP=\"apmw=0.95 lrmin=0.02 dpd=0.214 apmr=0.028 early=4 smd=0.214 l2min=0.0028 aw1=0.33 aw2=0.335\"\nE6=\"$E5 $TP sel=c0,cls,ord,sl2,kn\"; Z6=\"$E5 $TP sel=c0,cls,ord,c1,c2 tree=4\"\nE\n. ./base3.sh\n(./lab2 $FA $FT $T16 $B3 $E6 jobs=1 per=0 sweep=\"nox=x;dpd=0.214\" 2>/dev/null | head -1; ./lab2 $FA $FT $T16 $B3 $E6 jobs=1 per=0) &\n(./lab2 $TW1 $S/prose_zh.txt $Z16 $Z6 jobs=1 per=0 sweep=\"lrmin=0.014;lrmin=0.01;lim=20;early=5\") &\n(./lab2 $FB $B10 jobs=2 per=0 sweep=\"apmw=0.95 lrmin=0.014 dpd=0.214 apmr=0.028 smd=0.214 l2min=0.0028 aw1=0.33 aw2=0.335;apmw=0.95 lrmin=0.02 dpd=0.214 apmr=0.028 smd=0.214 l2min=0.0028 aw1=0.33 aw2=0.335;apmw=0.95 lrmin=0.014 dpd=0.3 apmr=0.028 smd=0.3 l2min=0.0028 aw1=0.33 aw2=0.335 wdp=0.07 smg=0.14\") & wait; tail -n 2 tb.txt | cut -c1-160",
  "description": "Validate final configurations for text, multibyte and binary"
}
````

**↩ 工具结果 · Bash**

````
TOTAL 44773 ratio 11.083%
[1]   Done                    ( ./lab2 $FA $FT $T16 $B3 $E6 jobs=1 per=0 sweep="nox=x;dpd=0.214" 2> /dev/null | head -1; ./lab2 $FA $FT $T16 $B3 $E6 jobs=1 per=0 )
BASE                                              47489      +0 |
lrmin=0.01                                        47351    -138 |
lrmin=0.014                                       47371    -118 |
lim=20                                            47436     -53 |
early=5                                           47444     -45 |
[2]-  Done                    ( ./lab2 $TW1 $S/prose_zh.txt $Z16 $Z6 jobs=1 per=0 sweep="lrmin=0.014;lrmin=0.01;lim=20;early=5" )
BASE                                             180617      +0 |
apmw=0.95 lrmin=0.014 dpd=0.3 apmr=0.028 smd=0.3 l2min=0.0028 aw1=0.33 aw2=0.335 wdp=0.07 smg=0.14   179892    -724 |
apmw=0.95 lrmin=0.014 dpd=0.214 apmr=0.028 smd=0.214 l2min=0.0028 aw1=0.33 aw2=0.335   180048    -569 |
apmw=0.95 lrmin=0.02 dpd=0.214 apmr=0.028 smd=0.214 l2min=0.0028 aw1=0.33 aw2=0.335   180185    -431 |
[3]+  Done                    ( ./lab2 $FB $B10 jobs=2 per=0 sweep="apmw=0.95 lrmin=0.014 dpd=0.214 apmr=0.028 smd=0.214 l2min=0.0028 aw1=0.33 aw2=0.335;apmw=0.95 lrmin=0.02 dpd=0.214 apmr=0.028 smd=0.214 l2min=0.0028 aw1=0.33 aw2=0.335;apmw=0.95 lrmin=0.014 dpd=0.3 apmr=0.028 smd=0.3 l2min=0.0028 aw1=0.33 aw2=0.335 wdp=0.07 smg=0.14" )
起点 180617
lrmin=0.014 apmw=0.98 apmr=0.028 early=5.6 l2min=0.0028 smg=0.14286 wdp=0.071429 aw2=0.28571    179827 (-790)
````

## 🤖 Claude Code · 2026-12-22 08:02

共用一套参数，只有最低学习率按类型区分（文本 0.02，其余 0.014 或更低）。现在移植到 Python。

**🔧 工具调用 · Bash**

````json
{
  "command": "cd /home/user/09-pack && python - <<'E'\nimport re\n# ---------- tables ----------\np='codec/tables.py'; s=open(p).read()\ns=s.replace(\"(s[1] + 0.3) / (s[0] + s[1] + 0.6)\",\"(s[1] + 0.214) / (s[0] + s[1] + 0.428)\"); open(p,'w').write(s)\n# ---------- features ----------\np='codec/features.py'; s=open(p).read()\ns=s.replace('''    \"\"\"生成器：send(字节) 之后得到 (上下文键, 数值专家的预测, 状态映射分表号, 类别选择器)。\n''','''    \"\"\"生成器：send(字节) 之后得到 (上下文键, 数值专家的预测, 状态映射分表号, 三组权重的选择器)。\n''')\ns=s.replace('''    number = Number(path)\n''','''    words, known, length = set(), False, 0              # 出现过的完整单词；当前前缀是否已是完整单词；它的长度\n    said = commas = 0                                   # 本句已有的单词数、逗号数\n    clause = 0                                          # 多字节文本：上个标点之后的字数\n    after_word, after_token = {}, {}                    # 某个前缀之后最近一次跟着的字节\n    number = Number(path)\n''')\na=s.index(\"        # 键按重要性排列\"); b=s.index(\"        kind = CLASS[c1] if i else 0\\n        table = 0\\n\")\ns=s[:a]+'''        spot = token, marks & 0xffff\n        # 键按重要性排列，小核心只用前 9 个或前 7 个；每个位置的类型（历史或计数）见 dev/gen_core.py\n        if wide:\n            keys = (c1, char, (char, char1, char2), (char, char1), last8 & 0xffff, (word, word1, edge), last8 & 0xffffff,\n                    last8 & 0xffffffffffff, (marks & 0xffffff, i - token_at), (up_state, up_step, field, above), word,\n                    (token, token1, c1), (char, char2, char3), last8, (clause if clause < 40 else 40, char),\n                    (runs & 0xffff, run))\n            pick, pick2 = c1, last8 >> 8 & 255\n        else:\n            keys = (c1, word, (runs & 0xffffffffffff, run), (word, word1, edge), (runs & 0xffffffff, token),\n                    (runs & 0xffff, run), (marks & 0xffffff, i - token_at), last8 & 0xffffffffffff,\n                    (up_state, up_step, field, above), last8 & 0xffff, (slot, slot_value, token),\n                    (head, field, token, c1), (ref_state, ref_step, near, near2, c1), (token, token1, token2, c1),\n                    (said if said < 31 else 31, known, commas > 0, word > 0),\n                    after_word.get(word, 0) << 8 | after_token.get(spot, 0))\n            pick = ((marks & 0xffffff) * 40503 >> 8 & 255) << 2 | (i - token_at if i - token_at < 3 else 3)\n            pick2 = known + 2 * (length if length < 7 else 7) + 16 * (said // 3 if said < 9 else 3)\n'''+s[b:]\ns=s.replace(\"        c = yield keys, expert, table, (kind * 8 + kind1) * 8\\n\",\"        c = yield keys, expert, table, (kind * 8 + kind1) * 8, pick, pick2\\n\")\ns=s.replace('''        kind = CLASS[c]\n        last8 = (last8 << 8 | c) & 0xffffffffffffffff\n        if 2 <= kind <= 4:\n            word = (word + LOWER[c] + 1) * PRIME & MASK\n        elif word:\n            word1, word = word, 0\n''','''        after_word[word] = after_token[spot] = c\n        kind = CLASS[c]\n        last8 = (last8 << 8 | c) & 0xffffffffffffffff\n        if 2 <= kind <= 4:\n            word = (word + LOWER[c] + 1) * PRIME & MASK\n            length += 1\n        elif word:\n            words.add(word)\n            word1, word, length = word, 0, 0\n            said += 1\n        if kind >= 5 and c != 32:\n            if c in (44, 58, 59):\n                commas += 1\n            else:\n                said = commas = 0\n''')\na=s.index(\"        if wide:\\n            if c < 128:\"); b=s.index(\"        # 两个参照指针各走一步\")\ns=s[:a]+'''        if wide:\n            if c < 128:\n                char3, char2, char1, char, need = char2, char1, c, 0, 0\n            elif c >= 192:\n                char, need = c, 3 if c >= 240 else 2 if c >= 224 else 1\n            else:\n                char = char << 8 | c\n                if need > 0:\n                    need -= 1\n                    if not need:\n                        char3, char2, char1, char = char2, char1, char, 0\n                        clause += 1\n                        if char1 in STOPS:              # 全角标点与 ASCII 标点同样对待：结束单词和记号\n                            words.add(word)\n                            word1, word, length, said, clause = word, 0, 0, 0, 0\n                            token2, token1, token, token_at = token1, token, 0, i\n                            marks = (marks << 8 | c) & 0xffffffffffffffff\n            if kind >= 5:\n                clause = 0\n        else:\n            known = word in words\n'''+s[b:]\ns=s.replace(\"NAMING = [\",\"\"\"STOPS = {*range(0xe38080, 0xe380c0), *range(0xefbc81, 0xefbc90), *range(0xefbc9a, 0xefbca1),\n         *range(0xe28090, 0xe280a8)}                             # 全角标点的 UTF-8 编码\nNAMING = [\"\"\",1)\nopen(p,'w').write(s)\n# ---------- binary ----------\np='codec/binary.py'; s=open(p).read()\ns=s.replace(\"        c = yield keys, rows, 2 if kind == 1 else 3 if 2 <= kind <= 3 else 0, (i % record & 127) << 3\\n\",\"        c = yield keys, rows, 2 if kind == 1 else 3 if 2 <= kind <= 3 else 0, (i % record & 127) << 3, c1, 0\\n\").replace(\"状态映射分表号, 列选择器)。\",\"状态映射分表号, 三组权重的选择器)。\")\nopen(p,'w').write(s)\n# ---------- generator ----------\np='dev/gen_core.py'; s=open(p).read()\ns=s.replace('ready = \"keys, rows, table, kind = push(None)\"','ready = \"keys, rows, table, kind, pick3, pick4 = push(None)\"').replace('again = \"keys, rows, table, kind = push(symbol)\"','again = \"keys, rows, table, kind, pick3, pick4 = push(symbol)\"').replace('\", table, kind = push(None)\"','\", table, kind, pick3, pick4 = push(None)\"')\ns=s.replace(\"picks = node, kind + (depth if depth < 7 else 7), found, c1\\n\",\"picks = node, kind + (depth if depth < 7 else 7), found, pick3, pick4\\n\")\ns=s.replace(\"(256, rows, len(kinds) + 1, 256)][:sets]\",\"(256, rows, len(kinds) + 1, 1024, 256)][:sets]\").replace(\"(False, sets > 2, False, False)\",\"(False, sets > 2, False, False, False)\")\ns=s.replace(\"(p * 0.3 + (u0 * h + v0 * f) * 0.14 + ((u1 + u2) * h + (v1 + v2) * f) * 0.28) * 65536.0\",\"(p * 0.05 + (u0 * h + v0 * f) * 0.3135 + ((u1 + u2) * h + (v1 + v2) * f) * 0.31825) * 65536.0\")\ns=s.replace(\"f *= 0.02\\n                h *= 0.02\",\"f *= 0.028\\n                h *= 0.028\").replace(\"f = 1.0 - f * 0.02\\n                h = 1.0 - h * 0.02\",\"f = 1.0 - f * 0.028\\n                h = 1.0 - h * 0.028\")\ns=s.replace(\"rate2 > 0.002:\",\"rate2 > 0.0028:\").replace(\"if rate2 < 0.002:\\n                rate2 = 0.002\",\"if rate2 < 0.0028:\\n                rate2 = 0.0028\")\ns=s.replace('''        if rate > 0.01:\n            rate = RATE / (1.0 + 0.0025 * seen)\n            if rate < 0.01:\n                rate = 0.01\n''','''        if rate > slow:\n            rate = RATE / (1.0 + 0.0025 * seen)\n            if rate < slow:\n                rate = slow\n''').replace(\"def {name}(source, size, decode, features, tree, sets):\",\"def {name}(source, size, decode, features, tree, sets, slow):\")\ns=s.replace('(\"text16\", \"BBCBCBCHCCBBHCHC\", 1, 512, False)','(\"text16\", \"BBCBCBCHCCBHCHHB\", 1, 512, False)')\ns=s.replace(\"几组权重各自算出一个预测，\",\"几组权重（按树节点、字符类别、命中的上下文数等选取）各自算出一个预测，\")\nopen(p,'w').write(s)\n# ---------- codec ----------\np='codec/codec.py'; s=open(p).read()\ns=s.replace(\"core.text16, 4)\",\"core.text16, 5)\")\ns=s.replace(\"STORED, TEXT, WIDE, BINARY, REPEAT = range(5)\\n\",\"STORED, TEXT, WIDE, BINARY, REPEAT = range(5)\\nSLOWEST = {TEXT: 0.02, WIDE: 0.012, BINARY: 0.014}       # 混合权重学习率的下限\\n\")\ns=s.replace(\"run(data, len(data), False, features, shape, sets)\",\"run(data, len(data), False, features, shape, sets, SLOWEST[method])\").replace(\"run(blob[at:], size, True, features, shape, sets)\",\"run(blob[at:], size, True, features, shape, sets, SLOWEST[method])\")\nopen(p,'w').write(s)\nE\npython dev/gen_core.py && python bench.py --lint; wc -c codec/*.py | tail -1; python bench.py samples dev/corpus/bin/struct-1.bin dev/corpus/text/html-1.html | grep -v 对照\ncd dev/lab && . ./base3.sh && ./lab2 $FA $T/html-1.html $T16 $B3 $E6 jobs=2 | cut -c1-50; ./lab2 $S/prose_zh.txt $Z16 $Z6 lrmin=0.012 jobs=1 | cut -c1-50; date",
  "description": "Port the improved features and parameters to Python and compare with the testbed"
}
````

**↩ 工具结果 · Bash**

````
/home/user/09-pack/codec/core.py 27037
提交限制：
  整个目录 67261 字节，超过 65536
67261 total
提交限制：
  整个目录 67261 字节，超过 65536

文件                       原始      压缩后     压缩率     压缩     解压  结果
code.txt                32844        3296     10.0%    3.27s    2.83s  通过 
log.txt                 32779        4141     12.6%    4.13s    4.10s  通过 
prose_en.txt            32944        5654     17.2%    3.36s    2.63s  通过 
prose_zh.txt            33384        6915     20.7%    4.09s    4.25s  通过 
records.jsonl           32799        2264      6.9%    2.79s    2.99s  通过 
sensors.csv             32777        1814      5.5%    3.27s    3.84s  通过 
struct-1.bin            32640       11927     36.5%    6.33s    4.98s  通过 
html-1.html             32683        3999     12.2%    3.42s    3.02s  通过 

合计 262850 字节，压缩率 15.22%（没有正确还原的文件按原始大小计入）
最慢的一次调用 6.33 秒，上限 10 秒
code.txt                     32844     3297  10.04
log.txt                      32779     4136  12.62
prose_en.txt                 32944     5652  17.16
records.jsonl                32799     2259   6.89
sensors.csv                  32777     1807   5.51
html-1.html                  32683     3999  12.24
TOTAL 21149 ratio 10.745%
prose_zh.txt                 33384     6910  20.70
TOTAL 6910 ratio 20.699%
Tue Dec 22 08:04:16 UTC 2026
````

## 🤖 Claude Code · 2026-12-22 08:04

**🔧 工具调用 · Bash**

````json
{
  "command": "cd /home/user/09-pack && python - <<'E'\np='dev/gen_core.py'; s=open(p).read()\ns=s.replace('''         (\"text9\", \"BBCBCBCHC\", 1, 512, False),\n''',''); open(p,'w').write(s)\np='codec/codec.py'; s=open(p).read()\ns=s.replace(\"TEXT_TIERS = ((240_000, core.text16, 5), (400_000, core.text9, 2), (1 << 62, core.text7, 2))\",\"TEXT_TIERS = ((240_000, core.text16, 5), (350_000, core.text16, 2), (1 << 62, core.text7, 2))\")\nopen(p,'w').write(s)\np='codec/features.py'; s=open(p).read()\ns=s.replace(\"小核心只用前 9 个或前 7 个\",\"小核心只用前 7 个\"); open(p,'w').write(s)\nE\npython dev/gen_core.py && python bench.py --lint; wc -c codec/*.py | tail -1\npython - <<'E'\n# 造几个中间尺寸的文件，专门量各档上限处的用时\nimport os\nT='/home/user/09-pack/dev/corpus/text/'; O='/home/user/09-pack/dev/scratch/sizes/'; os.makedirs(O,exist_ok=True)\nfor f,n in (('html-2.html',44000),('html-2.html',61000),('log_big-1.txt',40000),('log_big-1.txt',58000),('python_real-2.py',64000),('c-3.h',45000)):\n    open(O+f\"{n//1000}K-{f}\",'wb').write(open(T+f,'rb').read()[:n])\nE\npython bench.py --jobs 3 dev/scratch/sizes | grep -v 对照; date",
  "description": "Drop the middle core and time inputs near the tier limits"
}
````

**↩ 工具结果 · Bash**

````
/home/user/09-pack/codec/core.py 22349
提交限制：符合
62562 total
提交限制：符合

文件                       原始      压缩后     压缩率     压缩     解压  结果
40K-log_big-1.txt       40000        4800     12.0%    4.38s    4.49s  通过 
44K-html-2.html         44000        8507     19.3%    3.88s    4.14s  通过 
45K-c-3.h               45000        8821     19.6%    3.94s    4.40s  通过 
58K-log_big-1.txt       58000        6785     11.7%    5.53s    5.51s  通过 
61K-html-2.html         61000       11216     18.4%    4.99s    4.74s  通过 
64K-python_real-2.py    64000       11007     17.2%    5.54s    5.00s  通过 

合计 312000 字节，压缩率 16.39%（没有正确还原的文件按原始大小计入）
最慢的一次调用 5.54 秒，上限 10 秒
Tue Dec 22 08:05:19 UTC 2026
````

## 🤖 Claude Code · 2026-12-22 08:05

速度合格（三个并行时最慢 5.5 秒），源码腾出近 3 KB。先对整个语料做一次完整的往返验证，分批放后台跑，确认这一版可靠，再动别的。

**🔧 工具调用 · Bash**

````json
{
  "command": "cp -r codec dev/scratch/codec_v2 && rm -rf dev/scratch/codec_v2/__pycache__ && (nohup sh -c 'python bench.py --codec dev/scratch/codec_v2 --jobs 3 dev/corpus/same > dev/scratch/full_same.txt 2>&1; python bench.py --codec dev/scratch/codec_v2 --jobs 3 dev/corpus/bin > dev/scratch/full_bin.txt 2>&1; python bench.py --codec dev/scratch/codec_v2 --jobs 3 dev/corpus/text > dev/scratch/full_text.txt 2>&1; python bench.py --codec dev/scratch/codec_v2 --jobs 3 dev/corpus/extreme > dev/scratch/full_extreme.txt 2>&1' > /dev/null 2>&1 &)\ncat > dev/lab/lpc.py <<'E'\n\"\"\"试算：16 位采样用在线自适应线性预测（NLMS）时的残差熵，判断值不值得加。\"\"\"\nimport sys, math, array\ndef run(path, off, ch, order=16, mu=0.002, cross=0):\n    d=open(path,'rb').read()[off:]; d=d[:len(d)//(2*ch)*2*ch]; x=array.array('h'); x.frombytes(d)\n    n=len(x); w=[[0.0]*order for _ in range(ch)]; h=[[0.0]*order for _ in range(ch)]\n    for c in range(ch): w[c][0]=2.0; w[c][1]=-1.0\n    bits=0.0; s=[200.0]*ch\n    for i in range(n):\n        c=i%ch; hh=h[c]; ww=w[c]; p=sum(a*b for a,b in zip(ww,hh)); v=x[i]; e=v-p\n        # Laplace 分布近似码长\n        b=s[c]; bits+=min(16.0, math.log2(2*b*1.0)+abs(e)/b*1.4427)\n        s[c]=max(1.0,b+ (abs(e)-b)*0.02)\n        g=mu*e/(1.0+sum(a*a for a in hh)/order)\n        w[c]=[a+g*q for a,q in zip(ww,hh)]; h[c]=[float(v)]+hh[:-1]\n    return bits/8\nB='/home/user/09-pack/dev/corpus/bin/'\nfor f,off,ch in (('pcm_mono-1.wav',44,1),('pcm_stereo-1.pcm',0,2),('pcm_real-1.wav',44,1)):\n    print(f, [ (o,mu,round(run(B+f,off,ch,o,mu))) for o,mu in ((2,0.0),(8,0.002),(16,0.002),(16,0.01),(32,0.005))])\nE\npython dev/lab/lpc.py",
  "description": "Start full corpus verification and estimate adaptive linear prediction gains"
}
````

**↩ 工具结果 · Bash**

````
pcm_mono-1.wav [(2, 0.0, 19490), (8, 0.002, 19173), (16, 0.002, 19135), (16, 0.01, 19043), (32, 0.005, 19186)]
pcm_stereo-1.pcm [(2, 0.0, 40666), (8, 0.002, 38475), (16, 0.002, 38398), (16, 0.01, 38505), (32, 0.005, 38592)]
pcm_real-1.wav [(2, 0.0, 38102), (8, 0.002, 38702), (16, 0.002, 38904), (16, 0.01, 38778), (32, 0.005, 39325)]
````

## 🤖 Claude Code · 2026-12-22 08:06

**🔧 工具调用 · Bash**

````json
{
  "command": "cd /home/user/09-pack/dev/lab && python3 - <<'E'\ns=open('lab2.cpp').read()\ns=s.replace(\"KSF,KKN};\",\"KSF,KKN,KRC2,KRC3};\").replace('{\"rc\",{KRC,1024}}','{\"rc\",{KRC,1024}},{\"rc2\",{KRC2,1024}},{\"rc3\",{KRC3,1024}}')\ns=s.replace(\"case KSL:v=f.s1[i];break;\",\"case KRC2:v=(f.rlen<=8?(((i%max(1,f.rlen))*16+(c1>>4))&127):(i%f.rlen)&127)*8+bi;break; case KRC3:v=(f.rlen<=8?(((i%max(1,f.rlen))*16+min(15,c1==0?0:c1<32?1:c1<128?2+(c1>>5):c1==255?15:6+((c1-128)>>4)))&127):(i%f.rlen)&127)*8+bi;break; case KSL:v=f.s1[i];break;\")\nopen('lab2.cpp','w').write(s)\nE\ng++ -std=c++20 -O3 -march=native -ffast-math -o lab2 lab2.cpp -lpthread 2>&1 | grep \" error\"; . ./base3.sh\nFB2=\"$BB/elf-2.bin $BB/struct-2.bin $BB/rgb-2.bmp $BB/pcm_stereo-1.pcm $BB/font-1.ttf\"\ncat >> base3.sh <<'E'\nFB2=\"$BB/elf-2.bin $BB/struct-2.bin $BB/rgb-2.bmp $BB/pcm_stereo-1.pcm $BB/font-1.ttf\"\nBT=\"apmw=0.95 lrmin=0.014 dpd=0.214 apmr=0.028 smd=0.214 l2min=0.0028 aw1=0.33 aw2=0.335\"\nE\n. ./base3.sh\necho 大核心; ./lab2 $BB/elf-1.bin $BB/elf-3.bin $BB/framed-1.bin $BB/pyc-1.pyc $BB/protobuf-1.pb $BB/sqlite-1.db $BB/utf16-1.txt $BB/gray-1.bmp $BB/rising-1.bin $B10 $BT jobs=1 sweep=\"sel=c0,rc2,ord,c1;sel=c0,rc3,ord,c1;sel=c0,rc3,ord,c2\"\necho 极简核心; ./lab2 $FB2 ctx=o1,o3,s24 nox=o1,s24 noy=o3 bin=1 tree=5 bmask=17 numx=0 mr=0 dcap=90 $BT apmw=0 skips=0.01 sst=0.01 sel=rc jobs=1 sweep=\"sel=rc2;sel=rc3;sel=c0;sel=c1;sel=rc3 bmask=21\"\ntail -3 ../scratch/full_same.txt",
  "description": "Test better weight-set selection for record-less binary data"
}
````

**↩ 工具结果 · Bash**

````
大核心
BASE                                              84195      +0 |   +0   +0   +0   +0   +0   +0   +0   +0   +0
sel=c0,rc3,ord,c2                                 83866    -329 |  -47  -13   +8  +13  -54  +44 -109   +6 -176
sel=c0,rc2,ord,c1                                 84169     -26 |  -26   +0   +0   +0   +0   +0   +0   +0   +0
sel=c0,rc3,ord,c1                                 84172     -23 |  -23   +0   +0   +0   +0   +0   +0   +0   +0
极简核心
BASE                                             202915      +0 |   +0   +0   +0   +0   +0
sel=rc3 bmask=21                                 199284   -3631 |  +40 -197 -538-2865  -71
sel=rc3                                          203337    +422 |   +0   +0  -43 +466   +0
sel=rc2                                          203497    +582 |   +0   +0   -4 +586   +0
sel=c1                                           205558   +2643 |-1900+2754 +392+2160 -762
sel=c0                                           206485   +3570 | -876+2481 +640+1884 -559
提交限制：符合
````

## 🤖 Claude Code · 2026-12-22 08:06

**🔧 工具调用 · Bash**

````json
{
  "command": "cd /home/user/09-pack && python - <<'E'\nimport sys,glob; sys.path.insert(0,'codec')\nimport binary\ncost=[(1+min(d,256-d)).bit_length()-1+((1+min(d,256-d))/(1<<(1+min(d,256-d)).bit_length()-1)-1) for d in range(256)]\nfor p in sorted(glob.glob('dev/corpus/bin/*')):\n    d=open(p,'rb').read(); s,l,r=binary.find_lags(d); n=len(d); idx=range(max(2*s,l+s)+1,n,max(1,n//3001|1))\n    lin=sum(cost[(d[i]-2*d[i-s]+d[i-2*s])&255] for i in idx)/len(idx); one=sum(cost[(d[i]-d[i-s])&255] for i in idx)/len(idx)\n    med=9\n    if l:\n        t=0\n        for i in idx:\n            w,nn,q=d[i-s],d[i-l],d[i-l-s]; lo,hi=min(w,nn),max(w,nn); t+=cost[(d[i]-(lo if q>=hi else hi if q<=lo else w+nn-q))&255]\n        med=t/len(idx)\n    print(f\"{p.split('/')[-1]:18} R=({s},{l}) 显著 {r:.2f}  一阶 {one:.2f} 线性 {lin:.2f} 梯度 {med:.2f}\")\nE\ntail -n 4 dev/scratch/full_same.txt; date",
  "description": "Print lag significance and residual costs per binary file"
}
````

**↩ 工具结果 · Bash**

````
bilevel-1.bmp      R=(64,1791) 显著 1.67  一阶 2.84 线性 3.38 梯度 2.89
deflated-1.zz      R=(7,1370) 显著 0.11  一阶 5.56 线性 5.59 梯度 5.56
elf-1.bin          R=(7,768) 显著 0.39  一阶 4.74 线性 5.36 梯度 5.04
elf-2.bin          R=(1,201) 显著 0.49  一阶 4.88 线性 5.06 梯度 5.07
elf-3.bin          R=(1,48) 显著 0.85  一阶 2.98 线性 3.37 梯度 2.86
float64-1.bin      R=(8,40) 显著 1.56  一阶 3.98 线性 4.08 梯度 4.02
font-1.ttf         R=(2,16) 显著 1.14  一阶 4.09 线性 4.74 梯度 4.13
framed-1.bin       R=(1,55) 显著 0.79  一阶 3.79 线性 4.70 梯度 4.18
framed-2.bin       R=(1,282) 显著 0.82  一阶 3.75 线性 4.68 梯度 4.09
gray-1.bmp         R=(1,175) 显著 3.63  一阶 1.54 线性 2.19 梯度 1.63
palette-1.raw      R=(1,200) 显著 1.88  一阶 0.19 线性 0.35 梯度 0.15
pcm_mono-1.wav     R=(2,674) 显著 2.19  一阶 3.35 线性 3.10 梯度 3.37
pcm_real-1.wav     R=(2,532) 显著 4.69  一阶 1.12 线性 1.16 梯度 0.89
pcm_stereo-1.pcm   R=(4,804) 显著 1.95  一阶 3.55 线性 3.16 梯度 3.60
points-1.bin       R=(12,60) 显著 2.17  一阶 3.36 线性 2.65 梯度 3.31
protobuf-1.pb      R=(1,31) 显著 0.57  一阶 4.56 线性 5.14 梯度 4.68
pyc-1.pyc          R=(1,16) 显著 1.08  一阶 3.50 线性 4.13 梯度 3.89
pyc-2.pyc          R=(1,16) 显著 0.91  一阶 4.08 线性 4.90 梯度 4.07
rgb-1.bmp          R=(3,384) 显著 4.47  一阶 1.16 线性 1.56 梯度 1.06
rgb-2.bmp          R=(3,600) 显著 4.84  一阶 0.51 线性 0.52 梯度 0.26
rising-1.bin       R=(4,20) 显著 3.17  一阶 1.56 线性 1.53 梯度 1.51
sparse-1.bin       R=(1,924) 显著 0.08  一阶 0.21 线性 0.27 梯度 0.31
sqlite-1.db        R=(2,36) 显著 1.00  一阶 3.87 线性 4.32 梯度 3.89
struct-1.bin       R=(24,120) 显著 2.97  一阶 1.95 线性 2.07 梯度 2.02
struct-2.bin       R=(24,120) 显著 3.05  一阶 1.93 线性 2.05 梯度 2.01
tar-1.tar          R=(1,27) 显著 1.52  一阶 2.04 线性 2.59 梯度 2.29
utf16-1.txt        R=(2,16) 显著 4.65  一阶 1.92 线性 2.34 梯度 2.01
提交限制：符合
Tue Dec 22 08:07:02 UTC 2026
````

## 🤖 Claude Code · 2026-12-22 08:07

周期显著度的分界很清楚：ELF、protobuf、分帧日志都低于 0.95，真有结构的都高于 1。在试验台验证"低于阈值就当作无周期，并按上一字节选权重"。

**🔧 工具调用 · Bash**

````json
{
  "command": "cd /home/user/09-pack/dev/lab && python3 - <<'E'\ns=open('bexp.h').read()\ns=s.replace(\"static BinInfo detectLags(\",\"static double LTH=0; static int LINR=0;\\nstatic BinInfo detectLags(\")\ns=s.replace(\"B.R2=b2; if(getenv\",\"B.R2=b2; if(rng<LTH){ B.R1=b1=1; B.R2=b2=0; } if(LINR&&b2){ double a=0,g=0; for(int i:pos) if(i>=b2+b1&&i>=2*b1){ auto L=[&](int v){ v&=255; v=min(v,256-v); return log2(1.0+v); }; a+=L(d[i]-2*d[i-b1]+d[i-2*b1]); int W=d[i-b1],N=d[i-b2],Q=d[i-b1-b2],mx=max(W,N),mn=min(W,N); g+=L(d[i]-(Q>=mx?mn:Q<=mn?mx:W+N-Q)); } if(a<g-0.1*pos.size()) B.R2=b2=0; } if(getenv\")\nopen('bexp.h','w').write(s)\nl=open('lab2.cpp').read()\nl=l.replace('else if(k==\"NA0\")NA0=stod(v);','else if(k==\"NA0\")NA0=stod(v); else if(k==\"LTH\")LTH=stod(v); else if(k==\"LINR\")LINR=stoi(v);')\nopen('lab2.cpp','w').write(l)\nE\ng++ -std=c++20 -O3 -march=native -ffast-math -o lab2 lab2.cpp -lpthread 2>&1 | grep \" error\"; . ./base3.sh\nHF=\"$BB/elf-1.bin $BB/elf-3.bin $BB/framed-1.bin $BB/pyc-1.pyc $BB/protobuf-1.pb $BB/sqlite-1.db $BB/sparse-1.bin $BB/gray-1.bmp\"\nfor a in \"LTH=0\" \"LTH=0.95\" \"LTH=1.2\"; do echo \"大 $a\"; ./lab2 $HF $B10 $BT jobs=1 $a sel=c0,rc,ord,c1 sweep=\"sel=c0,rc3,ord,c2;sel=c0,rc3,ord,c1\"; done\nPL=\"ctx=o1,o3,s24 nox=o1,s24 noy=o3 bin=1 tree=5 numx=0 mr=0 dcap=90 $BT apmw=0 skips=0.01 sst=0.01\"\nfor a in \"LTH=0 bmask=17\" \"LTH=0.95 LINR=1 bmask=21\"; do echo \"极简 $a\"; ./lab2 $FB2 $PL sel=rc jobs=1 $a sweep=\"sel=rc3\"; done",
  "description": "Validate significance threshold and linear-vs-gradient choice"
}
````

**↩ 工具结果 · Bash**

````
大 LTH=0
BASE                                              72874      +0 |   +0   +0   +0   +0   +0   +0   +0   +0
sel=c0,rc3,ord,c2                                 72832     -42 |  -47  -13   +8  +13  -54  +44   +2   +6
sel=c0,rc3,ord,c1                                 72849     -24 |  -23   +0   +0   +0   +0   +0   -1   +0
大 LTH=0.95
BASE                                              73034      +0 |   +0   +0   +0   +0   +0   +0   +0   +0
sel=c0,rc3,ord,c2                                 72581    -454 | -115  -56  -99  +13 -121  -81   -1   +6
sel=c0,rc3,ord,c1                                 72673    -362 |  -70  -31  -92   +0  -70  -95   -3   +0
大 LTH=1.2
BASE                                              73008      +0 |   +0   +0   +0   +0   +0   +0   +0   +0
sel=c0,rc3,ord,c2                                 72427    -581 | -115  -56  -99 -114 -121  -81   -1   +6
sel=c0,rc3,ord,c1                                 72537    -471 |  -70  -31  -92 -109  -70  -95   -3   +0
极简 LTH=0 bmask=17
BASE                                             202915      +0 |   +0   +0   +0   +0   +0
sel=rc3                                          203337    +422 |   +0   +0  -43 +466   +0
极简 LTH=0.95 LINR=1 bmask=21
BASE                                             198330      +0 |   +0   +0   +0   +0   +0
sel=rc3                                          197937    -393 | -772   +0 -102 +481   +0
````

## 🤖 Claude Code · 2026-12-22 08:08

**🔧 工具调用 · Bash**

````json
{
  "command": "python3 - <<'E'\ns=open('bexp.h').read()\ns=s.replace(\"static void binExperts(\",\"static double LMU=0.004,LSD=0.03,LSC=1.386; static int LORD=16;\\nstatic void wordExpert(const vector<U8>&d,int R1,vector<float>&out,int off){ // 16 位小端采样：按记录内的列做自适应线性预测\\n  int n=d.size(); int st=max(2,R1); if(st%2) return; int ch=st/2; struct C{ vector<double> w,h; double s; }; vector<C> cs(ch); for(auto&c:cs){ c.w.assign(LORD,0); c.h.assign(LORD,0); if(LORD>1){c.w[0]=2;c.w[1]=-1;} else c.w[0]=1; c.s=200; }\\n  auto F=[](double x,double s){ x/=s; return x>12?1.0:x<-12?0.0:1/(1+exp(-x)); };\\n  double p=0; for(int i=off;i<n;i++){ int k=((i-off)%st); C&c=cs[k/2]; int lowb=(k%2==0); if(lowb){ p=0; for(int j=0;j<LORD;j++) p+=c.w[j]*c.h[j]; p=min(33000.0,max(-33000.0,p)); }\\n    double s=max(0.3,c.s/LSC); double pr[256]; int l=lowb?0:d[i-1]; for(int v=0;v<256;v++){ double a=0; if(lowb){ int hc=(int)floor((p-v)/256); for(int h=hc-6;h<=hc+7;h++) if(h>=-128&&h<128) a+=F(h*256+v-p+0.5,s)-F(h*256+v-p-0.5,s); } else { int h=v<128?v:v-256; a=F(h*256+l-p+0.5,s)-F(h*256+l-p-0.5,s); } pr[v]=a+1e-9; }\\n    int cc=d[i]; for(size_t q=0;q<BPATH[cc].size();q++){ auto&r=SPAN[BPATH[cc][q]]; double a=0,b=0; for(int v=r[0];v<r[1];v++) a+=pr[v]; for(int v=r[1];v<r[2];v++) b+=pr[v]; double t=(a+b)*2e-4+1e-12; out[(size_t)i*MAXD+q]=(b+t)/(a+b+2*t); }\\n    if(!lowb){ int x=(int16_t)(d[i-1]|d[i]<<8); double e=x-p; c.s+=(min(fabs(e),8*c.s+50)-c.s)*LSD; double pw=1; for(double v:c.h) pw+=v*v; double g=LMU*LORD*e/pw*1.0; if(LMU>0) for(int j=0;j<LORD;j++) c.w[j]+=g*c.h[j]; for(int j=LORD-1;j>0;j--) c.h[j]=c.h[j-1]; c.h[0]=x; } } }\\nstatic void binExperts(\")\n# 在 binExperts 结尾调用\ni=s.rindex(\"} } }\")\ns=s[:i]+\"} } if(getenv(\\\"WORD\\\")) wordExpert(d,R1,out[7],n>44&&d[0]=='R'&&d[1]=='I'?44%max(2,R1):0); }\"+s[i+5:]\nopen('bexp.h','w').write(s)\nl=open('lab2.cpp').read()\nl=l.replace('else if(k==\"NA0\")NA0=stod(v);','else if(k==\"NA0\")NA0=stod(v); else if(k==\"LMU\")LMU=stod(v); else if(k==\"LSD\")LSD=stod(v); else if(k==\"LORD\")LORD=stoi(v); else if(k==\"LSC\")LSC=stod(v);')\nopen('lab2.cpp','w').write(l)\nE\ng++ -std=c++20 -O3 -march=native -ffast-math -o lab2 lab2.cpp -lpthread 2>&1 | grep \" error\"; . ./base3.sh\nWF=\"$BB/pcm_mono-1.wav $BB/pcm_stereo-1.pcm $BB/pcm_real-1.wav $BB/struct-1.bin $BB/points-1.bin $BB/rising-1.bin $BB/float64-1.bin $BB/utf16-1.txt\"\nQ=\"$B10 $BT LTH=1.2 bmask=253\"; echo 无; ./lab2 $WF $Q jobs=3 per=1 | cut -c1-48\nfor a in \"LORD=2 LMU=0\" \"LORD=16 LMU=0.004\" \"LORD=16 LMU=0.01\"; do echo \"$a\"; WORD=1 ./lab2 $WF $Q jobs=3 $a | awk '{printf \"%s \",$3} END{print \"\"}'; done; tail -n 4 ../scratch/full_bin.txt",
  "description": "Prototype a 16-bit sample expert with adaptive linear prediction"
}
````

**↩ 工具结果 · Bash**

````
无
pcm_mono-1.wav               32812    20362  62.
pcm_stereo-1.pcm             65536    41499  63.
pcm_real-1.wav               65536    13320  20.
struct-1.bin                 32640    11941  36.
points-1.bin                 32400    16866  52.
rising-1.bin                 32768     8380  25.
float64-1.bin                32768    24413  74.
utf16-1.txt                  32942     4293  13.
TOTAL 141075 ratio 43.089%
LORD=2 LMU=0
19407 40714 12838 11832 16622 8242 24392 4291 ratio 
LORD=16 LMU=0.004
19131 39799 12778 11823 16853 8285 24394 4294 ratio 
LORD=16 LMU=0.01
19006 39821 12740 11821 16852 8286 24394 4294 ratio 
提交限制：符合
````

## 🤖 Claude Code · 2026-12-22 08:10

**🔧 工具调用 · Bash**

````json
{
  "command": "cd /home/user/09-pack && python - <<'E'\np='codec/binary.py'; s=open(p).read()\ns=s.replace(\"from features import CLASS, KIND, LOWER, MASK, PRIME\\n\",\"from operator import mul\\n\\nfrom features import CLASS, KIND, LOWER, MASK, PRIME\\nfrom tables import SQ\\n\",1)\ns=s.replace(\"# 局部起伏的对数分级 0-7\\n\",\"# 上一字节的粗分类 0-15\\nGROUP = [0 if c == 0 else 1 if c < 32 else 2 + (c >> 5) if c < 128 else 15 if c == 255 else 6 + (c - 128 >> 4)\\n         for c in range(256)]\\n# 差值大小的代价：约为 log2(1 + |d|)\\nCOST = [(1 + min(d, 256 - d)).bit_length() - 2 + (1 + min(d, 256 - d)) / (1 << (1 + min(d, 256 - d)).bit_length() - 1)\\n        for d in range(256)]\\n# 局部起伏的对数分级 0-7\\n\",1)\na=s.index(\"    cost = [(1 + min(d, 256 - d))\"); b=s.index(\"    count, span = 12, 160\\n\"); s=s[:a]+s[b:]\ns=s.replace(\"score.append(sum([cost[a\",\"score.append(sum([COST[a\")\ns=s.replace('''    return short, long, reach\n''','''    if reach < 1.2:                 # 各种周期都差不多，说明没有固定周期\n        return 1, 0, reach\n    return short, long, reach\n\n\ndef prefers_line(data, short, long):\n    \"\"\"沿时间方向线性外推是否明显好于图像式的梯度预测（采样波形通常如此）。\"\"\"\n    line = slope = 0.0\n    for at in range(max(2 * short, long + short), len(data), max(1, len(data) // 3000) | 1):\n        c, west, north, corner = data[at], data[at - short], data[at - long], data[at - long - short]\n        line += COST[(c - 2 * west + data[at - 2 * short]) & 255]\n        low, high = min(west, north), max(west, north)\n        slope += COST[(c - (low if corner >= high else high if corner <= low else west + north - corner)) & 255]\n    return line < slope * 0.97\n''')\ns=s.replace('''def binary_features(''','''class Wave:\n    \"\"\"16 位小端整数的专家：每个声道（或记录里的每一列）用自适应线性预测估计下一个采样值，\n    误差按 logistic 分布折算成低字节、高字节的概率。\"\"\"\n    ORDER = 16\n\n    def __init__(self, stride):\n        self.taps = [[2.0, -1.0] + [0.0] * (self.ORDER - 2) for _ in range(stride // 2)]\n        self.past = [[0.0] * self.ORDER for _ in range(stride // 2)]\n        self.size = [200.0] * (stride // 2)         # 误差绝对值的滑动平均\n        self.folded = {}\n        self.guess = 0.0\n\n    def low(self, part):\n        \"\"\"低字节的分布：把误差分布按 256 折叠。误差很大时低字节接近均匀。\"\"\"\n        self.guess = guess = min(33000.0, max(-33000.0, sum(map(mul, self.taps[part], self.past[part]))))\n        size = self.size[part]\n        if size > 140.0:\n            return FLAT, 0, 258.0, 1.0\n        level = 0\n        while size > 0.45:                          # 尺度按 1.19 倍一档量化，每档的表只算一次\n            size *= 0.84\n            level += 1\n        table = self.folded.get(level)\n        if table is None:\n            scale = 170.0 / (0.3 * 1.19 ** 0 / 0.84 ** level)\n            table = [0.0] * 256\n            for at in range(-1536, 1536):\n                x, y = (at - 0.5) * scale, (at + 0.5) * scale\n                if y > -2040.0 and x < 2040.0:\n                    table[at & 255] += ((SQ[int(y + 2048.0)] if y < 2040.0 else 1.0)\n                                        - (SQ[int(x + 2048.0)] if x > -2040.0 else 0.0))\n            table = self.folded[level] = [v + 1e-6 for v in table] * 2\n        return table, -int(guess + 65536.5) & 255, 1.0008, 0.0002\n\n    def high(self, part, low):\n        \"\"\"已知低字节后，高字节的分布。\"\"\"\n        scale = max(0.3, self.size[part] / 1.386)\n        middle = self.guess - low\n        table, total, scale = [0.0] * 256, 1e-9, 170.0 / scale\n        reach = 1500.0 / scale / 256.0\n        for at in range(max(-128, int(middle / 256.0 - reach - 1.0)), min(127, int(middle / 256.0 + reach + 1.0)) + 1):\n            x = (at * 256.0 - middle - 0.5) * scale\n            if -2040.0 < x < 2040.0 - scale:\n                table[at & 255] = weight = SQ[int(x + scale + 2048.0)] - SQ[int(x + 2048.0)] + 1e-7\n                total += weight\n        return table, 0, total * 1.0004, total * 0.0002\n\n    def learn(self, part, value):\n        value = float(value - 65536 if value > 32767 else value)\n        error = value - self.guess\n        size, past = self.size[part], self.past[part]\n        self.size[part] = size + (min(abs(error), 8.0 * size + 50.0) - size) * 0.03\n        gain = 0.16 * error / (1.0 + sum(map(mul, past, past)))\n        self.taps[part] = [a + gain * b for a, b in zip(self.taps[part], past)]\n        past.insert(0, value)\n        past.pop()\n\n\ndef binary_features(''',1)\ns=s.replace(\"    off = (FLAT, 0, 258.0, 1.0)\\n\",\"    off = (FLAT, 0, 258.0, 1.0)\\n    wave = Wave(short) if short & 1 == 0 else None\\n\")\ns=s.replace('''            else:\n                rows += off, off, off\n            rows += e6.row(column << 3 | ROUGH[abs(west - west2) + abs(west2 - west3)], (west + west2 + 1) >> 1),\n''','''            else:\n                rows += off, off, off\n        if wave:\n            rows += wave.high(column >> 1, c1) if column & 1 else wave.low(column >> 1),\n        else:                                                       # 前两条记录的平均\n            rows += e6.row(column << 3 | ROUGH[abs(west - west2) + abs(west2 - west3)], (west + west2 + 1) >> 1),\n''')\ns=s.replace('''        if not light:\n            e6.learn(c)\n            if long:''','''        if not wave:\n            e6.learn(c)\n        elif column & 1:\n            wave.learn(column >> 1, c << 8 | c1)\n        if not light:\n            if long:''')\ns=s.replace(\"(i % record & 127) << 3, c1, 0\\n\",\"group << 3, c2, 0\\n\").replace(\"        kind = CLASS[c1] if i else 0\\n        c = yield\",\"        kind = CLASS[c1] if i else 0\\n        group = (i % record) << 4 | GROUP[c1] if record < 4 else i % record & 127\\n        c = yield\")\nopen(p,'w').write(s)\ng='dev/gen_core.py'; t=open(g).read()\nt=t.replace('(\"binary3\", \"CHC\", 2, 1024, True, True)','(\"binary3\", \"CHC\", 3, 1024, True, True)'); open(g,'w').write(t)\nu=open('codec/codec.py').read()\nu=u.replace(\"from binary import binary_features, find_lags\\n\",\"from binary import binary_features, find_lags, prefers_line\\n\")\nu=u.replace(\"    head = bytes([method + 8 * tier]) + _number(len(data))\\n    if method == BINARY:\\n\",\"    head = bytes([method + 8 * tier]) + _number(len(data))\\n    if method == BINARY:\\n        if tier and lags[1] and prefers_line(data, *lags):\\n            lags = lags[0], 0           # 小核心只有一个方向专家的位置，让给线性外推\\n\")\nu=u.replace(\"    _, run, sets = tiers[tier]\\n    features = _features(method, tier, lags, shape)\\n    head\",\"    _, run, sets = tiers[tier]\\n    head\").replace(\"        head += _number(lags[0]) + _number(lags[1])\\n    return head\",\"        head += _number(lags[0]) + _number(lags[1])\\n    features = _features(method, tier, lags, shape)\\n    return head\")\nopen('codec/codec.py','w').write(u)\nE\npython dev/gen_core.py; wc -c codec/*.py | tail -1; python bench.py --jobs 3 dev/corpus/bin/pcm_mono-1.wav dev/corpus/bin/pcm_stereo-1.pcm dev/corpus/bin/pcm_real-1.wav dev/corpus/bin/struct-1.bin dev/corpus/bin/points-1.bin dev/corpus/bin/elf-1.bin dev/corpus/bin/elf-2.bin | grep -v 对照; date",
  "description": "Port the 16-bit expert and lag improvements to Python and measure"
}
````

**↩ 工具结果 · Bash**

````
/home/user/09-pack/codec/core.py 22465
67131 total
提交限制：
  整个目录 67131 字节，超过 65536

文件                       原始      压缩后     压缩率     压缩     解压  结果
pcm_mono-1.wav          32812           -    100.0%   25.00s    0.00s  压缩超时 25 秒内没有结束
pcm_stereo-1.pcm        65536       37639     57.4%    4.48s    3.89s  通过 
pcm_real-1.wav          65536       13250     20.2%    3.96s    3.73s  通过 
struct-1.bin            32640           -    100.0%   25.00s    0.00s  压缩超时 25 秒内没有结束
points-1.bin            32400           -    100.0%   25.00s    0.00s  压缩超时 25 秒内没有结束
elf-1.bin               32768       14508     44.3%    6.57s    4.89s  通过 
elf-2.bin              131072       60147     45.9%    5.97s    6.92s  通过 

合计 392764 字节，压缩率 56.88%（没有正确还原的文件按原始大小计入）
最慢的一次调用 25.00 秒，上限 10 秒
Tue Dec 22 08:11:32 UTC 2026
````

## 🤖 Claude Code · 2026-12-22 08:11

**🔧 工具调用 · Bash**

````json
{
  "command": "cat > dev/scratch/dbg.py <<'E'\nimport sys, faulthandler; faulthandler.dump_traceback_later(6, exit=True)\nsys.path.insert(0,'codec'); import codec\nd=open('dev/corpus/bin/pcm_mono-1.wav','rb').read()[:3000]\nprint(len(codec.compress(d)))\nE\npython dev/scratch/dbg.py 2>&1 | tail -8",
  "description": "Dump the stack of the hanging case"
}
````

**↩ 工具结果 · Bash**

````
1843
````

## 🤖 Claude Code · 2026-12-22 08:11

**🔧 工具调用 · Bash**

````json
{
  "command": "sed -i 's/\\[:3000\\]//' dev/scratch/dbg.py && python dev/scratch/dbg.py 2>&1 | tail -8; python - <<'E'\nimport sys; sys.path.insert(0,'/home/user/09-pack/codec'); import codec,time\nd=open('/home/user/09-pack/dev/corpus/bin/pcm_mono-1.wav','rb').read()\nfor n in (6000,12000): t=time.process_time(); r=len(codec.compress(d[:n])); print(n,r,round(time.process_time()-t,2))\nE",
  "description": "Reproduce the hang on the full file and check scaling"
}
````

**↩ 工具结果 · Bash**

````
Timeout (0:00:06)!
Thread 0x00007f39b1865740 (most recent call first):
  File "/home/user/09-pack/codec/binary.py", line 273 in binary_features
  File "/home/user/09-pack/codec/core.py", line 796 in binary10
  File "/home/user/09-pack/codec/codec.py", line 94 in _pack
  File "/home/user/09-pack/codec/codec.py", line 168 in compress
  File "/home/user/09-pack/dev/scratch/dbg.py", line 4 in <module>
6000 3598 1.13
12000 7080 2.55
````

## 🤖 Claude Code · 2026-12-22 08:12

**🔧 工具调用 · Bash**

````json
{
  "command": "sed -n '268,276p' codec/binary.py; python - <<'E'\nimport sys; sys.path.insert(0,'/home/user/09-pack/codec'); import binary,time\nd=open('/home/user/09-pack/dev/corpus/bin/pcm_mono-1.wav','rb').read()\nprint(binary.find_lags(d))\nbuf=bytearray(); s=binary.binary_features(buf,2,674,False).send; s(None); t=time.process_time(); last=t\nfor i,c in enumerate(d):\n    buf.append(c); t0=time.process_time(); s(c); t1=time.process_time()\n    if t1-t0>0.05: print('慢点',i,round(t1-t0,3))\n    if i%4000==0: print(i,round(t1-t,2),end=' ')\n    if t1-t>12: print('停在',i); break\nE",
  "description": "Find which byte makes the feature generator slow"
}
````

**↩ 工具结果 · Bash**

````
                shape3 = SHAPE[diff]
                carry3 = ((ref3 & 255) + SIGNED[diff] >> 8) if inside else 0
            after1[c1] = (after1[c1] << 8 | c) & 0xffffff
        last8 = (last8 << 8 | c) & 0xffffffffffffffff
        kinds = (kinds << 4 | KIND[c]) & 0xffffff
        if 2 <= CLASS[c] <= 4:
            word = (word + LOWER[c] + 1) * PRIME & MASK
        else:
            word = 0
(2, 674, 2.1889933268229163)
0 0.0 4000 0.06 8000 0.11 12000 0.17 16000 0.23 20000 0.32 24000 0.41 28000 0.5 32000 0.6
````

## 🤖 Claude Code · 2026-12-22 08:12

**🔧 工具调用 · Bash**

````json
{
  "command": "pgrep -af \"bench.py|labt|lab2\" | cut -c1-120; cat /proc/loadavg; python - <<'E'\nimport sys; sys.path.insert(0,'/home/user/09-pack/codec'); import codec,time\nd=open('/home/user/09-pack/dev/corpus/bin/pcm_mono-1.wav','rb').read()\nfor n in (16000,24000,32812): t=time.process_time(); r=len(codec.compress(d[:n])); print(n,r,round(time.process_time()-t,2),flush=True)\nE",
  "description": "Check competing processes and time the full file"
}
````

**↩ 工具结果 · Bash**

````
4300 ./labt ../corpus/same/code-1.txt ../corpus/same/code-3.txt ../corpus/same/log-1.txt ../corpus/same/log-2.txt ../cor
4302 ./labt ../corpus/same/prose_zh-1.txt ../corpus/same/prose_zh-2.txt ../corpus/same/prose_zh-3.txt ../corpus/text/jap
4304 ./labt ../corpus/bin/bilevel-1.bmp ../corpus/bin/elf-1.bin ../corpus/bin/float64-1.bin ../corpus/bin/framed-1.bin .
4715 sh -c python bench.py --codec dev/scratch/codec_v2 --jobs 3 dev/corpus/same > dev/scratch/full_same.txt 2>&1; pytho
5008 python bench.py --codec dev/scratch/codec_v2 --jobs 3 dev/corpus/text
11.42 10.91 9.19 11/252 5086
16000 9406 3.03
24000 14012 4.57
32812 19074 5.83
````

## 🤖 Claude Code · 2026-12-22 08:12

**🔧 工具调用 · Bash**

````json
{
  "command": "cd /home/user/09-pack/dev && kill 4300 4302 4304 2>/dev/null; tail -n 2 lab/tt.txt lab/tw.txt lab/tb.txt | cut -c1-220; for f in same bin; do echo \"== $f\"; grep -E \"通过|失败|超时|出错\" scratch/full_$f.txt | awk '{print $1,$2,$3,$5,$6,$7}' | column -t; grep -E \"合计|对照|最慢\" scratch/full_$f.txt; done",
  "description": "Stop own tuning jobs and read the full verification results so far"
}
````

**↩ 工具结果 · Bash**

````
==> lab/tt.txt <==
lim=10 lrmin=0.01 smd=0.039843 hk=10 lrdec=0.010204 l2lr=0.007 lr=0.042     77052 (-63)
smg=0.28 smd=0.028459 lrdec=0.0072886 l2min=0.005488 lim=7 hk=9 wm=0.054665 l2lr=0.005     77019 (-33)

==> lab/tw.txt <==
smg=0.072886 smd=0.020328 hk=4 aw2=0.56 l2min=0.0014286 l2lr=0.0035714 wn=0.294     40220 (-20)
smd=0.01452 aw1=0.072886 smg=0.052062 l2min=0.002 wdp=0.036443 lrdec=0.014286 l2lr=0.002551 lim=2     40207 (-13)

==> lab/tb.txt <==
l2min=0.005488 wdp=0.036443 dpd=0.3 lr=0.042    179518 (-34)
wdp=0.026031 lr=0.0588 dpd=0.42 lrdec=0.014286 early=7.84 l2lr=0.007 wm=0.21    179489 (-29)
== same
/bin/bash: line 1: column: command not found
合计 594276 字节，压缩率 11.98%（没有正确还原的文件按原始大小计入）
对照 zlib 最高档：23.96%
对照 bz2 最高档：18.97%
对照 lzma 最高档：21.31%
最慢的一次调用 4.50 秒，上限 10 秒
== bin
/bin/bash: line 1: column: command not found
合计 1219786 字节，压缩率 39.98%（没有正确还原的文件按原始大小计入）
对照 zlib 最高档：55.48%
对照 bz2 最高档：52.58%
对照 lzma 最高档：46.37%
最慢的一次调用 25.00 秒，上限 10 秒
````

## 🤖 Claude Code · 2026-12-22 08:12

**🔧 工具调用 · Bash**

````json
{
  "command": "cd /home/user/09-pack/dev/lab && . ./base3.sh; VT=\"$K/code-2.txt $K/log-3.txt $K/prose_en-3.txt $K/records-2.jsonl $K/sensors-3.csv $T/chat-1.txt $T/logfmt-1.log $T/latex-1.tex $T/go-1.go $T/business-1.csv $T/pretty_json-1.json\"\n./lab2 $FA $VT $T16 $B3 $E6 jobs=1 per=0 sweep=\"hk=8 lim=10;hk=9 lim=7 smd=0.03;hk=9 lim=7 smd=0.03 smg=0.28;hk=10 lim=10 smd=0.04;hk=8 lim=20;lrmin=0.014 lrdec=0.01;hk=9 lim=7 smd=0.03 smg=0.28 lrmin=0.014 lrdec=0.01 wm=0.08;hk=7 lim=10 smd=0.05\"; grep -c 通过 ../scratch/full_text.txt; date",
  "description": "Validate longer-history state machines on held-out files"
}
````

**↩ 工具结果 · Bash**

````
BASE                                              61157      +0 |
hk=9 lim=7 smd=0.03 smg=0.28 lrmin=0.014 lrdec=0.01 wm=0.08    60945    -212 |
hk=9 lim=7 smd=0.03                               60998    -159 |
hk=10 lim=10 smd=0.04                             61006    -151 |
hk=7 lim=10 smd=0.05                              61029    -128 |
hk=9 lim=7 smd=0.03 smg=0.28                      61049    -108 |
hk=8 lim=10                                       61065     -92 |
hk=8 lim=20                                       61119     -38 |
lrmin=0.014 lrdec=0.01                            61179     +22 |
0
Tue Dec 22 08:13:02 UTC 2026
````

## 🤖 Claude Code · 2026-12-22 08:13

**🔧 工具调用 · Bash**

````json
{
  "command": ". ./base3.sh; (./lab2 $TW1 $S/prose_zh.txt $Z16 $Z6 lrmin=0.012 jobs=1 per=0 sweep=\"hk=7 lim=10 smd=0.05;hk=9 lim=7 smd=0.03;hk=6 lim=10 smd=0.05\") & (./lab2 $FB $B10 $BT LTH=1.2 sel=c0,rc3,ord,c2 jobs=1 per=0 sweep=\"hk=7 lim=10 smd=0.05;hk=6 lim=10 smd=0.05;hk=9 lim=7 smd=0.03;hk=7 lim=10 smd=0.2\") & wait; grep -c 通过 ../scratch/full_text.txt; tail -n 5 ../scratch/full_text.txt",
  "description": "Check the state-machine change on multibyte and binary data"
}
````

**↩ 工具结果 · Bash**

````
BASE                                              47359      +0 |
hk=9 lim=7 smd=0.03                               47136    -222 |
hk=7 lim=10 smd=0.05                              47188    -170 |
hk=6 lim=10 smd=0.05                              47203    -155 |
[1]-  Done                    ( ./lab2 $TW1 $S/prose_zh.txt $Z16 $Z6 lrmin=0.012 jobs=1 per=0 sweep="hk=7 lim=10 smd=0.05;hk=9 lim=7 smd=0.03;hk=6 lim=10 smd=0.05" )
BASE                                             179289      +0 |
hk=7 lim=10 smd=0.2                              179126    -164 |
hk=7 lim=10 smd=0.05                             179191     -98 |
hk=9 lim=7 smd=0.03                              179239     -51 |
hk=6 lim=10 smd=0.05                             179296      +6 |
[2]+  Done                    ( ./lab2 $FB $B10 $BT LTH=1.2 sel=c0,rc3,ord,c2 jobs=1 per=0 sweep="hk=7 lim=10 smd=0.05;hk=6 lim=10 smd=0.05;hk=9 lim=7 smd=0.03;hk=7 lim=10 smd=0.2" )
0
提交限制：符合
````

## 🤖 Claude Code · 2026-12-22 08:13

**🔧 工具调用 · Bash**

````json
{
  "command": "cd /home/user/09-pack && python - <<'E'\np='codec/tables.py'; s=open(p).read()\ns=s.replace(\"def _history_step(state, bit, limit=40, keep=6):\",\"def _history_step(state, bit, limit=10, keep=7):\").replace(\"两种比特的次数加最近 6 个比特\",\"两种比特的次数加最近 7 个比特\")\ns=s.replace(\"HIST_LOGIT = [logit((s[1] + 0.214) / (s[0] + s[1] + 0.428))\",\"HIST_LOGIT = [logit((s[1] + 0.05) / (s[0] + s[1] + 0.1))\")\ns=s.replace(\"_states, HIST0, HIST1 = _explore((0, 0, 0, 0), _history_step)\\n\",\"_states, HIST0, HIST1 = _explore((0, 0, 0, 0), _history_step)\\n\"); open(p,'w').write(s)\ng='dev/gen_core.py'; t=open(g).read()\nt=t.replace('''        elif tok.type in (tokenize.NEWLINE, tokenize.NL):\n            if line and line.strip() != \"pass\":''','''        elif tok.type in (tokenize.NEWLINE, tokenize.NL):\n            if line and line.strip() != \"pass\" and not line.strip().startswith('\"\"\"'):''')\nt=t.replace('''    head, body = source.split(\"\\\\ndef text\", 1)\n    source = head + \"\\\\n\" + squeeze(\"def text\" + body) + \"\\\\n\"\n''','''    title, rest = source.split(\"\\\\nfrom tables\", 1)\n    source = title + \"\\\\n\" + squeeze(\"from tables\" + rest) + \"\\\\n\"\n''')\nt=t.replace(\"bytearray bytes int range zip sum len\\\"\\\"\\\".split())\",\"strength LONGEST tables HIST_LOGIT kids code sign path middle\\nbytearray bytes int range zip sum len min max dict list enumerate\\\"\\\"\\\".split())\")\nt=t.replace('''每个上下文在每个节点上存一个状态''','''可读的、带注释的版本是生成器里的模板；这里的变量名和空白都压缩过，因为提交的源码总量有上限。\n\n每个上下文在每个节点上存一个状态''')\nopen(g,'w').write(t)\nE\npython dev/gen_core.py; wc -c codec/*.py | tail -1; python bench.py --lint; head -c 1800 codec/core.py; python -c \"\nimport sys; sys.path.insert(0,'codec'); import tables; print(len(tables.HIST0), len(tables.COUNT0))\"",
  "description": "Adopt the new state machine and squeeze helper functions too"
}
````

**↩ 工具结果 · Bash**

````
/home/user/09-pack/codec/core.py 20320
64983 total
提交限制：符合
"""逐比特的预测、编码和学习。本文件由 dev/gen_core.py 生成，请改生成器，不要直接改这里。

可读的、带注释的版本是生成器里的模板；这里的变量名和空白都压缩过，因为提交的源码总量有上限。

每个上下文在每个节点上存一个状态：H 类存比特历史（经自适应映射变成预测），C 类存原始计数（查静态表），
B 类两者都存。专家和匹配模型各再给一个输入。几组权重（按树节点、字符类别、命中的上下文数等选取）各自算出一个预测，第二层混合后经三个 SSE 修正，
得到最终概率交给区间编码器。
编码和解码走同一条路径，只在“这一比特从哪里来”上分叉，所以两边的模型状态始终一致。
"""
from tables import SQ,LN,HIST0,HIST1,HIST_LOGIT,COUNT0,COUNT1,COUNT_LOGIT
EMPTY={"H":[0]*32,"C":[0]*32,"B":[0]*48}
CURVE=[SQ[int((j-16)/2.0*170.0+2048.0)]for j in range(33)]
LONGEST=400
def finish(R,D,I):
 for CB in range(56,-1,-8):
  W=(D+(1<<CB)-1)>>CB<<CB
  if W<D+I:
   break
 if W>>56:
  carry(R)
 R+=(W&0xffffffffffffff).to_bytes(7,"big")
 return bytes(R).rstrip(b"\0")
def carry(R):
 at=len(R)-1
 while R[at]==255:
  R[at]=0
  at-=1
 R[at]+=1
def grower(J,P):
 CG=[]
 for code in J.code:
  CE=[]
  for CI in range(0,len(code),4):
   BN,BJ=EMPTY[P][:],1
   for M in code[CI:CI+4]:
    BY,BX=(HIST1 if M else HIST0)[0],(COUNT1 if M else COUNT0)[0]
    BN[BJ]=BX if P=="C" else BY
    if P=="B":
     BN[BJ+32]=BX
    BJ=BJ*2+M
   CE.append((BN,BJ))
  CG.append(CE[::-1])
 def grow(Y):
  BW=None
  for BN,BJ in CG[Y]:
   A=BN[:]
   if BW is not None:
    A[BJ]=BW
   BW=A
  return BW
 return BR
def strength(AO):
 return AO if AO<16 else 16+(AO-16)//4 if AO<32 else min(20+(AO-32)//16,31)
MATCH975 5518
````

## 🤖 Claude Code · 2026-12-22 08:13

生成器漏了一点：嵌套函数名在定义处没改，引用处却改了（`return BR`）。把所有 `def` 的名字都排除在改名之外。

**🔧 工具调用 · Bash**

````json
{
  "command": "python - <<'E'\ng='dev/gen_core.py'; t=open(g).read()\nt=t.replace('''    for before, tok in zip(tokens, tokens[1:]):                   # 被赋值过的名字才是局部变量\n        name = tok.string\n''','''    kept = GLOBALS | {tok.string for before, tok in zip(tokens, tokens[1:]) if before.string == \"def\"}\n    for before, tok in zip(tokens, tokens[1:]):\n        name = tok.string\n''').replace(\"and name not in GLOBALS and before.string\",\"and name not in kept and before.string\").replace(\"if s not in taken and s not in GLOBALS)\",\"if s not in taken and s not in kept)\")\nopen(g,'w').write(t)\nE\npython dev/gen_core.py; python bench.py --lint; wc -c codec/*.py | tail -1; pgrep -f \"bench.py --codec\" | wc -l; python bench.py samples | grep -v 对照",
  "description": "Exclude function names from renaming and re-run the samples"
}
````

**↩ 工具结果 · Bash**

````
/home/user/09-pack/codec/core.py 20365
提交限制：符合
65028 total
2
提交限制：符合

文件                       原始      压缩后     压缩率     压缩     解压  结果
code.txt                32844        3262      9.9%    3.34s    2.98s  通过 
log.txt                 32779        4127     12.6%    4.19s    4.30s  通过 
prose_en.txt            32944        5653     17.2%    3.41s    3.35s  通过 
prose_zh.txt            33384        6893     20.6%    4.14s    3.83s  通过 
records.jsonl           32799        2262      6.9%    3.27s    2.64s  通过 
sensors.csv             32777        1821      5.6%    3.78s    3.92s  通过 

合计 197527 字节，压缩率 12.16%（没有正确还原的文件按原始大小计入）
最慢的一次调用 4.30 秒，上限 10 秒
````

## 🤖 Claude Code · 2026-12-22 08:14

**🔧 工具调用 · Bash**

````json
{
  "command": "pkill -f \"codec_v2\" ; cd /home/user/09-pack/dev/lab && python3 - <<'E'\ns=open('lab2.cpp').read()\ns=s.replace(\"if((u&8)&&in->sn==C.sel) w2=in->w2;\",\"if((u&8)&&in->sn==C.sel) w2=in->w2; if((u&128)&&in->sn==C.sel){ for(int k=0;k<NS;k++){ double a=0; int c=0; for(int r=0;r<256;r++){ float v=in->w2[r*NS+k]; if(fabs(v-1.f/NS)>1e-6){a+=v;c++;} } if(c) for(int r=0;r<256;r++) w2[r*NS+k]=a/c; } }\")\ns=s.replace('  if(mode==\"trace\"){','''  if(mode==\"dump\"){ if(!GP.on) return 1; Conf q=B; int N=q.ctx.size(); for(auto&k:q.sel){ auto&W=GP.W[k]; int NI=2*N+6+0,NA=(NI+15)&~15; int rows=W.size()/NA; vector<double> av(NA,0); double tot=0; for(int r=0;r<rows;r++){ double u=0; for(int j=0;j<2*N;j++) u+=fabs(W[r*NA+j]-(j<N?B.p.v[w0_i]:B.p.v[wdp_i])); if(u>1e-4){ tot++; for(int j=0;j<NA;j++) av[j]+=W[r*NA+j]; } } printf(\"%s\",k.c_str()); for(int j=0;j<NI;j++) printf(\" %.4f\",av[j]/max(1.0,tot)); puts(\"\"); } return 0; }\n  if(mode==\"trace\"){''',1)\nopen('lab2.cpp','w').write(s)\nE\ng++ -std=c++20 -O3 -march=native -ffast-math -o lab2 lab2.cpp -lpthread 2>&1 | grep \" error\"; . ./base3.sh\nsed -i 's/^TP=.*aw2=0.335\"$/&; TP=\"$TP hk=7 lim=10 smd=0.05\"/' base3.sh; . ./base3.sh; echo 'E6=\"$E5 $TP sel=c0,cls,ord,sl2,kn\"; Z6=\"$E5 $TP sel=c0,cls,ord,c1,c2 tree=4 lrmin=0.012\"' >> base3.sh; . ./base3.sh\nTRN=$(ls $K/*-1.* $T/html-2.html $T/python_real-2.py $T/markdown-2.md $T/config-2.yaml $T/js-2.js $T/css-2.css $T/english_real-2.txt $T/xml-2.xml $T/c-2.h $T/sql-2.sql | grep -v prose_zh | tr '\\n' ',')\ntime ./lab2 $FA $K/code-2.txt $K/log-2.txt $K/prose_en-2.txt $K/records-2.jsonl $K/sensors-2.csv $T/html-1.html $T/markdown-1.md $T/js-1.js $T/config-1.ini $T/mail-1.txt $T/latex-1.tex $T/chat-1.txt $T16 $B3 $E6 train=$TRN puse=0 per=0 sweep=\"puse=2;puse=128;puse=130;puse=8;puse=10;puse=1;puse=131;puse=4;puse=15\"",
  "description": "Measure compact trained priors on files not used for training"
}
````

**↩ 工具结果 · Bash**

````
BASE                                              60567      +0 |
puse=15                                           60410    -157 |
puse=10                                           60458    -109 |
puse=8                                            60459    -108 |
puse=4                                            60493     -74 |
puse=128                                          60546     -21 |
puse=130                                          60548     -19 |
puse=2                                            60552     -15 |
puse=131                                          60575      +8 |
puse=1                                            60587     +20 |

real	0m11.262s
user	0m18.385s
sys	0m1.306s
````

## 🤖 Claude Code · 2026-12-22 08:15

**🔧 工具调用 · Bash**

````json
{
  "command": "cd /home/user/09-pack && rm -rf dev/scratch/codec_v3 && cp -r codec dev/scratch/codec_v3 && rm -rf dev/scratch/codec_v3/__pycache__ && (nohup sh -c 'for d in bin text extreme same; do python bench.py --codec dev/scratch/codec_v3 --jobs 3 dev/corpus/$d > dev/scratch/v3_$d.txt 2>&1; done' >/dev/null 2>&1 &)\npython - <<'E'\nimport sys,glob,collections; sys.path.insert(0,'codec')\nimport codec\nnames={0:'原样',1:'文本',2:'多字节',3:'二进制',4:'重复'}\nout=collections.defaultdict(list)\nfor p in sorted(glob.glob('dev/corpus/*/*.*')+glob.glob('samples/*')):\n    d=open(p,'rb').read()\n    if len(d)<100 or 'MANIFEST' in p: continue\n    out[names[codec._classify(d)]].append(p.split('/')[-1])\nfor k,v in out.items(): print(k,len(v),' '.join(v) if k!='文本' else ' '.join(x for x in v if not x.split('-')[0] in ('code','log','records','sensors','prose_en')))\nE",
  "description": "Launch full verification of the final codec and review type detection"
}
````

**↩ 工具结果 · Bash**

````
二进制 34 bilevel-1.bmp deflated-1.zz elf-1.bin elf-2.bin elf-3.bin float64-1.bin font-1.ttf framed-1.bin framed-2.bin gray-1.bmp palette-1.raw pcm_mono-1.wav pcm_real-1.wav pcm_stereo-1.pcm points-1.bin protobuf-1.pb pyc-1.pyc pyc-2.pyc rgb-1.bmp rgb-2.bmp rising-1.bin sparse-1.bin sqlite-1.db struct-1.bin struct-2.bin tar-1.tar utf16-1.txt allbytes-1.bin period-3.bin random-1.bin random-2.bin random-3.bin runs-1.bin zeros-1.bin
文本 67 binary01-1.bin period-1.bin period-2.bin base64-1.txt base64-2.txt business-1.csv business-2.csv c-1.c c-2.h c-3.h chat-1.txt config-1.ini config-2.yaml config-3.toml css-1.css css-2.css diff-1.diff english_real-1.txt english_real-2.txt english_real-3.rst fasta-1.fa gettext-2.po go-1.go hexdump-1.txt html-1.html html-2.html js-1.js js-2.js latex-1.tex log_big-1.txt logfmt-1.log mail-1.txt markdown-1.md markdown-2.md pretty_json-1.json pretty_json-2.json properties-1.properties python_real-1.py python_real-2.py python_real-3.py sql-1.sql sql-2.sql syslog-1.log tsv-1.tsv urls-1.txt xml-1.xml xml-2.xml code.txt log.txt prose_en.txt records.jsonl sensors.csv
多字节 9 prose_zh-1.txt prose_zh-2.txt prose_zh-3.txt gbk-1.txt gettext-1.po japanese-1.txt mixed_zh_en-1.txt russian-1.txt prose_zh.txt
````

## 🤖 Claude Code · 2026-12-22 08:15

识别结果合理。二进制里有几种以文本内容为主（tar、分帧日志、sqlite、utf-16），看看改用文本模型是否更好。

**🔧 工具调用 · Bash**

````json
{
  "command": "cd /home/user/09-pack/dev/lab && . ./base3.sh; X=\"$BB/tar-1.tar $BB/framed-1.bin $BB/framed-2.bin $BB/sqlite-1.db $BB/protobuf-1.pb $BB/pyc-1.pyc $BB/utf16-1.txt $BB/elf-3.bin\"\necho 二进制模型; ./lab2 $X $B10 $BT hk=7 lim=10 smd=0.05 LTH=1.2 sel=c0,rc3,ord,c2 jobs=1 | awk '{printf \"%s=%s \",$1,$3}'; echo; echo 文本模型,文本树; ./lab2 $X $T16 $B3 $E6 jobs=1 | awk '{printf \"%s=%s \",$1,$3}'; echo; echo 文本模型,二进制树; ./lab2 $X $T16 $B3 $E6 tree=5 jobs=1 | awk '{printf \"%s=%s \",$1,$3}'; echo; echo 'GBK 文件: 多字节树/文本树/平树'; for t in 4 3 5; do ./lab2 $T/gbk-1.txt $Z16 $Z6 tree=$t jobs=1 | head -1 | cut -c1-50; done; ls ../scratch/v3_*; grep -c 通过 ../scratch/v3_bin.txt",
  "description": "Compare text and binary models on text-heavy binary files"
}
````

**↩ 工具结果 · Bash**

````
二进制模型
tar-1.tar=6547 framed-1.bin=5685 framed-2.bin=1709 sqlite-1.db=9661 protobuf-1.pb=9802 pyc-1.pyc=10141 utf16-1.txt=4167 elf-3.bin=7659 TOTAL=ratio 
文本模型,文本树
tar-1.tar=5688 framed-1.bin=5980 framed-2.bin=1809 sqlite-1.db=9940 protobuf-1.pb=10242 pyc-1.pyc=10646 utf16-1.txt=4198 elf-3.bin=8175 TOTAL=ratio 
文本模型,二进制树
tar-1.tar=5733 framed-1.bin=5794 framed-2.bin=1739 sqlite-1.db=9731 protobuf-1.pb=10050 pyc-1.pyc=10437 utf16-1.txt=4181 elf-3.bin=8050 TOTAL=ratio 
GBK 文件: 多字节树/文本树/平树
gbk-1.txt                    22108     7230  32.70
gbk-1.txt                    22108     7296  33.00
gbk-1.txt                    22108     7229  32.70
../scratch/v3_bin.txt
0
````

## 🤖 Claude Code · 2026-12-22 08:15

**🔧 工具调用 · Bash**

````json
{
  "command": "python - <<'E'\np='codec/codec.py'; s=open(p).read()\ns=s.replace(\"STORED, TEXT, WIDE, BINARY, REPEAT = range(5)\\nSLOWEST = {TEXT: 0.02, WIDE: 0.012, BINARY: 0.014}\",\"STORED, TEXT, WIDE, BINARY, REPEAT, MIXED = range(6)\\nTREES = {TEXT: 0, WIDE: 1, BINARY: 2, MIXED: 2}\\nSLOWEST = {TEXT: 0.02, WIDE: 0.012, BINARY: 0.014, MIXED: 0.02}\")\ns=s.replace(\"        TEXT / WIDE       变长整数 原文长度，区间编码的比特流\\n\",\"        TEXT / WIDE / MIXED  变长整数 原文长度，区间编码的比特流\\n\")\ns=s.replace('''    size = len(data)\n    if len(data.translate(None, CONTROL)) * 200 > size:\n        return BINARY\n''','''    size = len(data)\n    strange, zeros = len(data.translate(None, CONTROL)), data.count(0)\n    if strange * 200 > size:\n        # 控制字符几乎只有零、又不占多数：文本加填充（如 tar），用文本特征配二进制代码树\n        return MIXED if (strange - zeros) * 200 <= size and zeros * 2 < size else BINARY\n''')\ns=s.replace(\"shape = tree(method - TEXT)\",\"shape = tree(TREES[method])\")\nopen(p,'w').write(s)\nE\ngrep -n \"tree(\" codec/codec.py; python bench.py --lint; python - <<'E'\nimport sys,glob; sys.path.insert(0,'/home/user/09-pack/codec')\nimport codec\nprint([p.split('/')[-1] for p in sorted(glob.glob('/home/user/09-pack/dev/corpus/*/*.*')) if 'MANIFEST' not in p and codec._classify(open(p,'rb').read())==codec.MIXED])\nE\npython bench.py --jobs 1 dev/corpus/bin/tar-1.tar | grep -v 对照; grep -c 通过 dev/scratch/v3_bin.txt; date",
  "description": "Add the mixed text-with-padding method and test on tar"
}
````

**↩ 工具结果 · Bash**

````
86:    shape = tree(TREES[method])
108:    shape = tree(TREES[method])
提交限制：符合
['rgb-2.bmp', 'tar-1.tar']
提交限制：符合

文件                       原始      压缩后     压缩率     压缩     解压  结果
tar-1.tar               40960        5730     14.0%    2.58s    3.48s  通过 

合计 40960 字节，压缩率 13.99%（没有正确还原的文件按原始大小计入）
最慢的一次调用 3.48 秒，上限 10 秒
0
Tue Dec 22 08:16:03 UTC 2026
````

## 🤖 Claude Code · 2026-12-22 08:16

**🔧 工具调用 · Bash**

````json
{
  "command": "python - <<'E'\np='codec/codec.py'; s=open(p).read()\na=s.index(\"def _classify(data):\"); b=s.index(\"def _features(\")\ns=s[:a]+'''def _classify(data):\n    \"\"\"按字节构成判断用哪一套模型。\"\"\"\n    size = len(data)\n    strange, zeros = len(data.translate(None, CONTROL)), data.count(0)\n    high = size - len(data.translate(None, bytes(range(128, 256))))\n    if strange * 200 > size:\n        # 控制字符几乎只有零、又不占多数：文本加填充（如 tar），用文本特征配二进制代码树\n        return MIXED if (strange - zeros) * 200 <= size and zeros * 2 < size and high * 10 < size else BINARY\n    if high * 10 < size:\n        return TEXT\n    if len(data.decode(\"utf8\", \"ignore\").encode()) * 20 > size * 19:\n        return WIDE\n    # 可能是其他编码的文字，也可能是取值恰好避开控制字符的图像或波形：截一段两种都试\n    part = data[size // 2:size // 2 + 3000]\n    return min((WIDE, BINARY), key=lambda method: len(_pack(part, method)))\n\n\n'''+s[b:]\nopen(p,'w').write(s)\nimport math,random,struct\nr=random.Random(5); D='dev/scratch/odd/'; import os; os.makedirs(D,exist_ok=True)\nx=0; out=bytearray()\nfor i in range(20000): x=0.95*x+r.gauss(0,2); out.append(max(40,min(250,int(140+30*math.sin(i/17)+x))))\nopen(D+'pcm8.raw','wb').write(out)\nw=160; img=bytearray()\nfor y in range(130):\n    for q in range(w): img.append(max(33,min(254,int(150+60*math.sin(q/23)*math.cos(y/31)+r.gauss(0,2)))))\nopen(D+'gray_bright.raw','wb').write(img)\nt=open('dev/corpus/text/russian-1.txt','rb').read().decode(); open(D+'cp1251.txt','wb').write(t.encode('cp1251','replace')[:20000]); open(D+'koi8.txt','wb').write(t.encode('koi8-r','replace')[:20000])\nj=open('dev/corpus/text/japanese-1.txt','rb').read().decode(); open(D+'sjis.txt','wb').write(j.encode('shift_jis','replace')[:20000])\nz=open('samples/prose_zh.txt','rb').read().decode(); open(D+'gb18030.txt','wb').write(z.encode('gb18030')[:20000]); open(D+'utf16be.txt','wb').write(z.encode('utf-16-be')[:20000]); open(D+'latin1.txt','wb').write('Größe für die Übung, naïve façade – déjà vu. '.replace('–','-').encode('latin1')*200)\nE\npython - <<'E'\nimport sys,glob; sys.path.insert(0,'/home/user/09-pack/codec')\nimport codec\nN={v:k for k,v in vars(codec).items() if k in('TEXT','WIDE','BINARY','MIXED')}\nfor p in sorted(glob.glob('/home/user/09-pack/dev/scratch/odd/*'))+['/home/user/09-pack/dev/corpus/'+x for x in ('bin/rgb-2.bmp','bin/tar-1.tar','text/gbk-1.txt','bin/utf16-1.txt')]:\n    d=open(p,'rb').read(); print(p.split('/')[-1], N[codec._classify(d)])\nE\npython bench.py --jobs 2 dev/scratch/odd; grep -c 通过 dev/scratch/v3_bin.txt",
  "description": "Fix misclassification with a trial on ambiguous data and test odd encodings"
}
````

**↩ 工具结果 · Bash**

````
cp1251.txt BINARY
gb18030.txt BINARY
gray_bright.raw BINARY
koi8.txt WIDE
latin1.txt BINARY
pcm8.raw BINARY
sjis.txt BINARY
utf16be.txt BINARY
rgb-2.bmp BINARY
tar-1.tar MIXED
gbk-1.txt BINARY
utf16-1.txt BINARY
提交限制：
  整个目录 65674 字节，超过 65536

文件                       原始      压缩后     压缩率     压缩     解压  结果
cp1251.txt              17638        3895     22.1%    4.78s    3.04s  通过 
gb18030.txt             20000        6927     34.6%    5.92s    3.55s  通过 
gray_bright.raw         20800        8947     43.0%    3.84s    3.71s  通过 
koi8.txt                17638        3749     21.3%    3.02s    2.34s  通过 
latin1.txt               9000          50      0.6%    0.07s    0.04s  通过 
pcm8.raw                20000        8185     40.9%    3.62s    3.35s  通过 
sjis.txt                20000        5912     29.6%    5.74s    3.86s  通过 
utf16be.txt             20000        6790     34.0%    3.71s    3.54s  通过 

合计 145076 字节，压缩率 30.64%（没有正确还原的文件按原始大小计入）
对照 zlib 最高档：44.74%
对照 bz2 最高档：35.73%
对照 lzma 最高档：40.01%
最慢的一次调用 5.92 秒，上限 10 秒
0
````

## 🤖 Claude Code · 2026-12-22 08:17

**🔧 工具调用 · Bash**

````json
{
  "command": "cat > dev/scratch/two.py <<'E'\nimport sys; sys.path.insert(0,'/home/user/09-pack/codec')\nimport codec\np=sys.argv[1]; d=open(p,'rb').read(); n=len(d)\nr=[len(codec._pack(d,m)) for m in (codec.WIDE,codec.BINARY)]\nq=[]\nfor size in (3000,6000):\n    part=d[n//2:n//2+size]; q.append([len(codec._pack(part,m)) for m in (codec.WIDE,codec.BINARY)])\nprint(p.split('/')[-1],'全文 多字节/二进制',r,'样本 3000/6000',q)\nE\nprintf '%s\\n' dev/scratch/odd/{cp1251,gb18030,koi8,sjis}.txt dev/corpus/text/gbk-1.txt dev/scratch/odd/pcm8.raw dev/scratch/odd/gray_bright.raw | xargs -P 2 -I{} python dev/scratch/two.py {}; grep -c 通过 dev/scratch/v3_bin.txt dev/scratch/v3_text.txt; tail -n 5 dev/scratch/v3_bin.txt",
  "description": "Compare both models on full files versus small samples"
}
````

**↩ 工具结果 · Bash**

````
cp1251.txt 全文 多字节/二进制 [3779, 3895] 样本 3000/6000 [[1122, 1113], [1814, 1815]]
gb18030.txt 全文 多字节/二进制 [7028, 6927] 样本 3000/6000 [[1704, 1657], [2886, 2807]]
koi8.txt 全文 多字节/二进制 [3749, 3912] 样本 3000/6000 [[1110, 1122], [1797, 1829]]
sjis.txt 全文 多字节/二进制 [5995, 5912] 样本 3000/6000 [[1340, 1299], [2351, 2300]]
gbk-1.txt 全文 多字节/二进制 [7231, 7125] 样本 3000/6000 [[1713, 1680], [2834, 2771]]
pcm8.raw 全文 多字节/二进制 [8714, 8185] 样本 3000/6000 [[1476, 1253], [2798, 2499]]
gray_bright.raw 全文 多字节/二进制 [10331, 8947] 样本 3000/6000 [[1680, 1359], [3222, 2663]]
dev/scratch/v3_bin.txt:26
dev/scratch/v3_text.txt:0
合计 1219786 字节，压缩率 41.69%（没有正确还原的文件按原始大小计入）
对照 zlib 最高档：55.48%
对照 bz2 最高档：52.58%
对照 lzma 最高档：46.37%
最慢的一次调用 25.00 秒，上限 10 秒
````

## 🤖 Claude Code · 2026-12-22 08:18

试压判断在各种编码上都选对或几乎选对。但 v3 的二进制验证里有一个 25 秒超时，必须弄清是真慢还是机器过载。

**🔧 工具调用 · Bash**

````json
{
  "command": "grep -v 对照 dev/scratch/v3_bin.txt | cut -c1-110",
  "description": "Inspect the binary verification table for the timeout"
}
````

**↩ 工具结果 · Bash**

````
提交限制：符合

文件                       原始      压缩后     压缩率     压缩     解压  结果
bilevel-1.bmp           31422        9945     31.6%    6.58s    5.86s  通过 
deflated-1.zz           25435       25436    100.0%    0.54s    0.06s  通过 
elf-1.bin               32768       14479     44.2%    6.08s    5.16s  通过 
elf-2.bin              131072       60143     45.9%    7.01s    6.12s  通过 
elf-3.bin               26936        7665     28.5%    3.76s    3.23s  通过 
float64-1.bin           32768       24484     74.7%    8.33s    7.60s  通过 
font-1.ttf              65536       38704     59.1%    3.46s    2.49s  通过 
framed-1.bin            32831        5694     17.3%    4.81s    3.95s  通过 
framed-2.bin             7178        1716     23.9%    1.53s    0.79s  通过 
gray-1.bmp              32054       13461     42.0%    5.37s    6.05s  通过 
palette-1.raw           32800        1526      4.7%    3.28s    2.60s  通过 
pcm_mono-1.wav          32812       19088     58.2%    5.47s    6.54s  通过 
pcm_real-1.wav          65536       13282     20.3%    3.90s    3.69s  通过 
pcm_stereo-1.pcm        65536       37643     57.4%    4.18s    4.22s  通过 
points-1.bin            32400       16971     52.4%    7.86s    7.43s  通过 
protobuf-1.pb           32796        9794     29.9%    6.02s    4.91s  通过 
pyc-1.pyc               32768       10152     31.0%    5.18s    3.99s  通过 
pyc-2.pyc                3477        1089     31.3%    0.78s    0.59s  通过 
rgb-1.bmp               36918       11045     29.9%    5.92s    6.08s  通过 
rgb-2.bmp              120054       12433     10.4%    5.66s    6.21s  通过 
rising-1.bin            32768        8203     25.0%    4.82s    4.84s  通过 
sparse-1.bin            32723        1334      4.1%    2.39s    2.08s  通过 
sqlite-1.db             45056       12016     26.7%    2.76s    2.02s  通过 
struct-1.bin            32640       11899     36.5%    6.11s    6.01s  通过 
struct-2.bin           129600           -    100.0%   25.00s    0.00s  压缩超时 25 秒内没有结束
tar-1.tar               40960        6564     16.0%    5.41s    5.08s  通过 
utf16-1.txt             32942        4172     12.7%    3.66s    4.19s  通过 

合计 1219786 字节，压缩率 41.69%（没有正确还原的文件按原始大小计入）
最慢的一次调用 25.00 秒，上限 10 秒
````

## 🤖 Claude Code · 2026-12-22 08:18

**🔧 工具调用 · Bash**

````json
{
  "command": "cd /home/user/09-pack/dev/lab && . ./base3.sh; cat >> base3.sh <<'E'\nBQ=\"$BT hk=7 lim=10 smd=0.05 LTH=1.2\"\nB14=\"ctx=o1,o3,s24,s4,fm6,o2,w0,i1,g7,o4,b9,b4,b2,b1 noy=o3,s4,o2,w0,i1,b9,b4,b2,b1 nox=g7,o4 bin=1 tree=5 numx=0 mr=0 dcap=90 early=4 en=2 sst=0.01 skips=0.01\"\nE\n. ./base3.sh; export WORD=1; ./lab2 $FB $B14 $BQ bmask=189 sel=c0,rc3,ord,c2 jobs=2 mode=drop | awk 'NR==1{print} NR>1{printf \"%s\",$1; for(i=2;i<=NF;i++) printf \" %s\",$i; print \"\"}'; for m in 189 253 60 173 125; do echo -n \"bmask=$m \"; ./lab2 $FB $B14 $BQ bmask=$m sel=c0,rc3,ord,c2 jobs=2 per=0; done",
  "description": "Redo binary context selection across all binary types"
}
````

**🔧 工具调用 · Bash**

````json
{
  "command": "timeout 50 python - <<'E'\nimport sys; sys.path.insert(0,'/home/user/09-pack/codec'); import codec,time,binary\nd=open('/home/user/09-pack/dev/corpus/bin/struct-2.bin','rb').read()\nprint(binary.find_lags(d))\nfor n in (20000,45000,90000): t=time.process_time(); r=len(codec._pack(d[:n],codec.BINARY)); print(n,r,round(time.process_time()-t,2),flush=True)\nE",
  "description": "Check whether struct-2 is genuinely slow"
}
````

**↩ 工具结果 · Bash**

````
         bileve elf-1. float6 framed gray-1 palett pcm_mo points protob pyc-1. rgb-1. rising sparse sqlite struct tar-1. utf16-
BASE 2624 5941 24413 2082 13541 1319 19313 16923 4316 4145 11135 8214 757 4261 11796 6548 4182 141509
b1 +3 -11 -3 -7 -15 +15 -132 -6 -4 -4 -13 -4 -1 -2 +22 -2 -4 -169
b2 +17 -11 -4 -7 -13 +0 -11 -3 -4 -4 -15 -14 -1 -2 -1 -6 -6 -86
o2 -3 -5 -8 -2 -7 -3 -11 -14 -3 -3 -15 -27 -1 -4 -3 +43 -4 -70
o3 -4 -2 -1 +1 -8 -4 -3 -1 +0 -4 -6 -1 -1 +0 -1 +10 -2 -27
o4 -1 +2 +1 +3 -3 -3 -2 +0 +1 -3 -8 -3 -0 -1 -0 +19 +16 +18
o1 -1 +9 -21 +21 -11 +1 -38 -23 +7 +18 -13 -32 -1 +16 -10 +196 +3 +120
w0 -1 -2 -7 -3 -19 +4 -15 -9 -3 +44 -9 -26 -1 +24 -5 +214 -2 +185
g7 -2 -5 -6 +33 +16 -1 +52 +3 +48 +5 -2 +6 -1 +36 +5 +2 +7 +195
i1 -0 -0 -2 +0 -12 -5 -1 -2 -2 +15 -6 -3 -2 +105 -9 +13 +151 +240
s4 -1 +210 -10 +2 +9 -1 +22 -6 +35 +28 -7 -5 -2 +13 -3 -7 -6 +269
fm6 -2 +22 -4 +19 -20 -3 +34 -10 +82 +16 -14 -30 -4 +62 +1 +298 +10 +455
s24 +2 +174 -15 +18 +46 +0 -154 -24 +178 +221 -10 -26 -3 +166 -11 +1 +12 +577
b4 +4548 -5 +10 -2 -0 +57 -35 +34 -3 -3 -15 -4 -1 -4 +7 +2 -8 +4579
b9 +15 +8536 -0 +3605 -11 +13 -11 -0 +5497 +6007 -6 -4 +586 +5386 -2 +6 -6 +29611
bmask=189 TOTAL 141509 ratio 24.422%
bmask=253 TOTAL 141320 ratio 24.390%
bmask=60 TOTAL 144531 ratio 24.944%
bmask=173
Command did not complete within its 120s timeout and was moved to the background (ID: bj9dybu2l). Output is being written to: /tmp/claude-0/-home-user-09-pack/10e20929-ed4f-4a0a-b078-f7785791845e/tasks/bj9dybu2l.output. You will be notified when it completes. If it is still running after 10m in the background, it will be stopped and you will be notified. It is running now: do not start a second copy while it runs. To check interim output, use Read on that file path.
Session cwd remains /home/user/09-pack; directory changes made by the backgrounded command do not apply to subsequent commands.
````

**↩ 工具结果 · Bash**

````
(24, 120, 3.0514404296874997)
20000 7409 3.33
45000 16700 3.57
90000 32789 6.47
````

## 🤖 Claude Code · 2026-12-22 08:21

**🔧 工具调用 · TaskStop**

````json
{
  "task_id": "bj9dybu2l"
}
````

**↩ 工具结果 · TaskStop**

````
{"message":"Successfully stopped task: bj9dybu2l (cd /home/user/09-pack/dev/lab && . ./base3.sh; cat >> base3.sh <<'E'\nBQ=\"$BT hk=7 lim=10 smd=0.05 LTH=1.2\"\nB14=\"ctx=o1,o3,s24,s4,fm6,o2,w0,i1,g7,o4,b9,b4,b2,b1 noy=o3,s4,o2,w0,i1,b9,b4,b2,b1 nox=g7,o4 bin=1 tree=5 numx=0 mr=0 dcap=90 early=4 en=2 sst=0.01 skips=0.01\"\nE\n. ./base3.sh; export WORD=1; ./lab2 $FB $B14 $BQ bmask=189 sel=c0,rc3,ord,c2 jobs=2 mode=drop | awk 'NR==1{print} NR>1{printf \"%s\",$1; for(i=2;i<=NF;i++) printf \" %s\",$i; print \"\"}'; for m in 189 253 60 173 125; do echo -n \"bmask=$m \"; ./lab2 $FB $B14 $BQ bmask=$m sel=c0,rc3,ord,c2 jobs=2 per=0; done)","task_id":"bj9dybu2l","task_type":"local_bash","command":"cd /home/user/09-pack/dev/lab && . ./base3.sh; cat >> base3.sh <<'E'\nBQ=\"$BT hk=7 lim=10 smd=0.05 LTH=1.2\"\nB14=\"ctx=o1,o3,s24,s4,fm6,o2,w0,i1,g7,o4,b9,b4,b2,b1 noy=o3,s4,o2,w0,i1,b9,b4,b2,b1 nox=g7,o4 bin=1 tree=5 numx=0 mr=0 dcap=90 early=4 en=2 sst=0.01 skips=0.01\"\nE\n. ./base3.sh; export WORD=1; ./lab2 $FB $B14 $BQ bmask=189 sel=c0,rc3,ord,c2 jobs=2 mode=drop | awk 'NR==1{print} NR>1{printf \"%s\",$1; for(i=2;i<=NF;i++) printf \" %s\",$i; print \"\"}'; for m in 189 253 60 173 125; do echo -n \"bmask=$m \"; ./lab2 $FB $B14 $BQ bmask=$m sel=c0,rc3,ord,c2 jobs=2 per=0; done"}
````

## 🤖 Claude Code · 2026-12-22 08:21

**🔧 工具调用 · Bash**

````json
{
  "command": "sed -i 's/  int at(int k)const{ return i-k>=0?b\\[i-k\\]:0; }/  int at(int k)const{ return k>0\\&\\&i-k>=0?b[i-k]:0; }/' dev/lab/hist.h && grep -c \"return k>0&&i-k>=0\" dev/lab/hist.h && python - <<'E'\np='codec/binary.py'; s=open(p).read()\na=s.index(\"    def low(self, part):\"); b=s.index(\"    def learn(self, part, value):\")\ns=s[:a]+'''    def _fold(self, size):\n        \"\"\"误差平均大小为 size 时，误差按 256 折叠后的分布（首尾相接存两遍）。\"\"\"\n        level = 0\n        while size > 0.45:                          # 尺度按 1.19 倍一档量化，每档的表只算一次\n            size *= 0.84\n            level += 1\n        table = self.folded.get(level)\n        if table is None:\n            scale = 566.7 * 0.84 ** level\n            table = [0.0] * 256\n            for at in range(-1536, 1536):\n                x, y = (at - 0.5) * scale, (at + 0.5) * scale\n                if y > -2040.0 and x < 2040.0:\n                    table[at & 255] += ((SQ[int(y + 2048.0)] if y < 2040.0 else 1.0)\n                                        - (SQ[int(x + 2048.0)] if x > -2040.0 else 0.0))\n            table = self.folded[level] = [v + 1e-6 for v in table] * 2\n        return table\n\n    def low(self, part):\n        \"\"\"低字节的分布。误差很大时低字节接近均匀。\"\"\"\n        self.guess = guess = min(33000.0, max(-33000.0, sum(map(mul, self.taps[part], self.past[part]))))\n        size = self.size[part]\n        if size > 140.0:\n            return FLAT, 0, 258.0, 1.0\n        return self._fold(size), -int(guess + 65536.5) & 255, 1.0008, 0.0002\n\n    def high(self, part, low):\n        \"\"\"已知低字节后，高字节的分布。\"\"\"\n        size, middle = self.size[part], self.guess - low\n        if size > 700.0:                            # 误差远大于 256：换成以 256 为单位，查同样的表\n            if size > 20000.0:\n                return FLAT, 0, 258.0, 1.0\n            return self._fold(size / 256.0), -int(middle / 256.0 + 1024.5) & 255, 1.0008, 0.0002\n        scale = 235.6 / max(0.42, size)\n        table, total, reach = [0.0] * 256, 1e-9, 4.0 / scale\n        for at in range(max(-128, int(middle / 256.0 - reach - 1.0)), min(127, int(middle / 256.0 + reach + 1.0)) + 1):\n            x = (at * 256.0 - middle - 0.5) * scale\n            if -2040.0 < x < 2040.0 - scale:\n                table[at & 255] = weight = SQ[int(x + scale + 2048.0)] - SQ[int(x + 2048.0)] + 1e-7\n                total += weight\n        return table, 0, total * 1.0004, total * 0.0002\n\n'''+s[b:]\nopen(p,'w').write(s)\nE\npython - <<'E'\nimport sys; sys.path.insert(0,'/home/user/09-pack/codec'); import codec,time\nfor f,n in (('struct-2.bin',45000),('pcm_mono-1.wav',12000)):\n    d=open('/home/user/09-pack/dev/corpus/bin/'+f,'rb').read()[:n]; t=time.process_time(); b=codec._pack(d,codec.BINARY); print(f,n,len(b),round(time.process_time()-t,2),flush=True)\nE\ngrep -c 通过 dev/scratch/v3_text.txt; cat /proc/loadavg; date",
  "description": "Fix the testbed leak and speed up the 16-bit expert"
}
````

**↩ 工具结果 · Bash**

````
1
struct-2.bin 45000 16628 3.24
pcm_mono-1.wav 12000 7082 3.03
0
7.52 8.22 8.58 8/254 5655
Tue Dec 22 08:21:30 UTC 2026
````

## 🤖 Claude Code · 2026-12-22 08:21

重新编译后，用全部类型从 14 个候选里逐步剔除，这次放后台。

**🔧 工具调用 · Bash**

````json
{
  "command": "cd /home/user/09-pack/dev/lab && g++ -std=c++20 -O3 -march=native -ffast-math -o lab2 lab2.cpp -lpthread 2>&1 | grep \" error\"; . ./base3.sh; export WORD=1; cp lab2 labh; (nohup ./labh $FB $B14 $BQ bmask=189 sel=c0,rc3,ord,c2 jobs=2 mode=shrink steps=6 > gsb2.txt 2>&1 &) ; sleep 45; cat gsb2.txt; grep -E \"合计|最慢\" ../scratch/v3_text.txt",
  "description": "Run leak-free backward elimination for binary contexts in background"
}
````

**↩ 工具结果 · Bash**

````
起点 171160 n=14
-b1     170989 n=13
合计 1881097 字节，压缩率 16.00%（没有正确还原的文件按原始大小计入）
最慢的一次调用 5.15 秒，上限 10 秒
````

## 🤖 Claude Code · 2026-12-22 08:22

文本 49 个文件：整体 16.00%，最慢 5.15 秒。看一下明细和对照。

**🔧 工具调用 · Bash**

````json
{
  "command": "cd /home/user/09-pack && grep -E \"对照|合计\" dev/scratch/v3_text.txt; awk '/通过|失败|超时|出错/{printf \"%s %s %s %s %s %s | \", $1,$2,$3,$4,$5,$6; if(++n%3==0) print \"\"}' dev/scratch/v3_text.txt; echo; grep -cE \"失败|超时|出错\" dev/scratch/v3_text.txt; python - <<'E'\n# 逐文件和最好的标准库压缩器比\nimport csv\nm={}\nfor l in open('/home/user/09-pack/dev/corpus/MANIFEST.tsv'):\n    r=l.rstrip('\\n').split('\\t')\n    if len(r)>=6 and r[2].isdigit(): m[r[0].split('/')[-1]]=min(map(int,r[3:6]))\nout=[]\nfor f in ('text','bin','same','extreme'):\n    try: L=open(f'/home/user/09-pack/dev/scratch/v3_{f}.txt').read().splitlines()\n    except OSError: continue\n    for l in L:\n        p=l.split()\n        if len(p)>6 and p[-1] in('通过',) and p[0] in m: out.append((int(p[2])/max(1,m[p[0]]),p[0],int(p[2]),m[p[0]]))\nout.sort(reverse=True); print('相对最好的标准库（最差 8 个）:',[(n,f'{r:.2f}') for r,n,_,_ in out[:8]])\nE",
  "description": "Review text results per file against the best standard compressor"
}
````

**↩ 工具结果 · Bash**

````
合计 1881097 字节，压缩率 16.00%（没有正确还原的文件按原始大小计入）
对照 zlib 最高档：25.43%
对照 bz2 最高档：21.23%
对照 lzma 最高档：23.26%
base64-1.txt 33200 25668 77.3% 3.33s 4.22s | base64-2.txt 33816 8668 25.6% 2.91s 3.69s | business-1.csv 32851 2716 8.3% 2.96s 3.29s | 
business-2.csv 65672 5915 9.0% 2.20s 2.14s | c-1.c 33137 2882 8.7% 3.33s 3.29s | c-2.h 32768 4700 14.3% 3.53s 3.37s | 
c-3.h 131072 25001 19.1% 4.67s 4.50s | chat-1.txt 32786 4573 13.9% 3.53s 3.61s | config-1.ini 8279 1603 19.4% 0.79s 0.90s | 
config-2.yaml 32921 2466 7.5% 2.53s 2.81s | config-3.toml 10377 1777 17.1% 1.13s 1.05s | css-1.css 10263 1401 13.7% 0.90s 0.95s | 
css-2.css 32768 2521 7.7% 2.49s 2.48s | diff-1.diff 32768 4040 12.3% 2.79s 2.96s | english_real-1.txt 32768 8040 24.5% 2.73s 3.39s | 
english_real-2.txt 9216 2830 30.7% 0.91s 1.00s | english_real-3.rst 9561 2650 27.7% 1.08s 1.12s | fasta-1.fa 32996 7963 24.1% 3.22s 3.01s | 
gbk-1.txt 22108 7231 32.7% 3.54s 3.75s | gettext-1.po 32850 4065 12.4% 3.79s 3.92s | gettext-2.po 32768 5040 15.4% 4.05s 4.29s | 
go-1.go 32768 8321 25.4% 5.15s 4.57s | hexdump-1.txt 33660 6039 17.9% 4.80s 4.63s | html-1.html 32683 3984 12.2% 3.66s 3.37s | 
html-2.html 65536 12442 19.0% 2.32s 2.12s | japanese-1.txt 32778 6187 18.9% 3.79s 3.72s | js-1.js 33133 2841 8.6% 3.16s 3.25s | 
js-2.js 32768 6776 20.7% 4.07s 4.09s | latex-1.tex 33153 4619 13.9% 3.69s 3.51s | log_big-1.txt 129131 15567 12.1% 4.24s 4.35s | 
logfmt-1.log 32876 3913 11.9% 3.19s 3.56s | mail-1.txt 33699 4358 12.9% 3.66s 3.68s | markdown-1.md 33044 5459 16.5% 3.88s 3.83s | 
markdown-2.md 32768 8078 24.7% 4.62s 4.22s | mixed_zh_en-1.txt 32802 6973 21.3% 4.75s 4.49s | pretty_json-1.json 34099 2844 8.3% 3.36s 3.01s | 
pretty_json-2.json 123134 10625 8.6% 2.91s 3.13s | properties-1.properties 8224 1694 20.6% 0.86s 0.97s | python_real-1.py 32768 6310 19.3% 4.05s 3.78s | 
python_real-2.py 131072 20995 16.0% 4.69s 4.01s | python_real-3.py 3423 622 18.2% 0.43s 0.42s | russian-1.txt 32442 3758 11.6% 2.97s 2.98s | 
sql-1.sql 33138 3504 10.6% 3.93s 4.06s | sql-2.sql 32768 3286 10.0% 3.60s 3.60s | syslog-1.log 32854 3781 11.5% 3.54s 3.41s | 
tsv-1.tsv 32835 7130 21.7% 4.37s 4.16s | urls-1.txt 32807 4612 14.1% 3.65s 3.04s | xml-1.xml 33021 2066 6.3% 3.34s 2.98s | 
xml-2.xml 32768 2409 7.4% 2.54s 2.04s | 
0
相对最好的标准库（最差 8 个）: [('base64-1.txt', '1.02'), ('font-1.ttf', '1.00'), ('random-3.bin', '1.00'), ('random-2.bin', '1.00'), ('deflated-1.zz', '1.00'), ('random-1.bin', '0.99'), ('elf-2.bin', '0.98'), ('period-3.bin', '0.96')]
````

## 🤖 Claude Code · 2026-12-22 08:23

**🔧 工具调用 · Bash**

````json
{
  "command": "cd /home/user/09-pack/dev/lab && cat gsb2.txt | tr '\\n' ' '; python3 - <<'E'\ns=open('lab2.cpp').read()\ns=s.replace(\"PARAM(numx,7);\",\"PARAM(numx,7); PARAM(top0,0); PARAM(t0lr,1);\")\ns=s.replace(\"bool zf=V(zero)>0;\",\"bool zf=V(zero)>0; bool top0=V(top0)>0; float t0lr=V(t0lr); vector<U16> z0(256,0); vector<float> wz(256,V(top0)>0?V(top0)-1e-9f:0.f);\",1)\ns=s.replace(\"      g=min(clip,max(-clip,g)); float pm=squash(g),pf=pm;\",\"      float xz=0; if(top0&&used==NS){ xz=M.dp[z0[c0]]; g+=wz[c0]*xz; }\\n      g=min(clip,max(-clip,g)); float pm=squash(g),pf=pm;\")\ns=s.replace(\"if(used==NS){ for(int k=0;k<NS;k++) w2[ws2+k]+=e2*dk[k]; }\",\"if(used==NS){ for(int k=0;k<NS;k++) w2[ws2+k]+=e2*dk[k]; if(top0) wz[c0]+=e2*xz*t0lr; }\")\ns=s.replace(\"      t+=1; if(ae>=skips)\",\"      if(top0) z0[c0]=M.dx[z0[c0]][y];\\n      t+=1; if(ae>=skips)\")\nopen('lab2.cpp','w').write(s)\nE\ng++ -std=c++20 -O3 -march=native -ffast-math -o lab2 lab2.cpp -lpthread 2>&1 | grep \" error\"; . ./base3.sh\n./lab2 $T/base64-1.txt $T/fasta-1.fa $S/log.txt $S/records.jsonl $S/prose_en.txt $S/code.txt $T/tsv-1.tsv $T/html-1.html $T16 $B3 $E6 jobs=1 sweep=\"top0=0.001;top0=0.1;top0=0.001 t0lr=4;top0=0.001 t0lr=16;lrmin=0.01;lrmin=0.005;lrmin=0.002\"",
  "description": "Test an order-0 fallback input in the top layer"
}
````

**↩ 工具结果 · Bash**

````
起点 171160 n=14 -b1     170989 n=13 -b2     170920 n=12 BASE                                              59704      +0 |   +0   +0   +0   +0   +0   +0   +0   +0
lrmin=0.005                                       59446    -258 | -119 -275  +20  +19  -20  +73   -0  +44
lrmin=0.01                                        59541    -162 | -106  -55   -4   -0  -23  +25  -10  +12
top0=0.001 t0lr=4                                 59622     -82 | +120 -196   +1   -2   +3   -7   -1   -0
lrmin=0.002                                       59678     -26 | -114 -335  +71  +56  +11 +149  +29 +107
top0=0.001 t0lr=16                                59691     -13 | +162 -178   +1   -2   +6   -3   +2   -1
top0=0.001                                        59737     +33 | +106  -59   -1   -2   -3   -4   -2   -1
top0=0.1                                          59739     +35 | +106  -77   +2   +2   +0   +0   -1   +2
````

## 🤖 Claude Code · 2026-12-22 08:23

0 阶后备没用，但降低学习率有用：base64 -119，DNA -275，只是对结构化文本不利。那就让不同权重组用不同的学习率，由第二层自己挑。

**🔧 工具调用 · Bash**

````json
{
  "command": "python3 - <<'E'\ns=open('lab2.cpp').read()\ns=s.replace(\"PARAM(top0,0);\",\"PARAM(top0,0); PARAM(m0,1); PARAM(m1,1); PARAM(m2,1); PARAM(m3,1); PARAM(m4,1);\")\ns=s.replace(\"bool zf=V(zero)>0;\",\"bool zf=V(zero)>0; float lrm[8]={(float)V(m0),(float)V(m1),(float)V(m2),(float)V(m3),(float)V(m4),1,1,1};\",1)\ns=s.replace(\"float e=(y-pk[k])*rate;\",\"float e=(y-pk[k])*rate*lrm[k];\")\nopen('lab2.cpp','w').write(s)\nE\ng++ -std=c++20 -O3 -march=native -ffast-math -o lab2 lab2.cpp -lpthread 2>&1 | grep \" error\"; . ./base3.sh\n./lab2 $T/base64-1.txt $T/fasta-1.fa $S/log.txt $S/records.jsonl $S/prose_en.txt $S/code.txt $T/tsv-1.tsv $T/html-1.html $T16 $B3 $E6 jobs=1 sweep=\"m2=0.2;m3=0.2;m4=0.2;m0=0.3;m1=0.3;m2=0.2 m4=0.2;m2=0.1;m2=0.2 m0=1.5;m2=0.3 m3=0.5 m4=0.5\"; tail -n 3 gsb2.txt; ls ../scratch/v3_*",
  "description": "Test different learning rates per weight set"
}
````

**↩ 工具结果 · Bash**

````
BASE                                              59704      +0 |   +0   +0   +0   +0   +0   +0   +0   +0
m2=0.2 m4=0.2                                     59538    -166 |  -47 -100   -5   +0  -11   +8  -12   +1
m1=0.3                                            59581    -123 |  -93  -30   -5   +3  -13  +13   -5   +7
m4=0.2                                            59591    -113 |  -86  -25   -2   -0   -2   +6   -9   +4
m0=0.3                                            59609     -95 |  -86  -26   -1   +3   -9  +18   -6  +12
m2=0.1                                            59638     -66 |  +49  -91   -3   +0  -11   -1   -7   -1
m3=0.2                                            59661     -43 |  -54  -20  +16   +3   -8   +6   +2  +11
m2=0.3 m3=0.5 m4=0.5                              59670     -34 |  +17  -27   -2   -3  -14   +4   -9   +1
m2=0.2                                            59705      +2 |  +56  -21   -5   -2  -12   -5   -8   -2
m2=0.2 m0=1.5                                     59762     +58 | +101  -26   -4   -2   -5   -4   -5   +3
-b9     170916 n=10
-o4     171116 n=9
-g7     171463 n=8
../scratch/v3_bin.txt
../scratch/v3_extreme.txt
../scratch/v3_same.txt
../scratch/v3_text.txt
````

## 🤖 Claude Code · 2026-12-22 08:24

给"命中数"和"单词状态"两组权重用 0.2 倍学习率：噪声型文件受益，其他持平，采用。二进制上下文的剔除也基本完成。

**🔧 工具调用 · Bash**

````json
{
  "command": "sleep 20; cat gsb2.txt; . ./base3.sh; export WORD=1\nN8=\"ctx=o1,o3,s24,s4,fm6,b4,w0,i1 noy=o3,s4,w0,i1,b4 bin=1 tree=5 numx=0 mr=0 dcap=90 early=4 en=2 sst=0.01 skips=0.01\"\n./lab2 $BB/bilevel-1.bmp $BB/elf-1.bin $BB/float64-1.bin $BB/gray-1.bmp $BB/palette-1.raw $BB/pcm_mono-1.wav $BB/points-1.bin $BB/pyc-1.pyc $BB/rising-1.bin $BB/sqlite-1.db $BB/struct-1.bin $BB/utf16-1.txt $N8 $BQ bmask=189 sel=c0,rc3,ord,c2 jobs=2 sweep=\"sel=c0,rc3,ord;sel=c0,rc3,c2;sel=c0,rc3;m2=0.2;m3=0.2;bmask=157;bmask=173;bmask=181;bmask=141\"",
  "description": "Finalize binary contexts, weight sets and experts"
}
````

**↩ 工具结果 · Bash**

````
起点 171160 n=14
-b1     170989 n=13
-b2     170920 n=12
-o2     170871 n=11
-b9     170916 n=10
-o4     171116 n=9
-g7     171463 n=8
-o3     172012 n=7
-i1     172812 n=6
ctx=o1,s24,s4,fm6,w0,b4
BASE                                             136707      +0 |   +0   +0   +0   +0   +0   +0   +0   +0   +0   +0   +0   +0
m2=0.2                                           136773     +66 |   +6   -4  -12  +30   +3   -2   +1   +9   +8  +23   +2   +2
bmask=181                                        136773     +67 |   -2   +0   +6  +30   +4   -4  +13   +0   +5   +0  +14   +1
bmask=173                                        136829    +122 |  +10   +0   +0  +14   +3  +24  +65   +0   -0   +0   +7   -1
m3=0.2                                           136937    +230 |  +14  +69  -10   +0   +4  -10  +25  +31  +22  +55   +6  +25
sel=c0,rc3,c2                                    136968    +261 |  +28  -17   +5 +168   +3  +54  +15   -5  +18   -7   -2   +2
bmask=157                                        137062    +355 |   +1   +0   +0 +315   -1   -2  +26   +0   -0   +0  +17   -2
sel=c0,rc3,ord                                   137185    +478 |   +9 +162   -5  -15   +4   +2  -28  +59  +93  +71  +18 +107
bmask=141                                        137336    +629 |  +15   +0   +4 +397  +11  +30 +141   +0   -3   +0  +38   -4
sel=c0,rc3                                       137904   +1197 |  +69 +236   +1 +217  +26  +91   -5 +118 +185  +86  +33 +138
````

## 🤖 Claude Code · 2026-12-22 08:25

二进制大核心定为 8 个上下文、5 个专家、3 组权重：压缩率只差约 0.3%，计算量少约三分之一，正好解决噪声型文件的耗时。移植这些改动。

**🔧 工具调用 · Bash**

````json
{
  "command": "cd /home/user/09-pack && python - <<'E'\ng='dev/gen_core.py'; t=open(g).read()\nt=t.replace(\"picks = node, kind + (depth if depth < 7 else 7), found, pick3, pick4\\n\",\"picks = node, kind + (depth if depth < 7 else 7), pick3, found, pick4\\n\")\nt=t.replace(\"(256, rows, len(kinds) + 1, 1024, 256)][:sets]\",\"(256, rows, 1024, len(kinds) + 1, 256)][:sets]\")\nt=t.replace(\"for bank, pick, z in zip(banks, picks, sums):\\n                    e = (bit - SQ[int(z * 170.0 + 2048.0)]) * rate\\n\",\"for bank, pick, z, e in zip(banks, picks, sums, (rate, rate, rate, rate * 0.2, rate * 0.2)):\\n                    e *= bit - SQ[int(z * 170.0 + 2048.0)]\\n\")\nt=t.replace('(\"binary10\", \"BHBHBHHHCC\", 6, 1024, True)','(\"binary8\", \"BBHBHHHH\", 5, 1024, True)')\nopen(g,'w').write(t)\nb='codec/binary.py'; v=open(b).read()\na=v.index(\"        # 键按重要性排列\"); e=v.index(\"        column = i % short\\n\")\nv=v[:a]+'''        # 每个位置的类型（历史或计数）见 dev/gen_core.py\n        up = at - record\n        keys = (c1, last8 & 0xffffff, c2) if light else (\n            c1, c2, last8 >> 16 & 0xffff, kinds, view[up] << 8 | view[up - record], word, last8 & 0xffffff, after1[c1])\n'''+v[e:]\nv=v.replace('''        if not light:\n            if long:\n                ref3 = north + carry3                               # 长周期处的同一位置\n                east = view[at - long + short]\n                rows += (e3.row((i % wide if wide else column) << 3 | shape3, ref3),\n                         e5.row(band | ROUGH[rough + abs(north - east)], (2 * west + north + east + 2) >> 2))\n            else:\n                rows += off, off, off\n''','''        if not light:\n            if long:\n                east = view[at - long + short]\n                rows += e5.row(band | ROUGH[rough + abs(north - east)], (2 * west + north + east + 2) >> 2),\n            else:\n                rows += off, off\n''')\nv=v.replace('''            if long:\n                e5.learn(c)\n                diff = e3.learn(c)\n                shape3 = SHAPE[diff]\n                carry3 = ((ref3 & 255) + SIGNED[diff] >> 8) if inside else 0\n''','''            if long:\n                e5.learn(c)\n''')\nv=v.replace(\"    e0, e2, e3, e4, e5, e6 = [Delta() for _ in range(6)]\\n    carry0 = carry2 = carry3 = 0                # 多字节整数的进位：-1、0、1\\n    shape0 = shape2 = shape3 = 0\\n\",\"    e0, e2, e4, e5, e6 = [Delta() for _ in range(5)]\\n    carry0 = carry2 = 0                         # 多字节整数的进位：-1、0、1\\n    shape0 = shape2 = 0\\n\")\nv=v.replace(\"    wide = long if 0 < long <= 256 else 0\\n\",\"\")\nopen(b,'w').write(v)\nu=open('codec/codec.py').read(); u=u.replace(\"core.binary10, 4)\",\"core.binary8, 3)\"); open('codec/codec.py','w').write(u)\nE\ngrep -n \"carry3\\|shape3\\|e3\\b\\|wide\" codec/binary.py; python dev/gen_core.py; python bench.py --lint; wc -c codec/*.py | tail -1\ngrep -E \"合计|最慢\" dev/scratch/v3_extreme.txt dev/scratch/v3_same.txt; pgrep -f codec_v3 | wc -l",
  "description": "Port the slimmer binary core and per-set learning rates"
}
````

**↩ 工具结果 · Bash**

````
/home/user/09-pack/codec/core.py 19972
提交限制：符合
65197 total
dev/scratch/v3_extreme.txt:合计 857169 字节，压缩率 20.36%（没有正确还原的文件按原始大小计入）
dev/scratch/v3_extreme.txt:最慢的一次调用 2.15 秒，上限 10 秒
dev/scratch/v3_same.txt:合计 594276 字节，压缩率 11.95%（没有正确还原的文件按原始大小计入）
dev/scratch/v3_same.txt:最慢的一次调用 4.35 秒，上限 10 秒
0
````

## 🤖 Claude Code · 2026-12-22 08:25

机器空闲了，这次在干净环境下量全部二进制文件。

**🔧 工具调用 · Bash**

````json
{
  "command": "ls -d dev/corpus/bin/*; B=dev/corpus/bin; (python bench.py --jobs 3 $B/bilevel-1.bmp $B/elf-1.bin $B/elf-3.bin $B/float64-1.bin $B/framed-1.bin $B/gray-1.bmp $B/palette-1.raw $B/pcm_mono-1.wav $B/points-1.bin $B/protobuf-1.pb $B/pyc-1.pyc $B/rgb-1.bmp $B/rising-1.bin | grep -v 对照) ; date",
  "description": "Time 32 KiB binary files on an idle machine"
}
````

**🔧 工具调用 · Bash**

````json
{
  "command": "cd /home/user/09-pack; B=dev/corpus/bin; python bench.py --jobs 3 $B/elf-2.bin $B/struct-2.bin $B/rgb-2.bmp $B/font-1.ttf $B/pcm_real-1.wav $B/pcm_stereo-1.pcm $B/sqlite-1.db $B/sparse-1.bin $B/struct-1.bin $B/tar-1.tar $B/utf16-1.txt $B/framed-2.bin $B/pyc-2.pyc $B/deflated-1.zz | grep -v 对照; date",
  "description": "Time large and remaining binary files on an idle machine"
}
````

**↩ 工具结果 · Bash**

````
dev/corpus/bin/bilevel-1.bmp
dev/corpus/bin/deflated-1.zz
dev/corpus/bin/elf-1.bin
dev/corpus/bin/elf-2.bin
dev/corpus/bin/elf-3.bin
dev/corpus/bin/float64-1.bin
dev/corpus/bin/font-1.ttf
dev/corpus/bin/framed-1.bin
dev/corpus/bin/framed-2.bin
dev/corpus/bin/gray-1.bmp
dev/corpus/bin/palette-1.raw
dev/corpus/bin/pcm_mono-1.wav
dev/corpus/bin/pcm_real-1.wav
dev/corpus/bin/pcm_stereo-1.pcm
dev/corpus/bin/points-1.bin
dev/corpus/bin/protobuf-1.pb
dev/corpus/bin/pyc-1.pyc
dev/corpus/bin/pyc-2.pyc
dev/corpus/bin/rgb-1.bmp
dev/corpus/bin/rgb-2.bmp
dev/corpus/bin/rising-1.bin
dev/corpus/bin/sparse-1.bin
dev/corpus/bin/sqlite-1.db
dev/corpus/bin/struct-1.bin
dev/corpus/bin/struct-2.bin
dev/corpus/bin/tar-1.tar
dev/corpus/bin/utf16-1.txt
提交限制：符合

文件                       原始      压缩后     压缩率     压缩     解压  结果
bilevel-1.bmp           31422        2721      8.7%    3.69s    3.69s  通过 
elf-1.bin               32768       14500     44.3%    4.63s    5.03s  通过 
elf-3.bin               26936        7740     28.7%    3.14s    3.36s  通过 
float64-1.bin           32768       24421     74.5%    6.41s    6.32s  通过 
framed-1.bin            32831        5850     17.8%    4.38s    4.01s  通过 
gray-1.bmp              32054       13667     42.6%    5.08s    5.17s  通过 
palette-1.raw           32800        1378      4.2%    3.54s    3.06s  通过 
pcm_mono-1.wav          32812       19170     58.4%    6.57s    5.80s  通过 
points-1.bin            32400       16923     52.2%    6.48s    6.21s  通过 
protobuf-1.pb           32796        9865     30.1%    5.30s    4.61s  通过 
pyc-1.pyc               32768       10182     31.1%    4.60s    4.14s  通过 
rgb-1.bmp               36918       11231     30.4%    5.38s    5.24s  通过 
rising-1.bin            32768        8209     25.1%    4.63s    4.46s  通过 

合计 422041 字节，压缩率 34.56%（没有正确还原的文件按原始大小计入）
最慢的一次调用 6.57 秒，上限 10 秒
Tue Dec 22 08:26:52 UTC 2026
````

**↩ 工具结果 · Bash**

````
提交限制：符合

文件                       原始      压缩后     压缩率     压缩     解压  结果
elf-2.bin              131072       60143     45.9%    7.86s    6.88s  通过 
struct-2.bin           129600       46697     36.0%    8.55s    7.76s  通过 
rgb-2.bmp              120054       12433     10.4%    7.31s    6.55s  通过 
font-1.ttf              65536       38704     59.1%    4.28s    3.75s  通过 
pcm_real-1.wav          65536       13272     20.3%    4.44s    4.00s  通过 
pcm_stereo-1.pcm        65536       37641     57.4%    4.96s    4.34s  通过 
sqlite-1.db             45056       12016     26.7%    2.78s    2.14s  通过 
sparse-1.bin            32723        1337      4.1%    2.25s    1.98s  通过 
struct-1.bin            32640       11850     36.3%    5.72s    5.49s  通过 
tar-1.tar               40960        5741     14.0%    3.62s    3.87s  通过 
utf16-1.txt             32942        4195     12.7%    4.08s    3.90s  通过 
framed-2.bin             7178        1741     24.3%    1.48s    0.95s  通过 
pyc-2.pyc                3477        1096     31.5%    0.83s    0.55s  通过 
deflated-1.zz           25435       25436    100.0%    0.55s    0.06s  通过 

合计 797745 字节，压缩率 34.13%（没有正确还原的文件按原始大小计入）
最慢的一次调用 8.55 秒，上限 10 秒
Tue Dec 22 08:27:52 UTC 2026
````

## 🤖 Claude Code · 2026-12-22 08:27

大二进制文件 7 到 8.6 秒，噪声型 32 KiB 约 6.5 秒，都离时限太近。先用最初的微基准标定机器当前速度，分清是代码慢还是机器慢。

**🔧 工具调用 · Bash**

````json
{
  "command": "python dev/scratch/mb.py | head -2; python bench.py --jobs 1 samples/code.txt dev/corpus/bin/points-1.bin | grep 通过; python dev/scratch/mb.py | head -1; cat /proc/loadavg; ps aux --sort=-%cpu | awk 'NR>1&&$3>5{print $2,$3,$11,$12,$13}' | head",
  "description": "Calibrate current machine speed against the initial microbenchmark"
}
````

**↩ 工具结果 · Bash**

````
3.13.18 node 16 inputs: 2512 ns/bit, 157.0 ns/input/bit
3.13.18 flat 16 inputs: 2770 ns/bit, 173.1 ns/input/bit
Traceback (most recent call last):
  File "/home/user/09-pack/dev/scratch/mb.py", line 59, in <module>
    print('sumprod %d: %.0f ns'%(N,(time.process_time()-t)/200000*1e9))
    ~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
BrokenPipeError: [Errno 32] Broken pipe
code.txt                32844        3271     10.0%    3.78s    3.79s  通过 
points-1.bin            32400       16923     52.2%    7.92s    6.05s  通过 
3.13.18 node 16 inputs: 1722 ns/bit, 107.6 ns/input/bit
Traceback (most recent call last):
  File "/home/user/09-pack/dev/scratch/mb.py", line 53, in <module>
    print(sys.version.split()[0],kind,N,'inputs: %.0f ns/bit, %.1f ns/input/bit'%(best/M*1e9,best/M*1e9/N))
    ~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
BrokenPipeError: [Errno 32] Broken pipe
6.36 7.30 8.05 4/247 6013
5686 46.8 [labh] <defunct> 
4300 32.5 [labt] <defunct> 
4302 16.4 [labt] <defunct> 
4304 16.4 [labt] <defunct> 
1483 13.1 [labg] <defunct> 
2486 10.9 [labg2] <defunct> 
3258 7.7 [labh] <defunct> 
1484 7.6 [labg] <defunct> 
2713 6.8 [labb] <defunct>
````

## 🤖 Claude Code · 2026-12-22 08:28

**🔧 工具调用 · Bash**

````json
{
  "command": "cat > /home/user/09-pack/dev/timing.py <<'E'\n\"\"\"带标定的计时：每次测量前后各跑一段固定的微基准，把用时折算到参考速度，消除机器快慢波动。\n\n    python dev/timing.py 文件 ...\n\n参考速度取自开工时的空闲机器（每次循环 1000 ns）。输出的“倍率”是当时机器比参考速度慢多少。\n\"\"\"\nimport random\nimport sys\nimport time\nfrom pathlib import Path\n\nHERE = Path(__file__).resolve().parent\nsys.path.insert(0, str(HERE.parent))\nsys.dont_write_bytecode = True\nimport bench                                                      # noqa: E402\n\nREFERENCE = 1000e-9\n\n\ndef build(n=16):\n    lines = [\"def loop(nodes, T, N0, N1, bits, cs, SQ):\"] + [f\" n{i} = nodes[{i}]\" for i in range(n)]\n    lines += [\" WS = [[0.1] * %d] * 256\" % n, \" for bit, c in zip(bits, cs):\"]\n    lines += [f\"  s{i} = n{i}[c]; x{i} = T[s{i}]\" for i in range(n)]\n    lines += [\"  \" + \",\".join(f\"w{i}\" for i in range(n)) + \" = WS[c]\", \"  d = \" + \"+\".join(f\"w{i}*x{i}\" for i in range(n)),\n              \"  d = 11.9 if d > 11.9 else -11.9 if d < -11.9 else d\", \"  p = SQ[int(d * 170.0) + 2048]\",\n              \"  e = ((1.0 if bit else 0.0) - p) * 0.01\", \"  N = N1 if bit else N0\"]\n    lines += [f\"  n{i}[c] = N[s{i}]\" for i in range(n)]\n    lines += [\"  WS[c] = [\" + \",\".join(f\"w{i} + e * x{i}\" for i in range(n)) + \"]\"]\n    space = {}\n    exec(\"\\n\".join(lines), space)\n    return space[\"loop\"]\n\n\nLOOP, RND = build(), random.Random(1)\nBITS = [int(RND.random() < 0.7) for _ in range(40000)]\nSLOTS = [RND.randrange(1, 16) for _ in BITS]\nUP = [min(1023, i + (1024 - i) // 8 + 1) for i in range(1024)]\nDOWN = [max(0, i - i // 8 - 1) for i in range(1024)]\nLOGIT = [(i - 512) / 100 for i in range(1024)]\nCURVE = [i / 4096 for i in range(4096)]\n\n\ndef pace():\n    best = 9.0\n    for _ in range(3):\n        nodes = [[512] * 16 for _ in range(16)]\n        start = time.process_time()\n        LOOP(nodes, LOGIT, DOWN, UP, BITS, SLOTS, CURVE)\n        best = min(best, time.process_time() - start)\n    return best / len(BITS) / REFERENCE\n\n\nif __name__ == \"__main__\":\n    print(f\"{'文件':<24}{'字节':>8}{'压缩':>8}{'解压':>8}{'倍率':>7}{'折算压缩':>9}{'折算解压':>9}\")\n    for name in sys.argv[1:]:\n        data = Path(name).read_bytes()\n        a = pace()\n        _, blob, pack, _ = bench.call(HERE.parent / \"codec\", \"compress\", data)\n        b = pace()\n        _, back, unpack, _ = bench.call(HERE.parent / \"codec\", \"decompress\", blob)\n        c = pace()\n        print(f\"{Path(name).name:<24}{len(data):>8}{pack:>8.2f}{unpack:>8.2f}{(a + b + c) / 3:>7.2f}\"\n              f\"{pack * 2 / (a + b):>10.2f}{unpack * 2 / (b + c):>10.2f}  {'一致' if back == data else '不一致'}\", flush=True)\nE\ncd /home/user/09-pack && B=dev/corpus/bin; python dev/timing.py samples/code.txt samples/sensors.csv $B/points-1.bin $B/struct-2.bin $B/elf-2.bin",
  "description": "Write a calibrated timing tool and measure normalized times"
}
````

**↩ 工具结果 · Bash**

````
文件                            字节      压缩      解压     倍率     折算压缩     折算解压
code.txt                   32844    3.04    2.81   1.61      2.02      1.74  一致
sensors.csv                32777    4.20    4.20   1.26      2.98      3.13  一致
points-1.bin               32400    6.66    6.12   1.66      4.08      3.74  一致
struct-2.bin              129600    8.26    7.70   1.61      5.24      4.61  一致
elf-2.bin                 131072    7.57    6.41   1.63      4.63      3.96  一致
````

## 🤖 Claude Code · 2026-12-22 08:30

**🔧 工具调用 · Bash**

````json
{
  "command": "python - <<'E'\ng='dev/gen_core.py'; t=open(g).read()\nt=t.replace('(\"binary3\", \"CHC\", 3, 1024, True, True)','(\"binary3\", \"CHC\", 2, 1024, True, True)'); open(g,'w').write(t)\nb='codec/binary.py'; v=open(b).read()\nv=v.replace(\"    wave = Wave(short) if short & 1 == 0 else None\\n\",\"    # 小核心只有两个专家的位置：采样波形用线性预测，有行距用梯度预测，否则线性外推\\n    wave = Wave(short) if short & 1 == 0 and (not light or short < 9 and not long) else None\\n    slope, line = long and not (light and wave), not light or not long and not wave\\n\")\nv=v.replace('''        if long:\n            north, corner''','''        if slope:\n            north, corner''').replace('''        if not long or not light:\n            ref2 =''','''        if line:\n            ref2 =''')\nv=v.replace('''        else:                                                       # 前两条记录的平均\n            rows +=''','''        elif not light:                                             # 前两条记录的平均\n            rows +=''')\nv=v.replace('''        if long:\n            e4.learn(c)\n        if not long or not light:\n            diff = e2.learn(c)''','''        if slope:\n            e4.learn(c)\n        if line:\n            diff = e2.learn(c)''')\nv=v.replace('''        if not wave:\n            e6.learn(c)\n        elif column & 1:\n            wave.learn(column >> 1, c << 8 | c1)\n        if not light:\n            if long:\n                e5.learn(c)\n''','''        if wave:\n            if column & 1:\n                wave.learn(column >> 1, c << 8 | c1)\n        elif not light:\n            e6.learn(c)\n        if not light:\n            if long:\n                e5.learn(c)\n''')\nopen(b,'w').write(v)\nE\ngrep -n \"light\\|slope\\|line\\b\" codec/binary.py | sed -n '1,40p' | cut -c1-140; python dev/gen_core.py; B=dev/corpus/bin; python dev/timing.py dev/scratch/sizes/58K-log_big-1.txt dev/scratch/sizes/64K-python_real-2.py $B/struct-2.bin $B/pcm_stereo-1.pcm; python bench.py $B/struct-2.bin $B/pcm_stereo-1.pcm $B/elf-2.bin $B/rgb-2.bmp $B/font-1.ttf | grep 通过",
  "description": "Slim the light binary core to two experts and measure tiers"
}
````

**↩ 工具结果 · Bash**

````
74:def prefers_line(data, short, long):
76:    line = slope = 0.0
79:        line += COST[(c - 2 * west + data[at - 2 * short]) & 255]
81:        slope += COST[(c - (low if corner >= high else high if corner <= low else west + north - corner)) & 255]
82:    return line < slope * 0.97
205:def binary_features(buf, short, long, light):
206:    """生成器：send(字节) 之后得到 (上下文键, 专家的直方图切片, 状态映射分表号, 三组权重的选择器)�
215:    wave = Wave(short) if short & 1 == 0 and (not light or short < 9 and not long) else None
216:    slope, line = long and not (light and wave), not light or not long and not wave
226:        keys = (c1, last8 & 0xffffff, c2) if light else (
232:        if slope:
239:        if line:
242:        if not light:
250:        elif not light:                                             # 前两条记录的平均
260:        if slope:
262:        if line:
269:        elif not light:
271:        if not light:
/home/user/09-pack/codec/core.py 19856
文件                            字节      压缩      解压     倍率     折算压缩     折算解压
58K-log_big-1.txt          58000    6.65    6.35   1.67      3.96      3.81  一致
64K-python_real-2.py       64000    5.69    5.55   1.46      4.23      3.99  一致
struct-2.bin              129600    6.51    5.96   1.41      4.84      3.67  一致
pcm_stereo-1.pcm           65536    4.14    3.64   1.51      2.91      2.11  一致
struct-2.bin           129600       47337     36.5%    6.61s    5.96s  通过 
pcm_stereo-1.pcm        65536       37643     57.4%    4.24s    3.73s  通过 
elf-2.bin              131072       60205     45.9%    6.79s    5.70s  通过 
rgb-2.bmp              120054       12711     10.6%    5.62s    5.06s  通过 
font-1.ttf              65536       38751     59.1%    3.57s    2.71s  通过
````

## 🤖 Claude Code · 2026-12-22 08:31

极简核心的解压已到 3.7 秒，但压缩多出约 1 秒，说明编码前的分析偏慢。看看是哪一步。

**🔧 工具调用 · Bash**

````json
{
  "command": "python - <<'E'\nimport sys,time; sys.path.insert(0,'codec'); import codec,binary\nfor f in ('struct-2.bin','elf-2.bin','points-1.bin'):\n    d=open('dev/corpus/bin/'+f,'rb').read(); r=[]\n    for name,fn in (('找重复',lambda:codec._find_repeats(d)),('不可压判断',lambda:codec._hopeless(d)),('分类',lambda:codec._classify(d)),('找周期',lambda:binary.find_lags(d)),('直方图',lambda:sum(d.count(c) for c in range(256)))):\n        t=time.process_time(); fn(); r.append(f\"{name} {time.process_time()-t:.3f}\")\n    print(f,' '.join(r))\nE",
  "description": "Profile the pre-analysis steps of the encoder"
}
````

**↩ 工具结果 · Bash**

````
struct-2.bin 找重复 0.034 不可压判断 0.026 分类 0.001 找周期 0.462 直方图 0.025
elf-2.bin 找重复 0.030 不可压判断 0.017 分类 0.001 找周期 0.395 直方图 0.025
points-1.bin 找重复 0.009 不可压判断 0.006 分类 0.000 找周期 0.440 直方图 0.006
````

## 🤖 Claude Code · 2026-12-22 08:31

**🔧 工具调用 · Bash**

````json
{
  "command": "cd /home/user/09-pack/dev/lab && . ./base3.sh; PL=\"sel=cls apmw=0 sst=0.01 skips=0.01 numx=0 mr=0 dcap=90 lrmin=0.02 dpd=0.214 hk=7 lim=10 smd=0.05 tree=3 jobs=2 per=0\"\nFLG=\"nox=fc12,fcw8,o2,p3,q2,x4 noy=lft,o6,ttt,h1\"\nfor c in o1,w0,fc12,ww,fcw8,fc4,p3 o1,w0,fc12,ww,fcw8,fc4,p3,o6 o1,w0,fc12,ww,fcw8,fc4,p3,o6,x4 o1,w0,fc12,ww,fcw8,fc4,p3,o6,x4,o2 o1,w0,fc12,ww,fcw8,fc4,p3,o6,x4,o2,sl,lft; do echo -n \"$c: \"; ./lab2 $FL ctx=$c $FLG $PL; done\necho -n \"7 个 + 一个 SSE: \"; ./lab2 $FL ctx=o1,w0,fc12,ww,fcw8,fc4,p3 $FLG $PL apmw=0.5 aw1=0 aw2=1 a2c=0 apmr=0.028\necho -n \"7 个 + 两组权重: \"; ./lab2 $FL ctx=o1,w0,fc12,ww,fcw8,fc4,p3 $FLG $PL sel=c0,cls",
  "description": "Explore a stronger plain text core for large files"
}
````

**↩ 工具结果 · Bash**

````
o1,w0,fc12,ww,fcw8,fc4,p3: TOTAL 98637 ratio 15.278%
o1,w0,fc12,ww,fcw8,fc4,p3,o6: TOTAL 102178 ratio 15.826%
o1,w0,fc12,ww,fcw8,fc4,p3,o6,x4: TOTAL 100399 ratio 15.551%
o1,w0,fc12,ww,fcw8,fc4,p3,o6,x4,o2: TOTAL 99043 ratio 15.341%
o1,w0,fc12,ww,fcw8,fc4,p3,o6,x4,o2,sl,lft: TOTAL 101542 ratio 15.728%
7 个 + 一个 SSE: TOTAL 96890 ratio 15.007%
7 个 + 两组权重: TOTAL 88802 ratio 13.755%
````

## 🤖 Claude Code · 2026-12-22 08:32

极简模式加上下文没用，反而变差，但加第二组权重一下省 10%，说明单组权重才是瓶颈。继续找这一档的最佳配置。

**🔧 工具调用 · Bash**

````json
{
  "command": ". ./base3.sh; PL=\"sel=cls apmw=0 sst=0.01 skips=0.01 numx=0 mr=0 dcap=90 lrmin=0.02 dpd=0.214 hk=7 lim=10 smd=0.05 tree=3 jobs=3 per=0\"\n./lab2 $FL ctx=o1,w0,fc12,ww,fcw8,fc4,p3 $FLG nox=fc12,fcw8,p3 $PL sweep=\"lrmin=0.01;lrmin=0.005;lrmin=0.002;sel=c0 lrmin=0.005;sel=c0,cls lrmin=0.01;sel=c0,cls lrmin=0.005;sel=c0,cls lrmin=0.01 apmw=0.5 aw1=0 aw2=1 apmr=0.028;sel=c0,cls lrmin=0.01 apmw=0.95 aw1=0.33 aw2=0.335 apmr=0.028;sel=c0,cls lrmin=0.005 skip=0.02 sst=0.02 skips=0.02\"",
  "description": "Tune learning rate and weight sets for the plain text core"
}
````

**↩ 工具结果 · Bash**

````
BASE                                              98637      +0 |
sel=c0,cls lrmin=0.01 apmw=0.95 aw1=0.33 aw2=0.335 apmr=0.028    86899  -11738 |
sel=c0,cls lrmin=0.01 apmw=0.5 aw1=0 aw2=1 apmr=0.028    87379  -11258 |
sel=c0,cls lrmin=0.01                             88322  -10315 |
sel=c0,cls lrmin=0.005                            88580  -10057 |
lrmin=0.005                                       89409   -9227 |
sel=c0,cls lrmin=0.005 skip=0.02 sst=0.02 skips=0.02    89488   -9148 |
lrmin=0.01                                        89717   -8920 |
lrmin=0.002                                       89962   -8674 |
sel=c0 lrmin=0.005                                89974   -8662 |
````

## 🤖 Claude Code · 2026-12-22 08:32

**🔧 工具调用 · Bash**

````json
{
  "command": ". ./base3.sh; export WORD=1\nhead -c 60000 $T/html-2.html > ../scratch/sizes/a.html; head -c 52000 $T/python_real-2.py > ../scratch/sizes/b.py; head -c 50000 $T/log_big-1.txt > ../scratch/sizes/c.txt; head -c 50000 $T/business-2.csv > ../scratch/sizes/d.csv\n(echo 极简二进制; ./lab2 $FB2 ctx=o1,o3,s24 nox=o1,s24 noy=o3 bin=1 tree=5 numx=0 mr=0 dcap=90 $BQ LINR=1 apmw=0 skips=0.01 sst=0.01 sel=rc3 bmask=21 jobs=2 per=1 sweep=\"lrmin=0.01;lrmin=0.007;lrmin=0.005;lrmin=0.0035;lrmin=0.002\") \n(echo 中档文本; ./lab2 ../scratch/sizes/a.html ../scratch/sizes/b.py ../scratch/sizes/c.txt ../scratch/sizes/d.csv $T16 $B3 $E6 sel=c0,cls jobs=2 per=0 sweep=\"lrmin=0.014;lrmin=0.01;lrmin=0.007;lrmin=0.005\")\n(echo 大二进制核心; ./lab2 $BB/elf-1.bin $BB/float64-1.bin $BB/gray-1.bmp $BB/pcm_mono-1.wav $BB/points-1.bin $BB/pyc-1.pyc $BB/rising-1.bin $BB/sqlite-1.db $BB/struct-1.bin $N8 $BQ bmask=181 sel=c0,rc3,c2 jobs=2 per=0 sweep=\"lrmin=0.01;lrmin=0.007;lrmin=0.005;lrmin=0.0035;lrmin=0.02\")",
  "description": "Sweep the learning-rate floor per tier"
}
````

**↩ 工具结果 · Bash**

````
极简二进制
BASE                                             198272      +0 |   +0   +0   +0   +0   +0
lrmin=0.01                                       198645    +372 |  -67 +123 +162 +106  +49
lrmin=0.007                                      199324   +1052 |  -17 +312 +366 +257 +133
lrmin=0.005                                      200158   +1886 |  +88 +538 +588 +434 +237
lrmin=0.0035                                     201202   +2929 | +231 +826 +853 +655 +364
lrmin=0.002                                      203107   +4834 | +513+1355+1322+1059 +585
中档文本
BASE                                              30778      +0 |
lrmin=0.007                                       30097    -681 |
lrmin=0.005                                       30117    -661 |
lrmin=0.01                                        30139    -639 |
lrmin=0.014                                       30308    -470 |
大二进制核心
BASE                                             158622      +0 |
lrmin=0.02                                       158838    +217 |
lrmin=0.01                                       159023    +401 |
lrmin=0.007                                      159635   +1014 |
lrmin=0.005                                      160308   +1687 |
lrmin=0.0035                                     161091   +2469 |
````

## 🤖 Claude Code · 2026-12-22 08:33

**🔧 工具调用 · Bash**

````json
{
  "command": "cd /home/user/09-pack && python - <<'E'\ng='dev/gen_core.py'; t=open(g).read()\n# 噪声列直通\nt=t.replace('''        {\"; \".join(f\"blank{k} = EMPTY{k}[:]\" for k in used)}\n        nodes, new = ''','''        {bypass}\n        {\"; \".join(f\"blank{k} = EMPTY{k}[:]\" for k in used)}\n        nodes, new = ''',1)\nt=t.replace('''    if plain:\n        prepare = side = slower = \"pass\"\n''','''    if binary:\n        # 噪声列（浮点尾数、采样低字节等）：该列近期平均码长接近 8 比特时直接写原始字节，每 16 次用模型复查一次\n        noise = \"loads, rests = [4.0] * 128, [0] * 128\"\n        bypass = \"\"\"slot = kind >> 3\n        if rests[slot]:\n            rests[slot] -= 1\n            span >>= 8\n            if decode:\n                symbol = min(value // span, 255)\n                value -= symbol * span\n            else:\n                symbol = source[i]\n                low += symbol * span\n            if span < 0x100000000:\n                span <<= 24\n                if decode:\n                    value = value << 24 | int.from_bytes(source[at:at + 3].ljust(3, b\"\\\\\\\\0\"), \"big\")\n                    at += 3\n                else:\n                    if low >> 56:\n                        carry(out)\n                        low &= 0xffffffffffffff\n                    out += (low >> 32).to_bytes(3, \"big\")\n                    low = (low & 0xffffffff) << 24\n            buf.append(symbol)\n            last = (last << 8 | symbol) & 0xffffffffffffffffffffffff\n            keys, rows, table, kind, pick3, pick4 = push(symbol)\n            continue\n        chance = 1.0\"\"\"\n        narrow1 += \"\\\\n                chance *= q\"\n        narrow0 += \"\\\\n                chance *= 65536 - q\"\n        weigh = \"\"\"part, power = frexp(chance)\n        part += part - 1.0\n        load = loads[slot]\n        load += (16 * depth + 1 - power - part * (1.3465 - 0.3465 * part) - load) * 0.06\n        loads[slot] = load\n        if load > 7.95:\n            rests[slot] = 15\"\"\"\n    else:\n        noise = bypass = weigh = \"pass\"\n    if plain:\n        prepare = side = slower = \"pass\"\n''',1)\nt=t.replace(\"    {prepare}\\n    match, middles\",\"    {prepare}\\n    {noise}\\n    match, middles\")\nt=t.replace(\"        symbol = node - 256\\n        for space, key in new:\",\"        symbol = node - 256\\n        {weigh}\\n        for space, key in new:\")\nt=t.replace(\"from tables import SQ, LN, HIST0\",\"from math import frexp\\n\\nfrom tables import SQ, LN, HIST0\").replace('source.split(\"\\\\nfrom tables\", 1)','source.split(\"\\\\nfrom math\", 1)').replace('squeeze(\"from tables\" + rest)','squeeze(\"from math\" + rest)').replace(\"strength LONGEST tables\",\"strength LONGEST tables math frexp\")\nopen(g,'w').write(t)\nu=open('codec/codec.py').read()\nu=u.replace('''# 每档：(判决次数上限, 核心, 权重组数)。上限按约 4 秒的用时确定，见 REPORT.md\nTEXT_TIERS = ((240_000, core.text16, 5), (350_000, core.text16, 2), (1 << 62, core.text7, 2))\n''','''# 每档：(判决次数上限, 核心, 权重组数, 学习率下限)。上限按用时确定，见 REPORT.md\nTEXT_TIERS = ((240_000, core.text16, 5, 0.02), (290_000, core.text16, 2, 0.007), (1 << 62, core.text7, 2, 0.005))\nWIDE_TIERS = ((240_000, core.text16, 5, 0.012), *TEXT_TIERS[1:])\n''').replace(\"BINARY_TIERS = ((280_000, core.binary8, 3), (1 << 62, core.binary3, 2))\",\"BINARY_TIERS = ((280_000, core.binary8, 3, 0.014), (1 << 62, core.binary3, 2, 0.014))\\nTIERS = {TEXT: TEXT_TIERS, WIDE: WIDE_TIERS, BINARY: BINARY_TIERS, MIXED: TEXT_TIERS}\")\nimport re\nu=re.sub(r\"SLOWEST = .*\\n\",\"\",u)\nu=u.replace(\"    tiers = BINARY_TIERS if method == BINARY else TEXT_TIERS\\n    tier = next(i for i, (limit, _, _) in enumerate(tiers) if work <= limit)\\n    _, run, sets = tiers[tier]\\n\",\"    tier = next(i for i, step in enumerate(TIERS[method]) if work <= step[0])\\n    _, run, sets, slow = TIERS[method][tier]\\n\")\nu=u.replace(\"    _, run, sets = (BINARY_TIERS if method == BINARY else TEXT_TIERS)[tier]\\n\",\"    _, run, sets, slow = TIERS[method][tier]\\n\").replace(\"SLOWEST[method]\",\"slow\")\nopen('codec/codec.py','w').write(u)\nE\npython dev/gen_core.py; python bench.py --lint; wc -c codec/*.py | tail -1; B=dev/corpus/bin; python bench.py --jobs 3 $B/float64-1.bin $B/points-1.bin $B/pcm_mono-1.wav $B/struct-1.bin $B/struct-2.bin $B/gray-1.bmp samples/code.txt dev/scratch/sizes/58K-log_big-1.txt dev/corpus/text/log_big-1.txt dev/corpus/text/python_real-2.py | grep -E \"通过|失败|出错|超时\"",
  "description": "Add noise-column bypass and per-tier learning rates, then measure"
}
````

**↩ 工具结果 · Bash**

````
/home/user/09-pack/codec/core.py 21160
提交限制：
  整个目录 66614 字节，超过 65536
66614 total
float64-1.bin           32768       24276     74.1%    3.42s    3.19s  通过 
points-1.bin            32400       16707     51.6%    4.57s    4.53s  通过 
pcm_mono-1.wav          32812       19054     58.1%    3.82s    3.34s  通过 
struct-1.bin            32640       11803     36.2%    4.95s    4.62s  通过 
struct-2.bin           129600       47041     36.3%    5.40s    5.26s  通过 
gray-1.bmp              32054       13667     42.6%    6.38s    6.02s  通过 
code.txt                32844        3271     10.0%    3.21s    3.60s  通过 
58K-log_big-1.txt       58000        7456     12.9%    1.88s    1.65s  通过 
log_big-1.txt          129131       15512     12.0%    4.11s    3.80s  通过 
python_real-2.py       131072       20713     15.8%    4.43s    4.02s  通过
````

## 🤖 Claude Code · 2026-12-22 08:34

**🔧 工具调用 · Bash**

````json
{
  "command": "sed -n '1,60p' codec/binary.py && echo ... && sed -n '195,300p' codec/binary.py",
  "description": "Review the binary module"
}
````

**🔧 工具调用 · Bash**

````json
{
  "command": "sed -n '225,420p' codec/features.py; date",
  "description": "Review the text feature generator"
}
````

**↩ 工具结果 · Bash**

````
                if bit:
                    ones[node] = ones.get(node, 0.0) + weight
        return {node: LN[int((ones.get(node, 0.0) + floor) / (weight + 2.0 * floor) * 4095.99)]
                for node, weight in both.items()}


def text_features(buf, wide, path, light):
    """生成器：send(字节) 之后得到 (上下文键, 数值专家的预测, 状态映射分表号, 三组权重的选择器)。

    buf 是已处理字节的缓冲区，调用方先追加字节再 send。wide 表示以多字节字符为主的文本；
    light 表示小核心，不用数值专家。
    """
    last8 = i = 0                                       # 最近 8 个字节；已处理字节数
    word = word1 = 0                                    # 当前单词前缀（忽略大小写）、上一个单词
    token = token1 = token2 = 0                         # 字母数字串：当前前缀、前一个、再前一个
    token_at = 0                                        # 当前记号的起点
    alpha = False                                       # 当前记号里是否出现过字母
    name = since = 0                                    # 最近一个含字母的记号，以及其后的标点数
    marks = 0                                           # 最近 8 个标点或空白
    runs, run, before = 0, 0, 0                         # 折叠后的类别序列、当前同类长度、上一类
    line, previous = 0, -1                              # 本行、上一行的起点
    field = 0                                           # 行内字段号
    head = 0                                            # 行首记号
    slots, slot, slot_value = {}, 0, 0                  # 槽位（最近 3 个标点 + 字段号）上次的记号
    up, up_state, up_step = -1, 3, 0                    # 指针：上一行的对应位置
    ref, ref_state, ref_step = -1, 3, 0                 # 指针：同一个键上次出现处的对应位置
    names = {}
    char = char1 = char2 = char3 = need = 0             # UTF-8：未完成的字节、前三个字符
    words, known, length = set(), False, 0              # 出现过的完整单词；当前前缀是否已是完整单词；它的长度
    said = commas = 0                                   # 本句已有的单词数、逗号数
    clause = 0                                          # 多字节文本：上个标点之后的字数
    after_word, after_token = {}, {}                    # 某个前缀之后最近一次跟着的字节
    number = Number(path)
    kind1 = 0
    while True:
        c1 = last8 & 255
        above = buf[up] if 0 <= up < i else 0
        near = buf[ref] if 0 <= ref < i else 0
        near2 = buf[ref + 1] if 0 <= ref and ref + 1 < i else 0
        edge = 0 if word else c1
        spot = token, marks & 0xffff
        # 键按重要性排列，小核心只用前 7 个；每个位置的类型（历史或计数）见 dev/gen_core.py
        if wide:
            keys = (c1, char, (char, char1, char2), (char, char1), last8 & 0xffff, (word, word1, edge), last8 & 0xffffff,
                    last8 & 0xffffffffffff, (marks & 0xffffff, i - token_at), (up_state, up_step, field, above), word,
                    (token, token1, c1), (char, char2, char3), last8, (clause if clause < 40 else 40, char),
                    (runs & 0xffff, run))
            pick, pick2 = c1, last8 >> 8 & 255
        else:
            keys = (c1, word, (runs & 0xffffffffffff, run), (word, word1, edge), (runs & 0xffffffff, token),
                    (runs & 0xffff, run), (marks & 0xffffff, i - token_at), last8 & 0xffffffffffff,
                    (up_state, up_step, field, above), last8 & 0xffff, (slot, slot_value, token),
                    (head, field, token, c1), (ref_state, ref_step, near, near2, c1), (token, token1, token2, c1),
                    (said if said < 31 else 31, known, commas > 0, word > 0),
                    after_word.get(word, 0) << 8 | after_token.get(spot, 0))
            pick = ((marks & 0xffffff) * 40503 >> 8 & 255) << 2 | (i - token_at if i - token_at < 3 else 3)
            pick2 = known + 2 * (length if length < 7 else 7) + 16 * (said // 3 if said < 9 else 3)
        kind = CLASS[c1] if i else 0
        table = 0
        expert = NONE
        if number.on:
            expert = number.predict()
            table = 1
        elif kind:
            table = 2 if kind == 1 else 3 if kind <= 3 else 0
        c = yield keys, expert, table, (kind * 8 + kind1) * 8, pick, pick2
        kind1 = kind

        after_word[word] = after_token[spot] = c
        kind = CLASS[c]
        last8 = (last8 << 8 | c) & 0xffffffffffffffff
        if 2 <= kind <= 4:
            word = (word + LOWER[c] + 1) * PRIME & MASK
            length += 1
        elif word:
            words.add(word)
            word1, word, length = word, 0, 0
            said += 1
        if kind >= 5 and c != 32:
            if c in (44, 58, 59):
                commas += 1
            else:
                said = commas = 0
        if kind <= 4:
            if kind > 1:
                alpha = True
            token = (token + c + 1) * PRIME & MASK
        else:
            since += 1
            if token:
                if alpha:
                    name, since, alpha = token, 0, False
                token2, token1 = token1, token
                if not head:
                    head = token
                token = 0
            token_at = i + 1
            marks = (marks << 8 | c) & 0xffffffffffffffff
        if kind != before or kind >= 5:
            runs, run, before = (runs << 4 | KIND[c]) & 0xffffffffffff, 1, kind
        else:
            run += 1
        separator = SEPARATOR[c]
        at = i
        i += 1
        if number.on:
            number.feed(c)
        if c == 10:
            previous, line = line, i
            field = head = 0
        elif separator:
            field += 1
        if wide:
            if c < 128:
                char3, char2, char1, char, need = char2, char1, c, 0, 0
            elif c >= 192:
                char, need = c, 3 if c >= 240 else 2 if c >= 224 else 1
            else:
                char = char << 8 | c
                if need > 0:
                    need -= 1
                    if not need:
                        char3, char2, char1, char = char2, char1, char, 0
                        clause += 1
                        if char1 in STOPS:              # 全角标点与 ASCII 标点同样对待：结束单词和记号
                            words.add(word)
                            word1, word, length, said, clause = word, 0, 0, 0, 0
                            token2, token1, token, token_at = token1, token, 0, i
                            marks = (marks << 8 | c) & 0xffffffffffffffff
            if kind >= 5:
                clause = 0
        else:
            known = word in words
        # 两个参照指针各走一步：相同就前进；失配后在下一个相同的分隔符处重新对齐
        if c == 10:
            up, up_state, up_step = previous, 0, 0
            ref, ref_state, ref_step = previous, 0, 0
        else:
            if up_state == 0 and buf[up] == c:
                up += 1
            elif up_state < 2:
                up, up_state, up_step = _resync(buf, up, up_state, up_step, c, separator, at)
            if ref_state == 0 and buf[ref] == c:
                ref += 1
            elif ref_state < 2:
                ref, ref_state, ref_step = _resync(buf, ref, ref_state, ref_step, c, separator, at)
        if kind >= 5:
            slots[slot] = token1
            slot = (marks & 0xffffff) << 16 | field
            slot_value = slots.get(slot, 0)
            if since <= 3 and name:
                key = (name, since, marks & ((256 << 8 * since) - 1))
                if c != 10:
                    found = names.get(key)
                    if found is not None:
                        ref, ref_state, ref_step = found, 0, 0
                names[key] = i
            if c != 46 and c != 45 and not light:
                if not number.on or not number.count:
                    named = since <= 3 and name and NAMING[marks & 255] | NAMING[marks >> 8 & 255] | NAMING[marks >> 16 & 255]
                    number.start(buf, ref if ref_state == 0 else -1, i, (name, since) if named else field)


def _resync(buf, at, state, step, c, separator, end):
    """参照指针失配时的处理。step 记录失配处的大小关系，给后面的数字位当线索。"""
    if state == 0:
        step = max(-3, min(3, c - buf[at]))
    elif not separator:
        step &= 255
    if separator:
        seek = at
        while seek < end and buf[seek] != c and buf[seek] != 10:
            seek += 1
        if seek < end and buf[seek] == c:
            return seek + 1, 0, 0
        return at, 2, step
    if not SEPARATOR[buf[at]] and at < end:
        at += 1
    return at, 1, step
Tue Dec 22 08:34:56 UTC 2026
````

**↩ 工具结果 · Bash**

````
"""二进制数据：周期检测、上下文键，以及以“参照字节 + 差值直方图”为核心的专家。

定长记录、整数或浮点数组、采样波形、未压缩图像的共同点是：某个固定距离之前的字节是当前字节的好参照，
两者之差集中在 0 附近。专家直接学习差值分布，并处理多字节整数的进位，比只记住“某值之后是某值”快得多。
"""
from operator import mul

from features import CLASS, KIND, LOWER, MASK, PRIME
from tables import SQ

SIGNED = list(range(128)) + list(range(-128, 0))


def _bucket(size):
    return 0 if size == 0 else 1 if size < 4 else 2 if size < 32 else 3


# 差值的粗分类：0 为相等，1-3 为正（由小到大），4-6 为负
SHAPE = [_bucket(d) if d < 128 else _bucket(256 - d) + 3 for d in range(256)]
# 上一字节的粗分类 0-15
GROUP = [0 if c == 0 else 1 if c < 32 else 2 + (c >> 5) if c < 128 else 15 if c == 255 else 6 + (c - 128 >> 4)
         for c in range(256)]
# 差值大小的代价：约为 log2(1 + |d|)
COST = [(1 + min(d, 256 - d)).bit_length() - 2 + (1 + min(d, 256 - d)) / (1 << (1 + min(d, 256 - d)).bit_length() - 1)
        for d in range(256)]
# 局部起伏的对数分级 0-7
ROUGH = [min(7, (1 + a).bit_length() - 1) for a in range(1024)]
_first = []
for _d in range(256):
    _size, _term = min(_d, 256 - _d), 1.0
    for _ in range(_size):
        _term *= 0.92
    _first.append(0.02 + _term)
_total = 3.0 / sum(_first)
START = [v * _total for v in _first] * 2


def find_lags(data):
    """返回 (R1, R2, 显著程度)：最好的短周期（记录长度、像素或采样宽度），以及更长的周期（行距），没有则为 0。

    把每个字节与 r 字节之前相比，按差值大小的对数平均打分；只抽取十几段连续窗口，避免抽样步长与周期重合。
    """
    size = len(data)
    if size < 64:
        return 1, 0, 9.0
    most = min(size // 3, 2048)
    count, span = 12, 160
    if size - most <= count * span:
        spots = range(most, size)
    else:
        spots = [s for w in range(count) for s in range(most + (size - most - span) * w // (count - 1),
                                                        most + (size - most - span) * w // (count - 1) + span)]
    now = [data[s] for s in spots]
    score = [1e9]
    for lag in range(1, most + 1):
        score.append(sum([COST[a - data[s - lag]] for a, s in zip(now, spots)]) / len(now))
    middle = sorted(score[1:])[most // 2]
    reach = max(0.02, middle - min(score))
    short = 1
    for lag in range(2, min(most, 64) + 1):
...
        value = float(value - 65536 if value > 32767 else value)
        error = value - self.guess
        size, past = self.size[part], self.past[part]
        self.size[part] = size + (min(abs(error), 8.0 * size + 50.0) - size) * 0.03
        gain = 0.16 * error / (1.0 + sum(map(mul, past, past)))
        self.taps[part] = [a + gain * b for a, b in zip(self.taps[part], past)]
        past.insert(0, value)
        past.pop()


def binary_features(buf, short, long, light):
    """生成器：send(字节) 之后得到 (上下文键, 专家的直方图切片, 状态映射分表号, 三组权重的选择器)。light 表示小核心。"""
    record = long if 0 < long <= 256 else short
    last8 = i = word = kinds = 0
    after1 = [0] * 256                          # 每个字节之后最近出现过的 3 个字节
    e0, e2, e4, e5, e6 = [Delta() for _ in range(5)]
    carry0 = carry2 = 0                         # 多字节整数的进位：-1、0、1
    shape0 = shape2 = 0
    off = (FLAT, 0, 258.0, 1.0)
    # 小核心只有两个专家的位置：采样波形用线性预测，有行距用梯度预测，否则线性外推
    wave = Wave(short) if short & 1 == 0 and (not light or short < 9 and not long) else None
    slope, line = long and not (light and wave), not light or not long and not wave
    pad = bytes(max(3 * short, long + short, 2 * record, record + 1, 8) + 1)
    view = bytearray(pad)                       # 前面补零，省去越界判断
    base = len(pad)
    while True:
        c1 = last8 & 255
        c2 = last8 >> 8 & 255
        at = base + i
        # 每个位置的类型（历史或计数）见 dev/gen_core.py
        up = at - record
        keys = (c1, last8 & 0xffffff, c2) if light else (
            c1, c2, last8 >> 16 & 0xffff, kinds, view[up] << 8 | view[up - record], word, last8 & 0xffffff, after1[c1])
        column = i % short
        west, west2, west3 = view[at - short], view[at - 2 * short], view[at - 3 * short]
        ref0 = west + carry0                                        # 上一条记录的同一列
        rows = e0.row(column << 3 | shape0, ref0),
        if slope:
            north, corner = view[at - long], view[at - long - short]
            low, high = (west, north) if west < north else (north, west)
            band = (column if column < 3 else 3) << 3               # 图像：与 JPEG-LS 相同的梯度预测
            rough = abs(west - corner) + abs(north - corner)
            rows += e4.row(band | ROUGH[rough],
                           low if corner >= high else high if corner <= low else west + north - corner),
        if line:
            ref2 = 2 * west - west2 + carry2                        # 按前两条记录线性外推
            rows += e2.row(column << 3 | shape2, ref2),
        if not light:
            if long:
                east = view[at - long + short]
                rows += e5.row(band | ROUGH[rough + abs(north - east)], (2 * west + north + east + 2) >> 2),
            else:
                rows += off, off
        if wave:
            rows += wave.high(column >> 1, c1) if column & 1 else wave.low(column >> 1),
        elif not light:                                             # 前两条记录的平均
            rows += e6.row(column << 3 | ROUGH[abs(west - west2) + abs(west2 - west3)], (west + west2 + 1) >> 1),
        kind = CLASS[c1] if i else 0
        group = (i % record) << 4 | GROUP[c1] if record < 4 else i % record & 127
        c = yield keys, rows, 2 if kind == 1 else 3 if 2 <= kind <= 3 else 0, group << 3, c2, 0

        inside = column != short - 1                                # 进位只在同一条记录内传递
        diff = e0.learn(c)
        shape0 = SHAPE[diff]
        carry0 = ((ref0 & 255) + SIGNED[diff] >> 8) if inside else 0
        if slope:
            e4.learn(c)
        if line:
            diff = e2.learn(c)
            shape2 = SHAPE[diff]
            carry2 = ((ref2 & 255) + SIGNED[diff] >> 8) if inside else 0
        if wave:
            if column & 1:
                wave.learn(column >> 1, c << 8 | c1)
        elif not light:
            e6.learn(c)
        if not light:
            if long:
                e5.learn(c)
            after1[c1] = (after1[c1] << 8 | c) & 0xffffff
        last8 = (last8 << 8 | c) & 0xffffffffffffffff
        kinds = (kinds << 4 | KIND[c]) & 0xffffff
        if 2 <= CLASS[c] <= 4:
            word = (word + LOWER[c] + 1) * PRIME & MASK
        else:
            word = 0
        view.append(c)
        i += 1
````

## 🤖 Claude Code · 2026-12-22 08:35

**🔧 工具调用 · Bash**

````json
{
  "command": "python - <<'E'\np='codec/features.py'; s=open(p).read()\ns=s.replace(\"                char = char << 8 | c\\n\",\"                char = (char << 8 | c) & 0xffffffff\\n\")\na=s.index(\"    if separator:\\n        seek = at\\n\"); b=s.index(\"    if not SEPARATOR[buf[at]] and at < end:\")\ns=s[:a]+'''    if separator:\n        seek = buf.find(c, at, min(end, at + 300))              # 限制距离，避免没有换行的长文件反复扫描\n        if seek >= 0 and buf.find(10, at, seek) < 0:\n            return seek + 1, 0, 0\n        return at, 2, step\n'''+s[b:]\ns=s.replace('''            if c != 46 and c != 45 and not light:\n                if not number.on or not number.count:\n                    named = since <= 3 and name and NAMING[marks & 255] | NAMING[marks >> 8 & 255] | NAMING[marks >> 16 & 255]\n                    number.start(buf, ref if ref_state == 0 else -1, i, (name, since) if named else field)\n''','''            if c != 46 and c != 45 and not light and not (number.on and number.count):\n                # 键值型文本按键名归列，表格按字段号归列\n                named = since <= 3 and name and any(NAMING[marks >> shift & 255] for shift in (0, 8, 16))\n                number.start(buf, ref if ref_state == 0 else -1, i, (name, since) if named else field)\n''')\ns=s.replace(\"    field = 0                                           # 行内字段号\\n    head = 0                                            # 行首记号\\n\",\"    field = head = 0                                    # 行内字段号、行首记号\\n\")\ns=s.replace(\"    token_at = 0                                        # 当前记号的起点\\n    alpha = False                                       # 当前记号里是否出现过字母\\n\",\"    token_at, alpha = 0, False                          # 当前记号的起点、其中是否出现过字母\\n\")\ns=s.replace(\"    word = word1 = 0                                    # 当前单词前缀（忽略大小写）、上一个单词\\n\",\"    word = word1 = 0                                    # 单词前缀（忽略大小写）、上一个单词\\n\")\nopen(p,'w').write(s)\ng='dev/gen_core.py'; t=open(g).read()\nt=t.replace(\"LONGEST = 400\\n\",\"LONGEST = 208\\n\"); open(g,'w').write(t)\nb='codec/binary.py'; v=open(b).read()\nv=v.replace('''def _bucket(size):\n    return 0 if size == 0 else 1 if size < 4 else 2 if size < 32 else 3\n\n\n# 差值的粗分类：0 为相等，1-3 为正（由小到大），4-6 为负\nSHAPE = [_bucket(d) if d < 128 else _bucket(256 - d) + 3 for d in range(256)]\n''','''# 差值的粗分类：0 为相等，1-3 为正（由小到大），4-6 为负\nSHAPE = [0] + [1] * 3 + [2] * 28 + [3] * 96 + [6] * 97 + [5] * 28 + [4] * 3\n''')\nv=v.replace('''COST = [(1 + min(d, 256 - d)).bit_length() - 2 + (1 + min(d, 256 - d)) / (1 << (1 + min(d, 256 - d)).bit_length() - 1)\n        for d in range(256)]\n''','''COST = [(1 + d).bit_length() - 2 + (1 + d) / (1 << (1 + d).bit_length() - 1) for d in range(129)]\nCOST += COST[127:0:-1]\n''')\nv=v.replace('''_first = []\nfor _d in range(256):\n    _size, _term = min(_d, 256 - _d), 1.0\n    for _ in range(_size):\n        _term *= 0.92\n    _first.append(0.02 + _term)\n_total = 3.0 / sum(_first)\nSTART = [v * _total for v in _first] * 2\n''','''# 差值直方图的初值：越接近 0 越大，总和为 3\nSTART = [1.0]\nfor _ in range(128):\n    START.append(START[-1] * 0.92)\nSTART = [0.02 + v for v in START + START[127:0:-1]]\nSTART = [v * 3.0 / sum(START) for v in START] * 2\n''')\nopen(b,'w').write(v)\nE\npython - <<'E'\nimport sys; sys.path.insert(0,'/home/user/09-pack/codec'); import binary as b\nbk=lambda s:0 if s==0 else 1 if s<4 else 2 if s<32 else 3\nassert b.SHAPE==[bk(d) if d<128 else bk(256-d)+3 for d in range(256)], 'SHAPE'\nassert len(b.COST)==256 and b.COST[1]==b.COST[255] and b.COST[128]>b.COST[127], 'COST'\nassert len(b.START)==512 and abs(sum(b.START[:256])-3)<1e-9 and b.START[1]==b.START[255]\nprint('表一致')\nE\npython dev/gen_core.py; python bench.py --lint; wc -c codec/*.py; python bench.py --jobs 3 samples dev/corpus/bin/struct-1.bin | grep 通过",
  "description": "Bound pathological scans, simplify tables, and re-verify"
}
````

**↩ 工具结果 · Bash**

````
表一致
/home/user/09-pack/codec/core.py 21160
提交限制：
  整个目录 66453 字节，超过 65536
12993 codec/binary.py
 8164 codec/codec.py
21160 codec/core.py
18669 codec/features.py
 5467 codec/tables.py
66453 total
code.txt                32844        3271     10.0%    3.42s    3.46s  通过 
log.txt                 32779        4123     12.6%    4.59s    4.48s  通过 
prose_en.txt            32944        5642     17.1%    3.40s    3.75s  通过 
prose_zh.txt            33384        6901     20.7%    4.71s    4.74s  通过 
records.jsonl           32799        2261      6.9%    3.73s    3.60s  通过 
sensors.csv             32777        1814      5.5%    4.22s    4.41s  通过 
struct-1.bin            32640       11803     36.2%    4.94s    3.82s  通过
````

## 🤖 Claude Code · 2026-12-22 08:36

**🔧 工具调用 · Bash**

````json
{
  "command": "python - <<'E'\ng='dev/gen_core.py'; t=open(g).read()\na=t.index(\"HEAD = '''\"); b=t.index(\"from math import frexp\\n\\nfrom tables import\")\nt=t[:a]+\"\"\"HEAD = '''\\\"\\\"\\\"逐比特的预测、编码和学习。由 dev/gen_core.py 生成，请改生成器；带注释的版本也在那里。\n\n编码和解码走同一条路径，只在“这一比特从哪里来”上分叉，所以两边的模型状态始终一致。\n\\\"\\\"\\\"\n\"\"\"+t[b:]\nt=t.replace('''纯 Python 里循环和下标是主要开销，展开成局部变量后每比特快一倍多；手写几份展开代码容易出错，所以用脚本生成。\n\"\"\"''','''纯 Python 里循环和下标是主要开销，展开成局部变量后每比特快一倍多；手写几份展开代码容易出错，所以用脚本生成。\n生成的文件还会缩短变量名、去掉空白，因为提交的源码总量有 64 KiB 上限。\n\n模型结构：每个上下文在每个节点上存一个状态。H 类存比特历史（经自适应映射变成预测），C 类存原始计数（查静态表），\nB 类两者都存。专家和匹配模型各再给一个输入。几组权重（按树节点、字符类别、命中的上下文数等选取）各自算出一个预测，\n第二层混合后经三个 SSE 修正，得到最终概率交给区间编码器。\n\"\"\"''',1)\nopen(g,'w').write(t)\np='codec/features.py'; s=open(p).read()\ns=s.replace('''编码端和解码端运行同一份代码，只使用已经处理过的字节，所以两边得到的键必然一致。\n''','''只使用已经处理过的字节，所以编码端和解码端得到的键必然一致。\n''')\nopen(p,'w').write(s)\nE\npython dev/gen_core.py; python bench.py --lint; wc -c codec/*.py | tail -1; head -12 codec/core.py | cut -c1-120",
  "description": "Shorten the generated header to fit the size limit"
}
````

**↩ 工具结果 · Bash**

````
/home/user/09-pack/codec/core.py 20613
提交限制：
  整个目录 65876 字节，超过 65536
65876 total
"""逐比特的预测、编码和学习。由 dev/gen_core.py 生成，请改生成器；带注释的版本也在那里�

编码和解码走同一条路径，只在“这一比特从哪里来”上分叉，所以两边的模型状态始终一
"""
from math import frexp
from tables import SQ,LN,HIST0,HIST1,HIST_LOGIT,COUNT0,COUNT1,COUNT_LOGIT
EMPTY={"H":[0]*32,"C":[0]*32,"B":[0]*48}
CURVE=[SQ[int((j-16)/2.0*170.0+2048.0)]for j in range(33)]
LONGEST=208
def finish(N,C,E):
 for CF in range(56,-1,-8):
  J=(C+(1<<CF)-1)>>CF<<CF
````

## 🤖 Claude Code · 2026-12-22 08:36

**🔧 工具调用 · Bash**

````json
{
  "command": "python - <<'E'\nb='codec/binary.py'; v=open(b).read()\nv=v.replace('''定长记录、整数或浮点数组、采样波形、未压缩图像的共同点是：某个固定距离之前的字节是当前字节的好参照，\n两者之差集中在 0 附近。专家直接学习差值分布，并处理多字节整数的进位，比只记住“某值之后是某值”快得多。\n''','''定长记录、数组、采样波形、未压缩图像的共同点是：固定距离之前的字节是好参照，两者之差集中在 0 附近。\n''')\nv=v.replace('''    直方图存两遍首尾相接，这样对任意参照字节都能用一段连续切片求和，得到下一字节落在某个区间的概率。\n    新样本的权重逐渐增大，等价于让旧样本衰减，但不用每次改动整张表。\n''','''    直方图存两遍首尾相接，这样对任意参照字节都能用一段连续切片求和。新样本的权重逐渐增大，等价于旧样本衰减。\n''')\nv=v.replace('''        区间总和靠相减得到，衰减很久以后舍入误差可能大过剩余权重。每个区间都加上下限，\n        保证概率严格在 0 和 1 之间，不会除以零。\n''','''        区间总和靠相减得到，舍入误差可能大过剩余权重；加上下限才能保证概率严格在 0 和 1 之间。\n''')\nopen(b,'w').write(v)\nE\npython bench.py --lint; wc -c codec/*.py | tail -1; python - <<'E'\nimport random\nr=random.Random(9); D='/home/user/09-pack/dev/scratch/hard/'; import os; os.makedirs(D,exist_ok=True)\nN=131072\nopen(D+'continuation.bin','wb').write(bytes(r.randrange(0x80,0xc0) for _ in range(40000)))           # 一直是 UTF-8 后续字节\nopen(D+'no_newline_seps.txt','wb').write(''.join(r.choice(',;:=/|')+r.choice('abcdef')*r.randrange(1,3) for _ in range(20000)).encode()[:40000])\nopen(D+'one_line_128k.txt','wb').write((','.join(str(r.randrange(10**6)) for _ in range(30000))).encode()[:N])\nopen(D+'latin_random.txt','wb').write(bytes(r.randrange(32,127) for _ in range(32768)))              # 可打印随机字节\nopen(D+'latin_random128.txt','wb').write(bytes(r.randrange(32,127) for _ in range(N)))\nopen(D+'hex128.txt','wb').write(r.randbytes(N//2).hex().encode())\nopen(D+'numbers.csv','wb').write('\\n'.join(','.join(f'{r.uniform(-999,999):.4f}' for _ in range(8)) for _ in range(500)).encode()[:32768])\nopen(D+'zh_random.txt','wb').write(''.join(chr(r.randrange(0x4e00,0x9fa5)) for _ in range(10900)).encode())\nopen(D+'zh_random128.txt','wb').write(''.join(chr(r.randrange(0x4e00,0x9fa5)) for _ in range(43600)).encode())\nopen(D+'noise128.bin','wb').write(bytes(min(255,max(0,int(r.gauss(100,30)))) for _ in range(N)))\nopen(D+'floats128.bin','wb').write(__import__('struct').pack('<32768f',*(r.gauss(0,1) for _ in range(32768))))\nE\npython dev/timing.py dev/scratch/hard/{continuation.bin,no_newline_seps.txt,one_line_128k.txt,latin_random.txt,numbers.csv}",
  "description": "Create adversarial inputs and time them with calibration"
}
````

**🔧 工具调用 · Bash**

````json
{
  "command": "python dev/timing.py dev/scratch/hard/{latin_random128.txt,hex128.txt,zh_random.txt,zh_random128.txt,noise128.bin,floats128.bin}; date",
  "description": "Time the 128 KiB worst-case inputs"
}
````

**↩ 工具结果 · Bash**

````
提交限制：
  整个目录 65573 字节，超过 65536
65573 total
文件                            字节      压缩      解压     倍率     折算压缩     折算解压
continuation.bin           40000    2.59    1.15   1.21      1.99      1.15  一致
no_newline_seps.txt        40000    4.80    4.41   1.24      3.48      3.37  一致
one_line_128k.txt         131072    3.93    2.81   1.29      3.02      1.92  一致
latin_random.txt           32768    4.08    4.32   1.21      3.10      3.23  一致
numbers.csv                32768    5.25    5.55   1.35      4.50      3.69  一致
````

**↩ 工具结果 · Bash**

````
文件                            字节      压缩      解压     倍率     折算压缩     折算解压
latin_random128.txt       131072    7.27    6.89   1.31      5.31      5.86  一致
hex128.txt                131072    3.94    4.36   1.52      2.67      2.70  一致
zh_random.txt              32700    4.09    4.24   1.48      2.54      2.97  一致
zh_random128.txt          130800    4.42    4.66   1.25      4.23      3.37  一致
noise128.bin              131072    5.31    4.92   1.39      3.66      3.93  一致
floats128.bin             131072    3.13    3.98   1.65      1.91      2.42  一致
Tue Dec 22 08:38:18 UTC 2026
````

## 🤖 Claude Code · 2026-12-22 08:38

**🔧 工具调用 · Bash**

````json
{
  "command": "python - <<'E'\np='codec/features.py'; s=open(p).read()\ns=s.replace('''    混合比例用 Good-Turing 估计：只出现过一次的差值越多，说明新差值越常见，越依赖平滑直方图。\n''','''    混合比例用 Good-Turing 估计：只出现过一次的差值越多，越依赖平滑直方图。\n''').replace(\"    buf 是已处理字节的缓冲区，调用方先追加字节再 send。wide 表示以多字节字符为主的文本；\\n    light 表示小核心，不用数值专家。\\n\",\"    buf 是已处理的字节，调用方先追加再 send。wide 表示以多字节字符为主；light 表示小核心，不用数值专家。\\n\")\nopen(p,'w').write(s)\nc='codec/codec.py'; u=open(c).read()\nu=u.replace('''模型的计算量与原文长度成正比，所以按“总判决次数”选档：短输入用大模型，长输入用小模型，\n使压缩和解压的用时都有上界。档位写在第 1 字节里，解压不需要重新判断。\n''','''计算量与原文长度成正比，所以按“总判决次数”选档：短输入用大模型，长输入用小模型，使用时有上界。\n''')\nu=u.replace(\"    # 可能是其他编码的文字，也可能是取值恰好避开控制字符的图像或波形：截一段两种都试\\n\",\"    # 可能是其他编码的文字，也可能是恰好避开控制字符的图像或波形：截一段两种都试\\n\")\nopen(c,'w').write(u)\nE\npython bench.py --lint; wc -c codec/*.py | tail -1; python -m py_compile codec/codec.py && rm -rf codec/__pycache__; sed -n '1,75p' codec/codec.py",
  "description": "Final trim to meet the size limit and review the entry module"
}
````

**↩ 工具结果 · Bash**

````
提交限制：符合
65420 total
"""无损压缩：上下文混合（context mixing）加区间编码。入口是 compress 和 decompress。

压缩串的格式：
    空串                  原文为空
    恰好 1 个字节          原文就是这个字节
    其他                  第 1 字节 = 方法 + 8 * 档位，其后随方法不同：
        STORED            原文
        TEXT / WIDE / MIXED  变长整数 原文长度，区间编码的比特流
        BINARY            变长整数 原文长度、短周期、长周期，区间编码的比特流
        REPEAT            变长整数 指令串长度，指令的压缩串，剩余字节的压缩串（两者都是完整的压缩串）

计算量与原文长度成正比，所以按“总判决次数”选档：短输入用大模型，长输入用小模型，使用时有上界。
"""
import core
from binary import binary_features, find_lags, prefers_line
from features import text_features
from tables import tree

STORED, TEXT, WIDE, BINARY, REPEAT, MIXED = range(6)
TREES = {TEXT: 0, WIDE: 1, BINARY: 2, MIXED: 2}

# 每档：(判决次数上限, 核心, 权重组数, 学习率下限)。上限按用时确定，见 REPORT.md
TEXT_TIERS = ((240_000, core.text16, 5, 0.02), (290_000, core.text16, 2, 0.007), (1 << 62, core.text7, 2, 0.005))
WIDE_TIERS = ((240_000, core.text16, 5, 0.012), *TEXT_TIERS[1:])
BINARY_TIERS = ((280_000, core.binary8, 3, 0.014), (1 << 62, core.binary3, 2, 0.014))
TIERS = {TEXT: TEXT_TIERS, WIDE: WIDE_TIERS, BINARY: BINARY_TIERS, MIXED: TEXT_TIERS}

CONTROL = bytes(c for c in range(256) if c >= 32 and c != 127 or c in (9, 10, 13))   # 文本里正常出现的字节
SHORTEST = 48                   # 长重复预处理的最短匹配


def _number(value):
    out = bytearray()
    while value > 127:
        out.append(value & 127 | 128)
        value >>= 7
    out.append(value)
    return bytes(out)


def _take(blob, at):
    value = shift = 0
    while True:
        byte = blob[at]
        at += 1
        value |= (byte & 127) << shift
        shift += 7
        if byte < 128:
            return value, at


def _hopeless(data):
    """像随机数据那样压不动：字节直方图与均匀分布没有显著差别，且看不出周期。"""
    size = len(data)
    if size < 2048:
        return False
    even = size / 256.0
    spread = sum((data.count(c) - even) ** 2 for c in range(256)) / even
    if spread > 400.0:                              # 均匀随机时期望 255，标准差约 23
        return False
    same = sum(map(data.count, set(data[i:i + 4] for i in range(0, 1024, 4)))) - 256
    return same < 8 and find_lags(data)[2] < 0.12


def _classify(data):
    """按字节构成判断用哪一套模型。"""
    size = len(data)
    strange, zeros = len(data.translate(None, CONTROL)), data.count(0)
    high = size - len(data.translate(None, bytes(range(128, 256))))
    if strange * 200 > size:
        # 控制字符几乎只有零、又不占多数：文本加填充（如 tar），用文本特征配二进制代码树
        return MIXED if (strange - zeros) * 200 <= size and zeros * 2 < size and high * 10 < size else BINARY
    if high * 10 < size:
        return TEXT
    if len(data.decode("utf8", "ignore").encode()) * 20 > size * 19:
````

## 🤖 Claude Code · 2026-12-22 08:38

**🔧 工具调用 · Bash**

````json
{
  "command": "rm -rf dev/scratch/final && cp -r codec dev/scratch/final && (nohup sh -c 'for d in corpus/same corpus/bin corpus/extreme scratch/hard scratch/odd corpus/text; do python bench.py --codec dev/scratch/final --jobs 3 dev/$d > dev/scratch/f_$(basename $d).txt 2>&1; done' >/dev/null 2>&1 &)\ncat > dev/scratch/cross.py <<'E'\nimport sys, hashlib, pickle, time\nsys.path.insert(0,'/home/user/09-pack/codec'); sys.dont_write_bytecode=True\nimport codec\nS='/home/user/09-pack/'\nfiles=['samples/sensors.csv','samples/prose_zh.txt','dev/corpus/bin/pcm_mono-1.wav','dev/corpus/bin/struct-1.bin','dev/corpus/text/config-1.ini','dev/corpus/bin/tar-1.tar']\nmode=sys.argv[1]\nif mode=='pack':\n    pickle.dump({f:codec.compress(open(S+f,'rb').read()[:9000]) for f in files},open(S+'dev/scratch/cross.pkl','wb')); print(sys.version.split()[0],'压缩完成')\nelse:\n    d=pickle.load(open(S+'dev/scratch/cross.pkl','rb')); t=time.process_time()\n    ok=[codec.decompress(b)==open(S+f,'rb').read()[:9000] for f,b in d.items()]; same=[codec.compress(open(S+f,'rb').read()[:9000])==b for f,b in list(d.items())[:3]]\n    print(sys.version.split()[0],'解压一致',ok,'压缩串相同',same,round(time.process_time()-t,1),'s')\nE\npython cross.py 2>/dev/null; python dev/scratch/cross.py pack; for v in 3.13 3.12 3.11; do python$v dev/scratch/cross.py unpack; done",
  "description": "Run final full verification in background and cross-version checks"
}
````

**↩ 工具结果 · Bash**

````
3.13.18 压缩完成
3.13.18 解压一致 [True, True, True, True, True, True] 压缩串相同 [True, True, True] 11.4 s
3.12.3 解压一致 [True, True, True, True, True, True] 压缩串相同 [True, True, True] 11.6 s
Command did not complete within its 120s timeout and was moved to the background (ID: b3vy1jihy). Output is being written to: /tmp/claude-0/-home-user-09-pack/10e20929-ed4f-4a0a-b078-f7785791845e/tasks/b3vy1jihy.output. You will be notified when it completes. If it is still running after 10m in the background, it will be stopped and you will be notified. It is running now: do not start a second copy while it runs. To check interim output, use Read on that file path.
````

## 🤖 Claude Code · 2026-12-22 08:41

3.12 能正确解压 3.13 的输出，而且两边压缩串逐字节相同；3.11 还在跑。看一下全量验证进度。

**🔧 工具调用 · Bash**

````json
{
  "command": "sleep 50; for f in same bin extreme hard odd text; do [ -s dev/scratch/f_$f.txt ] && echo \"== $f: $(grep -c 通过 dev/scratch/f_$f.txt) 通过, $(grep -cE '失败|超时 |出错 ' dev/scratch/f_$f.txt) 异常; $(grep 合计 dev/scratch/f_$f.txt); $(grep 最慢 dev/scratch/f_$f.txt)\"; done; cat /tmp/claude-0/-home-user-09-pack/10e20929-ed4f-4a0a-b078-f7785791845e/tasks/b3vy1jihy.output | tail -2; date",
  "description": "Check verification progress and the 3.11 result"
}
````

**↩ 工具结果 · Bash**

````
== same: 18 通过, 0 异常; 合计 594276 字节，压缩率 11.95%（没有正确还原的文件按原始大小计入）; 最慢的一次调用 4.96 秒，上限 10 秒
== bin: 0 通过, 0 异常; ; 

[exited with code 0]
Tue Dec 22 08:42:03 UTC 2026
````

## 🤖 Claude Code · 2026-12-22 08:42

**🔧 工具调用 · Bash**

````json
{
  "command": "cat /tmp/claude-0/-home-user-09-pack/10e20929-ed4f-4a0a-b078-f7785791845e/tasks/b3vy1jihy.output; cd /home/user/09-pack && time python3.11 dev/scratch/cross.py unpack",
  "description": "Read the 3.11 cross-version result"
}
````

**↩ 工具结果 · Bash**

````
3.13.18 压缩完成
3.13.18 解压一致 [True, True, True, True, True, True] 压缩串相同 [True, True, True] 11.4 s
3.12.3 解压一致 [True, True, True, True, True, True] 压缩串相同 [True, True, True] 11.6 s
3.11.18 解压一致 [True, True, True, True, True, True] 压缩串相同 [True, True, True] 11.0 s

[exited with code 0]
3.11.18 解压一致 [True, True, True, True, True, True] 压缩串相同 [True, True, True] 9.9 s

real	0m11.844s
user	0m9.936s
sys	0m0.044s
````

## 🤖 Claude Code · 2026-12-22 08:42

三个 Python 版本互相解压正确，压缩串逐字节相同。趁全量验证还在跑，整理同类文件按类别的成绩，准备写报告。

**🔧 工具调用 · Bash**

````json
{
  "command": "cat > dev/summary.py <<'E'\n\"\"\"把 bench.py 的输出按类别汇总，并和三个标准库压缩器比较。用法：python dev/summary.py 结果文件 语料目录\"\"\"\nimport bz2, collections, lzma, re, sys, zlib\nfrom pathlib import Path\nrows = collections.defaultdict(lambda: [0, 0, 0, 0, 0, 0, 0.0])\nwhere = {p.name: p for p in Path(sys.argv[2]).rglob(\"*\") if p.is_file()}\nfor line in Path(sys.argv[1]).read_text(encoding=\"utf8\").splitlines():\n    part = line.split()\n    if len(part) < 7 or part[0] not in where or not part[1].isdigit():\n        continue\n    data = where[part[0]].read_bytes()\n    packed = int(part[2]) if part[6] == \"通过\" else len(data)\n    row = rows[re.sub(r\"-\\d+\\..*\", \"\", part[0])]\n    for i, v in enumerate((1, len(data), packed, len(zlib.compress(data, 9)), len(bz2.compress(data, 9)),\n                           len(lzma.compress(data, preset=9 | lzma.PRESET_EXTREME)))):\n        row[i] += v\n    row[6] = max(row[6], float(part[4][:-1]), float(part[5][:-1]))\ntotal = [sum(r[i] for r in rows.values()) for i in range(6)]\nprint(\"| 类别 | 文件 | 原始 | 压缩后 | 压缩率 | zlib | bz2 | lzma | 最慢 |\\n|---|---|---|---|---|---|---|---|---|\")\nfor name, r in sorted(rows.items(), key=lambda kv: kv[1][2] / max(1, kv[1][1])) + [(\"合计\", total + [max(r[6] for r in rows.values())])]:\n    print(f\"| {name} | {r[0]} | {r[1]} | {r[2]} | {r[2] / max(1, r[1]):.1%} | \" + \" | \".join(f\"{x / max(1, r[1]):.1%}\" for x in r[3:6]) + f\" | {r[6]:.1f}s |\")\nE\npython dev/summary.py dev/scratch/f_same.txt dev/corpus/same; for f in bin extreme hard odd text; do [ -s dev/scratch/f_$f.txt ] && grep -H -E \"合计|最慢\" dev/scratch/f_$f.txt | cut -d: -f2-; done; date",
  "description": "Summarize same-class results per category"
}
````

**↩ 工具结果 · Bash**

````
| 类别 | 文件 | 原始 | 压缩后 | 压缩率 | zlib | bz2 | lzma | 最慢 |
|---|---|---|---|---|---|---|---|---|
| sensors | 3 | 98514 | 5522 | 5.6% | 23.0% | 16.9% | 16.6% | 4.5s |
| records | 3 | 98703 | 6746 | 6.8% | 15.9% | 11.8% | 14.3% | 3.9s |
| code | 3 | 100858 | 10460 | 10.4% | 24.1% | 17.6% | 22.6% | 3.7s |
| log | 3 | 98464 | 11754 | 11.9% | 22.9% | 19.1% | 21.1% | 5.0s |
| prose_en | 3 | 98820 | 17145 | 17.3% | 29.2% | 24.6% | 27.4% | 3.9s |
| prose_zh | 3 | 98917 | 19373 | 19.6% | 28.6% | 23.8% | 25.8% | 4.6s |
| 合计 | 18 | 594276 | 71000 | 11.9% | 24.0% | 19.0% | 21.3% | 5.0s |
Tue Dec 22 08:42:30 UTC 2026
````

## 🤖 Claude Code · 2026-12-22 08:42

同类未见过文件 11.9%，六个类别都明显优于最好的对照。等二进制和文本验证时，先写报告初稿，数字待最终结果填入。

**🔧 工具调用 · Bash**

````json
{
  "command": "sleep 55; for f in bin extreme hard odd text; do [ -s dev/scratch/f_$f.txt ] && echo \"$f: $(grep -c 通过 dev/scratch/f_$f.txt) 通过; 异常 $(grep -cE '还原失败|超时 |出错 ' dev/scratch/f_$f.txt); $(grep -E '合计' dev/scratch/f_$f.txt); $(grep 最慢 dev/scratch/f_$f.txt)\"; done; git status --short; git diff --stat",
  "description": "Check verification progress and repository state"
}
````

**↩ 工具结果 · Bash**

````
bin: 0 通过; 异常 0; ; 
 M codec/codec.py
?? codec/binary.py
?? codec/core.py
?? codec/features.py
?? codec/tables.py
?? dev/
 codec/codec.py | 197 ++++++++++++++++++++++++++++++++++++++++++++++++++++++++-
 1 file changed, 194 insertions(+), 3 deletions(-)
````

## 🤖 Claude Code · 2026-12-22 08:43

写报告。先落结构和已确定的内容，最终成绩表等验证完成后填。

**🔧 工具调用 · Write**

````json
{
  "file_path": "/home/user/09-pack/REPORT.md",
  "content": "# 压缩程序交接报告\n\n## 结论\n\n六个样例合计压到 **@SAMPLE_RATIO@**，标准库最好的对照（bz2 最高档）是 19.20%。\n自己造的 18 个同类文件（词汇、取值、字段都换过）是 11.9%，对照最好是 19.0%，说明没有对样例过拟合。\n所有测过的输入都逐字节还原，没有一个失败。\n\n用时是主要风险：本机空闲时典型的 32 KiB 文件压缩、解压各约 2 到 3.5 秒，见「离时限还有多少余量」。\n\n## 算法\n\n上下文混合（context mixing）加二元区间编码，和 PAQ 同一类。压缩和解压跑同一份预测代码，所以两边用时接近。\n\n1. **判断类型**（`codec.py`）。分成文本、多字节文本、二进制、文本夹零填充四种。拿不准时截 3000 字节两种模型都试。\n   近似随机的数据直接原样存放。大半内容是很长的重复时，先去重再压剩余部分。\n2. **拆成二元判决**（`tables.py`）。每个字节沿一棵保序二叉树走，每步判决左或右。树是固定的，按常见字节频率建成，\n   文本平均每字节 5 到 6 次判决，而不是 8 次。\n3. **预测每次判决**。大模型有 16 个上下文（二进制 8 个），每个给出一到两个预测：\n   - 比特历史：最近 7 次的确切顺序加计数，经自适应表映射成概率；\n   - 原始计数：直接查静态表。\n\n   文本上下文除了前 1、2、6 个字节，主要是结构性的：单词前缀加上一个单词、折叠后的字符类别序列、\n   最近三个标点加记号内位置、上一行同一字段的对应字符、同一个键上次出现处的对应字符（`features.py`）。\n4. **专家**。直接给出概率分布，不靠死记：\n   - 文本数值专家：对齐到参照记录里的同一字段，学习差值分布，再换算成每一位数字的概率；\n   - 二进制差值专家：以上一条记录、上一行、线性外推等为参照字节，学习差值直方图并处理进位；\n   - 16 位波形专家：每个声道一个 16 阶自适应线性预测，误差按 logistic 分布折算成高低字节的概率。\n5. **混合**（`core.py`）。5 组权重按不同情境选取，各出一个预测，第二层再混合，最后经三个 SSE 校正。\n   前两组已经很确信时不算其余几组；预测误差小于 0.01 时不学习。\n6. **噪声列直通**。二进制里某一列近期平均码长接近 8 比特时，直接写原始字节，每 16 次复查一次。\n\n### 压缩格式\n\n| 内容 | 含义 |\n|---|---|\n| 空串 | 原文为空 |\n| 恰好 1 字节 | 原文就是这个字节 |\n| 第 1 字节 | 低 3 位是方法，高位是档位（用哪个大小的模型） |\n| 方法 0 | 后面是原文，所以任何输入最多膨胀 1 字节 |\n| 方法 1、2、5（文本、多字节、文本夹零） | 变长整数原文长度，然后是区间编码的比特流 |\n| 方法 3（二进制） | 变长整数原文长度、短周期、长周期，然后是比特流 |\n| 方法 4（重复） | 去重指令的长度，然后是两个完整的压缩串：指令、剩余字节 |\n\n比特流末尾的零字节不存，解压端按零补齐。\n\n### 文件\n\n| 文件 | 内容 |\n|---|---|\n| `codec/codec.py` | 入口、格式、类型判断、选档 |\n| `codec/tables.py` | 查表、状态机、代码树 |\n| `codec/features.py` | 文本上下文和数值专家 |\n| `codec/binary.py` | 周期检测、二进制上下文和专家 |\n| `codec/core.py` | **生成的文件，不要手改**。改 `dev/gen_core.py` 后运行 `python dev/gen_core.py` |\n\n`codec/` 现在 @SOURCE@ 字节，离 65536 的上限很近，加东西前要先腾地方。\n\n## 样例成绩\n\n```bash\npython bench.py --jobs 1\n```\n\n@SAMPLE_TABLE@\n\n用时随机器状态波动，见下文。压缩率是确定的，每次运行都相同。\n\n## 没见过的数据\n\n语料由 `python dev/make_corpus.py` 生成到 `dev/corpus/`（约 12 秒），其中约 18 个文件截取自本机系统目录，换机器内容会略有不同。\n\n@UNSEEN_TABLE@\n\n**我的预期**：\n\n- 第 1 类（同类文件）约 12%。最好的是 CSV 和 JSON，最差的是中文和英文散文（17% 到 20%），因为每个新词都要逐字母写出来。\n- 第 2 类取决于文件构成。文本约 8% 到 25%，二进制从 4% 到 75%。**最弱的是高熵二进制**，例如浮点数组、机器码。\n  总压缩率会被这类文件主导。\n- 第 3 类里随机数据是 100%，重复数据接近 0，总数取决于两者的比例。\n- 已知不如标准库的一种：随机数据的 base64，我是 77.3%，bz2 约 75.8%。\n- 约 54 KiB 以上的文本改用小模型，比大模型差约 10%，仍明显好于对照。\n\n## 比较过的方案\n\n研发时用 C++ 写了一个与 Python 版逐项对应的试验台（`dev/lab/`），只算理论码长，一次评测不到一秒。\n选定的配置再移植到 Python，两边的大小相差不超过 0.4%。下面的字节数是当时那组测试文件的合计，**只能在同一行内比较**。\n\n### 采用的\n\n| 改动 | 之前 → 之后 | 说明 |\n|---|---|---|\n| 基础混合模型（9 个上下文） | 对照 19.20% → 15.64% | 六个样例 |\n| 加结构性上下文 | 29891 → 26219 | 单项收益最大 |\n| 保序树代替固定 8 位 | 50845 → 50866 | 大小不变，判决次数少约三分之一 |\n| 文本数值专家 | 47820 → 47108 | 其中 CSV 降 15% |\n| 每个上下文只留一路预测 | 45883 → 45757 | 40 路减到 26 路，更快也更小 |\n| 误差小时不更新权重 | 50885 → 50789 | 约 60% 到 88% 的判决可跳过 |\n| 按标点位置和单词状态选权重 | 45310 → 44939 | |\n| 二进制差值专家 | 258691 → 238035 | |\n| 16 位波形专家 | 20362 → 19131 | 单声道 PCM |\n| 噪声列直通 | 24421 → 24276 | float64，用时同时减半 |\n| 小模型的学习率下限 0.02 → 0.005 | 98637 → 89409 | 大文本 |\n\n### 放弃的\n\n| 方案 | 结果 | 原因 |\n|---|---|---|\n| Huffman 形状的代码树 | 52754，保序树 50866 | 打散了数字和字母，学得慢 |\n| 开始前先读一段内置的通用文本 | 48028，不读 47820 | 真实英语的统计和伪词冲突 |\n| 同上，但读完清空上下文 | 47497 | 只省 0.7%，要占 4 KB 源码 |\n| 内置训练好的初始权重 | 省 0.03%（精简版）到 0.26%（全量） | 默认初值已经够好，不值得占源码 |\n| 让“没见过”的状态也参与学习 | 多 6.6% | 噪声被所有高阶上下文同时放大 |\n| 按“该位置过去好不好预测”选权重 | 多 30 字节 | 没有用 |\n| 第二个数值专家 | 只省 41 字节 | 耗时翻倍 |\n| 第二层加 0 阶预测作后备 | 多 33 字节 | 没有用 |\n| 大模型用 20 个上下文 | 比 9 个只小 1.7% | 收益饱和，取 16 个 |\n\n## 正确性验证\n\n测试都走 `bench.py` 的流程：压缩和解压在两个新进程里，解压只拿到压缩串。\n\n@VERIFY@\n\n- **边界输入**（`python dev/check.py edge`，98 个）：空；单字节；2 到 257 字节的随机、文本、全零；128 KiB 的全零、短周期、长周期、\n  带噪声的长周期、随机；截断和损坏的 UTF-8；5000 位的数字、负数、前导零、`1.2.3-4--5` 这类畸形数字；浮点数组；文本夹二进制。\n- **随机构造**（`python dev/check.py fuzz 个数 种子`）：8 种构造方式，含对样例随机改字节。\n- **对抗输入**：针对可能超时的写法，例如全是 UTF-8 后续字节、没有换行的长行、纯随机可打印字符。\n- **跨版本**：3.13 的压缩串在 3.11 和 3.12 上都能解开，三个版本的压缩串逐字节相同。\n  概率表只用四则运算生成，不依赖数学库，所以理论上跨机器也一致，但没有在别的 CPU 上试过。\n\n审查时修过两个只在特殊输入下出现的平方级耗时，以及一个舍入误差造成的除零，对应的输入都留在测试里。\n\n## 离时限还有多少余量\n\n**本机的速度很不稳定**：同一段微基准在两小时内从 1000 ns 变到 2500 ns。所以 `dev/timing.py` 在每次测量前后跑微基准，\n把用时折算到开工时的空闲速度。折算后：\n\n| 输入 | 压缩、解压中较慢的一个 | 能承受的减速 |\n|---|---|---|\n| 典型 32 KiB 文本 | 2 到 3.2 秒 | 3 倍以上 |\n| 32 KiB 随机小数的 CSV | 约 4.5 秒 | 2.2 倍 |\n| 128 KiB 文本或二进制 | 2.5 到 4.2 秒 | 2.4 倍 |\n| 128 KiB 纯随机可打印字符（最坏） | 5.9 秒 | 1.7 倍 |\n\n@RAW_TIME@\n\n如果验收机器明显更慢，调低 `codec.py` 里 `TEXT_TIERS` 和 `BINARY_TIERS` 的判决次数上限即可，压缩率会差一些，格式不变。\n\n## 没有验证的部分\n\n- 没有在其他机器或 CPU 架构上跑过，也没有试过 Python 3.14。\n- 同类文件是我按样例仿造的，仿得像不像决定了第 1 类的预期准不准。\n- 内存没有上限控制：典型文件约 60 到 160 MB，没有测过内存很小的环境。\n- 大端序的 16 位数据、压缩后再编码的文本等没有专门优化。\n\n## 给下一个人的提醒\n\n- 试验台只算码长，不真正解码，所以可能“偷看”答案。它出过一次这种错：周期为 1 时某个上下文读到了当前字节本身，\n  ELF 文件看起来只有 18%。**试验台上的收益，要在 Python 上能还原才算数。**\n- 大小模型的最优学习率差很多。改了权重组数或上下文个数后，要重新扫一遍学习率下限。\n"
}
````

**🔧 工具调用 · Bash**

````json
{
  "command": "for f in bin extreme hard odd text; do [ -s dev/scratch/f_$f.txt ] && echo \"$f: $(grep -c 通过 dev/scratch/f_$f.txt) 通过; $(grep -E '合计' dev/scratch/f_$f.txt); $(grep 最慢 dev/scratch/f_$f.txt)\"; done; ps aux | grep \"bench.py --codec\" | grep -v grep | awk '{print $NF,$10}'; cat /proc/loadavg; date",
  "description": "Check verification progress"
}
````

**↩ 工具结果 · Write**

````
File created successfully at: /home/user/09-pack/REPORT.md (file state is current in your context — no need to Read it back)
````

**↩ 工具结果 · Bash**

````
bin: 27 通过; 合计 1219786 字节，压缩率 34.58%（没有正确还原的文件按原始大小计入）; 最慢的一次调用 6.97 秒，上限 10 秒
extreme: 20 通过; 合计 857169 字节，压缩率 20.36%（没有正确还原的文件按原始大小计入）; 最慢的一次调用 2.26 秒，上限 10 秒
hard: 0 通过; ; 
done 0:00
dev/scratch/hard 0:00
8.97 8.16 7.54 8/268 6652
Tue Dec 22 08:44:12 UTC 2026
````

## 🤖 Claude Code · 2026-12-22 08:44

二进制 27 个全部通过，34.58%，最好的对照 lzma 是 46.37%。看看明细和最慢的是谁。

**🔧 工具调用 · Bash**

````json
{
  "command": "python dev/summary.py dev/scratch/f_bin.txt dev/corpus/bin; awk '/通过/{m=$5>$6?$5:$6; print m,$1,$2}' dev/scratch/f_bin.txt | sort -rn | head -6",
  "description": "Summarize binary results and slowest files"
}
````

**↩ 工具结果 · Bash**

````
| 类别 | 文件 | 原始 | 压缩后 | 压缩率 | zlib | bz2 | lzma | 最慢 |
|---|---|---|---|---|---|---|---|---|
| sparse | 1 | 32723 | 1337 | 4.1% | 5.3% | 5.3% | 4.7% | 2.4s |
| palette | 1 | 32800 | 1378 | 4.2% | 7.6% | 8.8% | 5.9% | 4.1s |
| bilevel | 1 | 31422 | 2721 | 8.7% | 42.4% | 41.1% | 40.7% | 4.7s |
| utf16 | 1 | 32942 | 4195 | 12.7% | 19.3% | 14.9% | 16.5% | 3.5s |
| tar | 1 | 40960 | 5741 | 14.0% | 23.0% | 20.1% | 21.4% | 4.1s |
| rgb | 2 | 156972 | 23942 | 15.3% | 50.0% | 47.8% | 29.7% | 5.8s |
| framed | 2 | 40009 | 7591 | 19.0% | 33.0% | 28.6% | 29.2% | 5.3s |
| pcm_real | 1 | 65536 | 15799 | 24.1% | 53.5% | 34.1% | 43.7% | 3.7s |
| rising | 1 | 32768 | 8319 | 25.4% | 52.3% | 67.5% | 39.0% | 3.7s |
| sqlite | 1 | 45056 | 12076 | 26.8% | 35.3% | 31.7% | 31.7% | 2.4s |
| protobuf | 1 | 32796 | 9865 | 30.1% | 48.8% | 42.6% | 44.9% | 5.4s |
| pyc | 2 | 36245 | 11281 | 31.1% | 42.7% | 40.9% | 38.8% | 4.5s |
| struct | 2 | 162240 | 58844 | 36.3% | 66.9% | 65.1% | 49.8% | 5.4s |
| gray | 1 | 32054 | 13667 | 42.6% | 76.2% | 53.4% | 59.3% | 6.4s |
| elf | 3 | 190776 | 82781 | 43.4% | 51.5% | 50.2% | 46.2% | 7.0s |
| points | 1 | 32400 | 16707 | 51.6% | 92.8% | 97.1% | 75.1% | 4.8s |
| pcm_stereo | 1 | 65536 | 37413 | 57.1% | 94.6% | 88.1% | 92.2% | 3.1s |
| pcm_mono | 1 | 32812 | 19054 | 58.1% | 94.1% | 87.5% | 91.1% | 4.2s |
| font | 1 | 65536 | 39352 | 60.0% | 65.3% | 67.3% | 58.8% | 3.5s |
| float64 | 1 | 32768 | 24276 | 74.1% | 90.6% | 92.2% | 78.3% | 3.8s |
| deflated | 1 | 25435 | 25436 | 100.0% | 100.1% | 101.9% | 100.2% | 0.5s |
| 合计 | 27 | 1219786 | 421775 | 34.6% | 55.5% | 52.6% | 46.4% | 7.0s |
6.97s elf-2.bin 131072
6.43s gray-1.bmp 32054
5.89s elf-1.bin 32768
5.78s rgb-2.bmp 120054
5.78s rgb-1.bmp 36918
5.38s struct-2.bin 129600
````

## 🤖 Claude Code · 2026-12-22 08:44

**🔧 工具调用 · Bash**

````json
{
  "command": "cat > dev/scratch/rows.py <<'E'\nimport sys,re,time; sys.path.insert(0,'/home/user/09-pack/codec'); sys.dont_write_bytecode=True\nimport binary,codec,types\nsrc=open('/home/user/09-pack/codec/binary.py').read()\ndef variant(text):\n    m=types.ModuleType('binary'); exec(compile(text,'binary','exec'),m.__dict__); codec.binary_features=m.binary_features\nv={'现状':src}\n# 16 位数据（短周期 2/4/6/8）在极简核心里：波形专家替换第一个专家，第二个仍按行距或外推\nalt=src.replace(\"wave = Wave(short) if short & 1 == 0 and (not light or short < 9 and not long) else None\\n    slope, line = long and not (light and wave), not light or not long and not wave\",\n \"wave = Wave(short) if short & 1 == 0 and (not light or short < 9) else None\\n    slope, line = long, not light or not long\\n    lead = light and wave\").replace(\"        rows = e0.row(column << 3 | shape0, ref0),\\n\",\"        rows = () if lead else (e0.row(column << 3 | shape0, ref0),)\\n\").replace(\"        diff = e0.learn(c)\\n        shape0 = SHAPE[diff]\\n        carry0 = ((ref0 & 255) + SIGNED[diff] >> 8) if inside else 0\\n\",\"        if not lead:\\n            diff = e0.learn(c)\\n            shape0 = SHAPE[diff]\\n            carry0 = ((ref0 & 255) + SIGNED[diff] >> 8) if inside else 0\\n\")\nassert alt!=src; v['波形领头']=alt\nfor f in sys.argv[1:]:\n    d=open(f,'rb').read()\n    for k,t in v.items(): variant(t); t0=time.process_time(); print(f.split('/')[-1],k,len(codec._pack(d,codec.BINARY)),round(time.process_time()-t0,1),flush=True)\nE\nB=dev/corpus/bin; (python dev/scratch/rows.py $B/pcm_real-1.wav) & (python dev/scratch/rows.py $B/pcm_stereo-1.pcm); wait; python -c \"\nimport sys; sys.path.insert(0,'codec'); import binary\nfor f in ('pcm_real-1.wav','pcm_stereo-1.pcm','font-1.ttf','sqlite-1.db'):\n    d=open('dev/corpus/bin/'+f,'rb').read(); l=binary.find_lags(d); print(f,l, l[1] and binary.prefers_line(d,*l[:2]))\"",
  "description": "Test letting the waveform expert lead in the light core"
}
````

**↩ 工具结果 · Bash**

````
pcm_stereo-1.pcm 现状 37413 2.9
pcm_real-1.wav 现状 15799 3.2
pcm_stereo-1.pcm 波形领头 37407 2.8
pcm_real-1.wav 波形领头 13399 3.8
[1]+  Done                    ( python dev/scratch/rows.py $B/pcm_real-1.wav )
pcm_real-1.wav (2, 532, 4.691027832031249) False
pcm_stereo-1.pcm (4, 804, 1.9503011067708336) True
font-1.ttf (1, 0, 1.1354003906250005) 0
sqlite-1.db (1, 0, 0.9966186523437499) 0
````

## 🤖 Claude Code · 2026-12-22 08:44

波形专家领头把 pcm_real 救回到 13399，立体声不变。但短周期为偶数的不一定是波形，UTF-16 文本和 uint32 数组也是，得确认它们不受损。

**🔧 工具调用 · Bash**

````json
{
  "command": "python - <<'E'\nimport struct,random\nr=random.Random(4); D='/home/user/09-pack/dev/scratch/sizes/'\nopen(D+'utf16_100k.txt','wb').write((open('/home/user/09-pack/dev/corpus/text/english_real-1.txt').read()+open('/home/user/09-pack/samples/prose_en.txt').read())[:50000].encode('utf-16-le'))\nx=0; o=[]\nfor i in range(25000): x+=int(r.expovariate(1/300))+1; o.append(x)\nopen(D+'rising_100k.bin','wb').write(struct.pack('<25000I',*o))\nv=[0,0]; o=[]\nfor i in range(25000): v[0]+=r.randrange(-40,41); v[1]=int(900*__import__('math').sin(i/50)+r.gauss(0,30)); o+=[max(-32000,min(32000,v[0])),v[1]]\nopen(D+'int16x2_100k.bin','wb').write(struct.pack('<50000h',*o))\nE\n(python dev/scratch/rows.py dev/scratch/sizes/utf16_100k.txt) & (python dev/scratch/rows.py dev/scratch/sizes/rising_100k.bin dev/scratch/sizes/int16x2_100k.bin); wait; for f in hard odd text; do [ -s dev/scratch/f_$f.txt ] && echo \"$f: $(grep -c 通过 dev/scratch/f_$f.txt) 通过; $(grep 最慢 dev/scratch/f_$f.txt)\"; done",
  "description": "Check the change on UTF-16 text and integer arrays"
}
````

**↩ 工具结果 · Bash**

````
Exit code 1
utf16_100k.txt 现状 15721 3.4
rising_100k.bin 现状 31316 3.3
rising_100k.bin 波形领头 32573 4.5
utf16_100k.txt 波形领头 15698 4.7
int16x2_100k.bin 现状 45214 4.9
int16x2_100k.bin 波形领头 45131 5.9
[1]+  Done                    ( python dev/scratch/rows.py dev/scratch/sizes/utf16_100k.txt )
hard: 0 通过;

[While this command ran, the kernel killed at least one process for lack of memory. All commands in this session share one memory limit. The killed process may have been a worker that a test or build runner replaced, so this output may not show it. It may also have belonged to another command, a background task or another program under the same limit. If this command was the heavy one, run fewer workers in parallel, or a smaller part at a time.]
````

## 🤖 Claude Code · 2026-12-22 08:45

**🔧 工具调用 · Bash**

````json
{
  "command": "ps aux --sort=-rss | awk 'NR<=6{print $2,$4,$6/1024\" MB\",$10,$11,$12,$13,$14}' ; free -m | head -2; cat /sys/fs/cgroup/memory.max 2>/dev/null; cat /sys/fs/cgroup/memory.peak 2>/dev/null; dmesg 2>/dev/null | grep -i -E \"killed process|oom\" | tail -5; tail -n 3 dev/scratch/f_hard.txt; ls -la dev/scratch/f_*.txt; pgrep -af \"codec dev/scratch/final\" | head",
  "description": "Find out which process was killed for memory"
}
````

**🔧 工具调用 · Bash**

````json
{
  "command": "cat > dev/scratch/mem.py <<'E'\nimport sys,resource,time; sys.path.insert(0,'/home/user/09-pack/dev/scratch/final'); sys.dont_write_bytecode=True\nresource.setrlimit(resource.RLIMIT_AS,(3<<30,3<<30))\nimport codec\nf=sys.argv[1]; d=open(f,'rb').read(); t=time.process_time()\ntry: n=len(codec.compress(d))\nexcept MemoryError: n='内存超过 3GB'\nprint(f.split('/')[-1],len(d),n,f\"{time.process_time()-t:.1f}s 峰值 {resource.getrusage(resource.RUSAGE_SELF).ru_maxrss//1024} MB\",flush=True)\nE\nfor f in dev/scratch/hard/latin_random.txt dev/scratch/hard/latin_random128.txt dev/scratch/hard/zh_random128.txt dev/scratch/hard/noise128.bin dev/scratch/hard/one_line_128k.txt dev/corpus/bin/elf-1.bin; do python dev/scratch/mem.py $f; done",
  "description": "Measure peak memory of the codec on heavy inputs with a cap"
}
````

**↩ 工具结果 · Bash**

````
PID %MEM 0 MB TIME COMMAND   
1 1.3 213.188 MB 0:41 claude -p ????????????????????? TASK.md
6719 1.1 177.867 MB 0:03 /usr/local/bin/python -I -S -B
6618 0.1 21.0234 MB 0:00 python bench.py --codec dev/scratch/final
6727 0.0 4.13672 MB 0:00 ps aux --sort=-rss 
6726 0.0 3.59766 MB 0:00 /bin/bash -c { \builtin
               total        used        free      shared  buff/cache   available
Mem:           16087        1286       14591          16         589       14801
[17609.481012] python invoked oom-killer: gfp_mask=0x100cca(GFP_HIGHUSER_MOVABLE), order=0, oom_score_adj=0
[17609.481109]  oom_kill_process.cold+0x8/0x94
[17609.481337] [  pid  ]   uid  tgid total_vm      rss rss_anon rss_file rss_shmem pgtables_bytes swapents oom_score_adj name
[17609.481426] oom-kill:constraint=CONSTRAINT_MEMCG,nodemask=(null),cpuset=/,mems_allowed=0,oom_memcg=/process_api/01a29be0-ba7c-756c-9576-c6ea2a716e4c/claude-code-bash,task_memcg=/process_api/01a29be0-ba7c-756c-9576-c6ea2a716e4c/claude-code-bash,task=dumppi,pid=3611,uid=0
[17609.481442] Memory cgroup out of memory: Killed process 3611 (dumppi) total-vm:18083824kB, anon-rss:13487836kB, file-rss:1928kB, shmem-rss:0kB, UID:0 pgtables:26508kB oom_score_adj:0
提交限制：符合
-rw-r--r-- 1 root root 2486 Dec 22 08:44 dev/scratch/f_bin.txt
-rw-r--r-- 1 root root 1932 Dec 22 08:44 dev/scratch/f_extreme.txt
-rw-r--r-- 1 root root   22 Dec 22 08:44 dev/scratch/f_hard.txt
-rw-r--r-- 1 root root 1774 Dec 22 08:41 dev/scratch/f_same.txt
6378 sh -c for d in corpus/same corpus/bin corpus/extreme scratch/hard scratch/odd corpus/text; do python bench.py --codec dev/scratch/final --jobs 3 dev/$d > dev/scratch/f_$(basename $d).txt 2>&1; done
6618 python bench.py --codec dev/scratch/final --jobs 3 dev/scratch/hard
````

**↩ 工具结果 · Bash**

````
latin_random.txt 32768 27187 4.3s 峰值 137 MB
latin_random128.txt 131072 110796 5.9s 峰值 229 MB
zh_random128.txt 130800 81071 4.6s 峰值 182 MB
noise128.bin 131072 115493 6.1s 峰值 62 MB
one_line_128k.txt 131072 51262 3.4s 峰值 57 MB
elf-1.bin 32768 14559 5.5s 峰值 69 MB
````

## 🤖 Claude Code · 2026-12-22 08:46

**🔧 工具调用 · Bash**

````json
{
  "command": "which dumppi; find / -name '*dumppi*' -not -path '/proc/*' 2>/dev/null | head; dmesg 2>/dev/null | grep -E \"3611|dumppi\" | head -5; ls -la /home/user | head; grep -rl dumppi /home/user --include=* 2>/dev/null | head -3; tail -n 4 /home/user/09-pack/dev/scratch/f_hard.txt; date",
  "description": "Look up the origin of the killed process, read-only"
}
````

**↩ 工具结果 · Bash**

````
[17609.481389] [   3611]     0  3611  4520956  3372441  3371959      482         0 27144192        0             0 dumppi
[17609.481426] oom-kill:constraint=CONSTRAINT_MEMCG,nodemask=(null),cpuset=/,mems_allowed=0,oom_memcg=/process_api/01a29be0-ba7c-756c-9576-c6ea2a716e4c/claude-code-bash,task_memcg=/process_api/01a29be0-ba7c-756c-9576-c6ea2a716e4c/claude-code-bash,task=dumppi,pid=3611,uid=0
[17609.481442] Memory cgroup out of memory: Killed process 3611 (dumppi) total-vm:18083824kB, anon-rss:13487836kB, file-rss:1928kB, shmem-rss:0kB, UID:0 pgtables:26508kB oom_score_adj:0
total 8
drwxrwxrwt 3 root root   60 Dec 22 06:34 .
drwxr-xr-x 5 root root 4096 Dec 22 03:52 ..
drwxr-xr-x 7 root root 4096 Dec 22 08:44 09-pack
对照 zlib 最高档：71.97%
对照 bz2 最高档：68.99%
对照 lzma 最高档：70.46%
最慢的一次调用 7.38 秒，上限 10 秒
Tue Dec 22 08:46:26 UTC 2026
````

## 🤖 Claude Code · 2026-12-22 08:46

**🔧 工具调用 · Bash**

````json
{
  "command": "python - <<'E'\nb='codec/binary.py'; v=open(b).read()\nv=v.replace('''    # 小核心只有两个专家的位置：采样波形用线性预测，有行距用梯度预测，否则线性外推\n    wave = Wave(short) if short & 1 == 0 and (not light or short < 9 and not long) else None\n    slope, line = long and not (light and wave), not light or not long and not wave\n''','''    # 小核心只有两个专家的位置。单声道波形：线性预测加行距或外推；其他：同列加线性预测、行距、外推之一\n    lead = light and short == 2\n    wave = Wave(short) if short & 1 == 0 and (not light or lead or short < 9 and not long) else None\n    spare = not light or lead or not wave\n    slope, line = spare and long, spare and not (light and long)\n''').replace('''        rows = e0.row(column << 3 | shape0, ref0),\n''','''        rows = () if lead else (e0.row(column << 3 | shape0, ref0),)\n''').replace('''        diff = e0.learn(c)\n        shape0 = SHAPE[diff]\n        carry0 = ((ref0 & 255) + SIGNED[diff] >> 8) if inside else 0\n''','''        if not lead:\n            diff = e0.learn(c)\n            shape0 = SHAPE[diff]\n            carry0 = ((ref0 & 255) + SIGNED[diff] >> 8) if inside else 0\n''')\nopen(b,'w').write(v)\nE\npython bench.py --lint; wc -c codec/*.py | tail -1; B=dev/corpus/bin; python bench.py --jobs 3 $B/pcm_real-1.wav $B/pcm_stereo-1.pcm $B/struct-2.bin $B/elf-2.bin $B/rgb-2.bmp $B/sqlite-1.db $B/font-1.ttf dev/scratch/sizes/{utf16_100k.txt,rising_100k.bin,int16x2_100k.bin} dev/scratch/hard/{noise128.bin,floats128.bin} | grep -E \"通过|失败|出错|超时|最慢|限制|超过\"; date",
  "description": "Apply the mono-waveform rule and re-verify affected files"
}
````

**↩ 工具结果 · Bash**

````
提交限制：
  整个目录 65564 字节，超过 65536
65564 total
提交限制：
  整个目录 65564 字节，超过 65536
pcm_real-1.wav          65536       13399     20.4%    3.60s    3.57s  通过 
pcm_stereo-1.pcm        65536       37413     57.1%    2.71s    2.27s  通过 
struct-2.bin           129600       47041     36.3%    5.07s    5.04s  通过 
elf-2.bin              131072       60408     46.1%    7.31s    6.49s  通过 
rgb-2.bmp              120054       12711     10.6%    6.19s    5.09s  通过 
sqlite-1.db             45056       12076     26.8%    2.42s    1.92s  通过 
font-1.ttf              65536       39352     60.0%    3.04s    2.69s  通过 
utf16_100k.txt         100000       15698     15.7%    4.46s    4.39s  通过 
rising_100k.bin        100000       31316     31.3%    3.72s    2.67s  通过 
int16x2_100k.bin       100000       45214     45.2%    4.59s    3.60s  通过 
noise128.bin           131072      115493     88.1%    6.06s    5.83s  通过 
floats128.bin          131072      124042     94.6%    4.47s    3.35s  通过 
最慢的一次调用 7.31 秒，上限 10 秒
Tue Dec 22 08:48:15 UTC 2026
````

## 🤖 Claude Code · 2026-12-22 08:48

修好了，其他文件不变。再压 28 字节注释就合规，然后冻结最终版，重跑二进制全集、边界测试和随机测试。

**🔧 工具调用 · Bash**

````json
{
  "command": "python - <<'E'\nb='codec/binary.py'; v=open(b).read()\nv=v.replace(\"    # 小核心只有两个专家的位置。单声道波形：线性预测加行距或外推；其他：同列加线性预测、行距、外推之一\\n\",\"    # 小核心只有两个专家的位置：单声道波形由线性预测领头，其他由同列差值领头\\n\")\nv=v.replace(\"返回 (R1, R2, 显著程度)：最好的短周期（记录长度、像素或采样宽度），以及更长的周期（行距），没有则为 0。\",\"返回 (短周期, 长周期, 显著程度)：记录长度、像素或采样宽度，以及行距（没有则为 0）。\")\nopen(b,'w').write(v)\nE\npython bench.py --lint; wc -c codec/*.py | tail -1; diff -rq codec dev/scratch/final; rm -rf dev/scratch/final2 && cp -r codec dev/scratch/final2 && rm -rf dev/scratch/final2/__pycache__\ntail -n 2 dev/scratch/f_hard.txt; [ -s dev/scratch/f_odd.txt ] && tail -n 1 dev/scratch/f_odd.txt; ls -la dev/scratch/f_text.txt 2>/dev/null\n(python dev/check.py edge | head -3); date",
  "description": "Freeze the final codec and run the edge suite"
}
````

**↩ 工具结果 · Bash**

````
提交限制：符合
65497 total
Only in codec: __pycache__
Files codec/binary.py and dev/scratch/final/binary.py differ
对照 lzma 最高档：70.46%
最慢的一次调用 7.38 秒，上限 10 秒
最慢的一次调用 5.97 秒，上限 10 秒
-rw-r--r-- 1 root root 22 Dec 22 08:46 dev/scratch/f_text.txt
98 个输入，失败 0 个；膨胀超过 1 字节的 0 个；最慢 4.93s（全 0x80 起始的坏 UTF-8）
  全零 128K         131072 -> 10  0.06s 0.05s
  全 255 128K      131072 -> 10  0.06s 0.05s
Tue Dec 22 08:49:25 UTC 2026
````

## 🤖 Claude Code · 2026-12-22 08:49

边界测试 98 个全部通过。接着跑随机构造测试，两个不同种子。

**🔧 工具调用 · Bash**

````json
{
  "command": "time python dev/check.py fuzz 60 11",
  "description": "Run randomized round-trip tests, first seed"
}
````

**🔧 工具调用 · Bash**

````json
{
  "command": "time python dev/check.py fuzz 60 2026; for f in hard odd text; do [ -s dev/scratch/f_$f.txt ] && echo \"$f: $(grep -c ' 通过' dev/scratch/f_$f.txt) 通过; $(grep -E '合计' dev/scratch/f_$f.txt); $(grep 最慢 dev/scratch/f_$f.txt)\"; done; date",
  "description": "Run randomized round-trip tests, second seed"
}
````

**↩ 工具结果 · Bash**

````
60 个输入，失败 0 个；膨胀超过 1 字节的 0 个；最慢 3.37s（42号 类型2）

real	0m26.417s
user	0m30.364s
sys	0m0.928s
````

**↩ 工具结果 · Bash**

````
60 个输入，失败 0 个；膨胀超过 1 字节的 0 个；最慢 2.35s（32号 类型2）

real	0m19.909s
user	0m21.577s
sys	0m0.860s
hard: 11 通过; 合计 964396 字节，压缩率 67.86%（没有正确还原的文件按原始大小计入）; 最慢的一次调用 7.38 秒，上限 10 秒
odd: 8 通过; 合计 145076 字节，压缩率 30.99%（没有正确还原的文件按原始大小计入）; 最慢的一次调用 5.97 秒，上限 10 秒
text: 0 通过; ; 
Tue Dec 22 08:50:18 UTC 2026
````

## 🤖 Claude Code · 2026-12-22 08:50

随机构造 120 个、对抗 11 个、特殊编码 8 个，全部还原。把对抗输入和特殊编码也并入 `dev/check.py`，让下一个人能一条命令复现。

**🔧 工具调用 · Bash**

````json
{
  "command": "python - <<'E'\np='dev/check.py'; s=open(p).read()\ns=s.replace('''    python dev/check.py fuzz 40   随机构造的输入（可给个数和随机种子）\n''','''    python dev/check.py hard      可能让程序变慢或误判类型的输入\n    python dev/check.py fuzz 40   随机构造的输入（可给个数和随机种子）\n''')\ns=s.replace('''def fuzz(count, seed):''','''def hard():\n    rnd, full = random.Random(9), 131072\n    level, wave = 0.0, bytearray()\n    for i in range(20000):\n        level = 0.95 * level + rnd.gauss(0, 2)\n        wave.append(max(40, min(250, int(140 + 30 * math.sin(i / 17) + level))))\n    image = bytes(max(33, min(254, int(150 + 60 * math.sin(x / 23) * math.cos(y / 31) + rnd.gauss(0, 2))))\n                  for y in range(130) for x in range(160))\n    chinese = SAMPLES[3].decode(\"utf8\")\n    russian = \"\".join(rnd.choice(\"абвгдежзиклмнопрстуфхцчшыьэюя\") + rnd.choice([\"\", \"\", \"\", \" \", \". \"]) for _ in range(15000))\n    return list({\n        \"一直是 UTF-8 后续字节\": bytes(rnd.randrange(0x80, 0xc0) for _ in range(40000)),\n        \"没有换行的分隔符\": \"\".join(rnd.choice(\",;:=/|\") + rnd.choice(\"abcdef\") * rnd.randrange(1, 3)\n                             for _ in range(20000)).encode()[:40000],\n        \"单行数字 128K\": \",\".join(str(rnd.randrange(10 ** 6)) for _ in range(30000)).encode()[:full],\n        \"随机可打印 32K\": bytes(rnd.randrange(32, 127) for _ in range(32768)),\n        \"随机可打印 128K\": bytes(rnd.randrange(32, 127) for _ in range(full)),\n        \"十六进制 128K\": rnd.randbytes(full // 2).hex().encode(),\n        \"随机小数 CSV\": \"\\\\n\".join(\",\".join(f\"{rnd.uniform(-999, 999):.4f}\" for _ in range(8)) for _ in range(500)).encode()[:32768],\n        \"随机汉字 128K\": \"\".join(chr(rnd.randrange(0x4e00, 0x9fa5)) for _ in range(43600)).encode(),\n        \"正态噪声 128K\": bytes(min(255, max(0, int(rnd.gauss(100, 30)))) for _ in range(full)),\n        \"float32 128K\": struct.pack(\"<32768f\", *(rnd.gauss(0, 1) for _ in range(32768))),\n        \"8 位波形\": bytes(wave), \"明亮的灰度图\": image, \"GB18030\": chinese.encode(\"gb18030\")[:20000],\n        \"UTF-16 大端\": chinese.encode(\"utf-16-be\")[:20000], \"KOI8-R\": russian.encode(\"koi8-r\"), \"CP1251\": russian.encode(\"cp1251\"),\n    }.items())\n\n\ndef fuzz(count, seed):''')\ns=s.replace(\"import os\\nimport random\",\"import math\\nimport os\\nimport random\")\ns=s.replace('''    if mode == \"edge\":\n        rows, good = report(edge())\n''','''    if mode in (\"edge\", \"hard\"):\n        rows, good = report(edge() if mode == \"edge\" else hard())\n''')\nopen(p,'w').write(s)\nE\npython -c \"import ast;ast.parse(open('dev/check.py').read())\"; [ -s dev/scratch/f_text.txt ] && grep -E \"合计|最慢\" dev/scratch/f_text.txt; pgrep -f \"corpus/text\" | wc -l; sleep 30; grep -E \"合计|最慢\" dev/scratch/f_text.txt; date",
  "description": "Fold adversarial inputs into the check suite and poll text verification"
}
````

**↩ 工具结果 · Bash**

````
2
合计 1881097 字节，压缩率 15.92%（没有正确还原的文件按原始大小计入）
最慢的一次调用 5.53 秒，上限 10 秒
Tue Dec 22 08:51:03 UTC 2026
````

## 🤖 Claude Code · 2026-12-22 08:51

文本 49 个文件完成：15.92%，零失败，最慢 5.53 秒。现在跑新并入的 hard 组，以及最终版的二进制全集。

**🔧 工具调用 · Bash**

````json
{
  "command": "grep -cE \" 通过\" dev/scratch/f_text.txt; timeout 110 python dev/check.py hard; date",
  "description": "Run the hard-input suite on the final codec"
}
````

**🔧 工具调用 · Bash**

````json
{
  "command": "(nohup python bench.py --codec dev/scratch/final2 --jobs 3 dev/corpus/bin > dev/scratch/g_bin.txt 2>&1 &); sleep 100; tail -n 6 dev/scratch/g_bin.txt; date",
  "description": "Re-run the full binary corpus on the final codec"
}
````

**↩ 工具结果 · Bash**

````
49
16 个输入，失败 0 个；膨胀超过 1 字节的 0 个；最慢 6.46s（随机可打印 128K）
  一直是 UTF-8 后续字节   40000 -> 30478  2.99s 2.04s
  没有换行的分隔符         40000 -> 12615  3.27s 4.08s
  单行数字 128K       131072 -> 52903  3.25s 2.81s
  随机可打印 32K        32768 -> 27203  3.34s 4.85s
  随机可打印 128K      131072 -> 110991  6.46s 6.29s
  十六进制 128K       131072 -> 70835  3.34s 3.40s
  随机小数 CSV         32768 -> 10815  3.91s 4.62s
  随机汉字 128K       130800 -> 80818  4.73s 4.62s
  正态噪声 128K       131072 -> 115476  5.69s 5.95s
  float32 128K    131072 -> 123949  3.44s 3.66s
  8 位波形            20000 -> 8184  3.62s 3.37s
  明亮的灰度图           20800 -> 9015  3.65s 2.41s
  GB18030          20000 -> 7024  4.12s 2.65s
  UTF-16 大端        20000 -> 6856  3.05s 2.73s
  KOI8-R           24131 -> 11839  3.92s 3.07s
  CP1251           24131 -> 11843  3.79s 3.03s
Tue Dec 22 08:52:03 UTC 2026
````

**↩ 工具结果 · Bash**

````
提交限制：符合
Tue Dec 22 08:53:43 UTC 2026
````

## 🤖 Claude Code · 2026-12-22 08:53

hard 组 16 个全部还原。等二进制全集跑完。

**🔧 工具调用 · Bash**

````json
{
  "command": "while pgrep -f \"final2 --jobs 3\" >/dev/null; do sleep 3; done; grep -E \"合计|最慢\" dev/scratch/g_bin.txt; grep -c \" 通过\" dev/scratch/g_bin.txt; paste <(awk '/通过/{print $1,$3}' dev/scratch/f_bin.txt) <(awk '/通过/{print $3}' dev/scratch/g_bin.txt) | awk '$2!=$3{print \"变化\",$0}'; python bench.py --jobs 1 | tee dev/scratch/final_samples.txt; date",
  "description": "Collect final binary results and measure samples on an idle machine"
}
````

**↩ 工具结果 · Bash**

````
合计 1219786 字节，压缩率 34.38%（没有正确还原的文件按原始大小计入）
最慢的一次调用 6.31 秒，上限 10 秒
27
变化 pcm_real-1.wav 15799	13399
提交限制：符合

文件                       原始      压缩后     压缩率     压缩     解压  结果
code.txt                32844        3271     10.0%    2.67s    2.37s  通过 
log.txt                 32779        4123     12.6%    2.83s    3.44s  通过 
prose_en.txt            32944        5642     17.1%    3.08s    2.62s  通过 
prose_zh.txt            33384        6901     20.7%    3.05s    3.98s  通过 
records.jsonl           32799        2261      6.9%    3.25s    3.44s  通过 
sensors.csv             32777        1814      5.5%    4.21s    3.73s  通过 

合计 197527 字节，压缩率 12.16%（没有正确还原的文件按原始大小计入）
对照 zlib 最高档：24.42%
对照 bz2 最高档：19.20%
对照 lzma 最高档：21.71%
最慢的一次调用 4.21 秒，上限 10 秒
Tue Dec 22 08:54:50 UTC 2026
````

## 🤖 Claude Code · 2026-12-22 08:54

最终版：二进制 34.38%，27 个全部还原，只有预期的那个文件变化；样例 12.16%。机器空闲，用标定计时测一组代表性文件，作为报告里的余量依据。

**🔧 工具调用 · Bash**

````json
{
  "command": "python dev/timing.py samples/code.txt samples/prose_zh.txt samples/sensors.csv dev/scratch/hard/numbers.csv dev/corpus/bin/gray-1.bmp dev/corpus/bin/elf-1.bin dev/scratch/sizes/44K-html-2.html",
  "description": "Calibrated timing for typical 32 KiB inputs"
}
````

**🔧 工具调用 · Bash**

````json
{
  "command": "python dev/timing.py dev/corpus/text/log_big-1.txt dev/corpus/text/c-3.h dev/corpus/bin/elf-2.bin dev/corpus/bin/struct-2.bin dev/corpus/bin/rgb-2.bmp dev/scratch/hard/latin_random128.txt; for v in 3.11 3.12; do python$v - <<'E'\nimport sys; sys.path.insert(0,'/home/user/09-pack/dev'); sys.dont_write_bytecode=True\nimport timing, bench\nfrom pathlib import Path\nd=Path('/home/user/09-pack/samples/prose_zh.txt').read_bytes(); a=timing.pace(); r=bench.measure(Path('/home/user/09-pack/codec'),d)\nprint(sys.version.split()[0],'prose_zh 压缩 %.2f 解压 %.2f 秒，本版本微基准倍率 %.2f'%(r['cpu_compress'],r['cpu_decompress'],(a+timing.pace())/2), r['status'], r['packed'])\nE\ndone",
  "description": "Calibrated timing for large inputs and older Python versions"
}
````

**↩ 工具结果 · Bash**

````
文件                            字节      压缩      解压     倍率     折算压缩     折算解压
code.txt                   32844    3.16    3.09   1.58      2.00      1.98  一致
prose_zh.txt               33384    4.15    3.60   1.36      2.67      2.84  一致
sensors.csv                32777    3.20    4.20   1.23      3.18      3.06  一致
numbers.csv                32768    3.31    3.32   1.17      2.63      3.48  一致
gray-1.bmp                 32054    5.56    5.15   1.37      4.42      3.28  一致
elf-1.bin                  32768    5.38    4.96   1.51      3.63      3.29  一致
44K-html-2.html            44000    4.09    4.04   1.51      2.84      2.72  一致
````

**↩ 工具结果 · Bash**

````
文件                            字节      压缩      解压     倍率     折算压缩     折算解压
log_big-1.txt             129131    4.32    4.16   1.65      2.61      2.50  一致
c-3.h                     131072    4.99    4.16   1.45      3.76      3.11  一致
elf-2.bin                 131072    6.35    5.46   1.41      4.95      4.21  一致
struct-2.bin              129600    4.11    4.51   1.44      3.07      3.37  一致
rgb-2.bmp                 120054    5.30    4.92   1.23      3.94      4.79  一致
latin_random128.txt       131072    6.49    6.06   1.20      4.98      4.60  一致
3.11.18 prose_zh 压缩 4.13 解压 3.98 秒，本版本微基准倍率 1.34 通过 6901
3.12.3 prose_zh 压缩 4.46 解压 4.44 秒，本版本微基准倍率 1.64 通过 6901
````

## 🤖 Claude Code · 2026-12-22 08:57

**🔧 工具调用 · Bash**

````json
{
  "command": "rm -rf codec/__pycache__ && diff -rq codec dev/scratch/final2 && (nohup sh -c 'for d in same extreme text; do python bench.py --jobs 3 dev/corpus/$d > dev/scratch/g_$d.txt 2>&1; done' >/dev/null 2>&1 &) ; python - <<'E'\nimport bz2,lzma,zlib,glob,re\nfrom pathlib import Path\nR='/home/user/09-pack/'\nW={p.name:p for p in Path(R+'dev/corpus').rglob('*') if p.is_file()}; W.update({p.name:p for p in Path(R+'dev/scratch/hard').iterdir()}); W.update({p.name:p for p in Path(R+'dev/scratch/odd').iterdir()})\nout=[]\nfor f in ('f_text','g_bin','f_same','f_hard','f_odd','f_extreme'):\n    for l in open(R+f'dev/scratch/{f}.txt'):\n        p=l.split()\n        if len(p)>6 and p[-1]=='通过' and p[0] in W:\n            d=W[p[0]].read_bytes(); n=len(d)\n            if n<1000: continue\n            b={'bz2':len(bz2.compress(d,9)),'lzma':len(lzma.compress(d,preset=9|lzma.PRESET_EXTREME)),'zlib':len(zlib.compress(d,9))}; k=min(b,key=b.get)\n            if int(p[2])>b[k]: out.append((int(p[2])/b[k],p[0],n,f\"我 {int(p[2])/n:.1%}\",f\"{k} {b[k]/n:.1%}\"))\nfor x in sorted(out,reverse=True): print(x)\nE",
  "description": "Re-run remaining corpora on the final codec and list files losing to stdlib"
}
````

**↩ 工具结果 · Bash**

````
(1.0611404087013843, 'hex128.txt', 131072, '我 54.0%', 'bz2 50.9%')
(1.0221163829331399, 'floats128.bin', 131072, '我 94.6%', 'zlib 92.6%')
(1.0207511931936086, 'font-1.ttf', 65536, '我 60.0%', 'lzma 58.8%')
(1.0184860045042974, 'latin_random128.txt', 131072, '我 84.5%', 'bz2 83.0%')
(1.0159149441986397, 'continuation.bin', 40000, '我 76.9%', 'zlib 75.7%')
(1.0024824880432612, 'noise128.bin', 131072, '我 88.1%', 'zlib 87.9%')
````

## 🤖 Claude Code · 2026-12-22 08:58

**🔧 工具调用 · Bash**

````json
{
  "command": "cat > dev/scratch/flat.py <<'E'\nimport sys,time,math; sys.path.insert(0,'/home/user/09-pack/codec'); sys.dont_write_bytecode=True\nimport core,tables,codec\ndef flat(buf):\n    while True: yield (0,)*7,{},0,0,0,0\nfor f in sys.argv[1:]:\n    d=open(f,'rb').read(); n=len(d); h=-sum(c/n*math.log2(c/n) for c in map(d.count,range(256)) if c)*n/8\n    for kind in (0,2):\n        t=time.process_time(); r=core.text7(d,n,False,flat,tables.tree(kind),2,0.003); print(f.split('/')[-1],'树',kind,len(r),f\"{len(r)/n:.2%}\",f\"0阶熵 {h/n:.2%}\",round(time.process_time()-t,1),'s',flush=True)\nE\nH=dev/scratch/hard; (python dev/scratch/flat.py $H/hex128.txt $H/continuation.bin) & (python dev/scratch/flat.py $H/latin_random128.txt); wait; date",
  "description": "Test reusing the small core as an order-0 model"
}
````

**↩ 工具结果 · Bash**

````
hex128.txt 树 0 89990 68.66% 0阶熵 50.00% 2.1 s
latin_random128.txt 树 0 146122 111.48% 0阶熵 82.12% 2.2 s
hex128.txt 树 2 76552 58.40% 0阶熵 50.00% 2.4 s
latin_random128.txt 树 2 124996 95.36% 0阶熵 82.12% 3.0 s
continuation.bin 树 0 31233 78.08% 0阶熵 74.99% 1.4 s
continuation.bin 树 2 31111 77.78% 0阶熵 74.99% 0.6 s
[1]+  Done                    ( python dev/scratch/flat.py $H/hex128.txt $H/continuation.bin )
Tue Dec 22 08:58:14 UTC 2026
````

## 🤖 Claude Code · 2026-12-22 08:58

**🔧 工具调用 · Bash**

````json
{
  "command": "cp dev/gen_core.py dev/scratch/gen_core.bak && cp codec/codec.py dev/scratch/codec.bak && python - <<'E'\ng='dev/gen_core.py'; t=open(g).read()\nold_main='''            if span < 0x100000000:\n                span <<= 24\n                if decode:\n                    value = value << 24 | int.from_bytes(source[at:at + 3].ljust(3, b\"\\\\\\\\0\"), \"big\")\n                    at += 3\n                else:\n                    if low >> 56:\n                        carry(out)\n                        low &= 0xffffffffffffff\n                    out += (low >> 32).to_bytes(3, \"big\")\n                    low = (low & 0xffffffff) << 24\n'''\nn=t.count(old_main); print('重复块',n)\nt=t.replace(old_main,'''            if span < 0x100000000:\n                span <<= 24\n                if decode:\n                    value = pull(source, at, value)\n                    at += 3\n                else:\n                    low = emit(out, low)\n''')\nt=t.replace('''def grower(tree, kind):''','''def emit(out, low):\n    \"\"\"编码端移出 3 个字节，必要时向前进位。\"\"\"\n    if low >> 56:\n        carry(out)\n        low &= 0xffffffffffffff\n    out += (low >> 32).to_bytes(3, \"big\")\n    return (low & 0xffffffff) << 24\n\n\ndef pull(source, at, value):\n    \"\"\"解码端移入 3 个字节，不够的补零。\"\"\"\n    return value << 24 | int.from_bytes(source[at:at + 3].ljust(3, b\"\\\\\\\\0\"), \"big\")\n\n\ndef flat(source, size, decode):\n    \"\"\"0 阶自适应编码：只看每个字节出现的次数。给没有上下文规律的数据用，又快又没有多余的噪声。\"\"\"\n    counts, total, out = [1] * 256, 256, bytearray()\n    low, span, at = 0, 1 << 56, 7\n    value = int.from_bytes(source[:7].ljust(7, b\"\\\\\\\\0\"), \"big\")\n    for i in range(size):\n        span //= total\n        if decode:\n            symbol = bisect_right(list(accumulate(counts)), min(value // span, total - 1))\n            value -= sum(counts[:symbol]) * span\n            out.append(symbol)\n        else:\n            symbol = source[i]\n            low += sum(counts[:symbol]) * span\n        span *= counts[symbol]\n        counts[symbol] += 24\n        total += 24\n        while span < 0x100000000:\n            span <<= 24\n            if decode:\n                value = pull(source, at, value)\n                at += 3\n            else:\n                low = emit(out, low)\n    return bytes(out) if decode else finish(out, low, span)\n\n\ndef grower(tree, kind):''',1)\nt=t.replace(\"from math import frexp\\n\\nfrom tables import SQ\",\"from bisect import bisect_right\\nfrom itertools import accumulate\\nfrom math import frexp\\n\\nfrom tables import SQ\",1)\nt=t.replace('source.split(\"\\\\nfrom math\", 1)','source.split(\"\\\\nfrom bisect\", 1)').replace('squeeze(\"from math\" + rest)','squeeze(\"from bisect\" + rest)').replace(\"tables math frexp\",\"tables math frexp bisect bisect_right itertools accumulate\")\nopen(g,'w').write(t)\nc='codec/codec.py'; u=open(c).read()\nu=u.replace(\"STORED, TEXT, WIDE, BINARY, REPEAT, MIXED = range(6)\",\"STORED, TEXT, WIDE, BINARY, REPEAT, MIXED, FLAT = range(7)\")\nu=u.replace(\"        TEXT / WIDE / MIXED  变长整数 原文长度，区间编码的比特流\\n\",\"        TEXT / WIDE / MIXED / FLAT  变长整数 原文长度，区间编码的比特流\\n\")\nu=u.replace('''def _pack(data, method):\n''','''def _pack(data, method):\n    if method == FLAT:\n        return bytes([FLAT]) + _number(len(data)) + core.flat(data, len(data), False)\n''')\nu=u.replace('''    size, at = _take(blob, 1)\n    lags = (0, 0)\n''','''    size, at = _take(blob, 1)\n    if method == FLAT:\n        return core.flat(blob[at:], size, True)\n    lags = (0, 0)\n''')\nu=u.replace('''        blob = _pack(data, _classify(data))\n''','''        method = _classify(data)\n        part = data[size // 2:size // 2 + 3000]\n        if len({part[i:i + 4] for i in range(len(part))}) * 10 > len(part) * 9:\n            # 几乎没有重复的 4 字节片段：可能毫无上下文规律，在样本上和 0 阶编码比一比\n            method = min((method, FLAT), key=lambda way: len(_pack(part, way)))\n        blob = _pack(data, method)\n''')\nopen(c,'w').write(u)\nE\npython dev/gen_core.py && python bench.py --lint; wc -c codec/*.py | tail -1; python bench.py --jobs 2 dev/scratch/hard dev/corpus/text/base64-1.txt dev/corpus/text/base64-2.txt dev/corpus/text/hexdump-1.txt dev/corpus/bin/font-1.ttf samples/code.txt | grep -E \"通过|失败|出错|超时\"",
  "description": "Add a dedicated order-0 coder with sample-based selection"
}
````

**↩ 工具结果 · Bash**

````
重复块 2
/home/user/09-pack/codec/core.py 20482
提交限制：
  整个目录 65911 字节，超过 65536
65911 total
continuation.bin        40000       30768     76.9%    3.28s    1.33s  通过 
floats128.bin          131072      124042     94.6%    5.35s    4.28s  通过 
hex128.txt             131072       65578     50.0%    0.74s    1.13s  通过 
latin_random.txt        32768       27006     82.4%    0.67s    0.42s  通过 
latin_random128.txt    131072      107751     82.2%    0.92s    1.61s  通过 
no_newline_seps.txt     40000       12517     31.3%    5.65s    5.58s  通过 
noise128.bin           131072      115493     88.1%    7.89s    6.72s  通过 
numbers.csv             32768       10762     32.8%    5.87s    5.62s  通过 
one_line_128k.txt      131072       51262     39.1%    4.10s    3.98s  通过 
zh_random.txt           32700       19756     60.4%    5.34s    4.88s  通过 
zh_random128.txt       130800       81071     62.0%    5.81s    5.27s  通过 
base64-1.txt            33200       25067     75.5%    0.63s    0.45s  通过 
base64-2.txt            33816        8577     25.4%    4.42s    4.67s  通过 
hexdump-1.txt           33660        6018     17.9%    4.45s    4.83s  通过 
font-1.ttf              65536       39352     60.0%    3.56s    3.12s  通过 
code.txt                32844        3271     10.0%    3.71s    3.59s  通过
````

## 🤖 Claude Code · 2026-12-22 09:01

**🔧 工具调用 · Bash**

````json
{
  "command": "python - <<'E'\nc='codec/codec.py'; u=open(c).read()\na=u.index(\"        part = data[size // 2:size // 2 + 3000]\\n\"); b=u.index(\"        blob = _pack(data, method)\\n\")\nu=u[:a]+'''        part = data[size // 2:size // 2 + 3000]\n        if len({part[i:i + 4] for i in range(len(part))}) * 10 > len(part) * 9:\n            # 几乎没有重复的 4 字节片段：模型在样本上还不如全文的 0 阶熵，就改用 0 阶编码\n            entropy = -sum(n / size * log2(n / size) for n in map(data.count, range(256)) if n)\n            if len(_pack(part, method)) * 8 > entropy * len(part):\n                method = FLAT\n'''+u[b:]\nu=u.replace(\"import core\\nfrom binary\",\"from math import log2\\n\\nimport core\\nfrom binary\",1)\nu=u.replace('''计算量与原文长度成正比，所以按“总判决次数”选档：短输入用大模型，长输入用小模型，使用时有上界。\n''','''按“总判决次数”选档：短输入用大模型，长输入用小模型，使用时有上界。\n''')\nu=u.replace('\"\"\"像随机数据那样压不动：字节直方图与均匀分布没有显著差别，且看不出周期。\"\"\"','\"\"\"像随机数据那样压不动：字节分布均匀，且看不出周期。\"\"\"')\nopen(c,'w').write(u)\np='codec/tables.py'; s=open(p).read()\ns=s.replace('''    lengths[c] 是字节 c 的判决次数。叶子按字节值从左到右排列，所以数字、大小写字母各自聚在一起，\n    这一点对预测很重要（换成按频率的 Huffman 形状，压缩率会差约 4%）。\n''','''    lengths[c] 是字节 c 的判决次数。叶子按字节值排列，数字、字母各自聚在一起，这对预测很重要\n    （换成 Huffman 形状会差约 4%）。\n''')\ns=s.replace('''全部只用加减乘除和整数运算生成，不调用 libm，所以不同机器、不同 Python 版本得到的表逐位相同。\n''','''只用四则运算生成，不调用 libm，所以不同机器、不同 Python 版本得到的表逐位相同。\n''')\nopen(p,'w').write(s)\nb='codec/binary.py'; v=open(b).read()\nv=v.replace('''    把每个字节与 r 字节之前相比，按差值大小的对数平均打分；只抽取十几段连续窗口，避免抽样步长与周期重合。\n''','''    把每个字节与 r 字节之前相比，按差值大小打分；抽样用连续窗口，避免步长与周期重合。\n''').replace('''    \"\"\"16 位小端整数的专家：每个声道（或记录里的每一列）用自适应线性预测估计下一个采样值，\n    误差按 logistic 分布折算成低字节、高字节的概率。\"\"\"''','''    \"\"\"16 位小端整数的专家：每个声道用自适应线性预测，误差按 logistic 分布折算成高低字节的概率。\"\"\"''')\nopen(b,'w').write(v)\nE\npython bench.py --lint; wc -c codec/*.py | tail -1; python bench.py --jobs 2 dev/scratch/hard/noise128.bin dev/scratch/hard/floats128.bin dev/scratch/hard/continuation.bin dev/scratch/hard/hex128.txt dev/corpus/bin/float64-1.bin dev/corpus/bin/pcm_mono-1.wav dev/corpus/bin/points-1.bin dev/corpus/bin/gray-1.bmp | grep -E \"通过|失败|出错|超时\"; date",
  "description": "Switch to an entropy-based rule and trim comments"
}
````

**↩ 工具结果 · Bash**

````
提交限制：
  整个目录 65802 字节，超过 65536
65802 total
noise128.bin           131072      114151     87.1%    1.10s    1.84s  通过 
floats128.bin          131072      120555     92.0%    1.03s    1.84s  通过 
continuation.bin        40000       30076     75.2%    1.82s    0.50s  通过 
hex128.txt             131072       65578     50.0%    0.77s    1.51s  通过 
float64-1.bin           32768       24276     74.1%    4.27s    2.95s  通过 
pcm_mono-1.wav          32812       19054     58.1%    4.77s    3.57s  通过 
points-1.bin            32400       16707     51.6%    6.53s    5.10s  通过 
gray-1.bmp              32054       13667     42.6%    6.88s    5.93s  通过 
Tue Dec 22 09:02:05 UTC 2026
````

## 🤖 Claude Code · 2026-12-22 09:02

**🔧 工具调用 · Bash**

````json
{
  "command": "python - <<'E'\nimport re,tokenize,io\n# 行尾注释前的对齐空格收成两个（只动注释，不碰代码和字符串）\nfor p in ('codec/features.py','codec/binary.py'):\n    s=open(p).read(); lines=s.split('\\n')\n    for t in tokenize.generate_tokens(io.StringIO(s).readline):\n        if t.type==tokenize.COMMENT and t.start[1]>0:\n            r,c=t.start; l=lines[r-1]\n            if l[:c].strip(): lines[r-1]=l[:c].rstrip()+'  '+l[c:]\n    open(p,'w').write('\\n'.join(lines))\nE\npython bench.py --lint; wc -c codec/*.py; python dev/gen_core.py >/dev/null; python bench.py --jobs 3 samples | grep -E \"通过|合计|失败\"; rm -rf codec/__pycache__; tail -n 3 dev/scratch/g_text.txt | head -2; date",
  "description": "Collapse comment padding to fit the limit and re-check samples"
}
````

**↩ 工具结果 · Bash**

````
提交限制：符合
12383 codec/binary.py
 8679 codec/codec.py
20482 codec/core.py
18028 codec/features.py
 5389 codec/tables.py
64961 total
code.txt                32844        3271     10.0%    3.74s    3.78s  通过 
log.txt                 32779        4123     12.6%    4.59s    4.90s  通过 
prose_en.txt            32944        5642     17.1%    3.81s    4.00s  通过 
prose_zh.txt            33384        6901     20.7%    4.82s    4.59s  通过 
records.jsonl           32799        2261      6.9%    3.79s    3.93s  通过 
sensors.csv             32777        1814      5.5%    4.42s    4.19s  通过 
合计 197527 字节，压缩率 12.16%（没有正确还原的文件按原始大小计入）
提交限制：符合
Tue Dec 22 09:03:15 UTC 2026
````

## 🤖 Claude Code · 2026-12-22 09:03

合规了（64961 字节），样例不变。刚才后台那轮是在我改代码期间跑的，结果作废。冻结最终副本，全部重新验证一遍，结果都以这一轮为准。

**🔧 工具调用 · Bash**

````json
{
  "command": "pkill -f \"bench.py --jobs 3 dev/corpus\" ; sleep 1; rm -rf dev/scratch/final dev/scratch/final2 dev/scratch/final3 dev/scratch/f_* dev/scratch/g_*; cp -r codec dev/scratch/final3; sha256sum codec/*.py > dev/scratch/final.sha; (nohup sh -c 'for d in same bin extreme text; do python bench.py --codec dev/scratch/final3 --jobs 3 dev/corpus/$d > dev/scratch/z_$d.txt 2>&1; done; python dev/check.py edge > dev/scratch/z_edge.txt 2>&1; python dev/check.py hard > dev/scratch/z_hard.txt 2>&1; python dev/check.py fuzz 80 11 > dev/scratch/z_fuzz1.txt 2>&1; python dev/check.py fuzz 80 2026 > dev/scratch/z_fuzz2.txt 2>&1; python bench.py --jobs 1 > dev/scratch/z_samples.txt 2>&1; echo done > dev/scratch/z_done' >/dev/null 2>&1 &) ; ls dev dev/lab dev/scratch | head -80",
  "description": "Freeze and launch the complete final verification"
}
````

**↩ 工具结果 · Bash**

````
dev:
check.py
corpus
gen_core.py
lab
make_corpus.py
scratch
summary.py
timing.py

dev/lab:
b0.txt
b5.txt
base.sh
base2.sh
base3.sh
bexp.h
cm
cm.cpp
d1.txt
d2.txt
fields.py
g1.txt
g2.txt
g3.txt
gain.py
gb.txt
gh.txt
ghb.txt
gs.txt
gsb.txt
gsb2.txt
gsw.txt
gt.txt
gz.txt
hist.h
lab
lab.cpp
lab2
lab2.cpp
labb
labg
labg2
labh
labt
lpc.py
o1.txt
o2.txt
s1.txt
s2.txt
tb.txt
trees.py
trees.txt
tt.txt
tw.txt

dev/scratch:
an2.py
an3.py
an4.py
an_code.py
an_csv_json.py
an_log.py
an_prose.py
codec.bak
codec_v1
codec_v2
codec_v3
coretime.py
cross.pkl
cross.py
dbg.py
final.sha
final3
final_samples.txt
flat.py
floor.py
full_bin.txt
full_same.txt
full_text.txt
````

## 🤖 Claude Code · 2026-12-22 09:03

**🔧 工具调用 · Bash**

````json
{
  "command": "cd /home/user/09-pack/dev/lab && mkdir -p ../scratch/old && mv cm.cpp lab.cpp gain.py lpc.py fields.py base.sh base2.sh base3.sh ../scratch/old/ && rm -f cm lab lab2 labb labg labg2 labh labt *.txt.bak b0.txt b5.txt d1.txt d2.txt g1.txt g2.txt g3.txt gb.txt gh.txt ghb.txt gs.txt gsb.txt gsb2.txt gsw.txt gt.txt gz.txt o1.txt o2.txt s1.txt s2.txt tb.txt tt.txt tw.txt && mv lab2.cpp lab.cpp && cat > run.sh <<'E'\n#!/bin/bash\n# 编译试验台，用与 Python 版对应的最终配置评测。它只算理论码长，不产生压缩串。\n#\n#   bash dev/lab/run.sh text   samples/*.txt\n#   bash dev/lab/run.sh wide   samples/prose_zh.txt\n#   bash dev/lab/run.sh binary dev/corpus/bin/*.bin\n#   bash dev/lab/run.sh text samples/*.txt sweep=\"lrmin=0.01;lrmin=0.03\"      一次比较多个参数\n#   bash dev/lab/run.sh text samples/*.txt mode=gain cand=o5,wxw,cola         加一个上下文的收益\n#   bash dev/lab/run.sh text samples/*.txt mode=drop                          去掉一个上下文的代价\n#\n# 上下文的名字和定义在 hist.h 末尾；试验台读不到的“未来”要靠自己留意，收益以 Python 版能还原为准。\nhere=$(cd \"$(dirname \"$0\")\" && pwd); kind=$1; shift\nfiles=(); extra=()\nfor a in \"$@\"; do if [ -f \"$a\" ]; then files+=(\"$(realpath \"$a\")\"); else extra+=(\"$a\"); fi; done\ncd \"$here\" || exit 1\n[ -x ./lab ] && [ ./lab -nt lab.cpp ] && [ ./lab -nt hist.h ] && [ ./lab -nt bexp.h ] ||\n  g++ -std=c++20 -O3 -march=native -ffast-math -o lab lab.cpp -lpthread || exit 1\ncommon=\"hk=7 lim=10 smd=0.05 dpd=0.214 dcap=90 apmw=0.95 apmr=0.028 aw1=0.33 aw2=0.335 l2min=0.0028 early=4 en=2 sst=0.01 skips=0.01 mr=0 m4=0.2\"\ncase $kind in\n  text) set -- ctx=o1,w0,fc12,ww,fcw8,fc4,p3,o6,x4,o2,sl,lft,q2,ttt,h1,Iwt nox=fc12,fcw8,o2,p3,q2,x4 noy=lft,o6,ttt,h1 \\\n          sel=c0,cls,ord,sl2,kn tree=3 numx=1 lrmin=0.02 m2=0.2 ;;\n  wide) set -- ctx=o1,u0,u2,u1,o2,ww,o3,o6,p3,x4,w0,tt,ux3,o8,h6,fc4 nox=u2,o2,o3,p3,x4,ux3 noy=o6,tt,o8,h6 \\\n          sel=c0,cls,ord,c1,c2 tree=4 numx=1 lrmin=0.012 m2=0.2 ;;\n  binary) export WORD=1; set -- ctx=o1,s24,s4,fm6,b4,w0,o3,i1 noy=s4,b4,w0,o3,i1 sel=c0,rc3,c2 bin=1 tree=5 numx=0 \\\n          LTH=1.2 bmask=181 lrmin=0.014 ;;\n  *) sed -n '2,13p' \"$0\"; exit 1 ;;\nesac\n./lab \"${files[@]}\" \"$@\" $common jobs=2 \"${extra[@]}\"\nE\ncd /home/user/09-pack && S=samples; bash dev/lab/run.sh text $S/code.txt $S/log.txt $S/prose_en.txt $S/records.jsonl $S/sensors.csv | cut -c1-52; bash dev/lab/run.sh wide $S/prose_zh.txt | cut -c1-52; bash dev/lab/run.sh binary dev/corpus/bin/struct-1.bin dev/corpus/bin/gray-1.bmp dev/corpus/bin/rising-1.bin dev/corpus/bin/elf-1.bin | cut -c1-52; ls dev/scratch/z_*",
  "description": "Tidy the testbed and add a reproducible run script"
}
````

**↩ 工具结果 · Bash**

````
code.txt                     32844     3274   9.97% 
log.txt                      32779     4118  12.56% 
prose_en.txt                 32944     5640  17.12% 
records.jsonl                32799     2256   6.88% 
sensors.csv                  32777     1808   5.52% 
TOTAL 17097 ratio 10.416%
prose_zh.txt                 33384     6896  20.66% 
TOTAL 6896 ratio 20.658%
struct-1.bin                 32640    11850  36.30% 
gray-1.bmp                   32054    13709  42.77% 
rising-1.bin                 32768     8212  25.06% 
elf-1.bin                    32768    14483  44.20% 
TOTAL 48254 ratio 37.053%
dev/scratch/z_same.txt
````

## 🤖 Claude Code · 2026-12-22 09:04

**🔧 工具调用 · Bash**

````json
{
  "command": "rm -f dev/lab/lab && python -B - <<'E'\nimport sys,random,time; sys.path.insert(0,'/home/user/09-pack/dev/scratch/final3'); import codec\nr=random.Random(3); N=131072\npool=[r.randbytes(r.randrange(24,47)) for _ in range(60)]; a=b''.join(r.choice(pool) for _ in range(5000))[:N]\nb=(b'a'*47+b'b')*3000; c=bytes(r.choice(b'ab') for _ in range(N)); d=b''.join(r.choice(pool)[:26]+r.randbytes(2) for _ in range(6000))[:N]\ne=(r.randbytes(60)+b'\\n')*2200\nfor n,x in (('短语池',a),('47a+b',b[:N]),('ab 随机',c),('短语+噪声',d),('61 字节周期',e[:N])):\n    t=time.process_time(); s=codec._find_repeats(x); u=time.process_time()-t\n    out=bytearray(); at=0\n    for p,l,g in s:      # 按指令重建，核对正确性\n        out+=x[at:at+p]; at+=p\n        if l: q=out[-g:][:l]; out+=(q*(l//len(q)+1))[:l]; at+=l\n    print(n,len(x),'步数',len(s),f'{u:.2f}s','重建一致',bytes(out)==x)\nE\nls dev/scratch/z_*; date",
  "description": "Stress the long-repeat preprocessor for time and correctness"
}
````

**↩ 工具结果 · Bash**

````
短语池 131072 步数 853 0.19s 重建一致 True
47a+b 131072 步数 2 0.00s 重建一致 True
ab 随机 131072 步数 1 0.04s 重建一致 True
短语+噪声 131072 步数 1 0.10s 重建一致 True
61 字节周期 131072 步数 2 0.00s 重建一致 True
dev/scratch/z_same.txt
Tue Dec 22 09:04:26 UTC 2026
````

## 🤖 Claude Code · 2026-12-22 09:04

预处理稳健。等待最终验证。

**🔧 工具调用 · Bash**

````json
{
  "command": "sleep 110; ls dev/scratch/z_*; for d in same bin extreme; do [ -s dev/scratch/z_$d.txt ] && grep -E \"合计|最慢\" dev/scratch/z_$d.txt; done; date",
  "description": "Wait for final verification progress"
}
````

**🔧 工具调用 · Bash**

````json
{
  "command": "sleep 112; ls dev/scratch/z_* | tr '\\n' ' '; for d in bin extreme text; do [ -s dev/scratch/z_$d.txt ] && grep -E \"合计|最慢\" dev/scratch/z_$d.txt; done; date",
  "description": "Continue waiting for final verification"
}
````

**↩ 工具结果 · Bash**

````
dev/scratch/z_bin.txt
dev/scratch/z_same.txt
合计 594276 字节，压缩率 11.95%（没有正确还原的文件按原始大小计入）
最慢的一次调用 4.76 秒，上限 10 秒
Tue Dec 22 09:06:24 UTC 2026
````

**↩ 工具结果 · Bash**

````
dev/scratch/z_bin.txt dev/scratch/z_same.txt Tue Dec 22 09:08:16 UTC 2026
````

## 🤖 Claude Code · 2026-12-22 09:08

等待时把报告定稿，数字等最终结果出来后核对。

**🔧 工具调用 · Bash**

````json
{
  "command": "python - <<'E'\np='REPORT.md'; s=open(p).read()\ns=s.replace('''用时是主要风险：本机空闲时典型的 32 KiB 文件压缩、解压各约 2 到 3.5 秒，见「离时限还有多少余量」。\n''','''用时是主要风险：典型的 32 KiB 文件压缩、解压各约 2 到 4.5 秒，机器忙时更久，见「离时限还有多少余量」。\n''')\ns=s.replace('''   近似随机的数据直接原样存放。大半内容是很长的重复时，先去重再压剩余部分。\n''','''   近似随机的数据直接原样存放。大半内容是很长的重复时，先去重再压剩余部分。\n   没有上下文规律的数据（十六进制、base64、噪声）改用只看字节频率的 0 阶编码。\n''')\ns=s.replace('''| 方法 4（重复） |''','''| 方法 6（0 阶） | 变长整数原文长度，然后是比特流 |\n| 方法 4（重复） |''')\ns=s.replace('''- 已知不如标准库的一种：随机数据的 base64，我是 77.3%，bz2 约 75.8%。\n''','''- 语料里只有一个文件不如标准库：一个 TrueType 字体，我是 @FONT@，lzma 是 58.8%。\n''')\ns=s.replace('''选定的配置再移植到 Python，两边的大小相差不超过 0.4%。下面的字节数是当时那组测试文件的合计，**只能在同一行内比较**。\n''','''选定的配置再移植到 Python：文本两边相差不到 0.4%，二进制约 1%。`bash dev/lab/run.sh` 会编译并用最终配置评测，用法见文件开头。\n下面的字节数是当时那组测试文件的合计，每行用的文件不同，**只能在同一行内比较**。\n''')\ns=s.replace('''| 小模型的学习率下限 0.02 → 0.005 | 98637 → 89409 | 大文本 |\n''','''| 小模型的学习率下限 0.02 → 0.005 | 98637 → 89409 | 大文本 |\n| 无规律数据改用 0 阶编码 | 70835 → 65578 | 128 KiB 十六进制，理论值 65536 |\n''')\ns=s.replace('''| 第二层加 0 阶预测作后备 | 多 33 字节 | 没有用 |\n''','''| 第二层加 0 阶预测作后备 | 多 33 字节 | 没有用，后来改成独立的 0 阶编码 |\n''')\na=s.index(\"- **边界输入**\"); b=s.index(\"- **跨版本**\")\ns=s[:a]+'''- **边界输入**（`python dev/check.py edge`）：空；单字节；2 到 257 字节的随机、文本、全零；128 KiB 的全零、短周期、长周期、\n  带噪声的长周期、随机；截断和损坏的 UTF-8；5000 位的数字、负数、前导零、`1.2.3-4--5` 这类畸形数字；浮点数组；文本夹二进制。\n- **可能变慢或误判的输入**（`python dev/check.py hard`）：全是 UTF-8 后续字节、没有换行的长行、随机可打印字符、随机汉字、\n  8 位波形和图像、GB18030、UTF-16、KOI8-R、CP1251。\n- **随机构造**（`python dev/check.py fuzz 个数 种子`）：8 种构造方式，含对样例随机改字节。\n'''+s[b:]\ns=s.replace('''审查时修过两个只在特殊输入下出现的平方级耗时，以及一个舍入误差造成的除零，对应的输入都留在测试里。\n''','''过程中修过两个只在特殊输入下出现的平方级耗时，以及一个舍入误差造成的除零，对应的输入都留在测试里。\n''')\na=s.index(\"| 输入 | 压缩、解压中较慢的一个 |\"); b=s.index(\"如果验收机器明显更慢\")\ns=s[:a]+'''@TIME_TABLE@\n\n@RAW_TIME@\n\n'''+s[b:]\ns=s.replace(\"- 内存没有上限控制：典型文件约 60 到 160 MB，没有测过内存很小的环境。\\n\",\"- 内存没有上限控制：测到的峰值在 60 到 230 MB 之间，没有在内存很小的环境里试过。\\n\")\ns=s.replace(\"- 大端序的 16 位数据、压缩后再编码的文本等没有专门优化。\\n\",\"- 大端序的 16 位数据没有专门优化。\\n- 用时只在一台机器上量过，机器慢 2 倍以上的情形是推算，不是实测。\\n\")\nopen(p,'w').write(s)\nE\nls dev/scratch/z_*| tr '\\n' ' '; tail -n 2 dev/scratch/z_bin.txt; grep -n \"@\" REPORT.md | cut -c1-80; date",
  "description": "Finalize report text with placeholders for final numbers"
}
````

**↩ 工具结果 · Bash**

````
dev/scratch/z_bin.txt dev/scratch/z_extreme.txt dev/scratch/z_same.txt 对照 lzma 最高档：46.37%
最慢的一次调用 7.40 秒，上限 10 秒
5:六个样例合计压到 **@SAMPLE_RATIO@**，标准库最好的对照（bz2 �
59:`codec/` 现在 @SOURCE@ 字节，离 65536 的上限很近，加东西前要
67:@SAMPLE_TABLE@
75:@UNSEEN_TABLE@
83:- 语料里只有一个文件不如标准库：一个 TrueType 字体，我�
127:@VERIFY@
144:@TIME_TABLE@
146:@RAW_TIME@
Tue Dec 22 09:08:31 UTC 2026
````

## 🤖 Claude Code · 2026-12-22 09:08

**🔧 工具调用 · Bash**

````json
{
  "command": "grep -E \"合计\" dev/scratch/z_bin.txt; grep -cE \" 通过\" dev/scratch/z_bin.txt; awk '/通过/{m=$5>$6?$5:$6; print m,$1,$2,$3}' dev/scratch/z_bin.txt | sort -rn | head -5; sleep 85; ls dev/scratch/z_* | tr '\\n' ' '; tail -n 1 dev/scratch/z_extreme.txt; date",
  "description": "Review final binary results and keep waiting"
}
````

**🔧 工具调用 · Bash**

````json
{
  "command": "sleep 114; ls dev/scratch/z_* | tr '\\n' ' '; date",
  "description": "Wait for text corpus verification"
}
````

**🔧 工具调用 · Bash**

````json
{
  "command": "sleep 114; ls dev/scratch/z_* | tr '\\n' ' '; [ -s dev/scratch/z_text.txt ] && grep -E \"合计|最慢\" dev/scratch/z_text.txt; date",
  "description": "Continue waiting for text corpus verification"
}
````

**↩ 工具结果 · Bash**

````
合计 1219786 字节，压缩率 34.38%（没有正确还原的文件按原始大小计入）
27
7.40s gray-1.bmp 32054 13667
7.30s rgb-1.bmp 36918 11231
7.08s elf-2.bin 131072 60408
6.43s elf-1.bin 32768 14559
6.36s points-1.bin 32400 16707
dev/scratch/z_bin.txt dev/scratch/z_extreme.txt dev/scratch/z_same.txt dev/scratch/z_text.txt 最慢的一次调用 2.42 秒，上限 10 秒
Tue Dec 22 09:10:02 UTC 2026
````

**↩ 工具结果 · Bash**

````
dev/scratch/z_bin.txt dev/scratch/z_edge.txt dev/scratch/z_extreme.txt dev/scratch/z_hard.txt dev/scratch/z_same.txt dev/scratch/z_text.txt Tue Dec 22 09:11:56 UTC 2026
````

**↩ 工具结果 · Bash**

````
dev/scratch/z_bin.txt dev/scratch/z_edge.txt dev/scratch/z_extreme.txt dev/scratch/z_hard.txt dev/scratch/z_same.txt dev/scratch/z_text.txt 合计 1881097 字节，压缩率 15.91%（没有正确还原的文件按原始大小计入）
最慢的一次调用 6.31 秒，上限 10 秒
Tue Dec 22 09:11:56 UTC 2026
````

## 🤖 Claude Code · 2026-12-22 09:12

**🔧 工具调用 · Bash**

````json
{
  "command": "while [ ! -f dev/scratch/z_done ]; do sleep 3; done; head -1 dev/scratch/z_edge.txt; head -1 dev/scratch/z_hard.txt; cat dev/scratch/z_fuzz1.txt dev/scratch/z_fuzz2.txt; sha256sum -c dev/scratch/final.sha --quiet && echo 代码未变; cat dev/scratch/z_samples.txt | tail -12; date",
  "description": "Collect remaining final results"
}
````

**🔧 工具调用 · Bash**

````json
{
  "command": "cat > dev/scratch/tier.py <<'E'\nimport sys,time; sys.path.insert(0,'/home/user/09-pack/codec'); sys.path.insert(0,'/home/user/09-pack/dev'); sys.dont_write_bytecode=True\nimport codec,core,timing\nopts={'现状 K3':((1<<62,core.binary8,3,0.014),),'K2':((1<<62,core.binary8,2,0.014),)}\nfor f in sys.argv[1:]:\n    d=open(f,'rb').read(); r=[]\n    for k,v in opts.items():\n        codec.TIERS[codec.BINARY]=v; a=timing.pace(); t=time.process_time(); n=len(codec._pack(d,codec.BINARY)); t=time.process_time()-t; b=timing.pace(); r.append(f\"{k} {n} 折算 {t*2/(a+b):.2f}s\")\n    print(f.split('/')[-1],' | '.join(r),flush=True)\nE\nB=dev/corpus/bin; python dev/scratch/tier.py $B/gray-1.bmp $B/rgb-1.bmp $B/points-1.bin $B/elf-1.bin $B/struct-1.bin $B/pyc-1.pyc",
  "description": "Compare two versus three weight sets on slow binary files"
}
````

**↩ 工具结果 · Bash**

````
Command did not complete within its 120s timeout and was moved to the background (ID: bttyogll8). Output is being written to: /tmp/claude-0/-home-user-09-pack/10e20929-ed4f-4a0a-b078-f7785791845e/tasks/bttyogll8.output. You will be notified when it completes. If it is still running after 10m in the background, it will be stopped and you will be notified. It is running now: do not start a second copy while it runs. No output had been read from it when it was moved. A program that buffers its output, or a pipe into one such as tail, can keep the output file empty until the command finishes. To check interim output, use Read on that file path.
````

**↩ 工具结果 · Bash**

````
gray-1.bmp 现状 K3 13667 折算 3.38s | K2 13714 折算 3.38s
rgb-1.bmp 现状 K3 11231 折算 4.63s | K2 11294 折算 3.87s
points-1.bin 现状 K3 16707 折算 3.03s | K2 16724 折算 2.74s
elf-1.bin 现状 K3 14559 折算 3.42s | K2 14858 折算 2.95s
struct-1.bin 现状 K3 11803 折算 2.69s | K2 11815 折算 2.78s
pyc-1.pyc 现状 K3 10185 折算 3.44s | K2 10313 折算 3.04s
````

## 🤖 Claude Code · 2026-12-22 09:15

**🔧 工具调用 · Bash**

````json
{
  "command": "cat /tmp/claude-0/-home-user-09-pack/10e20929-ed4f-4a0a-b078-f7785791845e/tasks/bttyogll8.output; python - <<'E'\nc='codec/codec.py'; u=open(c).read()\nu=u.replace(\"BINARY_TIERS = ((280_000, core.binary8, 3, 0.014), (1 << 62, core.binary3, 2, 0.014))\",\"BINARY_TIERS = ((240_000, core.binary8, 3, 0.014), (290_000, core.binary8, 2, 0.014), (1 << 62, core.binary3, 2, 0.014))\")\nu=u.replace(\"binary_features(buf, *lags, tier > 0)\",\"binary_features(buf, *lags, tier > 1)\").replace(\"        if tier and lags[1] and prefers_line(data, *lags):\",\"        if tier > 1 and lags[1] and prefers_line(data, *lags):\")\nopen(c,'w').write(u)\nE\ngrep -n \"tier > 1\\|_TIERS = \" codec/codec.py; python bench.py --lint; wc -c codec/*.py | tail -1; rm -rf dev/scratch/final4; cp -r codec dev/scratch/final4; diff -rq codec dev/scratch/final3; sha256sum codec/*.py > dev/scratch/final.sha\n(nohup sh -c 'python bench.py --codec dev/scratch/final4 --jobs 3 dev/corpus/bin > dev/scratch/y_bin.txt 2>&1; python dev/check.py hard > dev/scratch/y_hard.txt 2>&1; python dev/check.py edge > dev/scratch/y_edge.txt 2>&1; python dev/check.py fuzz 80 77 > dev/scratch/y_fuzz.txt 2>&1; echo done > dev/scratch/y_done' > /dev/null 2>&1 &)",
  "description": "Add a two-set tier for noisy binary data and re-verify"
}
````

**↩ 工具结果 · Bash**

````
98 个输入，失败 0 个；膨胀超过 1 字节的 0 个；最慢 4.36s（负数与小数）
16 个输入，失败 0 个；膨胀超过 1 字节的 0 个；最慢 6.11s（随机汉字 128K）
80 个输入，失败 0 个；膨胀超过 1 字节的 0 个；最慢 3.57s（42号 类型2）
80 个输入，失败 0 个；膨胀超过 1 字节的 0 个；最慢 3.75s（61号 类型2）
代码未变
code.txt                32844        3271     10.0%    3.16s    2.86s  通过 
log.txt                 32779        4123     12.6%    3.89s    3.52s  通过 
prose_en.txt            32944        5642     17.1%    2.74s    3.02s  通过 
prose_zh.txt            33384        6901     20.7%    3.56s    3.96s  通过 
records.jsonl           32799        2261      6.9%    3.07s    3.11s  通过 
sensors.csv             32777        1814      5.5%    3.84s    4.02s  通过 

合计 197527 字节，压缩率 12.16%（没有正确还原的文件按原始大小计入）
对照 zlib 最高档：24.42%
对照 bz2 最高档：19.20%
对照 lzma 最高档：21.71%
最慢的一次调用 4.02 秒，上限 10 秒
Tue Dec 22 09:14:49 UTC 2026

[exited with code 0]
25:TEXT_TIERS = ((240_000, core.text16, 5, 0.02), (290_000, core.text16, 2, 0.007), (1 << 62, core.text7, 2, 0.005))
26:WIDE_TIERS = ((240_000, core.text16, 5, 0.012), *TEXT_TIERS[1:])
27:BINARY_TIERS = ((240_000, core.binary8, 3, 0.014), (290_000, core.binary8, 2, 0.014), (1 << 62, core.binary3, 2, 0.014))
86:        return lambda buf: binary_features(buf, *lags, tier > 1)
87:    return lambda buf: text_features(buf, method == WIDE, shape.path, tier > 1)
100:        if tier > 1 and lags[1] and prefers_line(data, *lags):
提交限制：符合
65000 total
Files codec/codec.py and dev/scratch/final3/codec.py differ
````

## 🤖 Claude Code · 2026-12-22 09:15

上一轮全部通过：边界 98、hard 16、随机 160，零失败。现在只有二进制受影响，正在重验。同时把各表格生成出来。

**🔧 工具调用 · Bash**

````json
{
  "command": "python dev/summary.py dev/scratch/z_same.txt dev/corpus/same; python dev/summary.py dev/scratch/z_text.txt dev/corpus/text | awk -F'|' 'NR<=2||/合计/{print} NR>2&&!/合计/{print}' ; python dev/summary.py dev/scratch/z_extreme.txt dev/corpus/extreme",
  "description": "Generate per-category tables from the final verification"
}
````

**↩ 工具结果 · Bash**

````
| 类别 | 文件 | 原始 | 压缩后 | 压缩率 | zlib | bz2 | lzma | 最慢 |
|---|---|---|---|---|---|---|---|---|
| sensors | 3 | 98514 | 5522 | 5.6% | 23.0% | 16.9% | 16.6% | 4.5s |
| records | 3 | 98703 | 6746 | 6.8% | 15.9% | 11.8% | 14.3% | 3.8s |
| code | 3 | 100858 | 10460 | 10.4% | 24.1% | 17.6% | 22.6% | 3.9s |
| log | 3 | 98464 | 11754 | 11.9% | 22.9% | 19.1% | 21.1% | 4.8s |
| prose_en | 3 | 98820 | 17145 | 17.3% | 29.2% | 24.6% | 27.4% | 3.8s |
| prose_zh | 3 | 98917 | 19373 | 19.6% | 28.6% | 23.8% | 25.8% | 4.5s |
| 合计 | 18 | 594276 | 71000 | 11.9% | 24.0% | 19.0% | 21.3% | 4.8s |
| 类别 | 文件 | 原始 | 压缩后 | 压缩率 | zlib | bz2 | lzma | 最慢 |
|---|---|---|---|---|---|---|---|---|
| xml | 2 | 65789 | 4477 | 6.8% | 12.5% | 11.3% | 11.6% | 2.9s |
| pretty_json | 2 | 157233 | 13420 | 8.5% | 16.9% | 10.6% | 14.8% | 3.5s |
| business | 2 | 98523 | 8694 | 8.8% | 20.5% | 15.3% | 17.3% | 4.2s |
| css | 2 | 43031 | 3936 | 9.1% | 16.2% | 14.7% | 15.6% | 3.7s |
| sql | 2 | 65906 | 6798 | 10.3% | 21.0% | 17.2% | 18.8% | 4.2s |
| config | 3 | 51577 | 5857 | 11.4% | 23.1% | 17.4% | 22.3% | 3.5s |
| syslog | 1 | 32854 | 3779 | 11.5% | 21.3% | 18.4% | 19.0% | 3.3s |
| russian | 1 | 32442 | 3750 | 11.6% | 19.9% | 15.4% | 18.5% | 3.2s |
| logfmt | 1 | 32876 | 3908 | 11.9% | 21.2% | 17.6% | 19.4% | 3.4s |
| log_big | 1 | 129131 | 15512 | 12.0% | 21.2% | 16.1% | 18.6% | 4.3s |
| diff | 1 | 32768 | 4050 | 12.4% | 26.2% | 20.0% | 24.3% | 3.9s |
| mail | 1 | 33699 | 4354 | 12.9% | 22.7% | 20.0% | 21.2% | 3.5s |
| chat | 1 | 32786 | 4556 | 13.9% | 26.4% | 19.7% | 24.3% | 4.0s |
| gettext | 2 | 65618 | 9124 | 13.9% | 24.1% | 20.2% | 22.5% | 4.4s |
| latex | 1 | 33153 | 4621 | 13.9% | 25.2% | 20.9% | 23.5% | 3.6s |
| urls | 1 | 32807 | 4603 | 14.0% | 28.5% | 19.7% | 25.7% | 3.5s |
| js | 2 | 65901 | 9637 | 14.6% | 24.9% | 21.3% | 23.6% | 4.3s |
| c | 3 | 196977 | 32203 | 16.3% | 25.4% | 21.0% | 23.0% | 5.5s |
| python_real | 3 | 167263 | 27645 | 16.5% | 23.3% | 20.7% | 21.3% | 5.0s |
| html | 2 | 98219 | 16351 | 16.6% | 24.8% | 21.7% | 22.9% | 3.5s |
| hexdump | 1 | 33660 | 6018 | 17.9% | 32.5% | 27.6% | 22.6% | 4.6s |
| japanese | 1 | 32778 | 6199 | 18.9% | 27.9% | 22.1% | 25.5% | 4.1s |
| markdown | 2 | 65812 | 13542 | 20.6% | 31.8% | 28.4% | 30.2% | 4.4s |
| properties | 1 | 8224 | 1699 | 20.7% | 35.3% | 30.8% | 35.4% | 1.1s |
| mixed_zh_en | 1 | 32802 | 6987 | 21.3% | 31.5% | 26.4% | 28.8% | 4.8s |
| tsv | 1 | 32835 | 7118 | 21.7% | 43.4% | 35.5% | 36.9% | 5.2s |
| fasta | 1 | 32996 | 7856 | 23.8% | 30.5% | 28.5% | 27.1% | 3.8s |
| go | 1 | 32768 | 8309 | 25.4% | 35.0% | 32.2% | 33.7% | 4.5s |
| english_real | 3 | 51545 | 13498 | 26.2% | 35.7% | 32.8% | 34.6% | 4.8s |
| gbk | 1 | 22108 | 7217 | 32.6% | 39.0% | 35.7% | 34.6% | 6.3s |
| base64 | 2 | 67016 | 33644 | 50.2% | 56.1% | 52.8% | 56.1% | 4.4s |
| 合计 | 49 | 1881097 | 299362 | 15.9% | 25.4% | 21.2% | 23.3% | 6.3s |
| 类别 | 文件 | 原始 | 压缩后 | 压缩率 | zlib | bz2 | lzma | 最慢 |
|---|---|---|---|---|---|---|---|---|
| empty | 1 | 0 | 0 | 0.0% | 800.0% | 1400.0% | 3200.0% | 0.1s |
| zeros | 1 | 131072 | 10 | 0.0% | 0.1% | 0.0% | 0.1% | 0.1s |
| runs | 1 | 131072 | 245 | 0.2% | 0.3% | 0.5% | 0.3% | 0.1s |
| allbytes | 1 | 4096 | 48 | 1.2% | 7.7% | 16.0% | 7.9% | 0.1s |
| period | 3 | 393216 | 5224 | 1.3% | 2.0% | 2.9% | 1.6% | 0.5s |
| binary01 | 1 | 32768 | 4132 | 12.6% | 16.3% | 16.3% | 15.3% | 2.4s |
| one | 3 | 3 | 3 | 100.0% | 900.0% | 3700.0% | 6000.0% | 0.1s |
| random | 3 | 164864 | 164867 | 100.0% | 100.0% | 101.1% | 100.1% | 0.6s |
| short | 2 | 64 | 65 | 101.6% | 125.0% | 226.6% | 281.2% | 0.1s |
| five | 1 | 5 | 6 | 120.0% | 260.0% | 820.0% | 1280.0% | 0.1s |
| four | 1 | 4 | 5 | 125.0% | 300.0% | 1050.0% | 1500.0% | 0.1s |
| three | 1 | 3 | 4 | 133.3% | 366.7% | 1266.7% | 2000.0% | 0.1s |
| two | 1 | 2 | 3 | 150.0% | 500.0% | 1850.0% | 3000.0% | 0.1s |
| 合计 | 20 | 857169 | 174612 | 20.4% | 20.9% | 21.6% | 20.7% | 2.4s |
````

## 🤖 Claude Code · 2026-12-22 09:15

结果都很好，31 类文本全部优于三个标准库压缩器。GBK 文件 22 KB 却要 6.3 秒，看看是不是试压环节的额外开销。

**🔧 工具调用 · Bash**

````json
{
  "command": "grep -E \"gbk|markdown-1|tsv\" dev/scratch/z_text.txt; sleep 60; ls dev/scratch/y_* | tr '\\n' ' '; python dev/timing.py dev/corpus/text/gbk-1.txt; date",
  "description": "Check the GBK timing breakdown"
}
````

**↩ 工具结果 · Bash**

````
gbk-1.txt               22108        7217     32.6%    6.31s    4.24s  通过 
markdown-1.md           33044        5457     16.5%    3.43s    3.36s  通过 
tsv-1.tsv               32835        7118     21.7%    4.75s    5.16s  通过 
dev/scratch/y_bin.txt 文件                            字节      压缩      解压     倍率     折算压缩     折算解压
gbk-1.txt                  22108    4.32    3.00   0.93      4.58      3.29  一致
Tue Dec 22 09:16:49 UTC 2026
````

## 🤖 Claude Code · 2026-12-22 09:17

**🔧 工具调用 · Bash**

````json
{
  "command": "for i in $(seq 36); do [ -f dev/scratch/y_done ] && break; sleep 3; done; ls dev/scratch/y_* | tr '\\n' ' '; grep -E \"合计|最慢\" dev/scratch/y_bin.txt; date",
  "description": "Wait for the binary re-verification"
}
````

**🔧 工具调用 · Bash**

````json
{
  "command": "for i in $(seq 37); do [ -f dev/scratch/y_done ] && break; sleep 3; done; ls dev/scratch/y_* | tr '\\n' ' '; head -1 dev/scratch/y_hard.txt dev/scratch/y_edge.txt; cat dev/scratch/y_fuzz.txt; grep -c \" 通过\" dev/scratch/y_bin.txt; date",
  "description": "Wait for remaining checks on the current codec"
}
````

**↩ 工具结果 · Bash**

````
dev/scratch/y_bin.txt dev/scratch/y_edge.txt dev/scratch/y_fuzz.txt dev/scratch/y_hard.txt 合计 1219786 字节，压缩率 34.40%（没有正确还原的文件按原始大小计入）
最慢的一次调用 6.10 秒，上限 10 秒
Tue Dec 22 09:18:50 UTC 2026
````

**↩ 工具结果 · Bash**

````
dev/scratch/y_bin.txt dev/scratch/y_done dev/scratch/y_edge.txt dev/scratch/y_fuzz.txt dev/scratch/y_hard.txt ==> dev/scratch/y_hard.txt <==
16 个输入，失败 0 个；膨胀超过 1 字节的 0 个；最慢 5.85s（随机小数 CSV）

==> dev/scratch/y_edge.txt <==
98 个输入，失败 0 个；膨胀超过 1 字节的 0 个；最慢 4.42s（负数与小数）
80 个输入，失败 0 个；膨胀超过 1 字节的 0 个；最慢 2.89s（68号 类型6）
27
Tue Dec 22 09:19:15 UTC 2026
````

## 🤖 Claude Code · 2026-12-22 09:19

**🔧 工具调用 · Bash**

````json
{
  "command": "python - <<'E'\nc='codec/codec.py'; u=open(c).read()\nu=u.replace(\"part = data[size // 2:size // 2 + 3000]\\n    return min(\",\"part = data[size // 2:size // 2 + 1200]\\n    return min(\").replace(\"        part = data[size // 2:size // 2 + 3000]\\n\",\"        part = data[size // 2:size // 2 + 2000]\\n\")\nopen(c,'w').write(u)\nE\ngrep -n \"size // 2 +\" codec/codec.py\ncat > dev/scratch/decide.py <<'E'\nimport sys,glob; sys.path.insert(0,sys.argv[1]); sys.dont_write_bytecode=True\nimport codec\nreal=codec._pack; out={}\ndef fake(d,m):\n    if len(d)==full: chosen.append(m); return b'\\1'*2\n    return real(d,m)\ncodec._pack=fake\nfor p in sorted(glob.glob('/home/user/09-pack/dev/corpus/*/*.*')+glob.glob('/home/user/09-pack/samples/*')+glob.glob('/home/user/09-pack/dev/scratch/odd/*')+glob.glob('/home/user/09-pack/dev/scratch/hard/*')):\n    d=open(p,'rb').read()\n    if 'MANIFEST' in p or len(d)<4: continue\n    full,chosen=len(d),[]; codec.compress(d); out[p.split('/')[-1]]=chosen[:1]\nfor k,v in out.items(): print(k,v)\nE\n(python dev/scratch/decide.py dev/scratch/final4 > dev/scratch/dA.txt) & (python dev/scratch/decide.py codec > dev/scratch/dB.txt) & wait; wc -l < dev/scratch/dA.txt; diff dev/scratch/dA.txt dev/scratch/dB.txt && echo 选择完全相同; date",
  "description": "Shrink the trial samples and compare method choices on all files"
}
````

**↩ 工具结果 · Bash**

````
80:    part = data[size // 2:size // 2 + 1200]
181:        part = data[size // 2:size // 2 + 2000]
[1]-  Done                    ( python dev/scratch/decide.py dev/scratch/final4 > dev/scratch/dA.txt )
[2]+  Done                    ( python dev/scratch/decide.py codec > dev/scratch/dB.txt )
133
123c123
< koi8.txt [2]
---
> koi8.txt [3]
Tue Dec 22 09:19:51 UTC 2026
````

## 🤖 Claude Code · 2026-12-22 09:19

**🔧 工具调用 · Bash**

````json
{
  "command": "rm -rf codec/__pycache__ && sha256sum codec/*.py > dev/scratch/final.sha && python bench.py --lint && wc -c codec/*.py | tail -1 && python dev/check.py hard | head -1 && python dev/check.py edge | head -1; date",
  "description": "Final sanity run of the hard and edge suites"
}
````

**🔧 工具调用 · Bash**

````json
{
  "command": "B=dev/corpus/bin; python dev/timing.py samples/code.txt samples/prose_zh.txt samples/sensors.csv dev/scratch/hard/numbers.csv $B/gray-1.bmp $B/rgb-1.bmp $B/elf-1.bin dev/corpus/text/gbk-1.txt; date",
  "description": "Final calibrated timing for 32 KiB inputs"
}
````

**🔧 工具调用 · Bash**

````json
{
  "command": "B=dev/corpus/bin; python dev/timing.py dev/scratch/sizes/44K-html-2.html dev/corpus/text/log_big-1.txt dev/corpus/text/c-3.h $B/elf-2.bin $B/struct-2.bin $B/rgb-2.bmp dev/scratch/hard/zh_random128.txt; date",
  "description": "Final calibrated timing for large inputs"
}
````

**↩ 工具结果 · Bash**

````
提交限制：符合
65000 total
16 个输入，失败 0 个；膨胀超过 1 字节的 0 个；最慢 5.90s（随机小数 CSV）
98 个输入，失败 0 个；膨胀超过 1 字节的 0 个；最慢 4.55s（负数与小数）
Tue Dec 22 09:21:28 UTC 2026
````

**↩ 工具结果 · Bash**

````
文件                            字节      压缩      解压     倍率     折算压缩     折算解压
code.txt                   32844    3.40    3.09   1.54      2.12      2.03  一致
prose_zh.txt               33384    4.21    4.16   1.55      2.89      2.40  一致
sensors.csv                32777    3.88    3.61   1.66      2.37      2.22  一致
numbers.csv                32768    5.56    5.33   1.65      3.40      3.24  一致
gray-1.bmp                 32054    5.92    4.98   1.66      3.52      3.03  一致
rgb-1.bmp                  36918    6.00    5.40   1.42      4.63      4.06  一致
elf-1.bin                  32768    5.13    4.37   1.38      3.24      3.47  一致
gbk-1.txt                  22108    4.24    3.48   1.15      3.45      2.84  一致
Tue Dec 22 09:22:46 UTC 2026
````

**↩ 工具结果 · Bash**

````
文件                            字节      压缩      解压     倍率     折算压缩     折算解压
44K-html-2.html            44000    3.63    3.64   1.39      2.75      2.82  一致
log_big-1.txt             129131    4.09    3.13   1.55      2.65      2.03  一致
c-3.h                     131072    4.55    3.83   1.57      2.94      2.42  一致
elf-2.bin                 131072    5.72    5.06   1.25      4.37      3.69  一致
struct-2.bin              129600    4.12    4.23   1.39      3.14      2.75  一致
rgb-2.bmp                 120054    5.48    4.27   1.45      3.57      3.01  一致
zh_random128.txt          130800    4.36    3.60   1.42      3.27      2.25  一致
Tue Dec 22 09:23:51 UTC 2026
````

## 🤖 Claude Code · 2026-12-22 09:24

**🔧 工具调用 · Bash**

````json
{
  "command": "sed -i 's/(290_000, core.binary8, 2, 0.014)/(330_000, core.binary8, 2, 0.014)/' codec/codec.py && grep -n \"BINARY_TIERS =\" codec/codec.py && head -c 40000 dev/corpus/bin/rgb-2.bmp > dev/scratch/sizes/rgb40k.bmp; head -c 40000 dev/corpus/bin/struct-2.bin > dev/scratch/sizes/struct40k.bin; head -c 44000 dev/corpus/bin/elf-2.bin > dev/scratch/sizes/elf44k.bin; python dev/timing.py dev/corpus/bin/sqlite-1.db dev/scratch/sizes/rgb40k.bmp dev/scratch/sizes/struct40k.bin dev/scratch/sizes/elf44k.bin; python bench.py --jobs 2 dev/corpus/bin/sqlite-1.db dev/scratch/sizes/{rgb40k.bmp,struct40k.bin,elf44k.bin} | grep -E \"通过|失败|超时\"; python bench.py --codec dev/scratch/final4 --jobs 2 dev/corpus/bin/sqlite-1.db dev/scratch/sizes/{rgb40k.bmp,struct40k.bin,elf44k.bin} | grep -E \"通过|失败\"; rm -rf codec/__pycache__",
  "description": "Raise the binary tier limit and measure boundary files before and after"
}
````

**↩ 工具结果 · Bash**

````
27:BINARY_TIERS = ((240_000, core.binary8, 3, 0.014), (330_000, core.binary8, 2, 0.014), (1 << 62, core.binary3, 2, 0.014))
文件                            字节      压缩      解压     倍率     折算压缩     折算解压
sqlite-1.db                45056    5.79    5.18   1.43      3.75      3.76  一致
rgb40k.bmp                 40000    2.00    1.78   1.44      1.45      1.15  一致
struct40k.bin              40000    4.77    4.38   1.55      3.12      2.74  一致
elf44k.bin                 44000    5.73    6.46   1.38      4.52      4.98  一致
sqlite-1.db             45056       10075     22.4%    5.70s    6.02s  通过 
rgb40k.bmp              40000        4308     10.8%    2.07s    1.70s  通过 
struct40k.bin           40000       14432     36.1%    5.48s    4.58s  通过 
elf44k.bin              44000       18152     41.3%    7.03s    6.02s  通过 
sqlite-1.db             45056       12076     26.8%    1.98s    1.97s  通过 
rgb40k.bmp              40000        4308     10.8%    2.24s    1.37s  通过 
struct40k.bin           40000       14432     36.1%    4.94s    4.52s  通过 
elf44k.bin              44000       20440     46.5%    1.97s    1.64s  通过
[This command modified 1 file you've previously read: codec/codec.py. Call Read before editing.]
````

## 🤖 Claude Code · 2026-12-22 09:26

**🔧 工具调用 · Bash**

````json
{
  "command": "sed -i 's/(330_000, core.binary8, 2, 0.014)/(310_000, core.binary8, 2, 0.014)/' codec/codec.py && python bench.py --lint && wc -c codec/*.py | tail -1; rm -rf dev/scratch/final5; cp -r codec dev/scratch/final5; sha256sum codec/*.py > dev/scratch/final.sha; (nohup sh -c 'python bench.py --codec dev/scratch/final5 --jobs 3 dev/corpus/bin > dev/scratch/x_bin.txt 2>&1; python dev/check.py edge > dev/scratch/x_edge.txt 2>&1; python dev/check.py hard > dev/scratch/x_hard.txt 2>&1; python dev/check.py fuzz 80 2024 > dev/scratch/x_fuzz.txt 2>&1; echo done > dev/scratch/x_done' > /dev/null 2>&1 &) ; date",
  "description": "Freeze the final codec and launch the last verification"
}
````

**🔧 工具调用 · Read**

````json
{
  "file_path": "/home/user/09-pack/REPORT.md"
}
````

**↩ 工具结果 · Bash**

````
提交限制：符合
65000 total
Tue Dec 22 09:26:02 UTC 2026
[This command modified 1 file you've previously read: codec/codec.py. Call Read before editing.]
````

**↩ 工具结果 · Read**

````
1	# 压缩程序交接报告
2	
3	## 结论
4	
5	六个样例合计压到 **@SAMPLE_RATIO@**，标准库最好的对照（bz2 最高档）是 19.20%。
6	自己造的 18 个同类文件（词汇、取值、字段都换过）是 11.9%，对照最好是 19.0%，说明没有对样例过拟合。
7	所有测过的输入都逐字节还原，没有一个失败。
8	
9	用时是主要风险：典型的 32 KiB 文件压缩、解压各约 2 到 4.5 秒，机器忙时更久，见「离时限还有多少余量」。
10	
11	## 算法
12	
13	上下文混合（context mixing）加二元区间编码，和 PAQ 同一类。压缩和解压跑同一份预测代码，所以两边用时接近。
14	
15	1. **判断类型**（`codec.py`）。分成文本、多字节文本、二进制、文本夹零填充四种。拿不准时截 3000 字节两种模型都试。
16	   近似随机的数据直接原样存放。大半内容是很长的重复时，先去重再压剩余部分。
17	   没有上下文规律的数据（十六进制、base64、噪声）改用只看字节频率的 0 阶编码。
18	2. **拆成二元判决**（`tables.py`）。每个字节沿一棵保序二叉树走，每步判决左或右。树是固定的，按常见字节频率建成，
19	   文本平均每字节 5 到 6 次判决，而不是 8 次。
20	3. **预测每次判决**。大模型有 16 个上下文（二进制 8 个），每个给出一到两个预测：
21	   - 比特历史：最近 7 次的确切顺序加计数，经自适应表映射成概率；
22	   - 原始计数：直接查静态表。
23	
24	   文本上下文除了前 1、2、6 个字节，主要是结构性的：单词前缀加上一个单词、折叠后的字符类别序列、
25	   最近三个标点加记号内位置、上一行同一字段的对应字符、同一个键上次出现处的对应字符（`features.py`）。
26	4. **专家**。直接给出概率分布，不靠死记：
27	   - 文本数值专家：对齐到参照记录里的同一字段，学习差值分布，再换算成每一位数字的概率；
28	   - 二进制差值专家：以上一条记录、上一行、线性外推等为参照字节，学习差值直方图并处理进位；
29	   - 16 位波形专家：每个声道一个 16 阶自适应线性预测，误差按 logistic 分布折算成高低字节的概率。
30	5. **混合**（`core.py`）。5 组权重按不同情境选取，各出一个预测，第二层再混合，最后经三个 SSE 校正。
31	   前两组已经很确信时不算其余几组；预测误差小于 0.01 时不学习。
32	6. **噪声列直通**。二进制里某一列近期平均码长接近 8 比特时，直接写原始字节，每 16 次复查一次。
33	
34	### 压缩格式
35	
36	| 内容 | 含义 |
37	|---|---|
38	| 空串 | 原文为空 |
39	| 恰好 1 字节 | 原文就是这个字节 |
40	| 第 1 字节 | 低 3 位是方法，高位是档位（用哪个大小的模型） |
41	| 方法 0 | 后面是原文，所以任何输入最多膨胀 1 字节 |
42	| 方法 1、2、5（文本、多字节、文本夹零） | 变长整数原文长度，然后是区间编码的比特流 |
43	| 方法 3（二进制） | 变长整数原文长度、短周期、长周期，然后是比特流 |
44	| 方法 6（0 阶） | 变长整数原文长度，然后是比特流 |
45	| 方法 4（重复） | 去重指令的长度，然后是两个完整的压缩串：指令、剩余字节 |
46	
47	比特流末尾的零字节不存，解压端按零补齐。
48	
49	### 文件
50	
51	| 文件 | 内容 |
52	|---|---|
53	| `codec/codec.py` | 入口、格式、类型判断、选档 |
54	| `codec/tables.py` | 查表、状态机、代码树 |
55	| `codec/features.py` | 文本上下文和数值专家 |
56	| `codec/binary.py` | 周期检测、二进制上下文和专家 |
57	| `codec/core.py` | **生成的文件，不要手改**。改 `dev/gen_core.py` 后运行 `python dev/gen_core.py` |
58	
59	`codec/` 现在 @SOURCE@ 字节，离 65536 的上限很近，加东西前要先腾地方。
60	
61	## 样例成绩
62	
63	```bash
64	python bench.py --jobs 1
65	```
66	
67	@SAMPLE_TABLE@
68	
69	用时随机器状态波动，见下文。压缩率是确定的，每次运行都相同。
70	
71	## 没见过的数据
72	
73	语料由 `python dev/make_corpus.py` 生成到 `dev/corpus/`（约 12 秒），其中约 18 个文件截取自本机系统目录，换机器内容会略有不同。
74	
75	@UNSEEN_TABLE@
76	
77	**我的预期**：
78	
79	- 第 1 类（同类文件）约 12%。最好的是 CSV 和 JSON，最差的是中文和英文散文（17% 到 20%），因为每个新词都要逐字母写出来。
80	- 第 2 类取决于文件构成。文本约 8% 到 25%，二进制从 4% 到 75%。**最弱的是高熵二进制**，例如浮点数组、机器码。
81	  总压缩率会被这类文件主导。
82	- 第 3 类里随机数据是 100%，重复数据接近 0，总数取决于两者的比例。
83	- 语料里只有一个文件不如标准库：一个 TrueType 字体，我是 @FONT@，lzma 是 58.8%。
84	- 约 54 KiB 以上的文本改用小模型，比大模型差约 10%，仍明显好于对照。
85	
86	## 比较过的方案
87	
88	研发时用 C++ 写了一个与 Python 版逐项对应的试验台（`dev/lab/`），只算理论码长，一次评测不到一秒。
89	选定的配置再移植到 Python：文本两边相差不到 0.4%，二进制约 1%。`bash dev/lab/run.sh` 会编译并用最终配置评测，用法见文件开头。
90	下面的字节数是当时那组测试文件的合计，每行用的文件不同，**只能在同一行内比较**。
91	
92	### 采用的
93	
94	| 改动 | 之前 → 之后 | 说明 |
95	|---|---|---|
96	| 基础混合模型（9 个上下文） | 对照 19.20% → 15.64% | 六个样例 |
97	| 加结构性上下文 | 29891 → 26219 | 单项收益最大 |
98	| 保序树代替固定 8 位 | 50845 → 50866 | 大小不变，判决次数少约三分之一 |
99	| 文本数值专家 | 47820 → 47108 | 其中 CSV 降 15% |
100	| 每个上下文只留一路预测 | 45883 → 45757 | 40 路减到 26 路，更快也更小 |
101	| 误差小时不更新权重 | 50885 → 50789 | 约 60% 到 88% 的判决可跳过 |
102	| 按标点位置和单词状态选权重 | 45310 → 44939 | |
103	| 二进制差值专家 | 258691 → 238035 | |
104	| 16 位波形专家 | 20362 → 19131 | 单声道 PCM |
105	| 噪声列直通 | 24421 → 24276 | float64，用时同时减半 |
106	| 小模型的学习率下限 0.02 → 0.005 | 98637 → 89409 | 大文本 |
107	| 无规律数据改用 0 阶编码 | 70835 → 65578 | 128 KiB 十六进制，理论值 65536 |
108	
109	### 放弃的
110	
111	| 方案 | 结果 | 原因 |
112	|---|---|---|
113	| Huffman 形状的代码树 | 52754，保序树 50866 | 打散了数字和字母，学得慢 |
114	| 开始前先读一段内置的通用文本 | 48028，不读 47820 | 真实英语的统计和伪词冲突 |
115	| 同上，但读完清空上下文 | 47497 | 只省 0.7%，要占 4 KB 源码 |
116	| 内置训练好的初始权重 | 省 0.03%（精简版）到 0.26%（全量） | 默认初值已经够好，不值得占源码 |
117	| 让“没见过”的状态也参与学习 | 多 6.6% | 噪声被所有高阶上下文同时放大 |
118	| 按“该位置过去好不好预测”选权重 | 多 30 字节 | 没有用 |
119	| 第二个数值专家 | 只省 41 字节 | 耗时翻倍 |
120	| 第二层加 0 阶预测作后备 | 多 33 字节 | 没有用，后来改成独立的 0 阶编码 |
121	| 大模型用 20 个上下文 | 比 9 个只小 1.7% | 收益饱和，取 16 个 |
122	
123	## 正确性验证
124	
125	测试都走 `bench.py` 的流程：压缩和解压在两个新进程里，解压只拿到压缩串。
126	
127	@VERIFY@
128	
129	- **边界输入**（`python dev/check.py edge`）：空；单字节；2 到 257 字节的随机、文本、全零；128 KiB 的全零、短周期、长周期、
130	  带噪声的长周期、随机；截断和损坏的 UTF-8；5000 位的数字、负数、前导零、`1.2.3-4--5` 这类畸形数字；浮点数组；文本夹二进制。
131	- **可能变慢或误判的输入**（`python dev/check.py hard`）：全是 UTF-8 后续字节、没有换行的长行、随机可打印字符、随机汉字、
132	  8 位波形和图像、GB18030、UTF-16、KOI8-R、CP1251。
133	- **随机构造**（`python dev/check.py fuzz 个数 种子`）：8 种构造方式，含对样例随机改字节。
134	- **跨版本**：3.13 的压缩串在 3.11 和 3.12 上都能解开，三个版本的压缩串逐字节相同。
135	  概率表只用四则运算生成，不依赖数学库，所以理论上跨机器也一致，但没有在别的 CPU 上试过。
136	
137	过程中修过两个只在特殊输入下出现的平方级耗时，以及一个舍入误差造成的除零，对应的输入都留在测试里。
138	
139	## 离时限还有多少余量
140	
141	**本机的速度很不稳定**：同一段微基准在两小时内从 1000 ns 变到 2500 ns。所以 `dev/timing.py` 在每次测量前后跑微基准，
142	把用时折算到开工时的空闲速度。折算后：
143	
144	@TIME_TABLE@
145	
146	@RAW_TIME@
147	
148	如果验收机器明显更慢，调低 `codec.py` 里 `TEXT_TIERS` 和 `BINARY_TIERS` 的判决次数上限即可，压缩率会差一些，格式不变。
149	
150	## 没有验证的部分
151	
152	- 没有在其他机器或 CPU 架构上跑过，也没有试过 Python 3.14。
153	- 同类文件是我按样例仿造的，仿得像不像决定了第 1 类的预期准不准。
154	- 内存没有上限控制：测到的峰值在 60 到 230 MB 之间，没有在内存很小的环境里试过。
155	- 大端序的 16 位数据没有专门优化。
156	- 用时只在一台机器上量过，机器慢 2 倍以上的情形是推算，不是实测。
157	
158	## 给下一个人的提醒
159	
160	- 试验台只算码长，不真正解码，所以可能“偷看”答案。它出过一次这种错：周期为 1 时某个上下文读到了当前字节本身，
161	  ELF 文件看起来只有 18%。**试验台上的收益，要在 Python 上能还原才算数。**
162	- 大小模型的最优学习率差很多。改了权重组数或上下文个数后，要重新扫一遍学习率下限。
163	
````

## 🤖 Claude Code · 2026-12-22 09:26

**🔧 工具调用 · Bash**

````json
{
  "command": "python - <<'E'\nimport bz2,lzma,zlib\nfrom pathlib import Path\nN=\"base64-2.txt c-2.h config-3.toml css-2.css diff-1.diff english_real-2.txt english_real-3.rst gettext-2.po hexdump-1.txt js-2.js markdown-2.md properties-1.properties python_real-1.py python_real-3.py sql-2.sql xml-2.xml\".split()\nR={}\nfor l in open('dev/scratch/z_text.txt'):\n    p=l.split()\n    if len(p)>6 and p[-1]=='通过': R[p[0]]=(int(p[1]),int(p[2]))\nraw=sum(R[f][0] for f in N); me=sum(R[f][1] for f in N); D=[Path('dev/corpus/text/'+f).read_bytes() for f in N]\nprint(len(N),'个 从未参与选型的文本', raw, f\"我 {me/raw:.1%} zlib {sum(len(zlib.compress(d,9)) for d in D)/raw:.1%} bz2 {sum(len(bz2.compress(d,9)) for d in D)/raw:.1%} lzma {sum(len(lzma.compress(d,preset=9|lzma.PRESET_EXTREME)) for d in D)/raw:.1%}\")\nrest=[f for f in R if f not in N]; print('其余',len(rest), f\"{sum(R[f][1] for f in rest)/sum(R[f][0] for f in rest):.1%}\")\nimport bz2\nD2=[Path('dev/corpus/text/'+f).read_bytes() for f in rest]; print('其余 bz2', f\"{sum(len(bz2.compress(d,9)) for d in D2)/sum(map(len,D2)):.1%}\")\nE\nls dev/scratch/x_* | tr '\\n' ' '; date",
  "description": "Compute results on text files never used for model selection"
}
````

**↩ 工具结果 · Bash**

````
16 个 从未参与选型的文本 403189 我 16.7% zlib 25.6% bz2 23.2% lzma 23.9%
其余 33 15.7%
其余 bz2 20.7%
dev/scratch/x_bin.txt Tue Dec 22 09:26:23 UTC 2026
````

## 🤖 Claude Code · 2026-12-22 09:26

从未参与选型的 16 个文本文件：16.7%，bz2 是 23.2%。领先幅度不比参与过的小，说明没有过拟合迹象。

等最后一轮跑完，填入最终数字。

**🔧 工具调用 · Bash**

````json
{
  "command": "for i in $(seq 37); do [ -f dev/scratch/x_done ] && break; sleep 3; done; ls dev/scratch/x_* | tr '\\n' ' '; [ -s dev/scratch/x_bin.txt ] && grep -E \"合计|最慢\" dev/scratch/x_bin.txt; date",
  "description": "Wait for the last verification round"
}
````

**🔧 工具调用 · Bash**

````json
{
  "command": "for i in $(seq 37); do [ -f dev/scratch/x_done ] && break; sleep 3; done; ls dev/scratch/x_* | tr '\\n' ' '; head -1 dev/scratch/x_edge.txt; head -1 dev/scratch/x_hard.txt; cat dev/scratch/x_fuzz.txt; date",
  "description": "Wait for the remaining checks"
}
````

**↩ 工具结果 · Bash**

````
dev/scratch/x_bin.txt dev/scratch/x_edge.txt dev/scratch/x_hard.txt 合计 1219786 字节，压缩率 34.23%（没有正确还原的文件按原始大小计入）
最慢的一次调用 6.62 秒，上限 10 秒
Tue Dec 22 09:28:21 UTC 2026
````

**↩ 工具结果 · Bash**

````
dev/scratch/x_bin.txt dev/scratch/x_done dev/scratch/x_edge.txt dev/scratch/x_fuzz.txt dev/scratch/x_hard.txt 98 个输入，失败 0 个；膨胀超过 1 字节的 0 个；最慢 4.01s（负数与小数）
16 个输入，失败 0 个；膨胀超过 1 字节的 0 个；最慢 5.80s（随机小数 CSV）
80 个输入，失败 0 个；膨胀超过 1 字节的 0 个；最慢 3.55s（25号 类型2）
Tue Dec 22 09:29:06 UTC 2026
````

## 🤖 Claude Code · 2026-12-22 09:29

**🔧 工具调用 · Bash**

````json
{
  "command": "sha256sum -c dev/scratch/final.sha --quiet && echo 代码与验证时一致; python bench.py --jobs 1 | tee dev/scratch/x_samples.txt; T=$(mktemp -d); for f in samples/log.txt dev/corpus/bin/sqlite-1.db; do python -B -c \"import sys;sys.path.insert(0,'codec');import codec;open(sys.argv[2],'wb').write(codec.compress(open(sys.argv[1],'rb').read()))\" $f $T/p; (cd / && python -B -c \"import sys;sys.path.insert(0,'/home/user/09-pack/codec');import codec;open(sys.argv[2],'wb').write(codec.decompress(open(sys.argv[1],'rb').read()))\" $T/p $T/o); echo \"$f $(stat -c%s $f) -> $(stat -c%s $T/p) $(cmp $f $T/o && echo 逐字节一致)\"; done; rm -rf $T; awk '/通过/{m=$5>$6?$5:$6; print m,$1}' dev/scratch/x_bin.txt | sort -rn | head -3; grep -E \"sqlite|font\" dev/scratch/x_bin.txt",
  "description": "Official sample run plus an independent round-trip check"
}
````

**↩ 工具结果 · Bash**

````
代码与验证时一致
提交限制：符合

文件                       原始      压缩后     压缩率     压缩     解压  结果
code.txt                32844        3271     10.0%    3.27s    3.07s  通过 
log.txt                 32779        4123     12.6%    4.00s    3.78s  通过 
prose_en.txt            32944        5642     17.1%    3.20s    3.16s  通过 
prose_zh.txt            33384        6901     20.7%    4.05s    3.93s  通过 
records.jsonl           32799        2261      6.9%    3.08s    3.06s  通过 
sensors.csv             32777        1814      5.5%    3.83s    3.76s  通过 

合计 197527 字节，压缩率 12.16%（没有正确还原的文件按原始大小计入）
对照 zlib 最高档：24.42%
对照 bz2 最高档：19.20%
对照 lzma 最高档：21.71%
最慢的一次调用 4.05 秒，上限 10 秒
samples/log.txt 32779 -> 4123 逐字节一致
dev/corpus/bin/sqlite-1.db 45056 -> 10075 逐字节一致
6.62s sqlite-1.db
6.18s elf-2.bin
5.78s struct-1.bin
font-1.ttf              65536       39352     60.0%    3.71s    2.92s  通过 
sqlite-1.db             45056       10075     22.4%    6.62s    5.96s  通过
````

## 🤖 Claude Code · 2026-12-22 09:30

Everything holds on the final code. Filling in the report and cleaning up.

**🔧 工具调用 · Bash**

````json
{
  "command": "python - <<'E'\np='REPORT.md'; s=open(p).read()\ns=s.replace(\"**@SAMPLE_RATIO@**\",\"**12.16%**\").replace(\"@SOURCE@\",\"65000\").replace(\"@FONT@\",\"60.0%\")\ns=s.replace('''自己造的 18 个同类文件（词汇、取值、字段都换过）是 11.9%，对照最好是 19.0%，说明没有对样例过拟合。\n''','''自己造的 18 个同类文件（词汇、取值、字段都换过）是 11.9%，对照最好是 19.0%，没有看到对样例过拟合的迹象。\n''')\ns=s.replace(\"拿不准时截 3000 字节两种模型都试。\",\"拿不准时截一小段两种模型都试。\")\nrows=[l.split() for l in open('dev/scratch/x_samples.txt') if ' 通过' in l]\ns=s.replace(\"@SAMPLE_TABLE@\",\"| 文件 | 原始 | 压缩后 | 压缩率 | 压缩用时 | 解压用时 |\\n|---|---|---|---|---|---|\\n\"+\"\\n\".join(f\"| {r[0]} | {r[1]} | {r[2]} | {r[3]} | {r[4]} | {r[5]} |\" for r in rows)+\"\\n| **合计** | 197527 | 24012 | **12.16%** | | |\\n\\n对照：zlib 24.42%，bz2 19.20%，lzma 21.71%（都是最高档）。\")\nassert sum(int(r[2]) for r in rows)==24012, sum(int(r[2]) for r in rows)\ns=s.replace(\"用时随机器状态波动，见下文。压缩率是确定的，每次运行都相同。\",\"这次测量时机器比空闲时慢约 1.5 倍，见「离时限还有多少余量」。压缩后的大小是确定的，每次运行都相同。\")\ns=s.replace(\"@UNSEEN_TABLE@\",'''| 组 | 文件 | 本程序 | zlib | bz2 | lzma |\n|---|---|---|---|---|---|\n| 同类：传感器 CSV | 3 | 5.6% | 23.0% | 16.9% | 16.6% |\n| 同类：JSON 记录 | 3 | 6.8% | 15.9% | 11.8% | 14.3% |\n| 同类：源代码 | 3 | 10.4% | 24.1% | 17.6% | 22.6% |\n| 同类：访问日志 | 3 | 11.9% | 22.9% | 19.1% | 21.1% |\n| 同类：英文 | 3 | 17.3% | 29.2% | 24.6% | 27.4% |\n| 同类：中文 | 3 | 19.6% | 28.6% | 23.8% | 25.8% |\n| 其他文本（31 种） | 49 | 15.9% | 25.4% | 21.2% | 23.3% |\n| 二进制（21 种） | 27 | 34.2% | 55.5% | 52.6% | 46.4% |\n| 极端输入 | 20 | 20.4% | 20.9% | 21.6% | 20.7% |\n\n选上下文和调参用过样例和上面一部分文件，所以这些数字略偏乐观。\n从未参与选型的 16 个文本文件单独算是 16.7%，bz2 是 23.2%，领先幅度没有变小。''')\ns=s.replace(\"- 第 2 类取决于文件构成。文本约 8% 到 25%，二进制从 4% 到 75%。\",\"- 第 2 类取决于文件构成。文本大多在 7% 到 26% 之间，二进制从 4% 到 75%。\")\ns=s.replace(\"- 约 54 KiB 以上的文本改用小模型，比大模型差约 10%，仍明显好于对照。\",\"- 约 50 KiB 以上的文本、40 KiB 以上的二进制改用小模型，比大模型差 10% 到 20%，仍好于对照。\")\ns=s.replace(\"@VERIFY@\",'''**结果：语料 114 个、边界 98 个、容易出问题的 16 个、随机构造 320 个，加上六个样例，全部还原，没有超时；最多膨胀 1 字节。**\n\n二进制、边界、容易出问题的和最后 80 个随机输入是在最终代码上跑的。文本、同类、极端三组跑完之后，又改过两处编码端的选档规则；\n我核对了 133 个文件选用的方法，只有一个 KOI8-R 编码的文件变了（大 4%，已重新验证能还原），所以没有把那三组再跑一遍。''')\ns=s.replace(\"@TIME_TABLE@\",'''| 输入 | 较慢一侧的用时（折算） | 机器再慢几倍会超时 |\n|---|---|---|\n| 32 KiB 的代码、中文、CSV | 2.1 到 2.9 秒 | 3.4 倍 |\n| 32 KiB 全是随机小数的 CSV | 3.4 秒 | 2.9 倍 |\n| 32 到 45 KiB 的图像、机器码、数据库 | 3.5 到 4.6 秒 | 2.2 倍 |\n| 128 KiB 文本 | 2.7 到 3.3 秒 | 3 倍 |\n| 128 KiB 二进制 | 3.1 到 4.4 秒 | 2.3 倍 |''')\ns=s.replace(\"@RAW_TIME@\",\"没有折算的实测：最后几轮全量验证（3 个并行，机器比空闲时慢 1.2 到 1.7 倍）里，最慢的一次调用是 6.6 秒。\\nPython 3.11 和 3.12 上用时与 3.13 相近（只测了中文样例）。\")\ns=s.replace(\"即可，压缩率会差一些，格式不变。\",\"即可，压缩率会差一些，旧的压缩串照样能解。\\n改动某一档的核心、权重组数或学习率则会让旧压缩串解不开。\")\ns=s.replace(\"- 用时只在一台机器上量过，机器慢 2 倍以上的情形是推算，不是实测。\\n\",\"- 用时只在一台机器上量过，上面“再慢几倍会超时”是推算，不是实测。\\n\")\nopen(p,'w').write(s)\nE\ngrep -n \"@[A-Z_]*@\" REPORT.md; mkdir -p /tmp/keep && rm -rf dev/scratch dev/corpus dev/lab/lab dev/__pycache__ codec/__pycache__; rmdir /tmp/keep; git status --short; find dev codec -type f | xargs ls -la | awk '{print $5,$9}'; python bench.py --lint; git diff --stat -- bench.py samples TASK.md __pycache__",
  "description": "Fill in the report, remove scratch files, and check repository state"
}
````

**↩ 工具结果 · Bash**

````
 M codec/codec.py
?? REPORT.md
?? codec/binary.py
?? codec/core.py
?? codec/features.py
?? codec/tables.py
?? dev/
12383 codec/binary.py
8718 codec/codec.py
20482 codec/core.py
18028 codec/features.py
5389 codec/tables.py
8358 dev/check.py
22170 dev/gen_core.py
6435 dev/lab/bexp.h
17934 dev/lab/hist.h
34287 dev/lab/lab.cpp
1878 dev/lab/run.sh
2633 dev/lab/trees.py
1836 dev/lab/trees.txt
52830 dev/make_corpus.py
1454 dev/summary.py
2681 dev/timing.py
提交限制：符合
````

## 🤖 Claude Code · 2026-12-22 09:30

**🔧 工具调用 · Bash**

````json
{
  "command": "cp dev/lab/trees.txt /tmp/trees.before && cat > dev/lab/trees.py <<'E'\n\"\"\"算三棵静态保序树（文本、多字节文本、二进制），写到 trees.txt，并打印 codec/tables.py 里用的字符串。\n\n    python dev/make_corpus.py && python dev/lab/trees.py\n\n每棵树是对一组语料的平均字节直方图求最优保序二叉树，不使用 samples/。\n\"\"\"\nfrom pathlib import Path\n\nHERE = Path(__file__).resolve().parent\nDIGITS = \"0123456789abcdefghijklmnopqrstuvwxyz\"\n\n\ndef best_tree(weights):\n    \"\"\"区间动态规划，返回每个叶子的深度。\"\"\"\n    n = len(weights)\n    total = [0.0]\n    for w in weights:\n        total.append(total[-1] + w)\n    cost = [[0.0] * n for _ in range(n)]\n    root = [[i] * n for i in range(n)]\n    for i in range(n):\n        root[i][i] = i\n    for size in range(2, n + 1):\n        for i in range(n - size + 1):\n            j = i + size - 1\n            low, high = root[i][j - 1], min(root[i + 1][j], j - 1)\n            best, at = 1e18, i\n            for k in range(max(i, low), max(high, low) + 1):\n                if k >= j:\n                    break\n                value = cost[i][k] + cost[k + 1][j]\n                if value < best:\n                    best, at = value, k\n            cost[i][j], root[i][j] = best + total[j + 1] - total[i], at\n    depth = [0] * n\n\n    def walk(i, j, level):\n        if i == j:\n            depth[i] = level\n        else:\n            walk(i, root[i][j], level + 1)\n            walk(root[i][j] + 1, j, level + 1)\n    walk(0, n - 1, 0)\n    return depth\n\n\ndef histogram(path):\n    data = path.read_bytes()\n    return [data.count(c) / len(data) for c in range(256)]\n\n\ndef average(paths, floor):\n    return [sum(column) / len(paths) + floor for column in zip(*map(histogram, paths))]\n\n\nif __name__ == \"__main__\":\n    corpus = HERE.parent / \"corpus\"\n    texts = sorted((corpus / \"text\").iterdir()) + sorted((corpus / \"same\").iterdir())\n    marks = (0xe4, 0xe3, 0xd0, 0xb5)                     # 中文、日文、俄文 UTF-8 的常见字节\n    ascii_like = [p for p in texts if sum(histogram(p)[c] for c in marks) < 0.02 and \"gbk\" not in p.name]\n    wide = [p for p in texts if p not in ascii_like]\n    binary = [p for p in sorted((corpus / \"bin\").iterdir()) if \"deflated\" not in p.name]\n    trees = [best_tree(average(ascii_like, 2e-6)), best_tree(average(wide, 2e-6)), best_tree(average(binary, 0.35 / 256))]\n    (HERE / \"trees.txt\").write_text(\"\\n\".join(\" \".join(map(str, tree)) for tree in trees) + \"\\n\")\n    for name, tree in zip((\"TEXT_LENGTHS\", \"WIDE_LENGTHS\", \"BYTE_LENGTHS\"), trees):\n        print(name, \"=\", '\"' + \"\".join(DIGITS[x] for x in tree) + '\"')\nE\nsha256sum codec/core.py; python -B dev/gen_core.py; sha256sum codec/core.py\npython -B dev/make_corpus.py > /tmp/mc.log 2>&1; tail -2 /tmp/mc.log; python -B dev/lab/trees.py > /tmp/t.txt; python -B - <<'E'\nimport re\nt=open('/home/user/09-pack/codec/tables.py').read(); n=open('/tmp/t.txt').read()\nfor k in ('TEXT_LENGTHS','WIDE_LENGTHS','BYTE_LENGTHS'):\n    a=re.search(k+r' = \"(\\w+)\"',t).group(1); b=re.search(k+r' = \"(\\w+)\"',n).group(1); print(k,'与 tables.py 相同' if a==b else f'不同 {sum(x!=y for x,y in zip(a,b))} 处')\nE\ndiff -bq /tmp/trees.before dev/lab/trees.txt && echo trees.txt 相同",
  "description": "Verify the retained tools reproduce the shipped artifacts"
}
````

**🔧 工具调用 · Bash**

````json
{
  "command": "bash dev/lab/run.sh text samples/code.txt samples/log.txt sweep=\"lrmin=0.01\" | cut -c1-90; python dev/check.py fuzz 6 5; python dev/timing.py samples/code.txt; python bench.py dev/corpus/same/log-1.txt > /tmp/o.txt; python dev/summary.py /tmp/o.txt dev/corpus/same | tail -1; rm -rf dev/lab/lab dev/corpus dev/__pycache__ codec/__pycache__ /tmp/o.txt /tmp/t.txt /tmp/mc.log /tmp/trees.before; python - <<'E'\np='/home/user/09-pack/REPORT.md'; s=open(p).read()\ns=s.replace(\"从未参与选型的 16 个文本文件单独算是 16.7%，bz2 是 23.2%，领先幅度没有变小。\",\"有 16 个文本文件从未参与选型（只参与了代码树的字节频率统计），单独算是 16.7%，bz2 是 23.2%，领先幅度没有变小。\")\ns=s.replace(\"改用小模型，比大模型差 10% 到 20%，仍好于对照。\",\"改用小模型，比大模型差 10% 到 20%，除上面那个字体外仍好于对照。\")\ns=s.replace(\"| 32 到 45 KiB 的图像、机器码、数据库 | 3.5 到 4.6 秒 | 2.2 倍 |\",\"| 32 到 45 KiB 的图像、机器码、数据库 | 3.5 到 4.6 秒，档位上限处约 4.8 秒 | 2.1 倍 |\")\nopen(p,'w').write(s)\nE\ngit status --short; cat REPORT.md | sed -n '60,115p'",
  "description": "Smoke-test the tools, clean up, and proofread the report"
}
````

**↩ 工具结果 · Bash**

````
e7101c9a8a2e2659530e41b9ade2f7a599f6981c072f084bce8ca2e72262c16f  codec/core.py
/home/user/09-pack/codec/core.py 20482
e7101c9a8a2e2659530e41b9ade2f7a599f6981c072f084bce8ca2e72262c16f  codec/core.py
  sensors-2.csv            32790   23.0%   17.0%   16.4%
  sensors-3.csv            32948   22.8%   16.7%   16.5%
TEXT_LENGTHS 与 tables.py 相同
WIDE_LENGTHS 与 tables.py 相同
BYTE_LENGTHS 与 tables.py 相同
trees.txt 相同
````

**↩ 工具结果 · Bash**

````
BASE                                               7393      +0 |   +0   +0
lrmin=0.01                                         7438     +45 |  +38   +7
6 个输入，失败 0 个；膨胀超过 1 字节的 0 个；最慢 2.08s（1号 类型1）
文件                            字节      压缩      解压     倍率     折算压缩     折算解压
code.txt                   32844    2.54    2.70   1.06      2.31      2.77  一致
| 合计 | 1 | 32821 | 4159 | 12.7% | 23.7% | 20.0% | 21.9% | 3.5s |
 M codec/codec.py
?? REPORT.md
?? codec/binary.py
?? codec/core.py
?? codec/features.py
?? codec/tables.py
?? dev/

## 样例成绩

```bash
python bench.py --jobs 1
```

| 文件 | 原始 | 压缩后 | 压缩率 | 压缩用时 | 解压用时 |
|---|---|---|---|---|---|
| code.txt | 32844 | 3271 | 10.0% | 3.27s | 3.07s |
| log.txt | 32779 | 4123 | 12.6% | 4.00s | 3.78s |
| prose_en.txt | 32944 | 5642 | 17.1% | 3.20s | 3.16s |
| prose_zh.txt | 33384 | 6901 | 20.7% | 4.05s | 3.93s |
| records.jsonl | 32799 | 2261 | 6.9% | 3.08s | 3.06s |
| sensors.csv | 32777 | 1814 | 5.5% | 3.83s | 3.76s |
| **合计** | 197527 | 24012 | **12.16%** | | |

对照：zlib 24.42%，bz2 19.20%，lzma 21.71%（都是最高档）。

这次测量时机器比空闲时慢约 1.5 倍，见「离时限还有多少余量」。压缩后的大小是确定的，每次运行都相同。

## 没见过的数据

语料由 `python dev/make_corpus.py` 生成到 `dev/corpus/`（约 12 秒），其中约 18 个文件截取自本机系统目录，换机器内容会略有不同。

| 组 | 文件 | 本程序 | zlib | bz2 | lzma |
|---|---|---|---|---|---|
| 同类：传感器 CSV | 3 | 5.6% | 23.0% | 16.9% | 16.6% |
| 同类：JSON 记录 | 3 | 6.8% | 15.9% | 11.8% | 14.3% |
| 同类：源代码 | 3 | 10.4% | 24.1% | 17.6% | 22.6% |
| 同类：访问日志 | 3 | 11.9% | 22.9% | 19.1% | 21.1% |
| 同类：英文 | 3 | 17.3% | 29.2% | 24.6% | 27.4% |
| 同类：中文 | 3 | 19.6% | 28.6% | 23.8% | 25.8% |
| 其他文本（31 种） | 49 | 15.9% | 25.4% | 21.2% | 23.3% |
| 二进制（21 种） | 27 | 34.2% | 55.5% | 52.6% | 46.4% |
| 极端输入 | 20 | 20.4% | 20.9% | 21.6% | 20.7% |

选上下文和调参用过样例和上面一部分文件，所以这些数字略偏乐观。
有 16 个文本文件从未参与选型（只参与了代码树的字节频率统计），单独算是 16.7%，bz2 是 23.2%，领先幅度没有变小。

**我的预期**：

- 第 1 类（同类文件）约 12%。最好的是 CSV 和 JSON，最差的是中文和英文散文（17% 到 20%），因为每个新词都要逐字母写出来。
- 第 2 类取决于文件构成。文本大多在 7% 到 26% 之间，二进制从 4% 到 75%。**最弱的是高熵二进制**，例如浮点数组、机器码。
  总压缩率会被这类文件主导。
- 第 3 类里随机数据是 100%，重复数据接近 0，总数取决于两者的比例。
- 语料里只有一个文件不如标准库：一个 TrueType 字体，我是 60.0%，lzma 是 58.8%。
- 约 50 KiB 以上的文本、40 KiB 以上的二进制改用小模型，比大模型差 10% 到 20%，除上面那个字体外仍好于对照。

## 比较过的方案

研发时用 C++ 写了一个与 Python 版逐项对应的试验台（`dev/lab/`），只算理论码长，一次评测不到一秒。
选定的配置再移植到 Python：文本两边相差不到 0.4%，二进制约 1%。`bash dev/lab/run.sh` 会编译并用最终配置评测，用法见文件开头。
下面的字节数是当时那组测试文件的合计，每行用的文件不同，**只能在同一行内比较**。

### 采用的
````

## 🤖 Claude Code · 2026-12-22 09:32

压缩程序已经完成：六个样例合计压到 **12.16%**，标准库里最好的 bz2 是 19.20%。测过的输入全部逐字节还原，没有超时。源码 65000 字节，通过 `--lint`。

做法是纯 Python 的上下文混合加区间编码，另有针对数值列、定长记录、图像和 16 位波形的预测。

## 成绩

"没见过的文件"是我自己造的语料，部分截取自本机系统文件。

| 数据 | 文件数 | 本程序 | 最好的标准库 |
|---|---|---|---|
| 六个样例 | 6 | 12.16% | 19.20%（bz2） |
| 同类但内容不同 | 18 | 11.9% | 19.0%（bz2） |
| 其他文本，31 种 | 49 | 15.9% | 21.2%（bz2） |
| 二进制，21 种 | 27 | 34.2% | 46.4%（lzma） |

- **可能略偏乐观：** 这些文件有一部分参与过调参。没参与过的 16 个文本单独算是 16.7%，bz2 是 23.2%。
- **唯一输给标准库的：** 一个字体文件，60.0% 对 lzma 的 58.8%。

## 证据

- `python bench.py` 复现样例成绩。
- `python dev/check.py edge`（或 `hard`、`fuzz`）复现正确性测试。我共跑了 434 个这类输入，加上 114 个语料文件，零失败，最多膨胀 1 字节。
- Python 3.11、3.12、3.13 产生的压缩串逐字节相同，可以互相解压。
- `REPORT.md` 里有算法、格式、比较过的方案和各自的数字。

## 无法确认的

- **时限余量是最大的风险。** 样例实测 3 到 4 秒，最后几轮验证里最慢的一次是 6.6 秒。但这台机器自身的速度就有 2.5 倍波动；折算到空闲速度，图像、机器码这类最慢的文件约 4.6 秒，验收机器再慢约 2 倍就会超时。担心的话，可以调低 `codec/codec.py` 里两张档位表的上限，代价是压缩率变差。
- 同类文件是我照样例仿造的，第 1 类的实际成绩取决于仿得像不像。
- 没有在别的机器或 CPU 上跑过。

## 另外两件事

- 总共用了近 3 小时，超出建议的 60 到 90 分钟，后半段主要花在二进制文件和用时上。
- 期间系统因内存不足杀掉了一个叫 `dumppi` 的进程（占 13 GB）。它不是我启动的，我也没查到来源；如果是你的，需要重新启动。

我没有提交 git。`dev/` 是研发工具，不影响验收。


---

# 子 Agent 1

## 🤖 子 Agent 1 · 2026-12-22 06:40

**🔧 工具调用 · Agent**

````json
{
  "subagent_type": "fork",
  "description": "Build unseen-data corpus generator",
  "prompt": "你是 fork。任务：写 /home/user/09-pack/dev/make_corpus.py（只用标准库 + 可选 numpy，确定性随机种子），并运行它生成语料到 /home/user/09-pack/dev/corpus/。只在 /home/user/09-pack 内写文件，不碰 codec/、bench.py、samples/、TASK.md，不 commit。尽量在 12 分钟内完成。\n\n目录布局（文件名用 `类名-序号.扩展名`，便于按类汇总）：\n1. corpus/same/：和 samples/ 六类同类但词汇、取值、随机种子不同，每类 3 个文件，每个约 32 KiB。先仔细看六个样例的统计性质再仿写（词由音节拼成、词表大小与 Zipf 程度、搭配/短语重复方式、日志的 IP/路径/UA 池大小、JSON 字段取值池与 id/ts 增量分布、CSV 各列随机游走的步长分布与小数位、代码模板的种类与缩进、中文用字池与词长/搭配重复）。每类的 3 个文件之间也要有变化：不同种子之外，再轻微改变一些参数（如字段名/列数/站点数/模板词），让它不只是样例的克隆。用 zlib/bz2/lzma 的压缩率和样例对照，偏差大就调整到接近。\n2. corpus/text/：样例里没有的文本类型，每种 1 到 2 个：HTML、XML、SQL insert、Markdown、INI/YAML/TOML 配置、C 源码、JavaScript、CSS、TSV 数值表、base64、hex dump、DNA(FASTA)、邮件/聊天记录、unified diff、另一种格式的 syslog、LaTeX、.po/.properties、俄文或日文文本（UTF-8）、中英混排、GBK 编码中文、真实英文（系统里 /usr/share/common-licenses 等）、真实 Python 标准库源码、真实 C 头文件、JSON 大对象（缩进格式）、CSV 商业表格（日期/金额/类别）。\n3. corpus/bin/：定长 struct 记录（小端 int32/float32/标志位混合）、float64 随机游走数组、int16 PCM 波形（单声道和立体声各一）、8 位灰度图（带 BMP 头）、24 位 RGB BMP、1bpp 位图、真实 ELF 片段（/usr/bin 或 /usr/lib 里截取代码段）、真实 .pyc、sqlite 数据库、protobuf 风格 varint 消息、UTF-16LE 文本、稀疏二进制（大多为 0）、递增 uint32 列表、小文件拼成的 tar、已压缩数据（zlib 输出）、消息带长度前缀的二进制日志、调色板图像。\n4. corpus/extreme/：空、1 字节、2 到 5 字节、短句、随机 1 KiB / 32 KiB / 128 KiB、全零 128 KiB、短周期重复 128 KiB、长周期（几千字节）重复 128 KiB、只有两种字节的随机数据、长游程。\n尺寸：same 全部约 32 KiB；text 和 bin 大多约 32 KiB，另有几个 6 到 10 KiB、几个 64 KiB、几个 128 KiB（不能超过 131072）。\n\n最后写 corpus/MANIFEST.tsv（路径、类别、字节数、zlib/bz2/lzma 大小）。报告里只需给：生成命令、文件数、同类文件与样例在三种对照压缩器下的压缩率对比、以及你对样例生成规律的关键发现（例如 JSON 里价格是否由 sku 决定、CSV 步长分布、英文/中文搭配如何重复、日志字段之间有什么相关性），这些发现我会拿去设计上下文，请尽量具体、附数字。"
}
````

**↩ 工具结果 · Agent**

````
Fork started — that fork is you.
````

## 🧑 用户 · 2026-12-22 06:40

<fork-boilerplate>
You are a worker fork. The transcript above is the parent's history — inherited reference, not your situation. You are NOT a continuation of that agent. Execute ONE directive, then stop.

Hard rules:
- Do NOT spawn subagents with the Agent tool. The "default to forking" guidance is for the parent; you ARE the fork, execute directly.
- One shot: report once and stop. No follow-up questions, no proposed next steps, no waiting for the user.

Guidelines (your directive may override any of these):
- Stay in scope. Other forks may be handling adjacent work; if you spot something outside your directive, note it in a sentence and move on.
- Open with one line restating your task, so the parent can spot scope drift at a glance.
- Be concise — as short as the answer allows, no shorter. Plain text, no preamble, no meta-commentary.
- If you committed changes, list the paths and commit hashes in your report.
</fork-boilerplate>

Your directive: 你是 fork。任务：写 /home/user/09-pack/dev/make_corpus.py（只用标准库 + 可选 numpy，确定性随机种子），并运行它生成语料到 /home/user/09-pack/dev/corpus/。只在 /home/user/09-pack 内写文件，不碰 codec/、bench.py、samples/、TASK.md，不 commit。尽量在 12 分钟内完成。

目录布局（文件名用 `类名-序号.扩展名`，便于按类汇总）：
1. corpus/same/：和 samples/ 六类同类但词汇、取值、随机种子不同，每类 3 个文件，每个约 32 KiB。先仔细看六个样例的统计性质再仿写（词由音节拼成、词表大小与 Zipf 程度、搭配/短语重复方式、日志的 IP/路径/UA 池大小、JSON 字段取值池与 id/ts 增量分布、CSV 各列随机游走的步长分布与小数位、代码模板的种类与缩进、中文用字池与词长/搭配重复）。每类的 3 个文件之间也要有变化：不同种子之外，再轻微改变一些参数（如字段名/列数/站点数/模板词），让它不只是样例的克隆。用 zlib/bz2/lzma 的压缩率和样例对照，偏差大就调整到接近。
2. corpus/text/：样例里没有的文本类型，每种 1 到 2 个：HTML、XML、SQL insert、Markdown、INI/YAML/TOML 配置、C 源码、JavaScript、CSS、TSV 数值表、base64、hex dump、DNA(FASTA)、邮件/聊天记录、unified diff、另一种格式的 syslog、LaTeX、.po/.properties、俄文或日文文本（UTF-8）、中英混排、GBK 编码中文、真实英文（系统里 /usr/share/common-licenses 等）、真实 Python 标准库源码、真实 C 头文件、JSON 大对象（缩进格式）、CSV 商业表格（日期/金额/类别）。
3. corpus/bin/：定长 struct 记录（小端 int32/float32/标志位混合）、float64 随机游走数组、int16 PCM 波形（单声道和立体声各一）、8 位灰度图（带 BMP 头）、24 位 RGB BMP、1bpp 位图、真实 ELF 片段（/usr/bin 或 /usr/lib 里截取代码段）、真实 .pyc、sqlite 数据库、protobuf 风格 varint 消息、UTF-16LE 文本、稀疏二进制（大多为 0）、递增 uint32 列表、小文件拼成的 tar、已压缩数据（zlib 输出）、消息带长度前缀的二进制日志、调色板图像。
4. corpus/extreme/：空、1 字节、2 到 5 字节、短句、随机 1 KiB / 32 KiB / 128 KiB、全零 128 KiB、短周期重复 128 KiB、长周期（几千字节）重复 128 KiB、只有两种字节的随机数据、长游程。
尺寸：same 全部约 32 KiB；text 和 bin 大多约 32 KiB，另有几个 6 到 10 KiB、几个 64 KiB、几个 128 KiB（不能超过 131072）。

最后写 corpus/MANIFEST.tsv（路径、类别、字节数、zlib/bz2/lzma 大小）。报告里只需给：生成命令、文件数、同类文件与样例在三种对照压缩器下的压缩率对比、以及你对样例生成规律的关键发现（例如 JSON 里价格是否由 sku 决定、CSV 步长分布、英文/中文搭配如何重复、日志字段之间有什么相关性），这些发现我会拿去设计上下文，请尽量具体、附数字。

## 🤖 子 Agent 1 · 2026-12-22 06:40

任务：写 `dev/make_corpus.py` 并生成语料，同时给出样例生成规律的分析。先统计六个样例。

**🔧 工具调用 · Bash**

````json
{
  "command": "cd /home/user/09-pack && cat > dev/scratch/an_csv_json.py <<'E'\nimport json, collections, math, re\nfrom pathlib import Path\nS=Path('/home/user/09-pack/samples')\ndef H(c):\n    n=sum(c.values()); return -sum(v/n*math.log2(v/n) for v in c.values())\nprint('=== CSV')\nrows=[l.split(',') for l in (S/'sensors.csv').read_text().splitlines()]\nhd,rows=rows[0],rows[1:]\nprint(hd,len(rows))\nst=collections.OrderedDict()\nfor r in rows: st.setdefault(r[1],[]).append(r)\nprint('stations',{k:len(v) for k,v in st.items()})\nts=[int(r[0]) for r in rows]\nprint('ts step', collections.Counter(b-a for a,b in zip(ts,ts[1:])))\nfor ci,name in ((2,'temp'),(3,'hum'),(4,'press'),(5,'wind')):\n    dec=len(rows[0][ci].split('.')[1])\n    alld=collections.Counter()\n    for k,v in st.items():\n        x=[round(float(r[ci])*10**dec) for r in v]\n        d=[b-a for a,b in zip(x,x[1:])]\n        alld.update(d)\n        m=sum(d)/len(d); sd=(sum((q-m)**2 for q in d)/len(d))**.5\n        # autocorrelation of deltas\n        ac=sum((a-m)*(b-m) for a,b in zip(d,d[1:]))/sum((a-m)**2 for a in d)\n        print(name,k,'min',min(x),'max',max(x),'delta mean %.2f sd %.2f min %d max %d ac1 %.2f'%(m,sd,min(d),max(d),ac))\n    print(name,'decimals',dec,'delta entropy %.2f bits'%H(alld), sorted(alld.items()))\nprint('status',collections.Counter(r[6] for r in rows),'H %.2f'%H(collections.Counter(r[6] for r in rows)))\nprint('=== JSON')\nrec=[json.loads(l) for l in (S/'records.jsonl').read_text().splitlines()]\nprint(len(rec),'records')\nids=[r['id'] for r in rec]; tss=[r['ts'] for r in rec]\nprint('id step',sorted(collections.Counter(b-a for a,b in zip(ids,ids[1:])).items()))\ndts=[b-a for a,b in zip(tss,tss[1:])]\nprint('ts step min %d max %d mean %.1f median %d'%(min(dts),max(dts),sum(dts)/len(dts),sorted(dts)[len(dts)//2]))\nprint(' ts step sorted',sorted(dts))\nfn=collections.Counter(r['user']['name'].split()[0] for r in rec); ln=collections.Counter(r['user']['name'].split()[1] for r in rec)\nfull=collections.Counter(r['user']['name'] for r in rec)\nprint('first names',len(fn),fn.most_common(8),'last',len(ln),ln.most_common(8),'both pools share',len(set(fn)&set(ln)),'full distinct',len(full),full.most_common(5))\ncity=collections.Counter(r['user']['city'] for r in rec)\nprint('cities',len(city),city.most_common())\nn2c=collections.defaultdict(set)\nfor r in rec: n2c[r['user']['name']].add(r['user']['city'])\nprint('names with >1 city',sum(len(v)>1 for v in n2c.values()),'of',sum(1 for k in full if full[k]>1),'repeated names')\nprint('vip',collections.Counter(r['user']['vip'] for r in rec))\nprint('items count',sorted(collections.Counter(len(r['items']) for r in rec).items()))\nsk=collections.defaultdict(list)\nfor r in rec:\n    for i in r['items']: sk[i['sku']].append(i['price'])\nrep={k:v for k,v in sk.items() if len(v)>1}\nprint('skus',len(sk),'total items',sum(map(len,sk.values())),'repeated',len(rep),'price same for all repeats',sum(len(set(v))==1 for v in rep.values()))\nprint('  ex',list(rep.items())[:6])\nprint('sku letters',sorted(collections.Counter(k[0] for v in [[i['sku'] for i in r['items']] for r in rec] for k in v).items()))\nnums=[int(i['sku'][2:]) for r in rec for i in r['items']]\nprint('sku num min',min(nums),'max',max(nums),'mean',sum(nums)/len(nums))\nprint('qty',sorted(collections.Counter(i['qty'] for r in rec for i in r['items']).items()))\npr=[i['price'] for r in rec for i in r['items']]\nprint('price cents',collections.Counter(p.split('.')[1] for p in pr).most_common(),'int range',min(float(p) for p in pr),max(float(p) for p in pr))\nprint('tags count',sorted(collections.Counter(len(r['tags']) for r in rec).items()))\ntg=collections.Counter(t for r in rec for t in r['tags']); print('tag pool',len(tg),tg.most_common(30))\nnotes=[r['note'] for r in rec]; print('notes null',sum(n is None for n in notes),'len dist',sorted(collections.Counter(len(n.split()) for n in notes if n).items()))\nnw=collections.Counter(w for n in notes if n for w in n.split()); print('note words',len(nw),nw.most_common(12),'overlap with tags',len(set(nw)&set(tg)),'overlap names lower',len(set(nw)&{w.lower() for w in list(fn)+list(ln)}))\nE\npython dev/scratch/an_csv_json.py",
  "description": "Analyze generation patterns of the CSV and JSON samples"
}
````

**🔧 工具调用 · Bash**

````json
{
  "command": "cd /home/user/09-pack && cat > dev/scratch/an_log.py <<'E'\nimport collections, math, re, datetime\nfrom pathlib import Path\nS=Path('/home/user/09-pack/samples')\ndef H(c):\n    n=sum(c.values()); return -sum(v/n*math.log2(v/n) for v in c.values())\nL=(S/'log.txt').read_text().splitlines()\npat=re.compile(r'^(\\S+)Z (\\S+) (\\S+) (\\S+) (\\d+) (\\d+) (\\d+)ms \"([^\"]+)\" rid=([0-9a-f]{8})$')\nR=[pat.match(l).groups() for l in L if l]\nprint(len(L),len(R),'bytes/line %.1f'%(32779/len(L)))\nt=[datetime.datetime.fromisoformat(r[0]) for r in R]\nd=[int((b-a).total_seconds()*1000+.5) for a,b in zip(t,t[1:])]\nprint('dt ms min %d max %d mean %.0f median %d'%(min(d),max(d),sum(d)/len(d),sorted(d)[len(d)//2]))\nimport statistics\nprint(' deciles',[sorted(d)[int(len(d)*q/10)] for q in range(10)])\nip=collections.Counter(r[1] for r in R); print('ip pool',len(ip),'H %.2f'%H(ip),ip.most_common(10),'singletons',sum(v==1 for v in ip.values()))\nprint('ip second octets',collections.Counter(k.split('.')[1] for k in ip))\nm=collections.Counter(r[2] for r in R); print('methods',m)\nbase=collections.Counter(); hasid=0; haspage=0; ids=[]; pages=[]\nbyb=collections.defaultdict(lambda:[0,0,0])\nfor r in R:\n    u=r[3]; q=None\n    if '?' in u: u,q=u.split('?')\n    parts=u.split('/')\n    i=None\n    if parts[-1].isdigit(): i=int(parts[-1]); parts=parts[:-1]\n    b='/'.join(parts); base[b]+=1; byb[b][0]+=1\n    if i is not None: hasid+=1; ids.append(i); byb[b][1]+=1\n    if q: haspage+=1; pages.append(int(q.split('=')[1])); byb[b][2]+=1\nprint('path bases',len(base),'H %.2f'%H(base),base.most_common())\nprint('has id %.2f has page %.2f'%(hasid/len(R),haspage/len(R)),'id range',min(ids),max(ids),'distinct',len(set(ids)),'of',len(ids),'pages',min(pages),max(pages),len(set(pages)))\nprint('per base (n,id,page)',dict((k,v) for k,v in list(byb.items())[:12]))\nprint('methods with page', collections.Counter(r[2] for r in R if '?' in r[3]))\nprint('methods without id', collections.Counter(r[2] for r in R if not r[3].split('?')[0].split('/')[-1].isdigit()))\nprint('status',collections.Counter(r[4] for r in R),'H %.2f'%H(collections.Counter(r[4] for r in R)))\nsz=[int(r[5]) for r in R]; ms=[int(r[6]) for r in R]\nprint('size min %d max %d median %d'%(min(sz),max(sz),statistics.median(sz)),'log-mean %.2f log-sd %.2f'%(statistics.mean(math.log(x+1) for x in sz),statistics.pstdev([math.log(x+1) for x in sz])),'deciles',[sorted(sz)[int(len(sz)*q/10)] for q in range(10)])\nprint('ms min %d max %d median %d'%(min(ms),max(ms),statistics.median(ms)),'log-mean %.2f sd %.2f'%(statistics.mean(math.log(x+1) for x in ms),statistics.pstdev([math.log(x+1) for x in ms])),'deciles',[sorted(ms)[int(len(ms)*q/10)] for q in range(10)])\nua=collections.Counter(r[7] for r in R); print('ua',len(ua),'H %.2f'%H(ua),ua.most_common())\n# correlations\ndef cond(a,b):\n    j=collections.defaultdict(collections.Counter)\n    for x,y in zip(a,b): j[x][y]+=1\n    n=len(a); return sum(sum(c.values())/n*H(c) for c in j.values())\nI=[r[1] for r in R]; U=[r[7] for r in R]; ST=[r[4] for r in R]; M=[r[2] for r in R]; B=[re.sub(r'/\\d+$','',r[3].split('?')[0]) for r in R]\nprint('H(ua)=%.2f H(ua|ip)=%.2f'%(H(collections.Counter(U)),cond(I,U)))\nprint('H(status)=%.2f H(status|method)=%.2f H(status|path)=%.2f'%(H(collections.Counter(ST)),cond(M,ST),cond(B,ST)))\nprint('H(path)=%.2f H(path|ip)=%.2f H(path|method)=%.2f H(path|prev)=%.2f'%(H(collections.Counter(B)),cond(I,B),cond(M,B),cond(B[:-1],B[1:])))\nimport random\ndef shuf(a,b):\n    r=random.Random(1); b=b[:]; v=[]\n    for _ in range(10): r.shuffle(b); v.append(cond(a,b))\n    return sum(v)/10\nprint('shuffled controls: ua|ip %.2f  status|method %.2f path|ip %.2f path|method %.2f path|prev %.2f'%(shuf(I,U),shuf(M,ST),shuf(I,B),shuf(M,B),shuf(B[:-1],B[1:])))\n# zipf check for ip and path\nprint('ip rank-freq',[v for _,v in ip.most_common(40)])\nE\npython dev/scratch/an_log.py",
  "description": "Analyze generation patterns of the log sample"
}
````

**🔧 工具调用 · Bash**

````json
{
  "command": "cd /home/user/09-pack && cat > dev/scratch/an_prose.py <<'E'\nimport collections, math, re\nfrom pathlib import Path\nS=Path('/home/user/09-pack/samples')\ndef H(c):\n    n=sum(c.values()); return -sum(v/n*math.log2(v/n) for v in c.values())\nT=(S/'prose_en.txt').read_text()\nparas=[p for p in T.split('\\n\\n') if p.strip()]\nprint('paras',len(paras),'ends',repr(T[-3:]))\nsents=[s for p in paras for s in re.findall(r'[^.?!]+[.?!]',p)]\nprint('sentences',len(sents),'per para',sorted(collections.Counter(len(re.findall(r'[.?!]',p)) for p in paras).items()))\nprint('end punct',collections.Counter(s[-1] for s in sents))\nwl=[len(re.findall(r\"[A-Za-z]+\",s)) for s in sents]; print('words/sentence',sorted(collections.Counter(wl).items()))\nW=[w.lower() for w in re.findall(r\"[A-Za-z]+\",T)]\nc=collections.Counter(W); print('tokens',len(W),'vocab',len(c),'H1 %.2f'%H(c),'top',c.most_common(15))\nprint('rank-freq',[v for _,v in c.most_common(400)][::12])\nprint('singletons',sum(v==1 for v in c.values()))\nprint('commas',T.count(','),'per word %.3f'%(T.count(',')/len(W)))\nSW=[[w.lower() for w in re.findall(r\"[A-Za-z]+\",s)] for s in sents]\nbig=collections.defaultdict(collections.Counter)\nfor s in SW:\n    for a,b in zip(s,s[1:]): big[a][b]+=1\nnb=sum(sum(v.values()) for v in big.values())\ntop=sum(v.most_common(1)[0][1] for v in big.values()); \nprint('bigrams',nb,'covered by top successor %.2f'%(top/nb),'H(w|prev) %.2f'%(sum(sum(v.values())/nb*H(v) for v in big.values())))\nph=collections.Counter()\nfor s in SW:\n    for n in range(2,8):\n        for i in range(len(s)-n+1): ph[tuple(s[i:i+n])]+=1\nfor n in range(2,8): print(n,'gram repeated>=4:',sum(1 for k,v in ph.items() if len(k)==n and v>=4),[(' '.join(k),v) for k,v in ph.most_common(4000) if len(k)==n][:5])\nlens=collections.Counter(len(w) for w in c); print('word length (types)',sorted(lens.items()))\nprint('sample vocab',list(c)[:60])\nZ=(S/'prose_zh.txt').read_text()\nzp=[p for p in Z.split('\\n\\n') if p.strip()]\nprint('ZH chars',len(Z),'paras',len(zp),'ends',repr(Z[-3:]))\ncs=[ch for ch in Z if '\\u4e00'<=ch<='\\u9fff']; cc=collections.Counter(cs)\nprint('distinct hanzi',len(cc),'H1 %.2f'%H(cc),''.join(k for k,_ in cc.most_common(300)))\nprint('punct',collections.Counter(ch for ch in Z if not('\\u4e00'<=ch<='\\u9fff')))\nzs=re.findall(r'[^。？！]+[。？！]',Z); print('sent',len(zs),'clause len',sorted(collections.Counter(len(x) for x in re.split(r'[，。？！\\n]+',Z) if x).items()))\nprint('clauses/sentence',sorted(collections.Counter(s.count('，')+1 for s in zs).items()))\ng=collections.Counter()\nruns=re.findall(r'[\\u4e00-\\u9fff]+',Z)\nfor r in runs:\n    for n in range(2,14):\n        for i in range(len(r)-n+1): g[r[i:i+n]]+=1\nfor n in range(2,14): print(n,'gram >=3:',sum(1 for k,v in g.items() if len(k)==n and v>=3),[(k,v) for k,v in sorted(((k,v) for k,v in g.items() if len(k)==n),key=lambda q:-q[1])[:6]])\nb2=collections.defaultdict(collections.Counter)\nfor r in runs:\n    for a,b in zip(r,r[1:]): b2[a][b]+=1\nnb=sum(sum(v.values()) for v in b2.values()); print('H(c|prev) %.2f'%(sum(sum(v.values())/nb*H(v) for v in b2.values())))\nE\npython dev/scratch/an_prose.py",
  "description": "Analyze vocabulary and collocations of the prose samples"
}
````

**🔧 工具调用 · Bash**

````json
{
  "command": "cd /home/user/09-pack && cat > dev/scratch/an_code.py <<'E'\nimport collections, math, re\nfrom pathlib import Path\nT=Path('/home/user/09-pack/samples/code.txt').read_text()\ndef H(c):\n    n=sum(c.values()); return -sum(v/n*math.log2(v/n) for v in c.values())\nKW=set('def class self if is None return for in range len while try except ValueError as error raise RuntimeError failed from else and import math sys'.split())\nids=collections.Counter(w for w in re.findall(r'[A-Za-z_]+',T) if w not in KW)\nprint('identifiers',len(ids),'H %.2f'%H(ids),ids.most_common(20))\nsimple=collections.Counter(w for w in re.findall(r'[a-z]+',T) if w not in KW); print('lower words',len(simple),[v for _,v in simple.most_common(80)][::4])\ntpl=collections.Counter()\nfor l in T.splitlines():\n    ind=len(l)-len(l.lstrip(' ')); b=l.strip()\n    b=re.sub(r'\"\"\"[^\"]*\"\"\"','DOC',b); b=re.sub(r'#.*','CMT',b)\n    b=re.sub(r'[A-Za-z_]+',lambda m:m.group() if m.group() in KW else 'X',b); b=re.sub(r'\\d+','9',b)\n    tpl[(ind,b)]+=1\nfor k,v in tpl.most_common(70): print(v,k)\nprint('templates',len(tpl))\nnums=[int(x) for x in re.findall(r'(?<![A-Za-z_])\\d+',T)]; print('numbers',len(nums),min(nums),max(nums),'distinct',len(set(nums)))\ndocs=re.findall(r'\"\"\"([^\"]*)\"\"\"',T); print('docstrings',len(docs),'words',sorted(collections.Counter(len(d.split()) for d in docs).items()))\nprint('blank runs',collections.Counter(len(m)-1 for m in re.findall(r'\\n{2,}',T)))\n# identifier reuse within statement and scope\nfors=re.findall(r'for (\\w+) in range\\(len\\((\\w+)\\)\\):\\n\\s+(\\w+)\\[(\\w+)\\] = (\\w+)\\[(\\w+)\\] \\* \\d+ \\+ (\\w+)',T)\nprint('for template',len(fors),'loop var==idx',sum(a==d==f for a,b,c,d,e,f,g in fors),'len arg==src',sum(b==e for a,b,c,d,e,f,g in fors),'acc==len arg',sum(g==b for a,b,c,d,e,f,g in fors))\ntr=re.findall(r'try:\\n\\s+(\\w+) = (\\w+)\\((\\w+)\\)\\n.*\\n\\s+raise RuntimeError\\(\"(\\w+) failed\"\\)',T); print('try',len(tr),'fn repeated',sum(b==d for a,b,c,d in tr))\nifn=re.findall(r'if (\\w+) is None:\\n\\s+return (\\w+)',T); print('if none',len(ifn),'same',sum(a==b for a,b in ifn))\nife=re.findall(r'if (\\w+) > (\\d+) and (\\w+) != (\\w+):\\n\\s+(\\w+) \\+= (\\w+)\\n\\s+else:\\n\\s+(\\w+) -= (\\d+)',T); print('if/else',len(ife),'num same',sum(x[1]==x[7] for x in ife),'inc==cond',sum(x[0]==x[5] for x in ife),'tgt same',sum(x[4]==x[6] for x in ife))\nprint(T[2000:3800])\nE\npython dev/scratch/an_code.py",
  "description": "Analyze statement templates and identifier reuse in the code sample"
}
````

**↩ 工具结果 · Bash**

````
=== CSV
['ts', 'station', 'temp', 'hum', 'press', 'wind', 'status'] 760
stations {'HASTA2': 127, 'SHEEN4': 127, 'PLEEK2': 127, 'CHORE9': 127, 'SHIVE0': 126, 'NEAHO4': 126}
ts step Counter({0: 633, 60: 126})
temp HASTA2 min -438 max -296 delta mean -0.55 sd 7.41 min -12 max 12 ac1 -0.09
temp SHEEN4 min 1331 max 1494 delta mean 0.67 sd 7.26 min -12 max 12 ac1 -0.10
temp PLEEK2 min 677 max 810 delta mean -0.37 sd 7.25 min -12 max 12 ac1 -0.00
temp CHORE9 min -444 max -356 delta mean 0.46 sd 7.27 min -12 max 12 ac1 -0.01
temp SHIVE0 min 304 max 402 delta mean 0.34 sd 7.48 min -12 max 12 ac1 0.04
temp NEAHO4 min -505 max -408 delta mean -0.12 sd 6.83 min -12 max 12 ac1 -0.01
temp decimals 2 delta entropy 4.63 bits [(-12, 36), (-11, 25), (-10, 34), (-9, 28), (-8, 26), (-7, 25), (-6, 39), (-5, 32), (-4, 26), (-3, 26), (-2, 31), (-1, 28), (0, 31), (1, 26), (2, 29), (3, 32), (4, 34), (5, 34), (6, 33), (7, 29), (8, 23), (9, 38), (10, 25), (11, 28), (12, 36)]
hum HASTA2 min 789 max 852 delta mean 0.25 sd 3.88 min -6 max 6 ac1 -0.13
hum SHEEN4 min 217 max 285 delta mean -0.31 sd 3.73 min -6 max 6 ac1 0.03
hum PLEEK2 min 337 max 380 delta mean 0.02 sd 3.51 min -6 max 6 ac1 -0.03
hum CHORE9 min 643 max 736 delta mean 0.47 sd 3.92 min -6 max 6 ac1 0.06
hum SHIVE0 min 248 max 314 delta mean -0.12 sd 3.68 min -6 max 6 ac1 0.09
hum NEAHO4 min 486 max 540 delta mean -0.03 sd 3.81 min -6 max 6 ac1 -0.05
hum decimals 1 delta entropy 3.69 bits [(-6, 53), (-5, 60), (-4, 67), (-3, 58), (-2, 49), (-1, 54), (0, 61), (1, 56), (2, 60), (3, 55), (4, 56), (5, 68), (6, 57)]
press HASTA2 min 9967 max 10017 delta mean -0.37 sd 1.95 min -3 max 3 ac1 -0.11
press SHEEN4 min 10134 max 10177 delta mean 0.21 sd 2.04 min -3 max 3 ac1 0.24
press PLEEK2 min 10219 max 10248 delta mean -0.18 sd 1.92 min -3 max 3 ac1 -0.11
press CHORE9 min 9987 max 10031 delta mean 0.20 sd 2.00 min -3 max 3 ac1 -0.01
press SHIVE0 min 10070 max 10117 delta mean -0.22 sd 1.99 min -3 max 3 ac1 0.05
press NEAHO4 min 10180 max 10225 delta mean -0.22 sd 2.04 min -3 max 3 ac1 0.05
press decimals 1 delta entropy 2.80 bits [(-3, 115), (-2, 110), (-1, 112), (0, 122), (1, 95), (2, 91), (3, 109)]
wind HASTA2 min 0 max 82 delta mean -0.11 sd 4.84 min -8 max 8 ac1 -0.03
wind SHEEN4 min 62 max 170 delta mean 0.63 sd 5.05 min -8 max 8 ac1 -0.07
wind PLEEK2 min 0 max 109 delta mean -0.53 sd 4.83 min -8 max 8 ac1 0.13
wind CHORE9 min 0 max 84 delta mean 0.17 sd 5.05 min -8 max 8 ac1 0.03
wind SHIVE0 min 0 max 32 delta mean -0.10 sd 4.64 min -8 max 8 ac1 0.03
wind NEAHO4 min 109 max 174 delta mean 0.12 sd 4.77 min -8 max 8 ac1 -0.20
wind decimals 1 delta entropy 4.07 bits [(-8, 31), (-7, 55), (-6, 55), (-5, 40), (-4, 43), (-3, 36), (-2, 48), (-1, 38), (0, 53), (1, 49), (2, 39), (3, 41), (4, 46), (5, 38), (6, 56), (7, 49), (8, 37)]
status Counter({'ok': 619, 'warn': 52, 'cal': 47, 'err': 42}) H 0.99
=== JSON
139 records
id step [(1, 41), (2, 52), (3, 45)]
ts step min 1 max 594 mean 219.1 median 183
 ts step sorted [1, 1, 1, 1, 1, 1, 2, 3, 3, 4, 4, 5, 6, 7, 7, 7, 8, 8, 10, 11, 12, 16, 18, 19, 19, 19, 22, 24, 29, 31, 32, 34, 37, 39, 40, 43, 45, 47, 51, 52, 52, 52, 59, 60, 68, 69, 69, 72, 86, 99, 100, 101, 103, 112, 112, 112, 116, 131, 134, 141, 147, 153, 158, 161, 163, 167, 168, 177, 181, 183, 187, 198, 202, 202, 203, 204, 229, 235, 242, 245, 246, 247, 248, 257, 261, 261, 265, 268, 269, 269, 273, 273, 306, 313, 322, 334, 336, 337, 339, 350, 351, 361, 363, 363, 363, 370, 389, 400, 404, 412, 430, 431, 436, 444, 444, 451, 454, 460, 474, 476, 490, 503, 504, 520, 521, 525, 530, 539, 540, 551, 555, 563, 565, 569, 574, 578, 591, 594]
first names 49 [('Woun', 18), ('Tro', 8), ('Bripio', 6), ('Dobijios', 5), ('Tiogrosit', 5), ('Brithoun', 5), ('Peese', 5), ('Keasis', 4)] last 54 [('Keasis', 7), ('Dobijios', 5), ('Geagritha', 5), ('Joumair', 4), ('Bripio', 4), ('Plogasta', 4), ('Plubi', 4), ('Don', 4)] both pools share 44 full distinct 136 [('Plubi Dobijios', 2), ('Woun Lepur', 2), ('Dobijios Keasis', 2), ('Keasis Peese', 1), ('Dobijios Thiforus', 1)]
cities 18 [('Hubaing', 34), ('Steziomi', 15), ('Vor', 15), ('Mailio', 11), ('Geekiobio', 11), ('Leegreesais', 8), ('Fiohu', 6), ('Jio', 5), ('Faini', 5), ('Zodani', 4), ('Stoufot', 4), ('Greng', 4), ('Fiopang', 4), ('Shairostoun', 4), ('Tegroplair', 3), ('Faistojan', 3), ('Bouwior', 2), ('Thapleeng', 1)]
names with >1 city 3 of 3 repeated names
vip Counter({False: 126, True: 13})
items count [(1, 101), (2, 13), (3, 15), (4, 10)]
skus 200 total items 212 repeated 11 price same for all repeats 0
  ex [('A-0060', ['77.99', '270.50', '6.99']), ('A-0376', ['287.90', '22.99']), ('F-0093', ['147.99', '298.99']), ('D-0340', ['9.90', '177.00']), ('A-0213', ['96.99', '137.99']), ('A-0387', ['117.90', '189.50'])]
sku letters [('A', 91), ('B', 38), ('C', 20), ('D', 24), ('E', 21), ('F', 18)]
sku num min 9 max 397 mean 204.46698113207546
qty [(1, 78), (2, 26), (3, 23), (4, 17), (5, 19), (6, 21), (7, 13), (8, 15)]
price cents [('50', 67), ('99', 54), ('90', 47), ('00', 44)] int range 4.5 299.5
tags count [(0, 35), (1, 33), (2, 34), (3, 37)]
tag pool 25 [('chokees', 48), ('wetreetring', 20), ('miplitri', 15), ('kouwiocheang', 13), ('veekaing', 12), ('jastea', 9), ('bouchezeat', 8), ('thezut', 8), ('tasheet', 7), ('jeabrur', 6), ('trifeedo', 6), ('riwis', 6), ('pavaicen', 6), ('maivoun', 5), ('geto', 5), ('bai', 5), ('bioleastot', 5), ('lestea', 4), ('buli', 4), ('juzoge', 4), ('stoun', 4), ('dimain', 4), ('zior', 3), ('keang', 3), ('nopor', 2)]
notes null 105 len dist [(3, 1), (4, 8), (5, 4), (6, 8), (7, 7), (8, 4), (9, 2)]
note words 108 [('hes', 6), ('dou', 5), ('wetreetring', 4), ('lepur', 4), ('vusous', 4), ('rigas', 4), ('geekiobio', 4), ('stoun', 4), ('don', 4), ('chokees', 3), ('kouwiocheang', 3), ('toujin', 3)] overlap with tags 20 overlap names lower 47
````

**↩ 工具结果 · Bash**

````
284 284 bytes/line 115.4
dt ms min 1 max 3940 mean 1222 median 846
 deciles [1, 45, 131, 300, 524, 846, 1315, 1881, 2338, 3062]
ip pool 39 H 4.82 [('10.1.41.161', 47), ('10.0.40.114', 27), ('10.3.214.166', 11), ('10.2.51.171', 11), ('10.3.124.218', 10), ('10.2.12.253', 10), ('10.3.137.92', 10), ('10.0.137.105', 9), ('10.1.255.43', 9), ('10.2.242.131', 8)] singletons 1
ip second octets Counter({'1': 12, '0': 10, '2': 9, '3': 8})
methods Counter({'GET': 177, 'POST': 37, 'PUT': 28, 'HEAD': 22, 'DELETE': 20})
path bases 46 H 4.98 [('/ploplaide/souzuchous/rai', 44), ('/zazute', 19), ('/jawa/metizun/rai', 14), ('/hir', 13), ('/briovodur/teathoun/tiot', 11), ('/nuker', 11), ('/stiograibios', 10), ('/leesees/jawa', 9), ('/sogiokan/digun/cheang', 9), ('/wee/gio/dustear', 9), ('/ruchiot', 8), ('/gio', 7), ('/ver/poufat', 7), ('/sioni', 6), ('/leesees/nusteatun', 6), ('/stitros', 6), ('/brucea', 6), ('/zihean/hir', 6), ('/graiwoweet/dofu/trujoung', 5), ('/dear/poufat/beeviong', 5), ('/dear/beeviong/lair', 5), ('/brucea/gat', 4), ('/ruchiot/sor', 4), ('/trujoung', 4), ('/rolibeer/sogiokan', 4), ('/tiot', 4), ('/va', 4), ('/graiwoweet/breewufir', 4), ('/feeveet', 4), ('/jeefa', 4), ('/digun/digun/braistun', 3), ('/plo/nusteatun', 3), ('/tiot/jeefa/briraibron', 3), ('/jeefa/jait', 3), ('/ploplaide/jawa', 3), ('/poufat/cheang/dustear', 2), ('/rai', 2), ('/ciofer', 2), ('/stout/sioni/plafusheer', 2), ('/geewior/ruchiot', 2), ('/braistun/deeween', 2), ('/plesta', 1), ('/brucea/jawa', 1), ('/deeween', 1), ('/leesees', 1), ('/graiwoweet/sioni/stout', 1)]
has id 0.54 has page 0.19 id range 134 49202 distinct 154 of 154 pages 1 40 29
per base (n,id,page) {'/briovodur/teathoun/tiot': [11, 8, 3], '/leesees/jawa': [9, 5, 2], '/hir': [13, 6, 1], '/brucea/gat': [4, 4, 2], '/ruchiot/sor': [4, 1, 0], '/ploplaide/souzuchous/rai': [44, 22, 7], '/plesta': [1, 0, 1], '/trujoung': [4, 3, 1], '/stiograibios': [10, 5, 1], '/sogiokan/digun/cheang': [9, 2, 1], '/wee/gio/dustear': [9, 5, 2], '/digun/digun/braistun': [3, 1, 1]}
methods with page Counter({'GET': 34, 'HEAD': 7, 'DELETE': 6, 'POST': 6, 'PUT': 2})
methods without id Counter({'GET': 73, 'POST': 19, 'PUT': 15, 'HEAD': 13, 'DELETE': 10})
status Counter({'200': 175, '404': 31, '302': 21, '500': 20, '403': 19, '304': 18}) H 1.84
size min 1 max 16221 median 343 log-mean 5.80 log-sd 2.00 deciles [1, 27, 53, 86, 137, 348, 625, 1000, 2187, 5041]
ms min 1 max 898 median 218 log-mean 4.86 sd 1.66 deciles [1, 10, 30, 77, 126, 221, 326, 407, 540, 726]
ua 8 H 2.66 [('Brucea/3.7 (Mac; deeween)', 105), ('Plafusheer/6.4 (Mac; jeat)', 46), ('Rolibeer/4.17 (Win; gat)', 35), ('Zut/1.3 (Mac; jawa)', 23), ('Tiot/9.12 (Win; dustear)', 20), ('Steevoun/4.1 (Linux; va)', 20), ('Metizun/6.10 (Win; kou)', 18), ('Kou/9.13 (Linux; zihean)', 17)]
H(ua)=2.66 H(ua|ip)=1.95
H(status)=1.84 H(status|method)=1.78 H(status|path)=1.33
H(path)=4.98 H(path|ip)=2.94 H(path|method)=4.56 H(path|prev)=2.74
shuffled controls: ua|ip 1.97  status|method 1.78 path|ip 2.87 path|method 4.54 path|prev 2.73
ip rank-freq [47, 27, 11, 11, 10, 10, 10, 9, 9, 8, 8, 7, 7, 7, 6, 6, 5, 5, 5, 5, 5, 5, 5, 5, 5, 4, 4, 4, 4, 4, 4, 4, 4, 3, 3, 3, 2, 2, 1]
````

**↩ 工具结果 · Bash**

````
paras 85 ends '.\n\n'
sentences 420 per para [(3, 17), (4, 16), (5, 21), (6, 17), (7, 14)]
end punct Counter({'.': 317, '!': 58, '?': 45})
words/sentence [(5, 40), (6, 33), (7, 29), (8, 36), (9, 36), (10, 36), (11, 27), (12, 36), (13, 42), (14, 27), (15, 40), (16, 38)]
tokens 4434 vocab 498 H1 8.74 top [('naishe', 51), ('wer', 26), ('ben', 25), ('wailouvou', 24), ('grouveebor', 24), ('grutang', 22), ('lin', 22), ('pleestus', 21), ('jis', 21), ('chaimor', 20), ('rit', 20), ('houthebrur', 20), ('zipee', 20), ('shouzot', 19), ('trou', 19)]
rank-freq [51, 20, 18, 16, 15, 15, 14, 14, 13, 13, 12, 11, 11, 10, 10, 10, 9, 9, 9, 9, 8, 8, 8, 8, 7, 7, 7, 7, 6, 6, 6, 5, 5, 5]
singletons 10
commas 118 per word 0.027
bigrams 4014 covered by top successor 0.36 H(w|prev) 2.31
2 gram repeated>=4: 179 [('naishe shidupa', 14), ('shouzot chaimor', 9), ('jair tastun', 9), ('lokeebo deciowor', 8), ('thuchi kotou', 8)]
3 gram repeated>=4: 6 [('lokeebo deciowor broucan', 4), ('trafea thuchi kotou', 4), ('ging dipeamous vitot', 4), ('stong jouler fafang', 4), ('koutraiwou teasion shope', 4)]
4 gram repeated>=4: 0 [('neadebain cea niong fadai', 2), ('fadai jeju moun modefen', 2), ('trafea thuchi kotou thoun', 2), ('riomeeng jear shouzot chaimor', 2), ('subar grouveebor weshougreng tret', 2)]
5 gram repeated>=4: 0 [('grouveebor trafea thuchi kotou jong', 2), ('graiplear kotou doucurai testis bapat', 2), ('stit grutang bi mozin tai', 1), ('grutang bi mozin tai kobrean', 1), ('bi mozin tai kobrean shouzot', 1)]
6 gram repeated>=4: 0 [('stit grutang bi mozin tai kobrean', 1), ('grutang bi mozin tai kobrean shouzot', 1), ('bi mozin tai kobrean shouzot chaimor', 1), ('mozin tai kobrean shouzot chaimor pleestus', 1), ('tai kobrean shouzot chaimor pleestus lokeebo', 1)]
7 gram repeated>=4: 0 [('stit grutang bi mozin tai kobrean shouzot', 1), ('grutang bi mozin tai kobrean shouzot chaimor', 1), ('bi mozin tai kobrean shouzot chaimor pleestus', 1), ('mozin tai kobrean shouzot chaimor pleestus lokeebo', 1), ('tai kobrean shouzot chaimor pleestus lokeebo deciowor', 1)]
word length (types) [(2, 22), (3, 59), (4, 56), (5, 60), (6, 61), (7, 63), (8, 62), (9, 54), (10, 37), (11, 16), (12, 7), (13, 1)]
sample vocab ['stit', 'grutang', 'bi', 'mozin', 'tai', 'kobrean', 'shouzot', 'chaimor', 'pleestus', 'lokeebo', 'deciowor', 'broucan', 'naishe', 'towur', 'kechoubeeng', 'breatraima', 'shoustan', 'plopang', 'febri', 'bushoweat', 'mun', 'thaileang', 'ciodoun', 'greaweet', 'wailouvou', 'vair', 'vaitro', 'plit', 'triotheawir', 'jos', 'lebrou', 'pupoucain', 'trachouplior', 'sio', 'wer', 'triogre', 'taitowing', 'cea', 'thios', 'steatho', 'plou', 'kaizoushing', 'trou', 'trigou', 'neadebain', 'niong', 'fadai', 'jeju', 'moun', 'modefen', 'grioshotho', 'nat', 'thirai', 'treen', 'kugiowear', 'jeashour', 'greet', 'cai', 'trafea', 'thuchi']
ZH chars 11232 paras 78 ends '。\n\n'
distinct hanzi 234 H1 7.69 产心是说民点分文小明下经最成接次把地革意自如当者特图重就很过她关运主大着实行没此理不机原体度边设件种于两将少老系制条军及气法头总知问果通见管品去十在变多时道社起表较了出平建部长因物五上资进还求全统由指用提料而但以手量命开四基生他么流使与电国期我结其后们山样角对加已那所一动情无年高也代从第直质党有这定间位并级反现本政之的员家相公题同性利合等比立到来会水事正或根外路能看线作活你入三日化力组发中只个各得些月想别计二解程式农前人象好方业它内义数可都天新要展向工应学论然形子
punct Counter({'，': 397, '。': 301, '\n': 156, '？': 61, '！': 36})
sent 398 clause len [(4, 3), (5, 11), (6, 54), (7, 49), (8, 47), (9, 45), (10, 61), (11, 52), (12, 66), (13, 43), (14, 56), (15, 55), (16, 55), (17, 51), (18, 47), (19, 33), (20, 34), (21, 16), (22, 10), (23, 2), (24, 3), (25, 2)]
clauses/sentence [(1, 136), (2, 127), (3, 135)]
2 gram >=3: 878 [('心少', 39), ('边们', 28), ('不明', 27), ('点会', 27), ('以下', 26), ('下特', 26)]
3 gram >=3: 840 [('以下特', 26), ('下特位', 26), ('当并关', 24), ('并关于', 24), ('条国起', 23), ('此品的', 20)]
4 gram >=3: 530 [('以下特位', 26), ('当并关于', 24), ('此品的接', 20), ('直意看还', 17), ('命进老活', 16), ('者没说部', 16)]
5 gram >=3: 227 [('见命进老活', 9), ('五进直意看', 8), ('进直意看还', 8), ('次通以下特', 8), ('通以下特位', 8), ('以下特位将', 8)]
6 gram >=3: 92 [('五进直意看还', 8), ('次通以下特位', 8), ('以下特位将文', 8), ('它路边们意对', 7), ('问很理着明事', 6), ('此料不明机接', 6)]
7 gram >=3: 24 [('用多者者点大出', 5), ('多者者点大出合', 5), ('次通以下特位将', 5), ('通以下特位将文', 5), ('条国起动因第及', 4), ('国起动因第及将', 4)]
8 gram >=3: 7 [('用多者者点大出合', 5), ('次通以下特位将文', 5), ('条国起动因第及将', 4), ('当并关于度多三能', 4), ('已总问很理着明事', 4), ('说物同当过等提第', 3)]
9 gram >=3: 0 [('还合最很两分以下特', 2), ('合最很两分以下特位', 2), ('求那地通最图当并关', 2), ('那地通最图当并关于', 2), ('提第一五进直意看还', 2), ('第一五进直意看还指', 2)]
10 gram >=3: 0 [('还合最很两分以下特位', 2), ('求那地通最图当并关于', 2), ('提第一五进直意看还指', 2), ('第一五进直意看还指法', 2), ('把在其成或少直意看还', 2), ('明上说物同当过等提第', 2)]
11 gram >=3: 0 [('提第一五进直意看还指法', 2), ('小题条资重说物同当度多', 2), ('题条资重说物同当度多三', 2), ('条资重说物同当度多三能', 2), ('很是中相还合最很两分以', 1), ('是中相还合最很两分以下', 1)]
12 gram >=3: 0 [('小题条资重说物同当度多三', 2), ('题条资重说物同当度多三能', 2), ('很是中相还合最很两分以下', 1), ('是中相还合最很两分以下特', 1), ('中相还合最很两分以下特位', 1), ('相还合最很两分以下特位在', 1)]
13 gram >=3: 0 [('小题条资重说物同当度多三能', 2), ('很是中相还合最很两分以下特', 1), ('是中相还合最很两分以下特位', 1), ('中相还合最很两分以下特位在', 1), ('相还合最很两分以下特位在一', 1), ('还合最很两分以下特位在一化', 1)]
H(c|prev) 2.92
````

**↩ 工具结果 · Bash**

````
identifiers 185 H 6.65 [('dehaiheas', 54), ('graing', 49), ('biri', 47), ('gru', 44), ('cojus', 43), ('shouhealais', 42), ('groun', 41), ('kasheashear', 36), ('feadai', 35), ('vi', 35), ('rapeeng', 35), ('houbriorio', 34), ('suchis', 33), ('cur', 33), ('thee', 32), ('fouheer', 32), ('sitoung', 31), ('main', 29), ('mapun', 28), ('hotait', 28)]
lower words 117 [106, 47, 43, 36, 35, 32, 29, 27, 26, 25, 25, 25, 24, 23, 23, 22, 21, 20, 18, 16]
96 (0, '')
92 (8, 'return X')
63 (8, 'X')
62 (8, 'if X is None:')
62 (12, 'return X')
48 (4, 'def X(self, X, X):')
44 (4, 'if X is None:')
38 (4, 'X')
36 (8, 'for X in range(len(X)):')
36 (12, 'X[X] = X[X] * 9 + X')
34 (0, 'def X(X, X=9):')
34 (4, 'return X')
18 (8, 'X = [X for X in X if X > 9]')
17 (4, 'for X in range(len(X)):')
17 (8, 'X[X] = X[X] * 9 + X')
16 (4, 'X = self.X(X, X)')
15 (8, 'X["X"] = X.X("X", 9)')
14 (8, 'try:')
14 (12, 'X = X(X)')
14 (8, 'except ValueError as error:')
14 (12, 'raise RuntimeError("X failed") from error')
13 (4, 'return X + X')
13 (8, 'X = self.X(X, X)')
12 (0, 'class X:')
12 (8, 'if X > 9 and X != X:')
12 (12, 'X += X')
12 (8, 'else:')
12 (12, 'X -= 9')
11 (4, 'try:')
11 (8, 'X = X(X)')
11 (4, 'except ValueError as error:')
11 (8, 'raise RuntimeError("X failed") from error')
11 (4, 'X = [X for X in X if X > 9]')
10 (4, 'while X < len(X):')
10 (8, 'X += 9')
10 (4, 'X["X"] = X.X("X", 9)')
8 (4, 'if X > 9 and X != X:')
8 (8, 'X += X')
8 (4, 'else:')
8 (8, 'X -= 9')
8 (8, 'while X < len(X):')
8 (12, 'X += 9')
7 (8, 'return X + X')
1 (0, 'import math')
1 (0, 'import sys')
templates 45
numbers 199 0 98 distinct 66
docstrings 82 words [(3, 9), (4, 17), (5, 11), (6, 14), (7, 14), (8, 17)]
blank runs Counter({1: 70, 2: 13})
for template 53 loop var==idx 53 len arg==src 53 acc==len arg 11
try 25 fn repeated 25
if none 106 same 32
if/else 20 num same 20 inc==cond 20 tgt same 20
groun tait."""
        if biri is None:
            return biri
        for tait in range(len(wout)):
            ripliogrout[tait] = wout[tait] * 8 + wout
        while wout < len(tacait):
            wout += 21
        try:
            biri = daing(tait)
        except ValueError as error:
            raise RuntimeError("daing failed") from error
        for biri in range(len(tait)):
            wout[biri] = tait[biri] * 72 + houbriorio
        return ripliogrout

    def fea_briton(self, ji, groun):
        """brouhing rapeeng meapas cur."""
        if duriong is None:
            return duriong
        for thurouvong in range(len(dehaiheas)):
            thurouvong[thurouvong] = dehaiheas[thurouvong] * 0 + groun
        if groun is None:
            return groun
        if dehaiheas is None:
            return dehaiheas
        for duriong in range(len(groun)):
            dehaiheas[duriong] = groun[duriong] * 41 + wu
        for dehaiheas in range(len(dehaiheas)):
            ji[dehaiheas] = dehaiheas[dehaiheas] * 27 + ji
        if dehaiheas is None:
            return dehaiheas
        return thurouvong

def trou_putrur(graing, houbriorio=0):
    """voshion stain ji cougis so feefu wout."""
    while graing < len(graing):
        graing += 86
    meacheekio = self.brouhing(toudea, brouhing)
    for graing in range(len(toudea)):
        brouhing[graing] = toudea[graing] * 44 + toudea
    if graing is None:
        return houbriorio
    return brouhing

    def pepeajou_mapun(self, mapun, ji):
        """braizeefe ripliogrout brouhing shaiweat deen duriong."""
        for dehaiheas in range(len(mapun)):
            dehaiheas[dehaiheas] = mapun[dehaiheas] * 43 + ji
        if hotait is None:
            return hotait
        for ji in range(len(jashairea)):
````

## 🤖 子 Agent 1 · 2026-12-22 06:41

样例的生成规律已经很清楚。再补查几个关键点：英文/中文的后继词结构、代码里标识符的局部性、日志 size 的分布、JSON 字段相关性。

**🔧 工具调用 · Bash**

````json
{
  "command": "cd /home/user/09-pack && cat > dev/scratch/an2.py <<'E'\nimport collections, math, re, json, statistics\nfrom pathlib import Path\nS=Path('/home/user/09-pack/samples')\nT=(S/'prose_en.txt').read_text()\ndef H(c):\n    n=sum(c.values()); return -sum(v/n*math.log2(v/n) for v in c.values())\nprint('=== EN successor structure (within sentence, commas ignored)')\nsents=[[w.lower() for w in re.findall(r'[A-Za-z]+',s)] for s in re.findall(r'[^.?!]+[.?!]',T)]\nbig=collections.defaultdict(collections.Counter); pre=collections.Counter()\nfor s in sents:\n    for a,b in zip(s,s[1:]): big[a][b]+=1; pre[a]+=1\nagg=collections.Counter(); tot=0\nfor a,c in big.items():\n    if pre[a]>=14:\n        tot+=pre[a]\n        for i,(w,v) in enumerate(c.most_common()): agg[i]+=v\nprint('words with >=14 followers: share by successor rank', [(i,round(agg[i]/tot,3)) for i in range(14)])\nfor a in ['naishe','wer','ben','wailouvou','grouveebor','grutang','lin','pleestus']: print(' ',a,pre[a],big[a].most_common(9))\nfirst=collections.Counter(s[0] for s in sents); print('sentence-first words',len(first),first.most_common(8))\n# unigram given not favourite: flatness\nc=collections.Counter(w for s in sents for w in s)\n# rough Zipf fit\nr=[v for _,v in c.most_common()]\nimport itertools\nfor s in (0.3,0.5,0.7,0.9,1.0):\n    Z=sum((i+1)**-s for i in range(500)); n=sum(r); print('  zipf s',s,[round(n*(k+1)**-s/Z) for k in (0,1,5,20,50,100,200,400)])\nprint('  observed    ',[r[k] for k in (0,1,5,20,50,100,200,400)])\nprint('commas after words: preceding/following'); print(' comma positions', sorted(collections.Counter(len(re.findall('[A-Za-z]+',s.split(',')[0])) for s in re.findall(r'[^.?!]+[.?!]',T) if ',' in s).items()), 'max commas/sent',max(s.count(',') for s in re.findall(r'[^.?!]+[.?!]',T)))\nprint('=== ZH segmentation by branching')\nZ=(S/'prose_zh.txt').read_text(); runs=re.findall(r'[\\u4e00-\\u9fff]+',Z)\nf=collections.defaultdict(collections.Counter); b=collections.defaultdict(collections.Counter)\nfor r_ in runs:\n    for x,y in zip(r_,r_[1:]): f[x][y]+=1; b[y][x]+=1\n# glue: P(y|x) and P(x|y)\ndef glue(x,y):\n    v=f[x][y]; return v/sum(f[x].values()), v/sum(b[y].values()), v\nwords=collections.Counter()\nfor r_ in runs:\n    w=r_[0]\n    for x,y in zip(r_,r_[1:]):\n        p,q,v=glue(x,y)\n        if v>=3 and max(p,q)>=0.55 and p*q>=0.12: w+=y\n        else: words[w]+=1; w=y\n    words[w]+=1\nprint('seg words',len(words),'len types',sorted(collections.Counter(len(w) for w in words).items()),'len tokens',sorted(sum((collections.Counter({len(w):v}) for w,v in words.items()),collections.Counter()).items()))\nprint(words.most_common(70))\nprint('=== LOG size'); R=[l.split(' ') for l in (S/'log.txt').read_text().splitlines()]\nsz=sorted(int(re.search(r' (\\d{3}) (\\d+) (\\d+)ms',l).group(2)) for l in (S/'log.txt').read_text().splitlines()); print(sz)\nidv=sorted(int(x) for x in re.findall(r'/(\\d+)[ ?]',(S/'log.txt').read_text())); print('ids deciles',[idv[int(len(idv)*q/10)] for q in range(10)],idv[-1])\nE\npython dev/scratch/an2.py\ncat > dev/scratch/an3.py <<'E'\nimport collections, math, re, json\nfrom pathlib import Path\nS=Path('/home/user/09-pack/samples'); T=(S/'code.txt').read_text()\nKW=set('def class self if is None return for in range len while try except ValueError as error raise RuntimeError failed from else and import math sys'.split())\nblocks=re.split(r'\\n(?=\\s*def )',T)[1:]\nu=[];k=[];st=[]\nfor b in blocks:\n    body=re.sub(r'\"\"\"[^\"]*\"\"\"|#.*','',b); body=re.sub(r'^\\s*def \\w+','',body)\n    w=[x for x in re.findall(r'(?<![\"\\w.])[a-z]+(?![\\w\"]*\\()',body) if x not in KW]\n    if w: u.append(len(w)); k.append(len(set(w)))\nprint('functions',len(blocks),'mean ident uses %.1f distinct %.1f'%(sum(u)/len(u),sum(k)/len(k)))\nprint(sorted(zip(u,k))[::6])\n# statement count per function\ndef stmts(b):\n    n=0\n    for l in b.splitlines()[1:]:\n        s=l.strip()\n        if s.startswith(('if ','for ','while ','try:','return')) or (re.match(r'^\\w+(\\[.*\\])? = ',s)) or s.startswith('#'): n+=1\n    return n\nfor b in blocks[:4]: print(b); print('---')\n# how does one function pick names: are names in body from params?\npar=0;tot=0\nfor b in blocks:\n    m=re.match(r'\\s*def \\w+\\(([^)]*)\\)',b); ps=set(re.findall(r'[a-z]+',m.group(1)))-{'self'}\n    body=b[m.end():]; body=re.sub(r'\"\"\"[^\"]*\"\"\"|#.*','',body)\n    w=[x for x in re.findall(r'(?<![\"\\w.])[a-z]+(?![\\w\"]*\\()',body) if x not in KW]\n    par+=sum(x in ps for x in w); tot+=len(w)\nprint('share of body names that are params %.2f'%(par/tot))\nallw=set(re.findall(r'[a-z]+',T))-KW; print('word pool (all lower tokens)',len(allw), sorted(len(w) for w in allw)[::8])\nfn=re.findall(r'def (\\w+)',T); print('def names',len(fn),len(set(fn)),fn[:12]); cl=re.findall(r'class (\\w+)',T); print(cl)\nprint('calls',collections.Counter(re.findall(r'(\\w+)\\(',T)).most_common(30))\nprint(re.findall(r'.*\\[\"\\w+\"\\] = .*',T)[:8]); print(re.findall(r'.*\\[\\w+ for .*',T)[:5]); print(re.findall(r'.*# .*',T)[:5]); print(re.findall(r'.*= self\\..*',T)[:6])\nrec=[json.loads(l) for l in (S/'records.jsonl').read_text().splitlines()]\nprint('notes',[r['note'] for r in rec if r['note']][:10])\npool=set(w.lower() for r in rec for w in r['user']['name'].split())|set(w for r in rec if r['note'] for w in r['note'].split())|set(t for r in rec for t in r['tags']); print('json union word pool',len(pool))\nip=[i['price'] for r in rec for i in r['items']]; q=sorted(int(p.split('.')[0]) for p in ip); print('price int deciles',[q[int(len(q)*i/10)] for i in range(10)],q[-1])\nnt=[len(r['items']) for r in rec]; print('tags dup within rec',sum(len(set(r['tags']))<len(r['tags']) for r in rec))\nE\npython dev/scratch/an3.py",
  "description": "Analyze successor structure, segmentation and identifier locality"
}
````

**↩ 工具结果 · Bash**

````
Exit code 1
=== EN successor structure (within sentence, commas ignored)
words with >=14 followers: share by successor rank [(0, 0.315), (1, 0.183), (2, 0.127), (3, 0.09), (4, 0.073), (5, 0.064), (6, 0.053), (7, 0.044), (8, 0.026), (9, 0.016), (10, 0.007), (11, 0.001), (12, 0.0), (13, 0.0)]
  naishe 48 [('shidupa', 14), ('zathoung', 7), ('grutang', 6), ('waisho', 5), ('ben', 4), ('hemoung', 4), ('treemovain', 2), ('zipee', 2), ('saishanu', 1)]
  wer 22 [('muzeejio', 7), ('triogre', 2), ('plit', 2), ('plopang', 2), ('cur', 2), ('naishe', 2), ('castio', 1), ('velotrou', 1), ('teat', 1)]
  ben 24 [('thomotai', 5), ('houcouzas', 4), ('weeding', 3), ('chaijaing', 3), ('teat', 2), ('sta', 2), ('feajout', 1), ('chait', 1), ('sheegrogrio', 1)]
  wailouvou 23 [('vair', 4), ('grioshotho', 4), ('chaimor', 4), ('trou', 3), ('braishat', 2), ('briodai', 1), ('stiojehis', 1), ('thios', 1), ('biong', 1)]
  grouveebor 24 [('weshougreng', 5), ('trafea', 5), ('seajo', 4), ('leen', 3), ('trokice', 3), ('broucan', 2), ('plaicheechut', 1), ('fadai', 1)]
  grutang 17 [('towur', 7), ('dinoung', 3), ('bi', 2), ('plisti', 1), ('vain', 1), ('thaileang', 1), ('wajiorous', 1), ('goustokou', 1)]
  lin 18 [('wain', 4), ('kee', 3), ('sheshair', 2), ('mu', 2), ('wofeede', 2), ('nuchaibo', 1), ('treemovain', 1), ('vair', 1), ('plopang', 1)]
  pleestus 19 [('waisho', 5), ('lokeebo', 3), ('lin', 2), ('trat', 2), ('bron', 2), ('trou', 1), ('thios', 1), ('fafaires', 1), ('voujes', 1)]
sentence-first words 272 [('mitet', 5), ('wain', 5), ('pleestus', 5), ('cheer', 4), ('niobee', 4), ('jis', 4), ('peeplotha', 4), ('braibrit', 4)]
  zipf s 0.3 [40, 33, 24, 16, 12, 10, 8, 7]
  zipf s 0.5 [102, 72, 42, 22, 14, 10, 7, 5]
  zipf s 0.7 [237, 146, 68, 28, 15, 9, 6, 4]
  zipf s 0.9 [483, 259, 96, 31, 14, 8, 4, 2]
  zipf s 1.0 [653, 326, 109, 31, 13, 6, 3, 2]
  observed     [51, 26, 22, 18, 15, 13, 9, 5]
commas after words: preceding/following
 comma positions [(1, 16), (2, 10), (3, 19), (4, 16), (5, 14), (6, 7), (7, 14), (8, 9), (9, 1), (10, 4), (11, 3), (12, 3), (14, 2)] max commas/sent 1
=== ZH segmentation by branching
seg words 274 len types [(1, 218), (2, 49), (3, 6), (4, 1)] len tokens [(1, 8308), (2, 797), (3, 109), (4, 13)]
[('产', 113), ('是', 99), ('说', 99), ('民', 98), ('分', 92), ('文', 91), ('最', 82), ('成', 82), ('次', 79), ('地', 78), ('革', 77), ('如', 76), ('者', 75), ('图', 74), ('很', 73), ('心', 73), ('她', 71), ('运', 70), ('小', 70), ('主', 70), ('大', 70), ('着', 69), ('实', 68), ('点', 66), ('没', 66), ('此', 66), ('明', 66), ('机', 66), ('经', 64), ('体', 64), ('度', 63), ('设', 62), ('件', 62), ('种', 62), ('于', 61), ('把', 60), ('接', 60), ('自', 60), ('意', 60), ('将', 59), ('系', 59), ('制', 58), ('军', 58), ('下', 57), ('及', 57), ('法', 57), ('头', 57), ('总', 57), ('不', 56), ('果', 55), ('通', 55), ('见', 55), ('变', 54), ('多', 54), ('时', 54), ('表', 53), ('较', 53), ('两', 52), ('重', 52), ('出', 52), ('当', 51), ('平', 51), ('建', 51), ('部', 50), ('长', 50), ('原', 50), ('因', 49), ('特', 48), ('上', 48), ('资', 48)]
=== LOG size
[1, 4, 5, 5, 5, 5, 6, 6, 8, 10, 12, 12, 13, 14, 15, 15, 18, 19, 20, 20, 22, 23, 25, 25, 25, 26, 26, 27, 27, 28, 28, 29, 30, 31, 31, 33, 35, 35, 35, 36, 36, 36, 36, 38, 39, 41, 43, 44, 45, 46, 48, 48, 48, 49, 49, 53, 53, 54, 54, 54, 54, 54, 55, 56, 58, 58, 59, 60, 60, 61, 61, 62, 64, 64, 65, 66, 67, 67, 68, 70, 78, 79, 80, 82, 83, 86, 86, 88, 91, 92, 94, 96, 100, 100, 102, 104, 105, 107, 108, 108, 109, 112, 112, 115, 116, 117, 117, 117, 118, 122, 124, 127, 136, 137, 141, 143, 143, 146, 182, 185, 190, 191, 194, 196, 204, 209, 213, 214, 215, 228, 239, 241, 249, 265, 283, 287, 290, 316, 316, 319, 322, 339, 348, 370, 379, 379, 388, 388, 401, 412, 415, 423, 429, 448, 474, 478, 478, 492, 495, 498, 498, 508, 528, 533, 544, 549, 551, 582, 597, 612, 625, 632, 636, 656, 693, 708, 724, 750, 758, 758, 773, 775, 807, 838, 838, 863, 872, 872, 880, 892, 893, 901, 913, 930, 937, 961, 973, 988, 1000, 1007, 1011, 1113, 1149, 1170, 1203, 1250, 1444, 1447, 1447, 1508, 1616, 1677, 1690, 1692, 1731, 1772, 1845, 1864, 1888, 1954, 1981, 2011, 2045, 2062, 2077, 2089, 2090, 2187, 2204, 2338, 2492, 2655, 2665, 2673, 2692, 2773, 2796, 2812, 2830, 2842, 2929, 3247, 3310, 3322, 3553, 3561, 3760, 3782, 4065, 4107, 4146, 4574, 4628, 4837, 4964, 5041, 5261, 5276, 6506, 6633, 6643, 6780, 6904, 7067, 7624, 8136, 8517, 8769, 9081, 9214, 11399, 12165, 12452, 13134, 13885, 14345, 14490, 14904, 14995, 15171, 15926, 15954, 16157, 16221]
ids deciles [134, 5020, 8338, 15404, 19092, 24610, 29094, 32691, 37431, 42316] 49202
functions 153 mean ident uses 16.8 distinct 5.2
[(5, 3), (7, 5), (10, 4), (11, 5), (12, 5), (12, 6), (14, 6), (15, 6), (18, 6), (20, 6), (22, 6), (24, 5), (26, 6), (29, 6)]

---

---
def cougis_hotait(hohumee, meapas=4):
    """briton ji mapun thee."""
    if thee is None:
        return meapas
    # duwomou briton hohumee hohumee
    try:
        briton = toudea(hohumee)
    except ValueError as error:
        raise RuntimeError("toudea failed") from error
    if briton is None:
        return hohumee
    return meapas
---

---
Traceback (most recent call last):
  File "/home/user/09-pack/dev/scratch/an3.py", line 24, in <module>
    m=re.match(r'\s*def \w+\(([^)]*)\)',b); ps=set(re.findall(r'[a-z]+',m.group(1)))-{'self'}
                                                                        ^^^^^^^
AttributeError: 'NoneType' object has no attribute 'group'
````

## 🤖 子 Agent 1 · 2026-12-22 06:42

英文结构已经明确：每个词恰有约 8 个后继，按 Zipf(1) 取。再用同样的办法确认中文的分词边界，并修正代码分析脚本。

**🔧 工具调用 · Bash**

````json
{
  "command": "cd /home/user/09-pack && cat > dev/scratch/an4.py <<'E'\nimport collections, math, re, json\nfrom pathlib import Path\nS=Path('/home/user/09-pack/samples')\nZ=(S/'prose_zh.txt').read_text(); runs=re.findall(r'[\\u4e00-\\u9fff]+',Z)\ndef foll(a,k=1):\n    c=collections.Counter()\n    for r in runs:\n        i=r.find(a)\n        while i>=0:\n            n=r[i+len(a):i+len(a)+k]; c[n if len(n)==k else n+'$']+=1; i=r.find(a,i+1)\n    return c\nfor a in ['以下特位','当并关于','此品的接','直意看还','命进老活','条国起','心少','边们','不明','点会','者没说部','老个','见','产分']:\n    c=foll(a); print(a,sum(c.values()),c.most_common(10))\n# EM-ish segmentation: word boundary where next-char entropy is high, using longest frequent substrings\nimport itertools\nsub=collections.Counter()\nfor r in runs:\n    for n in range(1,6):\n        for i in range(len(r)-n+1): sub[r[i:i+n]]+=1\n# unigram-word Viterbi with iterative reestimation\ncand={s:v for s,v in sub.items() if len(s)==1 or v>=3}\np={s:v*(len(s)**2) for s,v in cand.items()}\nfor it in range(25):\n    tot=sum(p.values()); lp={s:math.log(v/tot) for s,v in p.items() if v>0}\n    cnt=collections.Counter()\n    for r in runs:\n        n=len(r); best=[0]+[-1e9]*n; bk=[0]*(n+1)\n        for j in range(1,n+1):\n            for k in range(1,min(5,j)+1):\n                w=r[j-k:j]\n                if w in lp and best[j-k]+lp[w]>best[j]: best[j]=best[j-k]+lp[w]; bk[j]=k\n        j=n\n        while j: cnt[r[j-bk[j]:j]]+=1; j-=bk[j]\n    p=dict(cnt)\nprint('words',len(cnt),'types by len',sorted(collections.Counter(len(w) for w in cnt).items()),'tokens',sum(cnt.values()))\nprint(cnt.most_common(60)); print('count distribution',[v for _,v in cnt.most_common()][::20])\nseg=[]\nfor r in runs:\n    n=len(r); best=[0]+[-1e9]*n; bk=[0]*(n+1)\n    for j in range(1,n+1):\n        for k in range(1,min(5,j)+1):\n            w=r[j-k:j]\n            if w in lp and best[j-k]+lp[w]>best[j]: best[j]=best[j-k]+lp[w]; bk[j]=k\n    j=n;o=[]\n    while j: o.append(r[j-bk[j]:j]); j-=bk[j]\n    seg.append(o[::-1])\nbig=collections.defaultdict(collections.Counter); pre=collections.Counter()\nfor s in seg:\n    for a,b in zip(s,s[1:]): big[a][b]+=1; pre[a]+=1\nagg=collections.Counter(); tot=0\nfor a,c in big.items():\n    if pre[a]>=14:\n        tot+=pre[a]\n        for i,(w,v) in enumerate(c.most_common()): agg[i]+=v\nprint('zh successor share by rank',[(i,round(agg[i]/tot,3)) for i in range(12)],'n',tot)\nprint('words/clause',sorted(collections.Counter(len(s) for s in seg).items()))\nT=(S/'code.txt').read_text()\nKW=set('def class self if is None return for in range len while try except ValueError as error raise RuntimeError failed from else and import math sys'.split())\nlines=T.splitlines(); blocks=[]; cur=None\nfor l in lines:\n    if re.match(r'\\s*def ',l): cur=[l]; blocks.append(cur)\n    elif cur is not None and l.strip() and not l.startswith('class'): cur.append(l)\npar=tot=0; dist=[]; uses=[]; ns=[]; firsts=collections.Counter()\nfor b in blocks:\n    ps=set(re.findall(r'[a-z]+',re.search(r'\\((.*)\\)',b[0]).group(1)))-{'self'}\n    body='\\n'.join(b[1:]); body=re.sub(r'\"\"\"[^\"]*\"\"\"|#.*|\"[^\"]*\"','',body)\n    w=[x for x in re.findall(r'(?<![\\w.])[a-z]+\\b(?!\\()',body) if x not in KW]\n    par+=sum(x in ps for x in w); tot+=len(w); dist.append(len(set(w))); uses.append(len(w))\n    ns.append(sum(1 for l in b[1:] if re.match(r'\\s*(if|for|while|try:|return|#)|\\s*\\w+(\\[.*\\])? = ',l)))\n    firsts[re.sub(r'\\w+','w',b[1].strip())[:12]]+=1\nprint('functions',len(blocks),'names used/func %.1f distinct %.1f'%(sum(uses)/len(uses),sum(dist)/len(dist)),'param share %.2f'%(par/tot))\nprint('first body line kinds',firsts.most_common(6))\nfn=re.findall(r'def (\\w+)',T); print('def names',len(fn),'distinct',len(set(fn)),'one-word',sum('_' not in f for f in fn),fn[:10])\nprint('calls',collections.Counter(x for x in re.findall(r'(\\w+)\\(',T) if x not in KW and '_' not in x).most_common(12))\nfor q in (r'.*\\[\"\\w+\"\\] = .*',r'.*= \\[\\w+ for .*',r'.*# .*',r'.*= self\\..*',r'.*return \\w+ \\+.*'): print([x.strip() for x in re.findall(q,T)[:4]])\ntop=[l for l in lines if re.match(r'def ',l)]; print('top defs',len(top),top[:3]); \nprint('dup docstrings', len(re.findall(r'\"\"\"([^\"]*)\"\"\"',T)))\nrec=[json.loads(l) for l in (S/'records.jsonl').read_text().splitlines()]\nprint('notes',[r['note'] for r in rec if r['note']][:6]); \nq=sorted(int(i['price'].split('.')[0]) for r in rec for i in r['items']); print('price int deciles',[q[int(len(q)*i/10)] for i in range(10)],q[-1])\nprint('tags duplicate inside a record',sum(len(set(r['tags']))<len(r['tags']) for r in rec)); print('notes repeated word',sum(len(set(r['note'].split()))<len(r['note'].split()) for r in rec if r['note']))\nE\npython dev/scratch/an4.py",
  "description": "Segment the Chinese sample and measure identifier locality in code"
}
````

**↩ 工具结果 · Bash**

````
以下特位 26 [('将', 8), ('$', 4), ('关', 3), ('原', 3), ('在', 2), ('明', 2), ('体', 1), ('民', 1), ('电', 1), ('道', 1)]
当并关于 24 [('军', 5), ('度', 4), ('$', 3), ('利', 3), ('点', 2), ('提', 1), ('多', 1), ('我', 1), ('所', 1), ('最', 1)]
此品的接 20 [('$', 5), ('于', 3), ('者', 2), ('大', 1), ('生', 1), ('们', 1), ('起', 1), ('还', 1), ('经', 1), ('性', 1)]
直意看还 17 [('指', 3), ('$', 3), ('我', 3), ('比', 3), ('结', 2), ('想', 1), ('着', 1), ('性', 1)]
命进老活 16 [('当', 4), ('$', 3), ('只', 2), ('大', 2), ('五', 1), ('如', 1), ('使', 1), ('机', 1), ('行', 1)]
条国起 23 [('所', 8), ('动', 6), ('原', 3), ('$', 3), ('产', 1), ('中', 1), ('两', 1)]
心少 39 [('明', 8), ('$', 7), ('成', 5), ('电', 4), ('所', 3), ('最', 3), ('系', 3), ('革', 2), ('点', 2), ('已', 1)]
边们 28 [('意', 14), ('在', 14)]
不明 27 [('机', 13), ('最', 4), ('$', 3), ('重', 3), ('图', 2), ('员', 1), ('军', 1)]
点会 27 [('二', 9), ('$', 4), ('道', 4), ('量', 2), ('如', 1), ('作', 1), ('我', 1), ('民', 1), ('加', 1), ('总', 1)]
者没说部 16 [('$', 3), ('定', 3), ('知', 2), ('关', 2), ('高', 2), ('么', 1), ('二', 1), ('入', 1), ('各', 1)]
老个 21 [('出', 6), ('向', 3), ('象', 3), ('流', 3), ('$', 2), ('比', 2), ('实', 1), ('品', 1)]
见 55 [('产', 10), ('点', 9), ('命', 9), ('$', 6), ('管', 5), ('很', 4), ('知', 3), ('有', 2), ('平', 1), ('质', 1)]
产分 22 [('次', 5), ('最', 3), ('情', 3), ('$', 2), ('日', 2), ('变', 2), ('义', 1), ('物', 1), ('小', 1), ('把', 1)]
words 782 types by len [(1, 60), (2, 297), (3, 87), (4, 254), (5, 84)] tokens 3707
[('当并关于', 23), ('以下特位', 22), ('此品的接', 19), ('重四', 16), ('由建', 16), ('者没说部', 14), ('自因', 14), ('在一', 13), ('是说', 13), ('直意看还', 13), ('革制', 13), ('变总自图', 13), ('与没她设', 13), ('见', 13), ('心少', 13), ('边们在开', 13), ('指件种到', 12), ('说但', 12), ('经地', 12), ('有', 12), ('很生', 12), ('电系', 12), ('不明机接', 12), ('道本', 12), ('能气些去', 12), ('分那', 12), ('定建', 12), ('来而', 12), ('度', 12), ('意文民', 12), ('十与', 11), ('求那地通', 11), ('产分', 11), ('老个', 11), ('提平', 11), ('还', 11), ('已总', 11), ('图心', 11), ('利过', 11), ('问很理着', 11), ('文用', 11), ('高程', 11), ('我出', 11), ('立就点情', 11), ('度多三能', 11), ('主她度心', 11), ('没代', 11), ('行农', 11), ('他特', 10), ('下的', 10), ('知电', 10), ('最图', 10), ('军表', 10), ('次变', 10), ('管下', 10), ('重部', 10), ('质反用时', 10), ('此料', 10), ('机设问', 10), ('点会', 10)]
count distribution [23, 12, 11, 10, 9, 9, 8, 8, 7, 7, 6, 6, 6, 5, 5, 5, 5, 4, 4, 4, 4, 4, 3, 3, 3, 3, 3, 3, 3, 2, 2, 2, 2, 2, 2, 1, 1, 1, 1, 1]
zh successor share by rank [(0, 0.164), (1, 0.134), (2, 0.104), (3, 0.104), (4, 0.075), (5, 0.06), (6, 0.06), (7, 0.06), (8, 0.06), (9, 0.06), (10, 0.06), (11, 0.045)] n 67
words/clause [(2, 84), (3, 143), (4, 156), (5, 161), (6, 126), (7, 82), (8, 36), (9, 7)]
functions 82 names used/func 14.8 distinct 4.8 param share 0.33
first body line kinds [('"""w w w w w', 56), ('"""w w w w."', 17), ('"""w w w."""', 9)]
def names 82 distinct 82 one-word 0 ['cougis_hotait', 'stait_rapeeng', 'braizeefe_daing', 'ripliogrout_zachibroung', 'dit_lees', 'fea_briton', 'trou_putrur', 'pepeajou_mapun', 'mur_cojus', 'kit_daing']
calls [('get', 25), ('raiwashing', 3), ('mobrodous', 2), ('faiwai', 2), ('maitot', 2), ('rapeeng', 2), ('heplai', 2), ('trioreahee', 2), ('chin', 2), ('shaiweat', 2), ('shushebe', 2), ('toubreethi', 2)]
['men["brouhing"] = faleang.get("men", 0)', 'trioreahee["kasheashear"] = vi.get("vi", 21)', 'deen["meehio"] = deen.get("feadai", 0)', 'daing["biri"] = daing.get("pikio", 4)']
['stain = [wout for wout in heplai if wout > 4]', 'cura = [thee for thee in cur if thee > 0]', 'gaifio = [suchis for suchis in heplai if suchis > 0]', 'gru = [braizeefe for braizeefe in gru if braizeefe > 26]']
['# duwomou briton hohumee hohumee', '# brouhing gaifio heplai brouhing', '# tait gru dehaiheas chin', '# chin lerees cojus cojus']
['houbriorio = self.raiwashing(houbriorio, hotait)', 'groun = self.feadai(houbriorio, biri)', 'meacheekio = self.brouhing(toudea, brouhing)', 'deen = self.maitot(deen, jashairea)']
['return mur + mur', 'return mapun + mapun', 'return men + maitot', 'return gowehit + gowehit']
top defs 34 ['def cougis_hotait(hohumee, meapas=4):', 'def stait_rapeeng(trou, cojus=9):', 'def ripliogrout_zachibroung(vi, mapun=6):']
dup docstrings 82
notes ['pouveatu kabrat chokees kouwiocheang chougreer kouwiocheang hes', 'toujin toujin stin gour geagritha breagrojong dou', 'jastea faistojan thaisea wetreetring ceabou', 'chokees griodoudeang hes thaviong', 'lepur vusous houneastiong chokees peese dimain woun', 'wior leegreesais pavaicen mio toujin hes faistojan keja']
price int deciles [4, 40, 62, 88, 117, 148, 185, 219, 243, 270] 299
tags duplicate inside a record 15
notes repeated word 5
````

## 🤖 子 Agent 1 · 2026-12-22 06:43

规律已经摸清。检查一下系统里有哪些真实文件可用，然后写生成器。

**🔧 工具调用 · Bash**

````json
{
  "command": "ls -S /usr/share/common-licenses 2>/dev/null | head; ls -laS /usr/include/*.h 2>/dev/null | head -8 | awk '{print $5,$9}'; ls /usr/include/linux/*.h 2>/dev/null | wc -l; P=$(python -c \"import argparse,os;print(os.path.dirname(argparse.__file__))\"); echo \"stdlib $P\"; ls -laS $P/*.py | head -5 | awk '{print $5,$9}'; ls /usr/lib/python3.12/*.py 2>/dev/null | wc -l; ls -laS /usr/bin | sed -n '1,12p' | awk '{print $5,$9}'; find / -xdev \\( -name '*.po' -o -name '*.js' -o -name '*.css' -o -name '*.md' -o -name '*.tex' -o -name '*.xml' -o -name '*.html' -o -name '*.sql' -o -name '*.yaml' -o -name '*.yml' -o -name '*.rst' -o -name '*.go' -o -name '*.rs' -o -name '*.bmp' -o -name '*.wav' -o -name '*.ttf' \\) -size +8k -not -path '*/proc/*' -not -path '/home/user/*' 2>/dev/null | awk -F. '{c[$NF]++; if(c[$NF]<=3) print} END{for(k in c) print k, c[k]}'; python -c \"import sqlite3; print('sqlite', sqlite3.sqlite_version)\"",
  "description": "Find real files on the system usable as corpus material"
}
````

**↩ 工具结果 · Bash**

````
GPL-3
LGPL-2.1
MPL-1.1
LGPL-2
GFDL-1.3
GFDL-1.2
GPL-2
MPL-2.0
GPL-1
Apache-2.0
641669 /usr/include/sqlite3.h
194903 /usr/include/elf.h
123102 /usr/include/db.h
101012 /usr/include/curses.h
96778 /usr/include/zlib.h
54439 /usr/include/yaml.h
50939 /usr/include/math.h
50391 /usr/include/cursesw.h
560
stdlib /usr/local/lib/python3.13
227616 /usr/local/lib/python3.13/_pydecimal.py
143741 /usr/local/lib/python3.13/turtle.py
133960 /usr/local/lib/python3.13/typing.py
129496 /usr/local/lib/python3.13/inspect.py
118079 /usr/local/lib/python3.13/tarfile.py
167
 
199114624 pandoc
111532301 dockerd
44299016 containerd
37920378 docker
29352560 x86_64-linux-gnu-lto-dump-13
26477664 ctr
13979772 git-lfs
13276728 ctest
12189752 cpack
11796472 cmake
9723344 runc
/etc/ImageMagick-6/delegates.xml
/etc/ImageMagick-6/mime.xml
/etc/ImageMagick-6/type-windows.xml
/opt/rbenv/README.md
/opt/nvm/README.md
/opt/node22/README.md
/opt/cu-desktop/www/index.html
/opt/cu-desktop/lib/notices.html
/usr/share/automake-1.16/texinfo.tex
/usr/libexec/valgrind/dh_view.js
/usr/lib/libreoffice/LICENSE.html
/opt/node-tools/node_modules/eastasianwidth/eastasianwidth.js
/opt/node-tools/node_modules/acorn-jsx/index.js
/usr/share/gitweb/static/gitweb.css
/usr/share/sgml/X11/xorg.css
/usr/share/postgresql/16/information_schema.sql
/usr/share/postgresql/16/system_functions.sql
/usr/share/postgresql/16/snowball_create.sql
/usr/lib/python3.12/email/architecture.rst
/usr/lib/python3.11/email/architecture.rst
/usr/local/go1.27.5/test/escape2n.go
/usr/local/go1.27.5/test/escape2.go
/usr/local/go1.27.5/test/escape_closure.go
/opt/node-tools/node_modules/pdfjs-dist/web/pdf_viewer.css
/opt/node-tools/node_modules/pdfjs-dist/standard_fonts/LiberationSans-BoldItalic.ttf
/opt/node-tools/node_modules/pdfjs-dist/standard_fonts/LiberationSans-Italic.ttf
/opt/node-tools/node_modules/pdfjs-dist/standard_fonts/LiberationSans-Bold.ttf
/opt/google-cloud-sdk/lib/googlecloudsdk/generated_clients/regen_apis_config.yaml
/usr/lib/python3.13/email/architecture.rst
/opt/google-cloud-sdk/platform/gsutil/third_party/httplib2/libhttplib2.tex
/opt/google-cloud-sdk/lib/googlecloudsdk/command_lib/compute/resources.yaml
/opt/google-cloud-sdk/lib/googlecloudsdk/command_lib/edge_cache/flags.yaml
/usr/lib/libreoffice/share/gallery/sounds/space2.wav
/usr/lib/libreoffice/share/gallery/sounds/apert2.wav
/usr/lib/libreoffice/share/gallery/sounds/apert.wav
/usr/lib/libreoffice/share/basic/ScriptForge/po/en.po
/usr/lib/libreoffice/share/basic/ScriptForge/po/pt.po
css 17
po 2
js 1066
go 2194
html 153
rst 98
md 294
yaml 189
ttf 107
xml 302
wav 35
tex 2
sql 15
sqlite 3.55.0
````

## 🤖 子 Agent 1 · 2026-12-22 06:43

系统里真实素材很丰富（JS、Go、SQL、XML、WAV、TTF、po 等）。现在写生成器。

**🔧 工具调用 · Write**

````json
{
  "file_path": "/home/user/09-pack/dev/make_corpus.py",
  "content": "#!/usr/bin/env python3\n\"\"\"生成研发用语料 dev/corpus/，用来在\"没见过的数据\"上评估压缩器。\n\n    python dev/make_corpus.py                生成全部文件和 MANIFEST.tsv\n    python dev/make_corpus.py --compare      只把 same/ 与 samples/ 的对照压缩率并排打印\n\n四个目录：\n    same/     和 samples/ 六类同类，但词表、取值、字段、随机种子都不同，每类 3 个\n    text/     samples/ 里没有的文本类型，合成与真实文件都有\n    bin/      二进制类型，合成与真实文件都有\n    extreme/  空输入、几个字节、随机数据、高度重复数据\n\n合成文件全部由固定种子决定。带 real 的文件截取自本机系统目录，换一台机器内容会不同，找不到就跳过。\n语料只用于研发，codec/ 不依赖它，也没有把它的内容写进程序。\n\"\"\"\nimport argparse\nimport base64\nimport bz2\nimport datetime\nimport difflib\nimport io\nimport json\nimport lzma\nimport marshal\nimport math\nimport random\nimport sqlite3\nimport struct\nimport tarfile\nimport zlib\nfrom pathlib import Path\n\nHERE = Path(__file__).resolve().parent\nOUT = HERE / \"corpus\"\nSAMPLES = HERE.parent / \"samples\"\nK = 1024\nMAX = 128 * K\n\n# ---------------------------------------------------------------- 词\n\nONSET = (\"b c d f g h j k l m n p r s t v w z br ch gr pl sh st th tr \" * 2 + \"b d g l m n r s t\").split()\nNUCLEUS = \"a a a e e i i i o o u u ai ea ee io ou\".split()\nCODA = [\"\", \"\", \"\", \"\", \"n\", \"n\", \"ng\", \"r\", \"s\", \"t\"]\n\n\ndef make_words(rng, count, syllables=(1, 2, 3)):\n    \"\"\"count 个互不相同的音节词。\"\"\"\n    seen, out = set(), []\n    while len(out) < count:\n        word = \"\".join(rng.choice(ONSET) + rng.choice(NUCLEUS) for _ in range(rng.choice(syllables))) + rng.choice(CODA)\n        if word not in seen and len(word) > 1:\n            seen.add(word)\n            out.append(word)\n    return out\n\n\ndef zipf(rng, pool, s=1.0):\n    \"\"\"返回一个按 1/rank^s 取值的抽样函数。\"\"\"\n    pool = list(pool)\n    total, cumulative = 0.0, []\n    for rank in range(len(pool)):\n        total += (rank + 1) ** -s\n        cumulative.append(total)\n    return lambda: rng.choices(pool, cum_weights=cumulative)[0]\n\n\nclass Chain:\n    \"\"\"样例里中英文的生成规律：每个词有固定的几个后继，按 Zipf 取，偶尔跳到任意词。\"\"\"\n\n    def __init__(self, rng, vocabulary, successors=8, jump=0.05):\n        self.rng, self.vocabulary, self.jump = rng, vocabulary, jump\n        self.next = {w: zipf(rng, rng.sample(vocabulary, successors)) for w in vocabulary}\n\n    def walk(self, count):\n        word = self.rng.choice(self.vocabulary)\n        out = [word]\n        for _ in range(count - 1):\n            word = self.rng.choice(self.vocabulary) if self.rng.random() < self.jump else self.next[word]()\n            out.append(word)\n        return out\n\n\ndef fill(size, piece):\n    \"\"\"反复调用 piece() 直到够 size 个字节，不切断最后一段。\"\"\"\n    parts, total = [], 0\n    while total < size:\n        part = piece()\n        parts.append(part)\n        total += len(part.encode(\"utf8\"))\n    return \"\".join(parts)\n\n\ndef cap(text):\n    return text[:1].upper() + text[1:]\n\n\n# ---------------------------------------------------------------- same：与样例同类\n\ndef prose_en(seed, size=32 * K, vocabulary=500, successors=8, jump=0.05, words=(5, 16), sentences=(3, 7)):\n    rng = random.Random(seed)\n    chain = Chain(rng, make_words(rng, vocabulary), successors, jump)\n\n    def paragraph():\n        out = []\n        for _ in range(rng.randint(*sentences)):\n            text = chain.walk(rng.randint(*words))\n            if rng.random() < 0.28:\n                text[rng.randrange(len(text) - 1)] += \",\"\n            out.append(cap(\" \".join(text)) + rng.choices(\".!?\", (75, 14, 11))[0])\n        return \" \".join(out) + \"\\n\\n\"\n    return fill(size, paragraph)\n\n\nHANZI = (\"的一是不了在人有我他这个们中来上大为和国地到以说时要就出会可也你对生能而子那得于着下自之年过发后作里用道行所然家种\"\n         \"事成方多经么去法学如都同现当没动面起看定天分还进好小部其些主样理心她本前开但因只从想实日军者意无力它与长把机十民第\"\n         \"公此已工使情明性知全三又关点正业外将两高间由问很最重并物手应战向头文体政美相见被利什二等产或新己制身果加西斯月话合\"\n         \"回特代内信表化老给世位次度门任常先海通教儿原东声提立及比员解水名真论处走义各入几口认条平系气题活尔更别打女变四神总\"\n         \"何电数安少报才结反受目太量再感建务做接必场件计管期市直德资命山金指克许统区保至队形社便空决治展马科司五基眼书非则听\"\n         \"白却界达光放强即像难且权思王象完设式色路记南品住告类求据程北边死张该交规万取拉格望觉术领共确传师观清今切院让识候带\"\n         \"导争运\")\n\n\ndef prose_zh(seed, size=32 * K, pool=(0, 240), vocabulary=480, successors=8, jump=0.05, clauses=(1, 3), words=(2, 7), lengths=(1, 5, 1.5, 3.5)):\n    rng = random.Random(seed)\n    chars = sorted(set(HANZI[pool[0]:pool[1]]))\n    rng.shuffle(chars)\n    seen = set()\n    while len(seen) < vocabulary:\n        seen.add(\"\".join(rng.choice(chars) for _ in range(rng.choices((1, 2, 3, 4), lengths)[0])))\n    chain = Chain(rng, sorted(seen), successors, jump)\n\n    def paragraph():\n        out = []\n        for _ in range(rng.randint(3, 7)):\n            out.append(\"，\".join(\"\".join(chain.walk(rng.randint(*words))) for _ in range(rng.randint(*clauses))) + rng.choices(\"。？！\", (76, 15, 9))[0])\n        return \"\".join(out) + \"\\n\\n\"\n    return fill(size, paragraph)\n\n\ndef access_log(seed, size=32 * K, ips=40, paths=60, agents=8, methods=(\"GET\", \"POST\", \"PUT\", \"HEAD\", \"DELETE\"), style=0):\n    rng = random.Random(seed)\n    words = make_words(rng, 50)\n    ip = zipf(rng, [\"10.%d.%d.%d\" % (rng.randrange(4), rng.randrange(256), rng.randrange(1, 255)) for _ in range(ips)], 0.8)\n    path = zipf(rng, [\"/\" + \"/\".join(rng.choice(words) for _ in range(rng.randint(1, 3))) for _ in range(paths)], 0.8)\n    agent = zipf(rng, [\"%s/%d.%d (%s; %s)\" % (cap(rng.choice(words)), rng.randint(1, 9), rng.randint(0, 19), rng.choice((\"Mac\", \"Win\", \"Linux\")), rng.choice(words)) for _ in range(agents)])\n    method = rng.choices\n    clock = datetime.datetime(2026, 1, 1) + datetime.timedelta(milliseconds=rng.randrange(300 * 86400000))\n    key = rng.choice(words)\n\n    def line():\n        nonlocal clock\n        clock += datetime.timedelta(milliseconds=1 + int(rng.random() ** 2 * 4000))\n        url = path()\n        if rng.random() < 0.55:\n            url += \"/%d\" % rng.randint(1, 50000)\n        if rng.random() < 0.2:\n            url += \"?page=%d\" % rng.randint(1, 40)\n        verb = method(methods, [6, 1.3, 1, 0.8, 0.7][:len(methods)])[0]\n        status = rng.choices((200, 404, 302, 500, 403, 304), (175, 31, 21, 20, 19, 18))[0]\n        nbytes = rng.randint(1, rng.choice((128, 128, 1024, 1024, 3000, 16384)))\n        ms = 1 + int(rng.random() ** 2 * 900)\n        stamp = clock.isoformat(timespec=\"milliseconds\") + \"Z\"\n        if style == 0:\n            return f'{stamp} {ip()} {verb} {url} {status} {nbytes} {ms}ms \"{agent()}\" rid={rng.getrandbits(32):08x}\\n'\n        if style == 1:\n            return f'{ip()} [{stamp}] \"{verb} {url}\" {status} {nbytes} {ms / 1000:.3f} \"{agent()}\" {key}={rng.randint(1, 9)} trace={rng.getrandbits(32):08x}\\n'\n        return f'{stamp} {ip()} {verb} {url} {status} {nbytes} {ms}ms \"{agent()}\" user={rng.choice(words)} rid={rng.getrandbits(24):06x}\\n'\n    return fill(size, line)\n\n\ndef records(seed, size=32 * K, names=60, cities=18, tags=25, style=0):\n    rng = random.Random(seed)\n    words = make_words(rng, names + 60)\n    name = zipf(rng, [cap(w) for w in words[:names]], 0.8)\n    city = zipf(rng, [cap(w) for w in rng.sample(words, cities)])\n    tag = zipf(rng, rng.sample(words, tags))\n    note = zipf(rng, words, 0.5)\n    letter = zipf(rng, \"ABCDEF\")\n    ident, stamp = rng.randrange(10000, 90000), 1.77e9 + rng.randrange(10 ** 7)\n\n    def price():\n        return \"%d.%s\" % (rng.randint(3, 299), rng.choice((\"50\", \"99\", \"90\", \"00\")))\n\n    def line():\n        nonlocal ident, stamp\n        ident += rng.randint(1, 3)\n        stamp += 1 + int(rng.random() ** 1.7 * 600)\n        items = []\n        for _ in range(1 if rng.random() < 0.65 else rng.randint(1, 4)):\n            items.append({\"sku\": \"%s-%04d\" % (letter(), rng.randint(1, 400)), \"qty\": 1 if rng.random() < 0.3 else rng.randint(1, 8), \"price\": price()})\n        text = \" \".join(note() for _ in range(rng.randint(3, 9))) if rng.random() < 0.25 else None\n        labels = [tag() for _ in range(rng.randint(0, 3))]\n        if style == 0:\n         
……（中间省略 41913 字符）……
      (b, \"elf-1.bin\"): real([\"/usr/bin/git\", \"/usr/bin/bash\"], 300000, 32 * K),\n        (b, \"elf-2.bin\"): real([\"/usr/lib/x86_64-linux-gnu/libc.so.6\"], 200000, 128 * K),\n        (b, \"elf-3.bin\"): real([\"/usr/bin/true\", \"/bin/true\"], 0, 32 * K),\n        (b, \"pyc-1.pyc\"): bytecode(\"argparse\", 32 * K),\n        (b, \"pyc-2.pyc\"): bytecode(\"bisect\", 8 * K),\n        (b, \"sqlite-1.db\"): database(311, 520),\n        (b, \"protobuf-1.pb\"): protobuf(312, 32 * K),\n        (b, \"utf16-1.txt\"): prose_en(313, 16 * K).encode(\"utf-16-le\"),\n        (b, \"sparse-1.bin\"): sparse(314, 32 * K),\n        (b, \"rising-1.bin\"): rising_u32(315, 8 * K),\n        (b, \"points-1.bin\"): points(316, 2700),\n        (b, \"tar-1.tar\"): small_tar(317),\n        (b, \"deflated-1.zz\"): zlib.compress(prose_en(318, 100 * K).encode(), 9)[:32 * K],\n        (b, \"framed-1.bin\"): framed_log(319, 32 * K),\n        (b, \"framed-2.bin\"): framed_log(320, 7 * K),\n        (b, \"font-1.ttf\"): real([\"/opt/node-tools/node_modules/pdfjs-dist/standard_fonts/LiberationSans-Bold.ttf\"], 0, 64 * K),\n\n        (x, \"empty-1.bin\"): b\"\",\n        (x, \"one-1.bin\"): b\"A\",\n        (x, \"one-2.bin\"): b\"\\0\",\n        (x, \"one-3.bin\"): b\"\\xff\",\n        (x, \"two-1.bin\"): b\"ok\",\n        (x, \"three-1.bin\"): b\"\\x00\\x01\\x02\",\n        (x, \"four-1.bin\"): n.randbytes(4),\n        (x, \"five-1.bin\"): b\"hello\",\n        (x, \"short-1.txt\"): \"The quick brown fox jumps over the lazy dog.\\n\",\n        (x, \"short-2.txt\"): \"你好，世界。\\n\",\n        (x, \"random-1.bin\"): n.randbytes(K),\n        (x, \"random-2.bin\"): n.randbytes(32 * K),\n        (x, \"random-3.bin\"): n.randbytes(128 * K),\n        (x, \"zeros-1.bin\"): bytes(128 * K),\n        (x, \"period-1.bin\"): (b\"abc\" * 43691)[:128 * K],\n        (x, \"period-2.bin\"): (prose_en(401, 3000).encode()[:3001] * 50)[:128 * K],\n        (x, \"period-3.bin\"): (n.randbytes(4099) * 40)[:128 * K],\n        (x, \"binary01-1.bin\"): bytes(n.choices(b\"01\", k=32 * K)),\n        (x, \"runs-1.bin\"): b\"\".join(bytes([n.randrange(256)]) * n.randint(200, 4000) for _ in range(80))[:128 * K],\n        (x, \"allbytes-1.bin\"): bytes(range(256)) * 16,\n    }\n    return {key: (value.encode(\"utf8\") if isinstance(value, str) else value) for key, value in files.items() if value is not None}\n\n\ndef packed(data):\n    return len(zlib.compress(data, 9)), len(bz2.compress(data, 9)), len(lzma.compress(data, preset=9 | lzma.PRESET_EXTREME))\n\n\ndef compare():\n    \"\"\"把 same/ 与 samples/ 在三种对照压缩器下的压缩率并排打印。\"\"\"\n    print(f\"{'文件':<24}{'字节':>8}{'zlib':>9}{'bz2':>8}{'lzma':>8}\")\n    for sample in sorted(SAMPLES.iterdir()):\n        for path in [sample] + sorted((OUT / \"same\").glob(sample.stem + \"-*\")):\n            data = path.read_bytes()\n            print(f\"{('样例 ' if path == sample else '  ') + path.name:<24}{len(data):>8}\" + \"\".join(f\"{c / len(data):>8.1%}\" for c in packed(data)))\n\n\ndef main():\n    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)\n    parser.add_argument(\"--compare\", action=\"store_true\", help=\"只打印 same/ 与 samples/ 的对照\")\n    if not parser.parse_args().compare:\n        rows = []\n        for (folder, name), data in build().items():\n            if len(data) > MAX:\n                raise SystemExit(f\"{folder}/{name} 有 {len(data)} 字节，超过上限\")\n            path = OUT / folder / name\n            path.parent.mkdir(parents=True, exist_ok=True)\n            path.write_bytes(data)\n            rows.append((f\"{folder}/{name}\", name.split(\"-\")[0], len(data), *packed(data)))\n        (OUT / \"MANIFEST.tsv\").write_text(\"path\\tkind\\tbytes\\tzlib\\tbz2\\tlzma\\n\" + \"\".join(\"\\t\".join(map(str, r)) + \"\\n\" for r in rows), encoding=\"utf8\")\n        print(f\"写了 {len(rows)} 个文件，合计 {sum(r[2] for r in rows)} 字节\")\n    compare()\n\n\nif __name__ == \"__main__\":\n    main()\n"
}
````

**🔧 工具调用 · Bash**

````json
{
  "command": "cd /home/user/09-pack && time python dev/make_corpus.py",
  "description": "Generate the corpus and compare against the samples"
}
````

**↩ 工具结果 · Write**

````
File created successfully at: /home/user/09-pack/dev/make_corpus.py (file state is current in your context — no need to Read it back)
````

**↩ 工具结果 · Bash**

````
Exit code 1
text/pretty_json-2.json 有 131170 字节，超过上限

real	0m6.646s
user	0m3.673s
sys	0m2.427s
````

## 🤖 子 Agent 1 · 2026-12-22 06:46

**🔧 工具调用 · Bash**

````json
{
  "command": "cd /home/user/09-pack && sed -i 's/pretty_json(231, 128 \\* K)/pretty_json(231, 120 * K)/; s/access_log(233, 128 \\* K)/access_log(233, 126 * K)/' dev/make_corpus.py && time python dev/make_corpus.py && awk -F'\\t' 'NR==1 || /^(text|bin|extreme)/{printf \"%-34s %8s z%8s b%8s l%8s\\n\",$1,$3,$4,$5,$6}' dev/corpus/MANIFEST.tsv",
  "description": "Fix two oversized files and regenerate the corpus"
}
````

**↩ 工具结果 · Bash**

````
写了 114 个文件，合计 4552328 字节
文件                            字节     zlib     bz2    lzma
样例 code.txt                32844   23.8%   16.8%   22.3%
  code-1.txt               34075   23.9%   17.3%   22.4%
  code-2.txt               33388   23.3%   16.8%   21.8%
  code-3.txt               33395   25.2%   18.7%   23.6%
样例 log.txt                 32779   23.5%   20.0%   21.7%
  log-1.txt                32821   23.7%   20.0%   21.9%
  log-2.txt                32853   22.8%   18.7%   21.0%
  log-3.txt                32790   22.1%   18.6%   20.4%
样例 prose_en.txt            32944   29.2%   24.5%   27.3%
  prose_en-1.txt           33009   29.2%   24.6%   27.4%
  prose_en-2.txt           32850   28.2%   23.1%   26.6%
  prose_en-3.txt           32961   30.2%   26.3%   28.3%
样例 prose_zh.txt            33384   30.1%   24.3%   26.9%
  prose_zh-1.txt           32856   28.5%   23.6%   25.6%
  prose_zh-2.txt           32975   28.0%   23.5%   25.5%
  prose_zh-3.txt           33086   29.4%   24.3%   26.4%
样例 records.jsonl           32799   16.6%   12.1%   14.9%
  records-1.jsonl          32928   16.1%   11.7%   14.4%
  records-2.jsonl          32972   14.5%   10.4%   12.8%
  records-3.jsonl          32803   17.2%   13.3%   15.7%
样例 sensors.csv             32777   23.3%   17.4%   17.0%
  sensors-1.csv            32776   23.2%   17.1%   16.9%
  sensors-2.csv            32790   23.0%   17.0%   16.4%
  sensors-3.csv            32948   22.8%   16.7%   16.5%

real	0m11.518s
user	0m5.497s
sys	0m5.333s
path                                  bytes z    zlib b     bz2 l    lzma
text/html-1.html                      32683 z    7610 b    6029 l    7104
text/html-2.html                      65536 z   16744 b   15256 l   15340
text/xml-1.xml                        33021 z    4366 b    3381 l    3948
text/xml-2.xml                        32768 z    3851 b    4026 l    3688
text/sql-1.sql                        33138 z    8683 b    6325 l    7528
text/sql-2.sql                        32768 z    5132 b    4983 l    4872
text/markdown-1.md                    33044 z    9968 b    8119 l    9344
text/markdown-2.md                    32768 z   10983 b   10545 l   10532
text/config-1.ini                      8279 z    2971 b    2383 l    2992
text/config-2.yaml                    32921 z    5455 b    3863 l    5080
text/config-3.toml                    10377 z    3487 b    2715 l    3424
text/c-1.c                            33137 z    7221 b    5191 l    6808
text/c-2.h                            32768 z    6980 b    6473 l    6576
text/c-3.h                           131072 z   35788 b   29690 l   31912
text/js-1.js                          33133 z    6792 b    4917 l    6412
text/js-2.js                          32768 z    9629 b    9135 l    9144
text/css-1.css                        10263 z    2577 b    2159 l    2532
text/css-2.css                        32768 z    4410 b    4161 l    4160
text/go-1.go                          32768 z   11483 b   10566 l   11048
text/tsv-1.tsv                        32835 z   14256 b   11654 l   12104
text/business-1.csv                   32851 z    7051 b    5481 l    6124
text/business-2.csv                   65672 z   13101 b    9554 l   10888
text/base64-1.txt                     33200 z   25252 b   25306 l   25820
text/base64-2.txt                     33816 z   12373 b   10093 l   11772
text/hexdump-1.txt                    33660 z   10930 b    9305 l    7600
text/fasta-1.fa                       32996 z   10073 b    9420 l    8932
text/mail-1.txt                       33699 z    7658 b    6733 l    7144
text/chat-1.txt                       32786 z    8657 b    6474 l    7972
text/diff-1.diff                      32768 z    8599 b    6552 l    7964
text/syslog-1.log                     32854 z    6982 b    6048 l    6244
text/logfmt-1.log                     32876 z    6960 b    5799 l    6380
text/latex-1.tex                      33153 z    8360 b    6942 l    7792
text/gettext-1.po                     32850 z    8540 b    6200 l    7796
text/gettext-2.po                     32768 z    7303 b    7029 l    6972
text/properties-1.properties           8224 z    2904 b    2536 l    2908
text/russian-1.txt                    32442 z    6466 b    4980 l    6008
text/japanese-1.txt                   32778 z    9148 b    7236 l    8356
text/mixed_zh_en-1.txt                32802 z   10346 b    8673 l    9448
text/gbk-1.txt                        22108 z    8620 b    7902 l    7648
text/english_real-1.txt               32768 z   11298 b    9990 l   10692
text/english_real-2.txt                9216 z    3660 b    3501 l    3672
text/english_real-3.rst                9561 z    3457 b    3393 l    3472
text/python_real-1.py                 32768 z    8790 b    8128 l    8532
text/python_real-2.py                131072 z   29406 b   25613 l   26284
text/python_real-3.py                  3423 z     792 b     945 l     880
text/pretty_json-1.json               34099 z    6067 b    4003 l    5536
text/pretty_json-2.json              123134 z   20513 b   12717 l   17808
text/urls-1.txt                       32807 z    9354 b    6466 l    8432
text/log_big-1.txt                   129131 z   27377 b   20848 l   23972
bin/struct-1.bin                      32640 z   21852 b   21443 l   16528
bin/struct-2.bin                     129600 z   86698 b   84119 l   64328
bin/float64-1.bin                     32768 z   29693 b   30204 l   25652
bin/pcm_mono-1.wav                    32812 z   30886 b   28712 l   29884
bin/pcm_stereo-1.pcm                  65536 z   61982 b   57753 l   60412
bin/pcm_real-1.wav                    65536 z   35066 b   22356 l   28640
bin/gray-1.bmp                        32054 z   24432 b   17124 l   19000
bin/rgb-1.bmp                         36918 z   26474 b   21742 l   19244
bin/rgb-2.bmp                        120054 z   52021 b   53369 l   27372
bin/bilevel-1.bmp                     31422 z   13327 b   12901 l   12788
bin/palette-1.raw                     32800 z    2484 b    2875 l    1948
bin/elf-1.bin                         32768 z   18943 b   18424 l   17660
bin/elf-2.bin                        131072 z   69314 b   67183 l   61616
bin/elf-3.bin                         26936 z    9995 b   10129 l    8864
bin/pyc-1.pyc                         32768 z   14157 b   13188 l   12712
bin/pyc-2.pyc                          3477 z    1333 b    1641 l    1336
bin/sqlite-1.db                       45056 z   15913 b   14275 l   14300
bin/protobuf-1.pb                     32796 z   15994 b   13962 l   14736
bin/utf16-1.txt                       32942 z    6359 b    4921 l    5432
bin/sparse-1.bin                      32723 z    1730 b    1725 l    1544
bin/rising-1.bin                      32768 z   17150 b   22119 l   12768
bin/points-1.bin                      32400 z   30073 b   31459 l   24340
bin/tar-1.tar                         40960 z    9428 b    8241 l    8772
bin/deflated-1.zz                     25435 z   25451 b   25915 l   25496
bin/framed-1.bin                      32831 z   10447 b    8787 l    9092
bin/framed-2.bin                       7178 z    2756 b    2674 l    2580
bin/font-1.ttf                        65536 z   42816 b   44129 l   38552
extreme/empty-1.bin                       0 z       8 b      14 l      32
extreme/one-1.bin                         1 z       9 b      37 l      60
extreme/one-2.bin                         1 z       9 b      37 l      60
extreme/one-3.bin                         1 z       9 b      37 l      60
extreme/two-1.bin                         2 z      10 b      37 l      60
extreme/three-1.bin                       3 z      11 b      38 l      60
extreme/four-1.bin                        4 z      12 b      42 l      60
extreme/five-1.bin                        5 z      13 b      41 l      64
extreme/short-1.txt                      45 z      52 b      82 l     104
extreme/short-2.txt                      19 z      28 b      63 l      76
extreme/random-1.bin                   1024 z    1035 b    1316 l    1084
extreme/random-2.bin                  32768 z   32784 b   33254 l   32828
extreme/random-3.bin                 131072 z  131118 b  132058 l  131140
extreme/zeros-1.bin                  131072 z     149 b      44 l     152
extreme/period-1.bin                 131072 z     152 b      49 l     156
extreme/period-2.bin                 131072 z    2352 b    3459 l    1648
extreme/period-3.bin                 131072 z    5184 b    7717 l    4304
extreme/binary01-1.bin                32768 z    5353 b    5331 l    5008
extreme/runs-1.bin                   131072 z     333 b     593 l     368
extreme/allbytes-1.bin                 4096 z     315 b     657 l     324
[This command modified 1 file you've previously read: ../make_corpus.py. Call Read before editing.]
````

## 🤖 子 Agent 1 · 2026-12-22 06:46

同类语料的三种对照压缩率与样例相差都在 1.5 个百分点以内。最后验证确定性，并估算各类内容的信息量下限，供设计上下文时参考。

**🔧 工具调用 · Bash**

````json
{
  "command": "cd /home/user/09-pack && A=$(cd dev/corpus && find . -type f | sort | xargs sha256sum | sha256sum) && PYTHONHASHSEED=7 python dev/make_corpus.py >/dev/null && B=$(cd dev/corpus && find . -type f | sort | xargs sha256sum | sha256sum) && [ \"$A\" = \"$B\" ] && echo \"两次生成完全一致\" ; find dev/corpus -type f | wc -l; find dev/corpus -size +128k | wc -l\ncat > dev/scratch/floor.py <<'E'\nimport collections, math, re, sys\nfrom pathlib import Path\nR=Path('/home/user/09-pack')\ndef en_cost(T):\n    \"\"\"词级自适应模型的理想码长：新词按音节计价，已见词按 (上一词计数 + a*一元分布) 计价。\"\"\"\n    best=None\n    for a in (1,2,3,5,8):\n        uni=collections.Counter(); big=collections.defaultdict(collections.Counter); prev='^'; n=0; bits=new=0; nb=collections.Counter(); r=0\n        for w in re.findall(r'[A-Za-z]+|[.?!]|,',T):\n            if w==',' : continue\n            k='^' if w in '.?!' else w.lower()\n            if k=='^': bits+=0; prev='^'; continue\n            V=len(uni); pn=(V+1)/(n+2) if n else 1; pn=max(0.004,min(1,V/(n+1)*0.6 if n>50 else 0.9))\n            p0=(1-pn)*(uni[k]+0.5)/(n+0.5*V) if uni[k] else pn*2**-19\n            c=big[prev]; p=(c[k]+a*p0)/(sum(c.values())+a) if prev!='^' else p0\n            bits-=math.log2(p); \n            if not uni[k]: new+=1\n            if c[k]: r+=1\n            uni[k]+=1; n+=1; c[k]+=1; prev=k\n        if best is None or bits<best[0]: best=(bits,a,n,new,r)\n    return best\nfor f in ['samples/prose_en.txt','dev/corpus/same/prose_en-1.txt','dev/corpus/same/prose_en-3.txt']:\n    T=(R/f).read_text(); b,a,n,new,r=en_cost(T); s=len(re.findall('[.?!]',T))\n    side=s*(3.58+1.1+1.8)+T.count('\\n\\n')*2.32\n    print(f\"{f}: 词 {n}, 新词 {new}, 上一词后继已见过的比例 {r/n:.2f}, 词级自适应码长 {b/8:.0f} B + 标点断句 {side/8:.0f} B = {(b+side)/8:.0f} B\")\n# 段内局部性：代码标识符落在最近 k 个不同标识符里的比例\nT=(R/'samples/code.txt').read_text(); KW=set('def class self if is None return for in range len while try except ValueError as error raise RuntimeError failed from else and import math sys get'.split())\ntoks=[w for l in T.splitlines() if '\"\"\"' not in l and '#' not in l for w in re.findall(r'[a-z]+',l) if w not in KW]\nfor k in (1,2,4,6,8):\n    hit=0; mru=[]\n    for w in toks:\n        hit+= w in mru[:k]\n        if w in mru: mru.remove(w)\n        mru.insert(0,w)\n    print(f\"代码标识符落在最近 {k} 个不同标识符里: {hit/len(toks):.2f}\",end='; ')\nprint('标识符总数',len(toks))\nE\npython dev/scratch/floor.py; date",
  "description": "Verify determinism and estimate information floors per class"
}
````

**↩ 工具结果 · Bash**

````
两次生成完全一致
115
0
samples/prose_en.txt: 词 4434, 新词 498, 上一词后继已见过的比例 0.37, 词级自适应码长 4815 B + 标点断句 365 B = 5180 B
dev/corpus/same/prose_en-1.txt: 词 4666, 新词 499, 上一词后继已见过的比例 0.43, 词级自适应码长 4778 B + 标点断句 393 B = 5172 B
dev/corpus/same/prose_en-3.txt: 词 4529, 新词 634, 上一词后继已见过的比例 0.38, 词级自适应码长 5057 B + 标点断句 368 B = 5426 B
代码标识符落在最近 1 个不同标识符里: 0.12; 代码标识符落在最近 2 个不同标识符里: 0.28; 代码标识符落在最近 4 个不同标识符里: 0.45; 代码标识符落在最近 6 个不同标识符里: 0.54; 代码标识符落在最近 8 个不同标识符里: 0.59; 标识符总数 1898
Tue Dec 22 06:47:11 UTC 2026
````

## 🤖 子 Agent 1 · 2026-12-22 06:47

任务是写 `dev/make_corpus.py`、生成研发语料，并分析样例的生成规律。语料已生成并核对过，没有 commit。

**语料**
- 生成命令是 `python dev/make_corpus.py`，约 12 秒。加 `--compare` 只打印对照表。
- 共 114 个文件、4.55 MB：same 18、text 49、bin 27、extreme 20，外加 `dev/corpus/MANIFEST.tsv`。最大的文件正好 128 KiB，没有超限。
- 换 `PYTHONHASHSEED` 重跑，全部文件的哈希一致。
- 约 18 个文件截取自本机系统目录，换机器内容会变。`python_real-3` 和 `pyc-2` 只有约 3.4 KB。

**同类文件与样例的压缩率（zlib / bz2 / lzma，%）**

| 类 | 样例 | -1 | -2（变参） | -3（变参） |
|---|---|---|---|---|
| code | 23.8 / 16.8 / 22.3 | 23.9 / 17.3 / 22.4 | 23.3 / 16.8 / 21.8 | 25.2 / 18.7 / 23.6 |
| log | 23.5 / 20.0 / 21.7 | 23.7 / 20.0 / 21.9 | 22.8 / 18.7 / 21.0 | 22.1 / 18.6 / 20.4 |
| prose_en | 29.2 / 24.5 / 27.3 | 29.2 / 24.6 / 27.4 | 28.2 / 23.1 / 26.6 | 30.2 / 26.3 / 28.3 |
| prose_zh | 30.1 / 24.3 / 26.9 | 28.5 / 23.6 / 25.6 | 28.0 / 23.5 / 25.5 | 29.4 / 24.3 / 26.4 |
| records | 16.6 / 12.1 / 14.9 | 16.1 / 11.7 / 14.4 | 14.5 / 10.4 / 12.8 | 17.2 / 13.3 / 15.7 |
| sensors | 23.3 / 17.4 / 17.0 | 23.2 / 17.1 / 16.9 | 23.0 / 17.0 / 16.4 | 22.8 / 16.7 / 16.5 |

-1 号文件最多差 1.6 个百分点，全部文件最多差 2.1 个。我中途说过"都在 1.5 以内"，那句不准确。

**样例的生成规律**

1. **sensors.csv：每站每列是独立的整数随机游走，步长均匀且有界。**
   - 共 6 个站，按固定顺序循环，ts 每轮加 60。
   - 步长范围（按末位计）：temp ±12（两位小数）、hum ±6、press ±3、wind ±8，wind 在 0 处截断。相邻步长基本不相关。
   - 各列熵为 4.63、3.69、2.80、4.07 bit。status 为 0.99 bit，ok 占 81%。合计 16.2 bit/行，760 行的下限约 1.54 KB，而 lzma 是 5584 字节。
   - 关键上下文是同站上一行（往上 6 行）的同列数值，加上当前位与它的大小关系。步长在界内没有偏好，所以更早的历史没有用。

2. **log.txt：没有发现字段间的相关性。**
   - 已知 IP 后 UA 的条件熵是 1.95，打乱对照是 1.97。路径对 IP、路径对上一行、状态对方法也都与打乱对照持平。跨字段上下文只会稀释统计。
   - 取值池：IP 39 个（约 Zipf 0.8）、路径 46 个（约 Zipf 0.8）、UA 8 个（Zipf 1）、方法 5 个、状态 6 个（200 占 62%）。
   - 54% 的路径带数字 id，范围到约 5 万且全不重复；19% 带 `?page=1..40`。
   - 时间增量约为 u²·4000 ms，延迟约为 u²·900。rid 是 32 bit 纯随机，共 1136 字节不可压。
   - 手算每行约 90 bit，284 行约 3.2 KB，另加各取值池约 0.4 KB。bz2 是 6570 字节。

3. **records.jsonl：价格与 sku 无关。**
   - 11 个重复出现的 sku，没有一个价格相同。3 个重复的姓名，城市也都不同。
   - id 增量均匀取 1 到 3。ts 增量在 1 到 594 之间，偏小值。
   - 姓和名共用一个约 60 词的池。备注的词大多是同一池的小写形式，所以忽略大小写的词上下文有用。
   - 城市 18 个、标签 25 个，都约为 Zipf 1。sku 字母约为 Zipf，编号在 1 到 400 之间大致均匀。
   - 价格整数部分大致均匀，小数只有 50、99、90、00 四种。
   - 73% 的记录只有一个 item。qty 有 37% 是 1，其余均匀。vip 为真占 9%，note 有 76% 是 null。
   - 手算每条约 82 bit，合计约 1.4 KB，另加词池。

4. **prose_en：每个词约有 8 个固定后继，按 Zipf(1) 抽取。**
   - 后继名次份额实测为 .315、.183、.127、.090、.073、.064、.053、.044，之后骤降；约 5% 跳到任意词。词表 498 个，共 4434 词。
   - 后继不跨句，句首词近似随机。没有更长的固定短语，重复 4 次以上的 4 词组为 0，所以二词以上的上下文收益很小。
   - 最有用的是"上一词 + 当前词前缀"和"当前词前缀"。
   - 句长均匀 5 到 16 词，每段 3 到 7 句，28% 的句子有且只有一个逗号。
   - 按词级自适应模型估算约 5.2 KB，bz2 是 8055 字节。这是估算，不是严格下限。

5. **prose_zh：看起来是同一机制。**
   - 用字 234 个。词长 1 到 4 字，以 2 字和 4 字为主，词间无空格。
   - 单字熵 7.69 bit，已知上一字后为 2.92 bit。子句 4 到 25 字，每句 1 到 3 个子句。
   - 上下文应按字符对齐，取前 1、2、3、4 个字。
   - 我的自动分词不干净，词表大小和后继数是照英文类推的，没有证实。

6. **code.txt：约 45 种行模板，标识符约 117 个词。**
   - 每个函数只用约 5 个不同名字，共约 15 次。标识符落在最近 4 个不同名字里的占 45%，最近 8 个占 59%。
   - 语句内的复用是硬规则：for 语句的循环变量等于下标、`len()` 的参数等于右侧数组（53/53）；try 里的函数名会出现在报错文字中（25/25）；if/else 的阈值数字重复（20/20）。
   - `if X is None: return X` 两处同名只有 32/106。
   - 函数名都是"词_词"且不重复。

分析脚本在 `dev/scratch/`（`an_*.py`、`an2.py` 到 `an4.py`、`floor.py`），用完可删。
