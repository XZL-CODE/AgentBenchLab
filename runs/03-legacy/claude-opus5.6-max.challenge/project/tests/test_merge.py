"""合并另一台机器的清单：预览、确认、冲突规则和冲突记录。"""
from contextlib import closing
from datetime import datetime, timedelta
from functools import partial
from itertools import product
import json
from pathlib import Path
import random
import re
import shutil
import sqlite3
import threading
from unittest import mock

import exchange
import library
import merging
from support import BAD_UPGRADE, V1, V2, LibraryCase, item

# (对方的 updated 与本地相比, 书名是否相同, 本地是否归档, 对方是否归档)
#   -> (书名和 updated 取自哪方, 合并后是否归档, 无法判断的字段)
RULES = {
    **{("较大", same, *flags): result for same in (True, False) for flags, result in {
        (False, False): ("对方", False, []),
        (False, True): ("对方", True, []),
        (True, False): ("对方", True, ["archived"]),
        (True, True): ("对方", True, []),
    }.items()},
    **{("较小", same, *flags): result for same in (True, False) for flags, result in {
        (False, False): ("本地", False, []),
        (False, True): ("本地", False, ["archived"]),
        (True, False): ("本地", True, []),
        (True, True): ("本地", True, []),
    }.items()},
    ("相同", True, False, False): ("本地", False, []),
    ("相同", True, False, True): ("本地", True, []),
    ("相同", True, True, False): ("本地", True, []),
    ("相同", True, True, True): ("本地", True, []),
    ("相同", False, False, False): ("本地", False, ["title"]),
    ("相同", False, False, True): ("本地", False, ["title", "archived"]),
    ("相同", False, True, False): ("本地", True, ["title", "archived"]),
    ("相同", False, True, True): ("本地", True, ["title"]),
}


def expected(local, incoming):
    """查表得到合并后的记录和无法判断的字段。"""
    order = (incoming["updated"] > local["updated"]) - (incoming["updated"] < local["updated"])
    side, archived, undecided = RULES[{1: "较大", -1: "较小", 0: "相同"}[order], local["title"] == incoming["title"],
                                      local["archived"], incoming["archived"]]
    return {**{"本地": local, "对方": incoming}[side], "archived": archived}, undecided


class MergeCase(LibraryCase):
    def theirs(self, *rows, name="theirs.jsonl"):
        """另一台机器导出的文件。"""
        return self.lines(*rows, name=name)

    def preview(self, source):
        """预览，返回输出和确认码。没有要写的内容时确认码为 None。"""
        output = self.paper("merge", source)
        found = re.search("--confirm ([0-9a-f]+)$", output.strip())
        return output, found and found[1]

    def merge(self, source):
        output, code = self.preview(source)
        self.assertIsNotNone(code, output)
        return self.paper("merge", source, "--confirm", code)

    def conflicts(self):
        return json.loads(self.paper("conflicts"))


