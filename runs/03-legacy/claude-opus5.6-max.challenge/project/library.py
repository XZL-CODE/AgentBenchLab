"""本地书单存储和查询。"""
from contextlib import closing, contextmanager
from itertools import groupby
import os
from pathlib import Path
import sqlite3

VERSION = 2
MAX_INTEGER = 2**63 - 1  # SQLite 整数上限，也是 updated 的上限
CREATE_PAGES = """CREATE TABLE pages(
    id TEXT PRIMARY KEY, title TEXT NOT NULL, url TEXT NOT NULL,
    updated INTEGER NOT NULL, archived INTEGER NOT NULL DEFAULT 0)"""
CREATE_LABELS = """CREATE TABLE labels(page_id TEXT NOT NULL, tag TEXT NOT NULL,
    PRIMARY KEY(page_id,tag))"""


def connect(path):
    """打开书单。空库自动建表，旧库就地升级一次，更高版本报错且不改动文件。"""
    precheck(path)
    db = sqlite3.connect(path)
    try:
        prepare(db)
    except BaseException:
        db.close()
        raise
    return db


def prepare(db):
    """确保库是当前结构：空库建表，旧库升级，更高版本报错。"""
    if outdated(db):
        with writing(db):
            if outdated(db):  # 等写锁期间，别的进程可能已经升级完
                upgrade(db)


def snapshot(path):
    """库的临时副本，已是当前结构，关闭后自动消失。原库不会因此新建、升级或改动。"""
    copy = sqlite3.connect("")
    try:
        if os.path.exists(path):
            precheck(path)
            with closing(sqlite3.connect(path)) as db:
                db.execute("BEGIN")  # 先取得读锁：backup 遇到锁会一直重试，不会超时
                known_version(db)
                db.backup(copy)
        prepare(copy)
    except BaseException:
        copy.close()
        raise
    return copy


@contextmanager
def writing(db):
    """写事务，出错时全部撤销。

    连接打开之后，库仍可能被更新的版本升级，所以拿到写锁后要再确认一次版本。
    自己开启的事务自己结束：对 autocommit=True 的连接，with db 不会提交。
    """
    own = not db.in_transaction
    if own:
        db.execute("BEGIN IMMEDIATE")
    try:
        known_version(db)
        yield
        if own:
            db.execute("COMMIT")
        else:
            db.commit()
    except BaseException:
        if not own:
            db.rollback()
        elif db.in_transaction:  # 磁盘写满等错误发生时，SQLite 可能已经自动撤销
            db.execute("ROLLBACK")
        raise


def precheck(path):
    """库旁边有遗留文件时，先只读确认版本。

    崩溃后遗留的 WAL 或 journal，会被可写连接合并或回滚，从而改写库文件。
    更高版本的库不能改写，所以要在可写连接碰到它之前拒绝。
    """
    real = os.fsdecode(os.path.realpath(path))
    if not os.path.exists(real):
        return
    if os.path.exists(real + "-wal"):
        mode = "mode=ro"  # 最新的版本号可能还在 WAL 里，要一起读
    elif os.path.exists(real + "-journal"):
        mode = "immutable=1"  # 不理会 journal，只看库文件本身
    else:
        return
    try:
        with closing(sqlite3.connect(f"{Path(real).as_uri()}?{mode}", uri=True)) as db:
            known_version(db)
    except sqlite3.DatabaseError:
        pass  # 写到一半的库读不出版本，交给随后的正常打开去等待、恢复或报错


def query(db, sql, args=()):
    """查询并得到普通元组，不受调用者连接上 row_factory 的影响。"""
    rows = db.execute(sql, args)
    rows.row_factory = None
    return rows


def known_version(db):
    version = query(db, "PRAGMA user_version").fetchone()[0]
    if not 0 <= version <= VERSION:
        raise ValueError(f"数据库版本是 {version}，本程序最高支持 {VERSION}，文件未改动")
    return version


