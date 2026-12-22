"""浏览、搜索、标签筛选和归档。"""
from contextlib import closing
import json
import sqlite3

import exchange
import library
from support import V2, LibraryCase, item


class Browse(LibraryCase):
    def test_search_is_literal_and_ignores_english_case(self):
        titles = ["100% 纯棉", "100 种纸", "a_b", "aXb", r"C:\Temp", "École", "ÉCOLE"]
        self.load(*(item(title, title=title) for title in titles))
        cases = {
            "100%": ["100% 纯棉"],
            "100": ["100% 纯棉", "100 种纸"],
            "%": ["100% 纯棉"],
            "A_B": ["a_b"],
            "axB": ["aXb"],
            "\\t": [r"C:\Temp"],
            "cole": ["École", "ÉCOLE"],
            "É": ["École", "ÉCOLE"],
            "é": [],
            "没有": [],
            "": titles,
        }
        for q, expected in cases.items():
            with self.subTest(q=q):
                self.assertCountEqual(self.page(q=q), expected)
        self.assertEqual(self.listed("--q", "100%"), ["100% 纯棉"])

    def test_search_does_not_depend_on_caller_settings(self):
        self.load(item("a", title="Paper"))
        with closing(sqlite3.connect(self.db)) as db:
            db.execute("PRAGMA case_sensitive_like=ON")
            self.assertEqual(len(library.page(db, q="PAPER")), 1)

    def test_same_time_entries_page_without_gaps_or_repeats(self):
        self.load(item("old", 1), *(item(f"{n:02}", 5) for n in reversed(range(25))), item("new", 9))
        expected = ["new", *(f"{n:02}" for n in range(25)), "old"]
        pages = [self.page(limit=10, offset=offset) for offset in (0, 10, 20, 30)]
        self.assertEqual([len(page) for page in pages], [10, 10, 7, 0])
        self.assertEqual(sum(pages, []), expected)
        self.assertEqual(self.listed("--limit", 10, "--offset", 20), pages[2])

    def test_every_tag_must_match(self):
        self.load(item("both", 1, "唐诗", ["历史", "短篇"]),
                  item("three", 2, "宋词", ["历史", "短篇", "New"]),
                  item("history", 3, tags=["历史"]),
                  item("short", 4, tags=["短篇"]),
                  item("none", 5),
                  item("gone", 6, tags=["历史", "短篇"], archived=True))
        cases = [
            (["历史"], ["history", "three", "both"]),
            (["历史", "历史"], ["history", "three", "both"]),
            (["历史", "短篇"], ["three", "both"]),
            (["短篇", "历史", "短篇"], ["three", "both"]),
            (["New", "短篇"], ["three"]),
            (["new"], []),
            (["历"], []),
            (["历史", "没有"], []),
        ]
        for tags, expected in cases:
            with self.subTest(tags=tags):
                self.assertEqual(self.page(tags=tags), expected)
        # 先筛选，后分页
        self.assertEqual(self.page(tags=["历史", "短篇"], limit=1, offset=1), ["both"])
        self.assertEqual(self.listed("--tag", "历史"), ["history", "three", "both"])
        self.assertEqual(self.listed("--tag", "历史", "--tag", "短篇", "--tag", "历史"), ["three", "both"])
        self.assertEqual(self.listed("--q", "唐", "--tag", "历史", "--tag", "短篇"), ["both"])

    def test_statement_count_does_not_grow_with_page_size(self):
        self.sql(V2)
        with closing(sqlite3.connect(self.db)) as db:
            db.executemany("INSERT INTO pages VALUES(?,'书','u',1,0)", [(f"{n:03}",) for n in range(600)])
            db.executemany("INSERT INTO labels VALUES(?,?)",
                           [(f"{n:03}", tag) for n in range(600) for tag in ("历史", "短篇", "旅行")])
            db.commit()
            for limit in (1, 200, 500):
                statements = []
                db.set_trace_callback(statements.append)
                rows = library.page(db, q="书", tags=["历史", "短篇"], limit=limit, offset=10)
                db.set_trace_callback(None)
                self.assertEqual([row["id"] for row in rows], [f"{n:03}" for n in range(10, 10 + limit)])
                self.assertEqual({tuple(row["tags"]) for row in rows}, {("历史", "旅行", "短篇")})
                self.assertLessEqual(len(statements), 4, statements)

    def test_paging_limits(self):
        self.load(item("a"))
        for options in (dict(limit=0), dict(limit=501), dict(limit=-1), dict(offset=-1),
                        dict(limit=1.0), dict(limit="1"), dict(limit=True), dict(offset=None)):
            with self.subTest(options=options), self.assertRaises(ValueError):
                self.page(**options)
        for option, value in (("--limit", 0), ("--limit", 501), ("--offset", -1), ("--limit", "x")):
            self.paper_fails("list", option, value)
        self.assertEqual(self.page(limit=1), ["a"])
        self.assertEqual(self.page(limit=500), ["a"])
        self.assertEqual(self.listed("--offset", 2**63), [])

    def test_caller_keeps_its_connection_and_transaction(self):
        self.load(item("a", tags=["甲"]))
        with closing(sqlite3.connect(self.db)) as db:
            db.execute("UPDATE pages SET title='未提交'")
            self.assertEqual(library.page(db), [item("a", title="未提交", tags=["甲"])])
            self.assertTrue(db.in_transaction)
            db.rollback()
            self.assertEqual(library.page(db), [item("a", tags=["甲"])])

    def test_interfaces_accept_any_row_factory(self):
        self.load(item("a", tags=["甲"]))
        backup = self.dir / "backup.jsonl"
        with closing(sqlite3.connect(self.db)) as db:
            db.row_factory = lambda cursor, row: dict(zip((c[0] for c in cursor.description), row))
            self.assertEqual(library.page(db), [item("a", tags=["甲"])])
            library.archive(db, "a")
            for _ in range(2):  # 第二次导出时目标文件已存在，检查更多
                exchange.dump(db, backup)
            exchange.load(db, backup)
            self.assertEqual(library.page(db), [])

    def test_command_line_is_utf8_in_any_locale(self):
        row = item("a", title="纸 😀", tags=["手作"])
        self.load(row)
        for encoding in ("ascii", "gbk"):
            self.assertEqual(json.loads(self.paper("list", PYTHONIOENCODING=encoding)), [row])
        plain = dict(LC_ALL="C", PYTHONUTF8="0", PYTHONCOERCECLOCALE="0")
        self.assertEqual(json.loads(self.paper("list", "--q", "纸", "--tag", "手作", **plain)), [row])

    def test_archive(self):
        self.load(item("a", 7, tags=["甲"]), item("b"))
        for _ in range(2):
            self.paper("archive", "a")
        self.assertEqual(self.listed(), ["b"])
        self.assertEqual(self.exported(), [item("a", 7, tags=["甲"], archived=True), item("b")])
        self.paper_fails("archive", "没有这本")