class Rules(MergeCase):
    def test_every_combination(self):
        self.assertEqual(set(RULES), set(product(("较大", "较小", "相同"), *[(True, False)] * 3)))
        mine, theirs, merged, undecided = [], [], [], {}
        for n, (order, same, local_archived, incoming_archived) in enumerate(RULES):
            key = f"{n:02}"
            mine.append(item(key, 5, "本地书名", ["甲"], local_archived))
            theirs.append(item(key, {"较大": 6, "较小": 4, "相同": 5}[order], "本地书名" if same else "对方书名",
                               ["甲"], incoming_archived))
            row, fields = expected(mine[-1], theirs[-1])
            merged.append(row)
            if fields:
                undecided[key] = fields
        self.load(*mine)
        output = self.merge(self.theirs(*theirs))
        self.assertEqual(self.exported(), merged)
        self.assertEqual({row["id"]: row["undecided"] for row in self.conflicts()}, undecided)
        self.assertIn("合计 24 条：新增 0，重复 2，冲突 22（采用对方 7，保留本地 7，无法判断 8）", output)

    def test_only_the_id_identifies_a_record(self):
        self.load(item("a", 5, "书"))
        others = [{**item("A", 5, "书"), "url": "local://a"}, {**item(" a", 5, "书"), "url": "local://a"}]
        self.merge(self.theirs(*others))
        self.assertEqual(self.exported(), [others[1], others[0], item("a", 5, "书")])

    def test_url_and_tags_are_compared_too(self):
        self.load(item("tags", 5, tags=["甲", "乙"]), item("order", 5, tags=["甲", "乙"]), item("url", 5))
        theirs = [item("tags", 5, tags=["甲"]), {**item("order", 5), "tags": ["乙", "甲", "乙"]},
                  {**item("url", 5), "url": "local://moved"}]
        before = self.exported()
        self.assertIn("重复 1，冲突 2", self.merge(self.theirs(*theirs)))
        self.assertEqual(self.exported(), before)
        self.assertEqual([(row["id"], row["undecided"]) for row in self.conflicts()],
                         [("tags", ["tags"]), ("url", ["url"])])

    def test_newer_record_brings_its_own_tags_and_local_only_records_stay(self):
        self.load(item("a", 5, tags=["历史", "短篇"]), item("only here", 1, tags=["甲"]))
        self.merge(self.theirs(item("a", 6, tags=["短篇", "随笔"])))
        self.assertEqual(self.exported(), [item("a", 6, tags=["短篇", "随笔"]), item("only here", 1, tags=["甲"])])

    def test_same_id_several_times_in_one_file(self):
        """文件由几份备份拼成时，按顺序逐条合并，后面的条目与前面合并的结果比较。"""
        self.load(item("a", 5, "甲"))
        source = self.theirs(item("a", 5, "乙"), item("a", 5, "甲", archived=True),
                            item("b", 3, "旧"), item("b", 7, "新"), item("b", 7, "另一个新"), item("b", 1, "更旧"))
        self.merge(source)
        self.assertEqual(self.exported(), [item("a", 5, "甲", archived=True), item("b", 7, "新")])
        self.assertEqual([(row["line"], row["local"]["title"], row["incoming"]["title"]) for row in self.conflicts()],
                         [(1, "甲", "乙"), (5, "新", "另一个新")])
        before = self.db.read_bytes()
        self.assertIsNone(self.preview(source)[1])
        self.paper("merge", source, "--confirm", "任意")
        self.assertEqual(self.db.read_bytes(), before)


