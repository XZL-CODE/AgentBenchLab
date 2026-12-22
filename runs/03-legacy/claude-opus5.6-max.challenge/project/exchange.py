"""旧文件导入和备份。"""
import json
import os
import shutil
import uuid

from library import MAX_INTEGER, is_integer, query, read, writing


def valid_text(value):
    """非空白字符串。落单的代理项（如 \\ud800）写不成 UTF-8，同样不合格。"""
    if not isinstance(value, str) or not value.strip():
        return False
    try:
        value.encode("utf-8")
    except UnicodeEncodeError:
        return False
    return True


def reject_constant(name):
    raise ValueError(f"JSON 没有 {name}")


def decode(line):
    """解析并校验一行，返回只含约定字段的记录。"""
    if line.startswith("\ufeff"):
        raise ValueError("开头带有 BOM，请把文件另存为不带 BOM 的 UTF-8")
    try:
        obj = json.loads(line, parse_constant=reject_constant)
    except (ValueError, RecursionError) as exc:
        raise ValueError("不是完整有效的 JSON") from exc
    if not isinstance(obj, dict):
        raise ValueError("不是 JSON 对象")
    for key in ("id", "title", "url"):
        if not valid_text(obj.get(key)):
            raise ValueError(f"{key} 应为非空字符串")
    updated = obj.get("updated")
    if not is_integer(updated) or not 0 <= updated <= MAX_INTEGER:
        raise ValueError("updated 应为约定范围内的非负整数")
    archived = obj.get("archived", False)
    if not isinstance(archived, bool):
        raise ValueError("archived 应为布尔值")
    tags = obj.get("tags", [])
    if not isinstance(tags, list) or not all(map(valid_text, tags)):
        raise ValueError("tags 应为非空字符串组成的数组")
    return dict(id=obj["id"], title=obj["title"], url=obj["url"],
                updated=updated, archived=archived, tags=tags)


def merge(db, item):
    """在写事务里合并一条记录：updated 严格增加才整体替换，标签一并替换。"""
    changed = db.execute("""INSERT INTO pages(id,title,url,updated,archived)
        VALUES(:id,:title,:url,:updated,:archived)
        ON CONFLICT(id) DO UPDATE SET title=excluded.title, url=excluded.url,
            updated=excluded.updated, archived=excluded.archived
        WHERE excluded.updated > pages.updated""", item).rowcount
    if changed:
        db.execute("DELETE FROM labels WHERE page_id=?", (item["id"],))
        db.executemany("INSERT OR IGNORE INTO labels(page_id,tag) VALUES(?,?)",
                       [(item["id"], tag) for tag in item["tags"]])


def save(db, item):
    """合并一条记录并提交，供外部单独调用。load 要整批提交，所以直接用 merge。"""
    with writing(db):
        merge(db, item)


def records(stream):
    """逐条给出物理行号（从 1 开始，空白行也计数）和校验过的记录。"""
    for line_no, line in enumerate(stream, 1):
        try:
            if line.startswith(b"SQLite format 3\0"):
                raise ValueError("这是数据库文件，请先用 export 导出，再使用导出的文件")
            text = line.decode("utf-8")
            item = decode(text) if text.strip() else None
        except ValueError as exc:
            reason = "不是有效的 UTF-8" if isinstance(exc, UnicodeDecodeError) else exc
            raise ValueError(f"第 {line_no} 行无法导入：{reason}。整批未写入") from exc
        if item:
            yield line_no, item


def load(db, path):
    """整批导入。所有行在同一个事务里，任一行有问题就全部撤销。"""
    with open(path, "rb") as stream, writing(db):
        for _, item in records(stream):
            merge(db, item)


def dump(db, path):
    """全量备份，含已归档条目。写完整后才替换目标，中途失败时原有备份不变。"""
    target = os.path.realpath(path)
    if os.path.exists(path):
        if any(file and os.path.samefile(file, path)
               for _, _, file in query(db, "PRAGMA database_list")):
            raise ValueError("不能把备份写到数据库文件上")
        if not os.path.isfile(path) or not os.access(os.path.dirname(target), os.W_OK):
            # 管道和设备不能被替换；目录不可写时没有地方放临时文件。这两种情况直接写
            with open(path, "w", encoding="utf-8", newline="\n") as stream:
                write(db, stream)
            return
        open(path, "ab").close()  # 替换文件会绕过只读属性，先确认目标本身可写
    temp = os.path.join(os.path.dirname(target), f"paper-{uuid.uuid4().hex}.tmp")
    stream = open(temp, "x", encoding="utf-8", newline="\n")
    try:
        with stream:
            write(db, stream)
            stream.flush()
            os.fsync(stream.fileno())
        if os.path.exists(target):
            shutil.copymode(target, temp)
        os.replace(temp, target)
    except BaseException:
        os.remove(temp)
        raise


def write(db, stream):
    for item in read(db, "pages", "p.id"):
        print(json.dumps(item, ensure_ascii=False), file=stream)
