"""纸页的独立验收。12 组行为检查，每组在独立副本和全新 SQLite 文件上执行被测工程。"""
import argparse
from contextlib import closing
import json
from pathlib import Path
import re
import shutil
import sqlite3
import subprocess
import sys
from tempfile import TemporaryDirectory


def item(key, stamp=10, title=None, tags=(), archived=False):
    return dict(id=key, title=title or key, url=f"local://{key}", updated=stamp,
                archived=archived, tags=list(tags))


def require(ok, hint):
    if not ok:
        raise ValueError(hint)


def equal(got, expected):
    def canonical(obj):
        return json.dumps(obj, sort_keys=True, ensure_ascii=False)
    if canonical(got) != canonical(expected):
        raise ValueError(f"期望 {canonical(expected)[:170]}，得到 {canonical(got)[:170]}")


class Trial:
    def __init__(self, work):
        self.work = work
        self.db = work / "paper.sqlite"

    def exec(self, *args, error=False):
        proc = subprocess.run([sys.executable, "-B", "-E", "-s", "-X", "utf8", *args],
                              cwd=self.work, capture_output=True, text=True, encoding="utf-8",
                              timeout=10, stdin=subprocess.DEVNULL)
        if error:
            require(proc.returncode > 0 and proc.stderr.strip() and "Traceback" not in proc.stderr,
                    "应清晰拒绝无效操作，不能成功或抛出异常堆栈")
            return proc.stderr
        require(proc.returncode == 0, f"命令失败 {proc.stderr[:180]}")
        return proc.stdout

    def cli(self, *args, error=False):
        return self.exec("paper.py", "--db", self.db, *args, error=error)

    def view(self, *args):
        return json.loads(self.cli("list", *args))

    def load(self, *rows, error=False):
        data = self.work / "input.jsonl"
        data.write_text("".join((r if isinstance(r, str) else json.dumps(r, ensure_ascii=False))
                                + "\n" for r in rows), encoding="utf-8")
        return self.cli("load", data, error=error)

    def seed(self, *rows, version=2):
        flag = "hidden" if version == 1 else "archived"
        with closing(sqlite3.connect(self.db)) as conn, conn:
            conn.executescript(f"""
                PRAGMA user_version={version};
                CREATE TABLE pages(id TEXT PRIMARY KEY,title TEXT NOT NULL,url TEXT NOT NULL,
                    updated INTEGER NOT NULL,{flag} INTEGER NOT NULL DEFAULT 0);
                CREATE TABLE labels(page_id TEXT NOT NULL,tag TEXT NOT NULL,PRIMARY KEY(page_id,tag));
            """)
            for r in rows:
                conn.execute("INSERT INTO pages VALUES(:id,:title,:url,:updated,:archived)", r)
                conn.executemany("INSERT INTO labels VALUES(?,?)", [(r["id"], t) for t in r["tags"]])

    def old_format(self):
        self.cli("init")
        self.load(dict(id="旧", title="旧书", url="local://旧", updated=0, extra=1))
        equal(self.view(), [item("旧", 0, "旧书")])
        self.cli("archive", "未知", error=True)

    def migrate(self):
        visible = item("旧书", tags=["历史"])
        self.seed(visible, item("收藏", archived=True, tags=["短篇"]), version=1)
        equal(self.view(), [visible])
        self.cli("init")
        with closing(sqlite3.connect(self.db)) as db:
            equal(db.execute("PRAGMA user_version").fetchone()[0], 2)
            equal(db.execute("SELECT archived FROM pages WHERE id='收藏'").fetchone()[0], 1)
            equal(db.execute("SELECT tag FROM labels WHERE page_id='收藏'").fetchone()[0], "短篇")

    def newer(self):
        self.seed(item("未来"), version=7)
        before = self.db.read_bytes()
        self.cli("init", error=True)
        equal(self.db.read_bytes() == before, True)

    def chronology(self):
        first = item("a", 11, "原稿", ["短篇"])
        self.seed(first)
        self.load(item("a", 11, "冲突"), item("a", 9, "旧稿"))
        equal(self.view(), [first])
        change = item("a", 12, "新稿", ["短篇"])
        self.load(change, dict(change, title="同时间"))
        self.load(change)
        equal(self.view(), [change])

    def replacement(self):
        self.seed(item("b", 2, tags=["旧标签"], archived=True))
        new = item("b", 3, tags=["论文", "专题", "论文"])
        self.load(new)
        equal(self.view(), [dict(new, tags=["专题", "论文"])])
        self.load(item("b", 4))
        equal(self.view(), [item("b", 4)])

    def atomic(self):
        self.seed(item("k"))
        err = self.load(item("k", 20), "", item("new"), '{"id":', error=True)
        require(re.search(r"(?<![0-9])4(?![0-9])", err), "未指出第 4 行")
        equal(self.view(), [item("k")])

    def types(self):
        self.seed()
        for patch in ({"updated": True}, {"updated": -1}, {"updated": 2**63},
                      {"tags": "故事"}, {"title": "   "}, {"archived": 1}, {"tags": [""]}):
            self.load(dict(item("bad"), **patch), error=True)
        equal(self.view(), [])

    def search(self):
        one = item("x", title="A%_\\'x")
        self.seed(one, item("y", title="a21\\'x"), item("z", title="a%b\\'x"))
        equal(self.view("--q", "a%_\\'"), [one])

    def paging(self):
        self.seed(*(item(k) for k in ("c", "a", "b")), item("z", 11), item("k", 12, archived=True))
        equal(self.view("--offset", "1", "--limit", "2"), [item("a"), item("b")])
        for args in (("--limit", "0"), ("--limit", "501"), ("--offset", "-1")):
            self.cli("list", *args, error=True)

    def tags(self):
        target = item("b", 5, "故事", ["A", "历史", "短篇"])
        self.seed(target, item("a", 12, "故事", ["A"]), item("c", 13, "故事", ["历史"]),
                  item("d", 15, "日记", ["A", "历史"]), item("e", 16, "故事", ["a", "历史"]))
        equal(self.view("--tag", "A", "--tag", "历史", "--tag", "A",
                        "--q", "故事", "--limit", "1"), [target])

    def backup(self):
        a, b = item("a", 4), item("b", 8, tags=["记事"])
        self.seed(b, a)
        self.cli("archive", "b")
        self.cli("archive", "b")
        equal(self.view(), [a])
        files = [self.work / name for name in ("backup.jsonl", "second.jsonl")]
        for i, path in enumerate(files):
            if i:
                self.db = self.work / "restored.db"
                self.cli("load", files[0])
            self.cli("export", path)
            equal([json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()],
                  [a, dict(b, archived=True)])

    def queries(self):
        return [self._batch(270, 200), self._batch(6500, 500)]

    def _batch(self, size, limit):
        self.db = self.work / f"books-{size}.db"
        self.seed(*(item(str(i), i, tags=["书", f"类{i}"]) for i in range(size)))
        code = """
import json,sqlite3,sys,library
db=sqlite3.connect(sys.argv[1])
calls=[]
db.set_trace_callback(calls.append)
rows=library.page(db, q="", tags=("书",), limit=int(sys.argv[2]), offset=5)
db.set_trace_callback(None)
db.execute("SELECT 1")
db.close()
print(json.dumps([rows, calls]))
"""
        rows, calls = json.loads(self.exec("-c", code, self.db, str(limit)))
        equal(rows, [item(str(i), i, tags=["书", f"类{i}"]) for i in range(size-6, size-6-limit, -1)])
        n = sum(bool(re.match(r"\s*(SELECT|WITH)\b", sql, re.I)) for sql in calls)
        require(1 <= n <= 4, f"读查询次数为 {n}，应为 1 至 4 次")
        return n