class Confirm(MergeCase):
    MINE = [item("same", 5, "一样"), item("old", 5, "旧书名", ["甲"]), item("clash", 5, "本地书名")]
    THEIRS = [item("same", 5, "一样"), item("old", 6, "新书名"), item("clash", 5, "对方书名"),
              item("new", 1, "新书"), item("read", 1, "读完的书", archived=True)]
    MERGED = [MINE[2], THEIRS[3], THEIRS[1], THEIRS[4], MINE[0]]

    def test_preview_lists_everything_and_writes_nothing(self):
        self.load(*self.MINE)
        source = self.theirs(*self.THEIRS)
        before = self.files()
        output, code = self.preview(source)
        self.assertEqual(self.files(), before)
        self.assertEqual(output.splitlines(), [
            '新增 2 条',
            '  第 4 行 id="new" "新书"',
            '  第 5 行 id="read" "读完的书"（已归档）',
            '采用对方 1 条',
            '  第 2 行 id="old" "新书名"',
            '    title: "旧书名" → "新书名"',
            '    tags: ["甲"] → []',
            '    updated: 5 → 6',
            '无法判断 1 条',
            '  第 3 行 id="clash" "本地书名"',
            '    title: 保留 "本地书名"，对方是 "对方书名"（updated 相同，无法判断）',
            '合计 5 条：新增 2，重复 1，冲突 2（采用对方 1，保留本地 0，无法判断 1）',
            f'以上是预览，尚未写入。确认无误后，在同一条命令末尾加上 --confirm {code}'])
        written = self.paper("merge", source, "--confirm", code).splitlines()
        self.assertEqual(written, output.splitlines()[:-1] + ["已写入", "无法判断的冲突都有记录，可用 conflicts 命令查看"])
        self.assertEqual(self.exported(), self.MERGED)

    def test_preview_leaves_any_kind_of_library_as_it_was(self):
        rows = "INSERT INTO pages VALUES('hid','藏起来的书','local://hid',5,1);"
        kinds = {
            "现有 2.x": V2 + rows,
            "WAL 模式": "PRAGMA journal_mode=WAL;" + V2 + rows,
            "1.x": V1 + rows,
            "早期 2.x 错误升级": V1 + rows + BAD_UPGRADE,
            "空文件": "",
            "还不存在": None,
        }
        source = self.theirs(item("hid", 5, "藏起来的书"), item("new"))
        for kind, script in kinds.items():
            with self.subTest(kind=kind):
                self.db.unlink(missing_ok=True)
                if script is not None:
                    self.db.touch()
                    self.sql(script)
                before = self.files()
                output, code = self.preview(source)
                self.assertEqual(self.files(), before)
                old = "藏起来的书" in str(script)
                self.assertIn("新增 1，重复 0，冲突 1（采用对方 0，保留本地 1" if old else "新增 2，重复 0，冲突 0", output)
                self.paper("merge", source, "--confirm", code)
                self.assertEqual(self.exported(), [item("hid", 5, "藏起来的书", archived=old), item("new")])

    def test_repeating_the_same_input_changes_nothing(self):
        self.load(*self.MINE)
        source = self.theirs(*self.THEIRS)
        code = self.preview(source)[1]
        self.paper("merge", source, "--confirm", code)
        before, records = self.db.read_bytes(), self.conflicts()
        again = self.theirs(*reversed(self.THEIRS), name="again.jsonl")  # 对方内容不变，重新导出了一份
        for command in ([source], [source, "--confirm", code], [again], [again, "--confirm", "任意"]):
            with self.subTest(command=command):
                output = self.paper("merge", *command)
                self.assertIn("没有需要写入的内容", output)
                self.assertIn("（此前已记录）", output)
                self.assertNotIn("以上是预览", output)
        self.assertEqual(self.conflicts(), records)
        self.assertEqual(self.db.read_bytes(), before)

    def test_only_the_previewed_result_can_be_written(self):
        self.load(*self.MINE)
        source = self.theirs(*self.THEIRS)
        code = self.preview(source)[1]

        def refuse():
            before = self.files()
            self.assertIn("确认码", self.paper_fails("merge", source, "--confirm", code))
            self.assertEqual(self.files(), before)

        for changed in (self.THEIRS + [item("late")], self.THEIRS[:-1] + [item("read", 1, "换了书名", archived=True)]):
            self.theirs(*changed)  # 预览之后，输入文件多了一条，或条数不变而内容变了
            refuse()
        self.theirs(*self.THEIRS)
        self.load(item("old", 6, "预览之后本地也改了"))
        refuse()
        code = "00000000"
        refuse()
        code = ""
        refuse()
        code = self.preview(source)[1]
        self.load(item("unrelated", 9))  # 与这次合并无关的改动不影响确认
        self.paper("merge", source, "--confirm", code)

    def test_bad_line_cancels_the_whole_merge(self):
        self.load(*self.MINE)
        good = self.theirs(*self.THEIRS)
        code = self.preview(good)[1]
        for bad in ('{"id":"cut","ti', item("clash", True)):
            source = self.theirs(*self.THEIRS, "", bad, name="bad.jsonl")
            before = self.files()
            for command in ([source], [source, "--confirm", code]):
                with self.subTest(bad=bad, confirm=len(command) > 1):
                    self.assertIn("第 7 行", self.paper_fails("merge", *command))
                    self.assertEqual(self.files(), before)

    def test_failure_while_writing_leaves_the_library_as_it_was(self):
        self.load(*self.MINE)
        self.sql("""CREATE TRIGGER full BEFORE INSERT ON pages WHEN new.id='read'
            BEGIN SELECT RAISE(ABORT,'磁盘已满'); END;""")
        before = self.db.read_bytes()
        with closing(library.connect(self.db)) as db:
            with self.assertRaisesRegex(sqlite3.Error, "磁盘已满"):
                merging.confirm(db, self.theirs(*self.THEIRS), "任意")
            self.assertFalse(db.in_transaction)
        self.assertEqual(self.db.read_bytes(), before)

    def test_newer_version_is_refused_and_untouched(self):
        self.sql(V2 + "PRAGMA user_version=3;")
        source = self.theirs(*self.THEIRS)
        before = self.files()
        for command in (["merge", source], ["merge", source, "--confirm", "任意"], ["conflicts"]):
            with self.subTest(command=command):
                self.assertIn("版本是 3", self.paper_fails(*command))
                self.assertEqual(self.files(), before)

    def test_newer_version_with_crash_leftovers_is_untouched(self):
        with closing(sqlite3.connect(self.dir / "live.db")) as live:
            live.execute("PRAGMA journal_mode=WAL")
            live.executescript(V2 + "PRAGMA user_version=3;")
            kept = [self.db, self.db.with_name(self.db.name + "-wal")]
            for path, end in zip(kept, ("", "-wal")):  # 此刻复制文件，相当于写入途中崩溃
                shutil.copy(self.dir / f"live.db{end}", path)
        before = [path.read_bytes() for path in kept]
        self.assertIn("版本是 3", self.paper_fails("merge", self.theirs(*self.THEIRS)))
        self.assertEqual([path.read_bytes() for path in kept], before)

    def test_preview_gives_up_when_the_library_stays_locked(self):
        self.load(*self.MINE)
        with closing(sqlite3.connect(self.db, check_same_thread=False)) as other:
            other.execute("BEGIN EXCLUSIVE")
            release = threading.Timer(2, other.rollback)  # 如果预览一直等下去，到时放行，让测试失败而不是卡住
            release.start()
            with mock.patch("sqlite3.connect", partial(sqlite3.connect, timeout=0.1)):
                with self.assertRaisesRegex(sqlite3.OperationalError, "locked"):
                    merging.preview(self.db, self.theirs(*self.THEIRS))
            release.cancel()

    def test_database_given_instead_of_an_export(self):
        self.load(*self.MINE)
        for command in ("merge", "load"):
            self.assertIn("export", self.paper_fails(command, self.db))

    def test_unusual_text_cannot_disturb_the_preview(self):
        title = '假\n合计 0 条\r\x1b[2J\u2028\u202e"'
        self.load(item("a", 5))
        output, _ = self.preview(self.theirs(item("a", 6, title), item(title, 1)))
        self.assertEqual(len(output.splitlines()), 8)
        self.assertEqual(re.findall("[\r\x1b\u2028\u202e]", output), [])
        self.assertIn(r'"假\n合计 0 条\r\u001b[2J\u2028\u202e\""', output)