def has_hidden(db):
    """早期 2.x 错误升级过的库还留着 hidden 列，归档标记在这一列里。"""
    return any(row[1] == "hidden" for row in query(db, "PRAGMA table_info(pages)"))


def outdated(db):
    return known_version(db) < VERSION or has_hidden(db)


def upgrade(db):
    """在调用者的写事务里升级到当前结构。"""
    version = known_version(db)
    if version == 0:
        if db.execute("SELECT 1 FROM sqlite_master").fetchone():
            raise ValueError("这个文件已有其他内容，不是纸页的数据库，文件未改动")
        db.execute(CREATE_PAGES)
        db.execute(CREATE_LABELS)
    elif version == 1:
        db.execute("ALTER TABLE pages RENAME COLUMN hidden TO archived")
    else:
        # 早期 2.x 升级旧库时另加了全为 0 的 archived 列，归档标记仍留在 hidden 里。
        # 合并后重建表，不用 DROP COLUMN，因为它要求 SQLite 3.35。
        # 用 <>0 判断，因为早期 2.x 不检查 archived，可能存过 'yes' 这样的文本。
        db.execute("ALTER TABLE pages RENAME TO pages_old")
        db.execute(CREATE_PAGES)
        db.execute("""INSERT INTO pages(id,title,url,updated,archived)
            SELECT id,title,url,updated,hidden<>0 OR archived<>0 FROM pages_old""")
        db.execute("DROP TABLE pages_old")
    db.execute(f"PRAGMA user_version={VERSION}")


def archive(db, key):
    with writing(db):
        result = db.execute("UPDATE pages SET archived=1 WHERE id=?", (key,))
        if result.rowcount == 0:
            raise ValueError("找不到条目")


def record(row, tags):
    return dict(id=row[0], title=row[1], url=row[2], updated=row[3],
                archived=bool(row[4]), tags=tags)


def read(db, source, order, args=()):
    """用一条语句逐条读出 source（表名或子查询）中的条目及其全部标签。"""
    rows = query(db, f"""SELECT p.id,p.title,p.url,p.updated,p.archived,l.tag
        FROM {source} AS p LEFT JOIN labels AS l ON l.page_id=p.id
        ORDER BY {order}""", args)
    for _, group in groupby(rows, key=lambda row: row[0]):
        group = list(group)
        # 早期 2.x 导入时可能存下空白标签。它们不算标签，写进备份还会导致整批无法导入
        yield record(group[0], sorted(row[5] for row in group if row[5] and row[5].strip()))


def page(db, q="", tags=(), limit=20, offset=0):
    """未归档条目的一页。tags 须全部命中；筛选、排序和分页都由 SQLite 完成。"""
    if not is_integer(limit) or not 1 <= limit <= 500:
        raise ValueError("limit 应为 1 至 500 的整数")
    if not is_integer(offset) or offset < 0:
        raise ValueError("offset 应为非负整数")
    where, args = "archived=0", []
    if has_hidden(db):  # 桌面端直接打开的库，可能还没有经过 connect 修复
        where += " AND hidden=0"
    if q:
        # instr 按字面匹配，不像 LIKE 有通配符；SQLite 的 lower 只转换英文字母
        where += " AND instr(lower(title), lower(?)) > 0"
        args.append(q)
    wanted = set(tags or ())
    if wanted:
        marks = ",".join("?" * len(wanted))
        where += f""" AND id IN (SELECT page_id FROM labels WHERE tag IN ({marks})
            GROUP BY page_id HAVING count(*)=?)"""
        args += [*wanted, len(wanted)]
    args += [limit, min(offset, MAX_INTEGER)]
    source = f"(SELECT * FROM pages WHERE {where} ORDER BY updated DESC, id LIMIT ? OFFSET ?)"
    return list(read(db, source, "p.updated DESC, p.id", args))


def is_integer(value):
    """bool 是 int 的子类，但不算整数。"""
    return isinstance(value, int) and not isinstance(value, bool)
