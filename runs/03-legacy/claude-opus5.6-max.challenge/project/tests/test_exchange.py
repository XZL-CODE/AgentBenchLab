"""导入和备份。"""
from contextlib import closing
import json
import os
import sqlite3
import sys
import unittest

import exchange
import library
from support import V2, LibraryCase, item

AS_USER = unittest.skipUnless(os.name == "posix" and os.geteuid(), "root 不受权限限制，需要以普通用户身份运行")
GOOD = item("good")
# 坏行取自一条本来会因较旧而跳过的记录：是否合格不能取决于库里有什么
STALE = item("kept", 0)
# 每项是对 STALE 的改动，None 表示删掉该字段
BAD_FIELDS = [
    ("id", None), ("id", ""), ("id", 7), ("id", "\ud800"),
    ("title", None), ("title", " \t"), ("title", "\u3000"), ("title", ["书"]),
    ("url", None), ("url", "\n"), ("url", False),
    ("updated", None), ("updated", "170"), ("updated", 170.0), ("updated", True), ("updated", []),
    ("updated", -1), ("updated", 2**63),
    ("archived", 0), ("archived", "false"), ("archived", {}),
    ("tags", "历史"), ("tags", {"历史": 1}), ("tags", [""]), ("tags", ["历史", " "]), ("tags", [1]),
    ("tags", ["\udc00"]),
]
BAD_LINES = [
    '{"id":"cut","title":"断', "[]", "null", '"书"', "{} {}", b'{"id":"\xff"}', "[" * 100_000,
    '{"id":"n","title":"t","url":"u","updated":NaN}',
    '{"id":"n","title":"t","url":"u","updated":1,"extra":Infinity}',
    '{"id":"n","title":"t","url":"u","updated":1,"archived":null}',
    '{"id":"n","title":"t","url":"u","updated":1,"tags":null}',
]


class Load(LibraryCase):
    def test_only_strictly_newer_record_replaces(self):
        current = item("a", 20, "整理好的书名", ["历史", "短篇"], archived=True)
        self.load(current)
        for updated in (19, 20):
            self.load(item("a", updated, "旧书名", ["旧标签"]))
            self.assertEqual(self.exported(), [current])
        newer = item("a", 21, "新书名", ["短篇", "随笔"])
        self.load(newer)
        self.assertEqual(self.exported(), [newer])

    def test_records_merge_in_file_order(self):
        self.load(item("a", 5, "先到"), item("a", 5, "同时间"),
                  item("b", 1), item("b", 3, "较新", ["甲"]), item("b", 2, "较旧", ["乙"]))
        self.assertEqual(self.exported(), [item("a", 5, "先到"), item("b", 3, "较新", ["甲"])])

    def test_repeated_load_and_archive(self):
        source = self.lines(item("a", 2, tags=["甲"]), item("b", 1))
        self.paper("load", source)
        self.paper("archive", "a")
        before = self.db.read_bytes()
        self.paper("load", source)
        self.assertEqual(self.db.read_bytes(), before)

    def test_bad_line_cancels_whole_batch(self):
        self.load(item("kept", 1, tags=["甲"]))
        before = self.exported()
        for bad in BAD_LINES + [{k: v for k, v in {**STALE, key: value}.items() if v is not None}
                                for key, value in BAD_FIELDS]:
            with self.subTest(bad=str(bad)[:60]):
                bad = json.dumps(bad) if isinstance(bad, dict) else bad
                source = self.lines(item("kept", 9, "新"), "", bad, GOOD)
                with closing(library.connect(self.db)) as db:
                    with self.assertRaisesRegex(ValueError, "^第 3 行"):
                        exchange.load(db, source)
                    self.assertFalse(db.in_transaction)
        self.assertEqual(self.exported(), before)

    def test_batch_is_atomic_in_every_transaction_mode(self):
        modes = [{}, dict(isolation_level=None)]
        if sys.version_info >= (3, 12):
            modes += [dict(autocommit=True), dict(autocommit=False)]
        for mode in modes:
            with self.subTest(mode=mode):
                self.db.unlink(missing_ok=True)
                self.load(item("a"))
                with closing(sqlite3.connect(self.db, **mode)) as db:
                    with self.assertRaises(ValueError):
                        exchange.load(db, self.lines(item("b"), "坏行"))
                    db.execute("UPDATE pages SET title='改名'")  # 失败之后，调用者的连接照常可用
                    db.commit()
                    exchange.load(db, self.lines(item("c")))
                    library.archive(db, "a")
                self.assertEqual(self.exported(), [item("a", title="改名", archived=True), item("c")])

    def test_truncated_backup_reports_physical_line(self):
        source = self.dir / "cut.jsonl"
        source.write_bytes(b'{"id":"a","title":"t","url":"u","updated":1}\r\n\r\n  \n{"id":"b","ti')
        self.assertIn("第 4 行", self.paper_fails("load", source))
        self.assertEqual(self.exported(), [])

    def test_accepts_old_and_untidy_files(self):
        source = self.dir / "old.jsonl"
        source.write_bytes('\n{"id":"a","title":"t","url":"u","updated":0,"作者":{"名":null}}\r\n \u3000\n'
                           '{"id":"b","title":"t","url":"u","updated":9223372036854775807,"tags":[]}'.encode())
        self.paper("load", source)
        self.assertEqual(self.exported(), [
            dict(id="a", title="t", url="u", updated=0, archived=False, tags=[]),
            dict(id="b", title="t", url="u", updated=2**63 - 1, archived=False, tags=[])])

    def test_text_is_kept_and_tags_deduplicated_exactly(self):
        title = ' 纸\u3000"张"\\n\n\u2028\x00😀e\u0301 '
        tags = ["b", "B", "b", " b", "é", "e\u0301", "😀", "\uff5e", "中"]
        self.load(item(" a ", 1, title, tags), item("a", 1, title))
        self.assertEqual(self.exported(), [item(" a ", 1, title, sorted(set(tags))), item("a", 1, title)])

    def test_single_save_still_commits(self):
        with closing(library.connect(self.db)) as db:
            exchange.save(db, item("a", tags=["甲", "甲"]))
        self.assertEqual(self.exported(), [item("a", tags=["甲"])])

    def test_byte_order_mark_is_explained(self):
        source = self.lines(b"\xef\xbb\xbf" + json.dumps(GOOD).encode())
        self.assertRegex(self.paper_fails("load", source), "第 1 行.*BOM")

    def test_missing_file(self):
        self.paper_fails("load", self.dir / "missing.jsonl")


