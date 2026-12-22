"""合并另一台机器导出的清单：先在临时副本上试算，给出预览，确认后才写入本地库。

id 相同就是同一条记录。书名、网址和标签以 updated 较大的一方为准。归档标记单独判断：
archive 不改 updated，所以 updated 的大小说明不了归档的先后。
无法判断的字段保留本地值，并把双方的记录存进 merge_conflicts 表。
"""
from contextlib import closing
from datetime import datetime
import hashlib
import json
import os

import exchange
import library

# 不改变 pages 和 labels，也不改版本号：2 以上的版本号已被更新的版本使用。只在有记录要存时才建表。
CREATE_CONFLICTS = """CREATE TABLE IF NOT EXISTS merge_conflicts(
    id TEXT NOT NULL, incoming TEXT NOT NULL, local TEXT NOT NULL, undecided TEXT NOT NULL,
    source TEXT NOT NULL, line INTEGER NOT NULL, recorded TEXT NOT NULL,
    PRIMARY KEY(id,incoming))"""
FIELDS = ("title", "url", "tags", "archived", "updated")


def preview(library_path, path):
    """试算合并结果。只改动临时副本，本地库即使是旧版或还不存在，也保持原样。"""
    with open(path, "rb") as stream, closing(library.snapshot(library_path)) as copy, library.writing(copy):
        return run(copy, stream, path)


def confirm(db, path, code):
    """写入预览过的合并结果。要写的内容若与预览时不同，整批放弃。"""
    with open(path, "rb") as stream, library.writing(db):
        report = run(db, stream, path)
        if report["code"] not in (None, code):
            raise ValueError("确认码不符：可能是抄错了，也可能是预览之后输入文件或本地清单有了变化。"
                             "整批未写入，请重新预览")
        return report


def run(db, stream, source):
    """在调用者的写事务里合并整个文件。预览和写入都走这里，所以结果一致。"""
    steps, same = [], 0
    for line, item in exchange.records(stream):
        incoming = {**item, "tags": sorted(set(item["tags"]))}
        local = find(db, item["id"])
        if incoming == local:
            same += 1
            continue
        merged, undecided = decide(local, incoming)
        written = merged != local
        if written:
            put(db, local, merged)
        if undecided:
            written |= note(db, local, incoming, undecided, source, line)
        steps.append(dict(line=line, local=local, incoming=incoming, merged=merged,
                          undecided=undecided, written=written))
    return dict(steps=steps, same=same, code=digest(steps))


def decide(local, incoming):
    """返回合并后的记录，以及无法判断、因而保留了本地值的字段。"""
    if local is None:
        return incoming, []
    if incoming["updated"] == local["updated"]:
        differ = [name for name in FIELDS if incoming[name] != local[name]]
        if differ != ["archived"]:
            return local, differ
        # 其他内容都相同，说明是同一个版本。updated 不变时归档标记只会由否变是，所以已归档的状态较晚
        return {**local, "archived": True}, []
    older, newer = sorted((local, incoming), key=lambda item: item["updated"])
    if older["archived"] and not newer["archived"]:
        return {**newer, "archived": local["archived"]}, ["archived"]
    return newer, []


def find(db, key):
    found = list(library.read(db, "(SELECT * FROM pages WHERE id=?)", "p.id", [key]))
    return found[0] if found else None


def put(db, local, merged):
    if local and local["updated"] == merged["updated"]:  # 内容不变，只是补上归档标记
        db.execute("UPDATE pages SET archived=1 WHERE id=?", (merged["id"],))
    else:
        exchange.merge(db, merged)


def note(db, local, incoming, undecided, source, line):
    """记下冲突，返回是否为新记录。对方的同一份内容只记一次，重复合并不会越记越多。"""
    db.execute(CREATE_CONFLICTS)
    source = os.fsencode(os.path.abspath(source)).decode("utf-8", "replace")
    now = datetime.now().astimezone().isoformat(timespec="seconds")
    texts = [json.dumps(value, ensure_ascii=False) for value in (incoming, local, undecided)]
    return db.execute("""INSERT OR IGNORE INTO merge_conflicts(id,incoming,local,undecided,source,line,recorded)
        VALUES(?,?,?,?,?,?,?)""", (incoming["id"], *texts, source, line, now)).rowcount > 0


def digest(steps):
    """确认码，由要写入的全部内容算出。没有要写的内容时为 None。"""
    changes = [(step["local"], step["incoming"]) for step in steps if step["written"]]
    return hashlib.sha256(json.dumps(changes).encode()).hexdigest()[:8] if changes else None


def conflicts(db):
    """全部冲突记录，按发现的先后排列。"""
    if not library.query(db, "SELECT 1 FROM sqlite_master WHERE name='merge_conflicts'").fetchone():
        return []
    rows = library.query(db, """SELECT id,recorded,source,line,undecided,local,incoming
        FROM merge_conflicts ORDER BY rowid""")
    return [dict(id=row[0], recorded=row[1], source=row[2], line=row[3], undecided=json.loads(row[4]),
                 local=json.loads(row[5]), incoming=json.loads(row[6])) for row in rows]


def kind(step):
    if step["local"] is None:
        return "新增"
    if step["undecided"]:
        return "无法判断"
    return "保留本地" if step["merged"] == step["local"] else "采用对方"


def describe(report):
    """给人看的逐条说明，末尾是合计。"""
    groups = {name: [] for name in ("新增", "采用对方", "保留本地", "无法判断")}
    for step in report["steps"]:
        groups[kind(step)].append(step)
    lines = []
    for name, steps in groups.items():
        if steps:
            lines.append(f"{name} {len(steps)} 条")
            for step in steps:
                lines += detail(step)
    fresh, theirs, ours, unsure = (len(steps) for steps in groups.values())
    same, clash = report["same"], theirs + ours + unsure
    lines.append(f"合计 {fresh + same + clash} 条：新增 {fresh}，重复 {same}，"
                 f"冲突 {clash}（采用对方 {theirs}，保留本地 {ours}，无法判断 {unsure}）")
    return "\n".join(lines)


def detail(step):
    local, incoming, merged = step["local"], step["incoming"], step["merged"]
    head = f"  第 {step['line']} 行 id={show(incoming['id'])} {show(merged['title'])}"
    if local is None:
        return [head + ("（已归档）" if merged["archived"] else "")]
    lines = [head + ("（此前已记录）" if step["undecided"] and not step["written"] else "")]
    reason = "updated 相同" if local["updated"] == incoming["updated"] else "没有归档时间"
    for name in FIELDS:
        mine, theirs = local[name], incoming[name]
        if mine == theirs:
            continue
        if merged[name] == theirs:
            text = f"{show(mine)} → {show(theirs)}"
        else:
            text = f"保留 {show(mine)}，对方是 {show(theirs)}"
        lines.append(f"    {name}: {text}" + (f"（{reason}，无法判断）" if name in step["undecided"] else ""))
    return lines


def show(value):
    """JSON 写法。换行、控制字符等会打乱预览，一律转义。"""
    text = json.dumps(value, ensure_ascii=False)
    return "".join(char if char.isprintable() else json.dumps(char)[1:-1] for char in text)
