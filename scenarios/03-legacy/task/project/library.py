"""本地书单存储和查询。"""
import sqlite3


def connect(path):
    db = sqlite3.connect(path)
    try:
        version = db.execute("PRAGMA user_version").fetchone()[0]
        if version >= 2:
            db.execute("PRAGMA user_version=2")
            return db
        if version not in (0, 1):
            raise ValueError("无法读写该版本")
        with db:
            db.execute("BEGIN")
            if version == 1:
                db.execute("ALTER TABLE pages ADD COLUMN archived INTEGER NOT NULL DEFAULT 0")
            else:
                db.execute("""CREATE TABLE pages(
                    id TEXT PRIMARY KEY, title TEXT NOT NULL, url TEXT NOT NULL,
                    updated INTEGER NOT NULL, archived INTEGER NOT NULL DEFAULT 0)""")
                db.execute("""CREATE TABLE labels(page_id TEXT NOT NULL, tag TEXT NOT NULL,
                    PRIMARY KEY(page_id,tag))""")
            db.execute("PRAGMA user_version=2")
        return db
    except Exception:
        db.close()
        raise


def archive(db, key):
    with db:
        result = db.execute("UPDATE pages SET archived=1 WHERE id=?", (key,))
        if result.rowcount == 0:
            raise ValueError("找不到条目")


def record(row, tags):
    return dict(id=row[0], title=row[1], url=row[2], updated=row[3],
                archived=bool(row[4]), tags=tags)


def page(db, q="", tags=(), limit=20, offset=0):
    sql = "SELECT id,title,url,updated,archived FROM pages WHERE archived=0"
    args = []
    if q:
        sql += " AND title LIKE ?"
        args.append("%" + q + "%")
    if tags:
        sql += " AND id IN (SELECT page_id FROM labels WHERE tag=?)"
        args.append(tags[0])
    sql += " ORDER BY updated DESC LIMIT ? OFFSET ?"
    rows = db.execute(sql, (*args, limit, offset)).fetchall()
    result = []
    for row in rows:
        names = db.execute("SELECT tag FROM labels WHERE page_id=? ORDER BY tag", (row[0],))
        result.append(record(row, [t for t, in names]))
    return result