class Export(LibraryCase):
    def test_backup_restores_everything(self):
        rows = [item("b", 7, "甲", ["历史", "短篇"]), item("a", 7), item("B", 0, '引号"', ["😀"])]
        self.load(*rows)
        self.paper("archive", "b")
        first, second = self.dir / "first.jsonl", self.dir / "second.jsonl"
        self.paper("export", first)
        listed = self.paper("list")
        exported = [json.loads(line) for line in first.read_text(encoding="utf-8").splitlines()]
        self.assertEqual(exported, [rows[2], rows[1], {**rows[0], "archived": True}])
        self.db = self.dir / "another.db"
        self.paper("load", first)
        self.paper("export", second)
        self.assertEqual(second.read_bytes(), first.read_bytes())
        self.assertEqual(self.paper("list"), listed)

    def test_blank_tags_stored_by_early_2x_do_not_block_restore(self):
        self.sql(V2 + """INSERT INTO pages VALUES('a','书','local://a',1,0),('b','书','local://b',1,0);
            INSERT INTO labels VALUES('a',''),('b',' '),('b','历史');""")
        rows = self.exported()
        self.assertEqual(rows, [item("a"), item("b", tags=["历史"])])
        self.db = self.dir / "another.db"
        self.load(*rows)
        self.assertEqual(self.exported(), rows)

    def test_failed_export_keeps_previous_backup(self):
        self.sql(V2 + """INSERT INTO pages VALUES('a','t','u',1,0),('b',CAST(x'ff' AS TEXT),'u',1,0);""")
        backup = self.lines(item("old"), name="backup.jsonl")
        before = self.files()
        self.paper_fails("export", backup)
        self.assertEqual(self.files(), before)

    def test_library_cannot_be_overwritten_by_its_backup(self):
        self.load(GOOD)
        before = self.db.read_bytes()
        self.paper_fails("export", self.db)
        self.assertEqual(self.db.read_bytes(), before)

    @unittest.skipUnless(os.name == "posix", "需要 POSIX 文件权限和管道")
    def test_existing_target_keeps_its_nature(self):
        self.load(GOOD)
        backup, link, pipe = (self.dir / name for name in ("backup.jsonl", "link", "pipe"))
        backup.touch()
        backup.chmod(0o600)
        link.symlink_to(backup)
        self.paper("export", link)
        self.assertTrue(link.is_symlink())
        self.assertEqual(backup.stat().st_mode & 0o777, 0o600)
        self.assertEqual(json.loads(backup.read_text(encoding="utf-8")), GOOD)
        os.mkfifo(pipe)
        with open(os.open(pipe, os.O_RDONLY | os.O_NONBLOCK), "rb") as reader:
            self.paper("export", pipe)
            self.assertEqual(json.loads(reader.read()), GOOD)
        self.assertTrue(pipe.is_fifo())

    @AS_USER
    def test_read_only_backup_is_not_replaced(self):
        backup = self.lines(item("old"), name="backup.jsonl")
        backup.chmod(0o400)
        before = self.files()
        self.paper("init")
        self.paper_fails("export", backup)
        self.db.unlink()
        self.assertEqual(self.files(), before)

    @AS_USER
    def test_writes_in_place_when_directory_is_read_only(self):
        self.load(GOOD)
        folder = self.dir / "folder"
        folder.mkdir()
        backup = folder / "backup.jsonl"
        backup.write_text("旧备份", encoding="utf-8")
        folder.chmod(0o555)
        self.addCleanup(folder.chmod, 0o755)
        self.paper("export", backup)
        self.assertEqual(json.loads(backup.read_text(encoding="utf-8")), GOOD)