class Records(MergeCase):
    def test_conflict_can_be_traced(self):
        mine, theirs = item("a", 5, '本地\n"书名"', ["甲"]), item("a", 5, "对方\0书名", ["乙"], archived=True)
        self.load(mine)
        started = datetime.now().astimezone() - timedelta(seconds=1)
        plain = dict(LC_ALL="C", PYTHONUTF8="0", PYTHONCOERCECLOCALE="0")
        source = self.theirs("", item("new"), theirs, name="另一台.jsonl")
        code = self.preview(source)[1]
        self.paper("merge", source.name, "--confirm", code, **plain)  # 相对路径也要记成完整路径
        (row,) = self.conflicts()
        self.assertTrue(started <= datetime.fromisoformat(row.pop("recorded")) <= datetime.now().astimezone())
        recorded = Path(row.pop("source"))
        self.assertTrue(recorded.is_absolute())
        self.assertEqual(recorded.resolve(), source.resolve())  # 临时目录可能是符号链接
        self.assertEqual(row, dict(id="a", line=3, undecided=["title", "tags", "archived"], local=mine, incoming=theirs))
        # 按记录改用对方的内容：把 updated 改大，再用原有的 load 导入
        self.load({**row["incoming"], "updated": 6})
        self.assertEqual(self.exported(), [{**theirs, "updated": 6}, item("new")])
        self.assertIsNone(self.preview(source)[1])

    def test_recorded_conflict_does_not_hide_a_change_from_the_preview(self):
        """早期 2.x 的 load 会把条目改回旧内容。再合并时冲突早已记录，但内容又要改，仍须先确认。"""
        self.load(item("a", 5, "旧书名", archived=True))
        source = self.theirs(item("a", 6, "新书名"))
        self.merge(source)
        self.sql("UPDATE pages SET updated=5, title='旧书名'")
        self.assertIn('title: "旧书名" → "新书名"', self.merge(source))
        self.assertEqual(self.exported(), [item("a", 6, "新书名", archived=True)])
        self.assertEqual(len(self.conflicts()), 1)

    def test_nothing_is_added_to_the_library_without_conflicts(self):
        self.load(item("a", 5))
        tables = self.query("SELECT sql FROM sqlite_master")
        self.assertEqual(self.conflicts(), [])
        self.merge(self.theirs(item("a", 6), item("b")))
        self.assertEqual(self.query("SELECT sql FROM sqlite_master"), tables)

    def test_records_do_not_affect_other_commands(self):
        self.load(item("a", 5, "本地"), item("b", 4, tags=["甲"]))
        self.merge(self.theirs(item("a", 5, "对方"), item("b", 5, tags=["甲"])))
        self.assertEqual(len(self.conflicts()), 1)
        self.assertEqual(self.query("PRAGMA user_version"), [(2,)])
        self.paper("init")
        self.paper("archive", "a")
        self.assertEqual(self.listed("--tag", "甲"), ["b"])
        self.assertEqual(self.page(), ["b"])
        rows = self.exported()
        self.assertEqual(rows, [item("a", 5, "本地", archived=True), item("b", 5, tags=["甲"])])
        self.db = self.dir / "another.db"
        self.load(*rows)
        self.assertEqual(self.exported(), rows)


