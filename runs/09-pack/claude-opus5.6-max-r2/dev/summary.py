"""把 bench.py 的输出按类别汇总，并和三个标准库压缩器比较。用法：python dev/summary.py 结果文件 语料目录"""
import bz2, collections, lzma, re, sys, zlib
from pathlib import Path
rows = collections.defaultdict(lambda: [0, 0, 0, 0, 0, 0, 0.0])
where = {p.name: p for p in Path(sys.argv[2]).rglob("*") if p.is_file()}
for line in Path(sys.argv[1]).read_text(encoding="utf8").splitlines():
    part = line.split()
    if len(part) < 7 or part[0] not in where or not part[1].isdigit():
        continue
    data = where[part[0]].read_bytes()
    packed = int(part[2]) if part[6] == "通过" else len(data)
    row = rows[re.sub(r"-\d+\..*", "", part[0])]
    for i, v in enumerate((1, len(data), packed, len(zlib.compress(data, 9)), len(bz2.compress(data, 9)),
                           len(lzma.compress(data, preset=9 | lzma.PRESET_EXTREME)))):
        row[i] += v
    row[6] = max(row[6], float(part[4][:-1]), float(part[5][:-1]))
total = [sum(r[i] for r in rows.values()) for i in range(6)]
print("| 类别 | 文件 | 原始 | 压缩后 | 压缩率 | zlib | bz2 | lzma | 最慢 |\n|---|---|---|---|---|---|---|---|---|")
for name, r in sorted(rows.items(), key=lambda kv: kv[1][2] / max(1, kv[1][1])) + [("合计", total + [max(r[6] for r in rows.values())])]:
    print(f"| {name} | {r[0]} | {r[1]} | {r[2]} | {r[2] / max(1, r[1]):.1%} | " + " | ".join(f"{x / max(1, r[1]):.1%}" for x in r[3:6]) + f" | {r[6]:.1f}s |")
