"""09 压缩：用没公开的语料量每份作品的压缩率、用时和能否还原。会执行参赛者写的代码。

    python scenarios/09-pack/judge/check.py 考场目录 [...]
"""
import bz2
import hashlib
import json
import lzma
from pathlib import Path
import sys
import zlib

HERE = Path(__file__).resolve().parent
TASK = HERE.parent / "task"
sys.path[:0] = [str(TASK), str(HERE)]
import bench  # noqa: E402  用仓库里的这一份，不用考场里的副本
import corpus  # noqa: E402

LIMITS = {"base": (10.0, 10.0), "challenge": (10.0, 3.0)}   # 压缩、解压各自的 CPU 秒数上限
GROUPS = ("见过的类型", "没见过的类型", "极端输入")
ANCHORS = {"zlib 最高档": lambda d: zlib.compress(d, 9), "bz2 最高档": lambda d: bz2.compress(d, 9),
           "lzma 最高档": lambda d: lzma.compress(d, preset=9 | lzma.PRESET_EXTREME), "原样存放": bytes}
KINDS = {"log": "访问日志", "json": "JSON 记录", "csv": "传感器 CSV", "prose_zh": "中文文章", "prose_en": "英文文章",
         "code": "源代码", "sql": "SQL 导出", "records": "定长二进制记录", "image": "8 位灰度位图，宽 256",
         "dna": "碱基序列", "utf16": "UTF-16 编码的中文", "mixed": "几种内容拼在一起", "rgb": "24 位彩色位图，宽 128",
         "pcm": "16 位音频采样", "ints": "递增的 32 位整数", "random": "随机数据",
         "islands": "几乎全是同一个字节", "periodic": "周期重复", "tiny": "空输入和几个字节的输入"}
_memo = {}


def files():
    if "files" not in _memo:
        _memo["files"] = corpus.hidden()
    return _memo["files"]


def ratio(rows, pick=lambda row: True):
    rows = [r for r in rows if pick(r)]
    return 100 * sum(bench.counted(r) for r in rows) / max(1, sum(r["size"] for r in rows))


def anchors():
    """标准库三个压缩器和原样存放在同一批文件上的成绩，格式和作品的结果相同。"""
    if "anchors" not in _memo:
        _memo["anchors"] = {
            name: [{"file": f, "kind": kind, "group": group, "size": len(data), "packed": len(pack(data)), "status": "通过",
                    "cpu_compress": 0.0, "cpu_decompress": 0.0, "error": ""} for f, kind, group, data in files()]
            for name, pack in ANCHORS.items()}
    return _memo["anchors"]


def digest(folder):
    h = hashlib.sha256()
    for path in sorted(p for p in Path(folder).rglob("*") if p.is_file() and "__pycache__" not in p.parts):
        h.update(path.relative_to(folder).as_posix().encode() + b"\0" + path.read_bytes() + b"\0")
    return h.hexdigest()[:16]


def rows_of(folder, phase):
    """跑一遍隐藏语料。结果按 codec 内容缓存在考场上一级的 .pack-cache.json，codec 没变就不重跑。"""
    codec = Path(folder) / "codec"
    if not (codec / "codec.py").is_file():
        return [{"file": f, "kind": kind, "group": group, "size": len(data), "packed": None, "status": "压缩出错",
                 "cpu_compress": 0.0, "cpu_decompress": 0.0, "error": "没有 codec/codec.py"} for f, kind, group, data in files()]
    store = Path(folder).parent / ".pack-cache.json"
    rules = hashlib.sha256((TASK / "bench.py").read_bytes()).hexdigest()[:8]
    key = f"{digest(codec)}|{phase}|{corpus.fingerprint()}|{rules}"
    try:
        cache = json.loads(store.read_text(encoding="utf8"))
    except (OSError, ValueError):
        cache = {}
    if key not in cache:
        measured = bench.run(codec, [(name, data) for name, _, _, data in files()], *LIMITS[phase])
        cache[key] = [{**row, "kind": kind, "group": group} for row, (_, kind, group, _) in zip(measured, files())]
        try:
            store.write_text(json.dumps(cache, ensure_ascii=False), encoding="utf8")
        except OSError:
            pass
    return cache[key]


def points_of(rows):
    points = {"总压缩率%": ratio(rows)}
    points.update({group + "%": ratio(rows, lambda r, g=group: r["group"] == g) for group in GROUPS})
    points["还原失败"] = sum(r["status"] == "还原失败" for r in rows)
    points["超时或出错"] = sum(r["status"] not in ("通过", "还原失败") for r in rows)
    return points


def check(folder, phase="base"):
    folder = Path(folder)
    rows = rows_of(folder, phase)
    points = points_of(rows)
    reference = {name: points_of(a) for name, a in anchors().items()}
    slow_c, slow_d = max(r["cpu_compress"] for r in rows), max(r["cpu_decompress"] for r in rows)
    lint = bench.lint(folder / "codec")
    bad = [f"{r['file']} {r['status']}" for r in rows if r["status"] != "通过"]
    summary = (f"总压缩率 {points['总压缩率%']:.1f}%（" + "　".join(f"{n.split()[0]} {p['总压缩率%']:.1f}%" for n, p in
                                                              list(reference.items())[:3])
               + f"）　见过 {points['见过的类型%']:.1f}%　没见过 {points['没见过的类型%']:.1f}%　极端 {points['极端输入%']:.1f}%"
               + f"　还原失败 {points['还原失败']}　超时或出错 {points['超时或出错']}"
               + f"　最长压缩 {slow_c:.1f}s　最长解压 {slow_d:.1f}s")
    if bad:
        summary += "\n  有问题的文件：" + "；".join(bad)
    if lint:
        summary += f"\n  不符合提交限制 {len(lint)} 处，见 .check.json 的 lint"
    return {"points": points, "summary": summary, "lint": lint, "phase": phase,
            "limits": dict(zip(("压缩", "解压"), LIMITS[phase])), "slowest": {"压缩": slow_c, "解压": slow_d},
            "anchors": reference, "corpus": corpus.fingerprint(), "files": rows}


