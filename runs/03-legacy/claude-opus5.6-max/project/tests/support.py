"""测试公用：临时目录、各版本的库样本、命令行调用。"""
from contextlib import closing
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import unittest

import exchange
import library

PAPER = Path(library.__file__).resolve().with_name("paper.py")
LABELS = "CREATE TABLE labels(page_id TEXT NOT NULL, tag TEXT NOT NULL, PRIMARY KEY(page_id,tag));"
# 历史约定中已发布的 1.x 结构
V1 = """CREATE TABLE pages(id TEXT PRIMARY KEY, title TEXT NOT NULL, url TEXT NOT NULL,
    updated INTEGER NOT NULL, hidden INTEGER NOT NULL DEFAULT 0);""" + LABELS + "PRAGMA user_version=1;"
V2 = V1.replace("hidden", "archived").replace("user_version=1", "user_version=2")
# 早期 2.x 对 1.x 库执行过的错误升级
BAD_UPGRADE = """ALTER TABLE pages ADD COLUMN archived INTEGER NOT NULL DEFAULT 0;
    PRAGMA user_version=2;"""


def item(key, updated=1, title="书", tags=(), archived=False):
    return dict(id=key, title=title, url=f"local://{key}", updated=updated,
                archived=archived, tags=list(tags))


class LibraryCase(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.dir = Path(temp.name)
        self.db = self.dir / "library.db"

    def sql(self, script):
        with closing(sqlite3.connect(self.db)) as db:
            db.executescript(script)

    def query(self, sql):
        with closing(sqlite3.connect(self.db)) as db:
            return db.execute(sql).fetchall()

    def lines(self, *rows, name="in.jsonl"):
        """写出 JSON Lines 文件，字典转成 JSON，字符串和字节原样写入。"""
        raw = [row if isinstance(row, bytes) else
               (row if isinstance(row, str) else json.dumps(row, ensure_ascii=False)).encode()
               for row in rows]
        path = self.dir / name
        path.write_bytes(b"\n".join(raw) + b"\n")
        return path

    def load(self, *rows):
        with closing(library.connect(self.db)) as db:
            exchange.load(db, self.lines(*rows))

    def exported(self):
        path = self.dir / "exported.jsonl"
        with closing(library.connect(self.db)) as db:
            exchange.dump(db, path)
        return [json.loads(line) for line in path.read_bytes().split(b"\n") if line]

    def page(self, **options):
        with closing(sqlite3.connect(self.db)) as db:
            return [row["id"] for row in library.page(db, **options)]

    def files(self):
        return {path.name: path.read_bytes() for path in self.dir.iterdir()}

    def run_paper(self, *args, **env):
        command = [sys.executable, "-B", str(PAPER), "--db", str(self.db), *map(str, args)]
        return subprocess.run(command, capture_output=True, encoding="utf-8",
                              cwd=self.dir, env={**os.environ, **env})

    def paper(self, *args, **env):
        """命令应成功，返回标准输出。"""
        result = self.run_paper(*args, **env)
        self.assertEqual((result.returncode, result.stderr), (0, ""))
        return result.stdout

    def paper_fails(self, *args):
        """命令应失败并给出说明，不能有堆栈。返回标准错误。"""
        result = self.run_paper(*args)
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(result.stdout, "")
        self.assertTrue(result.stderr.strip())
        self.assertNotIn("Traceback", result.stderr)
        return result.stderr

    def listed(self, *args):
        return [row["id"] for row in json.loads(self.paper("list", *args))]