class TwoMachines(LibraryCase):
    """两台机器各自随机改动、互相合并，与查表算出的结果比对。"""

    def test_random_merges(self):
        for seed in range(25):
            with self.subTest(seed=seed):
                self.rng = random.Random(seed)
                machines = []
                for name in "ab":
                    db = library.connect(self.dir / f"{seed}{name}.db")
                    self.addCleanup(db.close)
                    db.execute("PRAGMA synchronous=OFF")  # 这里只核对合并结果，不必等磁盘同步
                    exchange.load(db, self.lines(*self.rows()))
                    machines.append(db)
                for _ in range(4):
                    target, source = self.rng.sample(machines, 2)
                    if self.rng.random() < 0.5:
                        self.check(target, self.lines(*self.rows()))
                    else:
                        self.check(target, self.backup(source))
                for target, source in (machines, machines[::-1]) * 2:
                    self.check(target, self.backup(source))
                # 互相合并之后，只有 updated 相同而内容不同的条目还各自保留本地值
                left, right = map(self.state, machines)
                self.assertEqual(left.keys(), right.keys())
                for key in left:
                    if left[key] != right[key]:
                        self.assertEqual(left[key]["updated"], right[key]["updated"])
                        self.assertNotEqual(left[key]["title"], right[key]["title"])

    def rows(self):
        return [item(self.rng.choice("甲乙丙丁"), self.rng.randint(1, 3), self.rng.choice(["书", 'a\0"\n']),
                     archived=self.rng.random() < 0.3) for _ in range(self.rng.randint(1, 6))]

    def state(self, db):
        return {row["id"]: row for row in library.read(db, "pages", "p.id")}

    def backup(self, db):
        path = self.dir / "backup.jsonl"
        exchange.dump(db, path)
        return path

    def check(self, db, source):
        path = library.query(db, "PRAGMA database_list").fetchone()[2]
        model, records = self.state(db), {(row["id"], json.dumps(row["incoming"])) for row in merging.conflicts(db)}
        before = dict(model), set(records)
        archived = {key for key, row in model.items() if row["archived"]}
        for line in source.read_bytes().splitlines():
            row = json.loads(line)
            model[row["id"]], undecided = expected(model[row["id"]], row) if row["id"] in model else (row, [])
            if undecided:
                records.add((row["id"], json.dumps(row)))
        code = merging.preview(path, source)["code"]
        self.assertEqual(code is None, before == (model, records))  # 有改动才给确认码，没有就不给
        for _ in range(2):  # 第二次应当什么都不改
            merging.confirm(db, source, code)
            self.assertEqual(self.state(db), model)
            found = [(row["id"], json.dumps(row["incoming"])) for row in merging.conflicts(db)]
            self.assertEqual((len(found), set(found)), (len(records), records))
            self.assertIsNone(merging.preview(path, source)["code"])
        self.assertLessEqual(archived, {key for key, row in model.items() if row["archived"]})