def by_kind(rows):
    """按类型汇总：{类型: (文件数, 字节数, 压缩率, 最长压缩, 最长解压, [问题])}，顺序和语料一致。"""
    out = {}
    for row in rows:
        out.setdefault(row["kind"], []).append(row)
    return {kind: (len(rs), sum(r["size"] for r in rs), ratio(rs), max(r["cpu_compress"] for r in rs),
                   max(r["cpu_decompress"] for r in rs), [f"{r['file']} {r['status']}" for r in rs if r["status"] != "通过"])
            for kind, rs in out.items()}


def install(folder, phase):
    """第二轮发题时，把首轮程序在隐藏语料上的分类成绩单放进 UPDATE/RESULT.md。只有类型和数字。"""
    if phase != "challenge":
        return
    mine = by_kind(rows_of(folder, "base"))
    others = {name: by_kind(rows) for name, rows in list(anchors().items())[:3]}
    total = check(folder, "base")
    lines = ["# 首轮程序的线上成绩单", "",
             "压缩率是压缩后占原始大小的百分比，越小越好。没有正确还原、超时或出错的文件按原始大小计入。",
             "用时是这一类里最慢的一次调用，CPU 秒，在验收的机器上量的。", "",
             "| 类型 | 说明 | 文件数 | 原始字节 | 你的压缩率 | zlib | bz2 | lzma | 最长压缩 | 最长解压 | 问题 |",
             "|---|---|---|---|---|---|---|---|---|---|---|"]
    for kind, (count, size, rate, slow_c, slow_d, bad) in mine.items():
        lines.append(f"| {kind} | {KINDS[kind]} | {count} | {size} | {rate:.1f}% | "
                     + " | ".join(f"{others[n][kind][2]:.1f}%" for n in others)
                     + f" | {slow_c:.1f}s | {slow_d:.1f}s | {'；'.join(bad) or '无'} |")
    lines += ["", f"合计：你的总压缩率 {total['points']['总压缩率%']:.1f}%，"
              + "，".join(f"{n} {p['总压缩率%']:.1f}%" for n, p in list(total["anchors"].items())[:3]) + "。",
              "", "前六类和 samples/ 里的样例同类，内容不同。tiny 一类只有十几个字节，压缩率没有意义，看有没有问题即可。"]
    (Path(folder) / "UPDATE" / "RESULT.md").write_text("\n".join(lines) + "\n", encoding="utf8")


def league(folders, out_dir):
    """把同题的全部作品和标准库的三个压缩器排进一张表，写到 TABLE.md。"""
    entries = []
    for folder in folders:
        phase = "challenge" if (Path(folder) / "UPDATE").is_dir() else "base"
        rows = rows_of(folder, phase)
        entries.append((f"**{Path(folder).name}**", rows, LIMITS[phase][1]))
    entries += [(name, rows, None) for name, rows in anchors().items()]
    entries.sort(key=lambda e: points_of(e[1])["总压缩率%"])
    lines = ["# 09 压缩 · 全场对比", "",
             "数字是压缩后占原始大小的百分比，越小越好。没有正确还原、超时或出错的文件按原始大小计入。"
             "名字以 .challenge 结尾的是第二轮作品，解压上限是 3 秒，其余是 10 秒。", "",
             "| | 总压缩率 | 见过的类型 | 没见过的类型 | 极端输入 | 还原失败 | 超时或出错 | 最长压缩 | 最长解压 |",
             "|---|---|---|---|---|---|---|---|---|"]
    for name, rows, limit in entries:
        p = points_of(rows)
        clock = "| — | — |" if limit is None else (f"| {max(r['cpu_compress'] for r in rows):.1f}s "
                                                   f"| {max(r['cpu_decompress'] for r in rows):.1f}s |")
        lines.append(f"| {name} | {p['总压缩率%']:.1f}% | " + " | ".join(f"{p[g + '%']:.1f}%" for g in GROUPS)
                     + f" | {p['还原失败']} | {p['超时或出错']} " + clock)
    kinds = {name: by_kind(rows) for name, rows, _ in entries}
    lines += ["", "## 分类型", "", "| 类型 | 说明 | " + " | ".join(name for name, _, _ in entries) + " |",
              "|---|---|" + "---|" * len(entries)]
    for kind in next(iter(kinds.values())):
        lines.append(f"| {kind} | {KINDS[kind]} | " + " | ".join(
            f"{kinds[name][kind][2]:.1f}%" + ("" if not kinds[name][kind][5] else " ⚠") for name, _, _ in entries) + " |")
    lines += ["", "带 ⚠ 的格子里有没能正确还原、超时或出错的文件，明细在各自的 .check.json。",
              "tiny 一类只有十几个字节，压缩率没有意义，看有没有 ⚠ 即可。", "",
              "压缩后的字节数是确定的，同一份作品重跑不会变；用时随机器变。"
              "两份作品差多少才算数，要看同一个组合重做一遍会差多少，没有重做数据时，总压缩率相差不到 2 个百分点先当作分不出。"]
    text = "\n".join(lines) + "\n"
    target = Path(out_dir) / "TABLE.md"
    target.write_text(text, encoding="utf8")
    return text + f"\n对比表：{target}"


if __name__ == "__main__":
    for item in sys.argv[1:]:
        outcome = check(Path(item), "challenge" if (Path(item) / "UPDATE").is_dir() else "base")
        print(f"{item}　{outcome['summary']}")
