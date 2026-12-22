"""打开空库、1.x 库、现有 2.x 库和更高版本的库。"""
from contextlib import closing
import shutil
import sqlite3
import threading
import time
from unittest import mock

import exchange
import library
from support import BAD_UPGRADE, V1, V2, LibraryCase, item

ROWS = """INSERT INTO pages VALUES('see','可见','local://see',10,0),('hid','藏起来的书','local://hid',20,1);
    INSERT INTO labels VALUES('see','短篇'),('hid','历史'),('hid','短篇');"""
UPGRADED = [item("hid", 20, "藏起来的书", ["历史", "短篇"], archived=True), item("see", 10, "可见", ["短篇"])]
COLUMNS = ["id", "title", "url", "updated", "archived"]


class Upgrade(LibraryCase):
    def assert_current_structure(self):
        self.assertEqual(self.query("PRAGMA user_version"), [(2,)])
        self.assertEqual([row[1] for row in self.query("PRAGMA table_info(pages)")], COLUMNS)

    def test_empty_library_is_initialized_on_first_use(self):
        for command in (["init"], ["list"], ["export", self.dir / "out.jsonl"]):
            for exists in (False, True):
                with self.subTest(command=command[0], exists=exists):
                    self.db.unlink(missing_ok=True)
                    if exists:
                        self.db.touch()
                    self.paper(*command)
                    self.assert_current_structure()

    def test_every_command_upgrades_v1(self):
        newcomer = self.lines(item("new", 5))
        for command in (["init"], ["list"], ["load", newcomer], ["export", self.dir / "out.jsonl"],
                        ["archive", "hid"]):
            with self.subTest(command=command[0]):
                self.db.unlink(missing_ok=True)
                self.sql(V1 + ROWS)
                self.paper(*command)
                self.assert_current_structure()
                self.assertNotIn("hid", self.page())
                self.assertEqual([row for row in self.exported() if row["id"] != "new"], UPGRADED)

    def test_upgrade_happens_once(self):
        self.sql(V1 + ROWS)
        self.paper("init")
        before = self.db.read_bytes()
        for command in ("init", "list"):
            self.paper(command)
        self.assertEqual(self.db.read_bytes(), before)

    def test_recovers_archived_flags_lost_by_early_2x(self):
        self.sql(V1 + ROWS + BAD_UPGRADE + """
            UPDATE pages SET archived=1 WHERE id='see';
            INSERT INTO pages VALUES('back','旧版归档，后来导入了更新的记录','local://back',30,0,0),
                                    ('text','早期 2.x 接受过的文本标记','local://text',40,0,'yes');""")
        self.assertEqual(self.page(), ["back"])  # 桌面端直接打开，还没有修复
        self.assertEqual(self.listed(), ["back"])
        self.assert_current_structure()
        self.assertEqual({row["id"]: row["archived"] for row in self.exported()},
                         {"back": False, "hid": True, "see": True, "text": True})
        self.assertEqual(len(self.query("SELECT * FROM labels")), 3)
        # 修复之后，新导入的归档状态不再受旧标记影响
        self.load(item("hid", 21))
        self.assertEqual(self.page(), ["back", "hid"])

    def test_failed_repair_leaves_library_as_it_was(self):
        self.sql(V1 + ROWS + BAD_UPGRADE)
        before = self.query("SELECT * FROM pages")
        with mock.patch.object(library, "CREATE_PAGES", "CREATE TABLE pages("):
            with self.assertRaises(sqlite3.Error):
                library.connect(self.db)
        self.assertEqual(self.query("SELECT * FROM pages"), before)
        self.assertEqual(self.listed(), ["see"])

    def test_reading_current_library_does_not_rewrite_it(self):
        self.sql(V2 + ROWS)
        before = self.db.read_bytes()
        self.assertEqual(self.listed(), ["see"])
        self.assertEqual(self.exported(), UPGRADED)
        self.paper("init")
        self.assertEqual(self.db.read_bytes(), before)

    def test_newer_version_is_refused_and_untouched(self):
        self.sql(V2 + ROWS + "PRAGMA user_version=3;")
        incoming = self.lines(item("see", 99))
        backup = self.lines(item("old"), name="backup.jsonl")
        before = self.files()
        for command in (["init"], ["list"], ["load", incoming], ["export", backup], ["archive", "see"]):
            with self.subTest(command=command[0]):
                self.assertIn("3", self.paper_fails(*command))
                self.assertEqual(self.files(), before)

    def test_newer_version_with_crash_leftovers_is_untouched(self):
        """遗留的 WAL 或 journal 会让普通连接改写库文件，拒绝时也不能碰。"""
        for mode, suffix in (("WAL", "-wal"), ("DELETE", "-journal")):
            with self.subTest(mode=mode), closing(sqlite3.connect(self.dir / f"{mode}.db")) as live:
                live.execute(f"PRAGMA journal_mode={mode}")
                live.execute("PRAGMA cache_size=1")
                live.executescript(V2 + "PRAGMA user_version=3;")
                live.executemany("INSERT INTO pages VALUES(?,?,'u',1,0)",
                                 [(str(n), "书" * 200) for n in range(100)])
                if mode == "WAL":
                    live.commit()
                # 此刻复制文件，相当于写入途中崩溃
                kept = [self.db, self.db.with_name(self.db.name + suffix)]
                for path, end in zip(kept, ("", suffix)):
                    shutil.copy(self.dir / f"{mode}.db{end}", path)
                before = [path.read_bytes() for path in kept]
                self.paper_fails("list")
                self.assertEqual([path.read_bytes() for path in kept], before)
                for path in self.dir.glob("library.db*"):
                    path.unlink()

    def test_power_loss_during_commit_is_recovered(self):
        """提交到一半断电，库文件残缺，要靠遗留的 journal 恢复。版本预检不能挡在前面。"""
        source = self.dir / "live.db"
        with closing(sqlite3.connect(source)) as live:
            live.execute("PRAGMA cache_size=1")
            live.executescript(V2 + ROWS)
            live.executemany("INSERT INTO pages VALUES(?,?,'u',1,0)", [(str(n), "书" * 200) for n in range(100)])
            shutil.copy(source, self.db)
            shutil.copy(f"{source}-journal", f"{self.db}-journal")
        with open(self.db, "r+b") as file:
            file.seek(28)
            file.write((10**6).to_bytes(4, "big"))  # 文件头里的新页数已写入，后面的页还没写完
        self.assertEqual(self.listed(), ["see"])
        self.assertEqual(self.exported(), UPGRADED)

    def test_writes_stop_once_a_newer_version_takes_over(self):
        """连接一直开着，期间库被更新的版本升级，之后的写入也要拒绝。"""
        self.sql(V2 + ROWS)
        source = self.lines(item("see", 99, "改写"))
        for write in (lambda db: exchange.load(db, source), lambda db: library.archive(db, "see")):
            with closing(library.connect(self.db)) as db:
                self.sql("PRAGMA user_version=3")
                before = self.db.read_bytes()
                with self.assertRaises(ValueError):
                    write(db)
            self.assertEqual(self.db.read_bytes(), before)
            self.sql("PRAGMA user_version=2")

    def test_other_database_is_refused(self):
        self.sql("CREATE TABLE notes(body TEXT); INSERT INTO notes VALUES('别人的数据');")
        before = self.db.read_bytes()
        self.paper_fails("init")
        self.assertEqual(self.db.read_bytes(), before)

    def test_waits_for_upgrade_by_another_process(self):
        self.sql(V1 + ROWS)
        seen = []

        def second():
            with closing(library.connect(self.db)) as db:
                seen.extend(row["id"] for row in library.page(db))

        with closing(sqlite3.connect(self.db)) as first:
            first.execute("BEGIN IMMEDIATE")
            thread = threading.Thread(target=second)
            thread.start()
            time.sleep(0.3)  # 让后来者读到旧版本号，停在等写锁处
            first.execute("ALTER TABLE pages RENAME COLUMN hidden TO archived")
            first.execute("PRAGMA user_version=2")
            first.commit()
            thread.join()
        self.assertEqual(seen, ["see"])