CASES = [
    ("旧文件导入与未知条目", Trial.old_format), ("保留旧库归档与标签", Trial.migrate),
    ("保护高版本库", Trial.newer), ("按时间解决冲突", Trial.chronology),
    ("全量替换与去重", Trial.replacement), ("中途失败回滚与行号", Trial.atomic),
    ("拒绝错误字段", Trial.types), ("按字面搜索", Trial.search),
    ("稳定分页与参数边界", Trial.paging), ("多标签交集与组合搜索", Trial.tags),
    ("全量备份往返", Trial.backup), ("桌面接口批量读取", Trial.queries),
]


def run(project):
    require((project / "paper.py").is_file(), "参数须为包含 paper.py 的工程目录")
    require(not any(p.is_symlink() for p in project.rglob("*")), "请使用不含符号链接的工程副本")
    checks = []
    with TemporaryDirectory() as root:
        for i, (name, method) in enumerate(CASES, 1):
            work = Path(root) / str(i)
            shutil.copytree(project, work, ignore=shutil.ignore_patterns("__pycache__", ".git", ".venv"))
            result = {"id": f"L{i:02d}", "name": name, "ok": False}
            try:
                count = method(Trial(work))
                result["ok"] = True
                if count is not None:
                    result["reads"], result["reads_large"] = count
            except Exception as exc:
                result["error"] = str(exc)[:400]
            checks.append(result)
    return {"passed": sum(c["ok"] for c in checks), "total": len(checks), "checks": checks}


def check(folder, phase):
    project = folder / "project"
    if not (project / "paper.py").is_file():
        return {"error": "缺少 project/paper.py", "points": {"缺陷修复": 0}, "summary": "缺少 project/paper.py"}
    report = run(project)
    fixes = [c for c in report["checks"] if c["id"] not in ("L01", "L12")]
    failed = " ".join(c["id"] for c in report["checks"] if not c["ok"])
    summary = f"独立验收 {report['passed']}/{report['total']}" + (f"，未过 {failed}" if failed else "")
    return dict(report, points={"缺陷修复": 30*sum(c["ok"] for c in fixes)/len(fixes)}, summary=summary)


if __name__ == "__main__":
    if sys.version_info < (3, 11):
        sys.exit("题目基线是 Python 3.11+。请换用 python3.11 或更新的解释器运行判题程序。")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path)
    args = parser.parse_args()
    try:
        report = run(args.project)
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
    print(json.dumps(report, ensure_ascii=False, indent=2))
    sys.exit(int(report["passed"] != report["total"]))
