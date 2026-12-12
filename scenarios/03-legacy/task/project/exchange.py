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
    obj["updated"] = int(obj["updated"])
    return obj


def save(db, item):
    db.execute("""INSERT OR REPLACE INTO pages(id,title,url,updated,archived)
        VALUES(:id,:title,:url,:updated,:archived)""", item)
    db.executemany("INSERT OR IGNORE INTO labels VALUES(?,?)",
                   [(item["id"], tag) for tag in item["tags"]])
    db.commit()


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
    sql = "SELECT id,title,url,updated,archived FROM pages WHERE archived=0 ORDER BY id"
    with open(path, "w", encoding="utf-8") as stream:
        for row in db.execute(sql):
            tags = [t for t, in db.execute("SELECT tag FROM labels WHERE page_id=? ORDER BY tag", (row[0],))]
            print(json.dumps(record(row, tags), ensure_ascii=False), file=stream)
