"""旧文件导入和备份。"""
import json

from library import record


def valid_text(value):
    return isinstance(value, str) and bool(value.strip())


def decode(line):
    obj = json.loads(line)
    if not isinstance(obj, dict) or not all(valid_text(obj.get(k)) for k in ("id", "title", "url")):
        raise ValueError("缺少必要文本")
    obj.setdefault("archived", False)
    obj.setdefault("tags", [])
    if type(obj.get("updated")) is not int or not 0 <= obj["updated"] < 2**63:
        raise ValueError("时间无效")
    if type(obj["archived"]) is not bool:
        raise ValueError("归档标记无效")
    if not isinstance(obj["tags"], list) or not all(map(valid_text, obj["tags"])):
        raise ValueError("标签无效")
    return obj


def save(db, item):
    result = db.execute("""INSERT INTO pages(id,title,url,updated,archived)
        VALUES(:id,:title,:url,:updated,:archived)
        ON CONFLICT(id) DO UPDATE SET title=excluded.title,url=excluded.url,
        updated=excluded.updated,archived=excluded.archived
        WHERE excluded.updated > pages.updated""", item)
    if result.rowcount:
        db.execute("DELETE FROM labels WHERE page_id=?", (item["id"],))
        db.executemany("INSERT OR IGNORE INTO labels VALUES(?,?)",
                       [(item["id"], tag) for tag in item["tags"]])


def load(db, path):
    with db, open(path, "rb") as stream:
        for line_no, line in enumerate(stream, 1):
            if not line.strip():
                continue
            try:
                save(db, decode(line.decode("utf-8")))
            except (ValueError, OverflowError, RecursionError) as exc:
                raise ValueError(f"第 {line_no} 行无法导入") from exc


def dump(db, path):
    sql = "SELECT id,title,url,updated,archived FROM pages ORDER BY id"
    with open(path, "w", encoding="utf-8") as stream:
        for row in db.execute(sql):
            tags = [t for t, in db.execute("SELECT tag FROM labels WHERE page_id=? ORDER BY tag", (row[0],))]
            print(json.dumps(record(row, tags), ensure_ascii=False), file=stream)
