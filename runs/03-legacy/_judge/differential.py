"""同一串随机操作分别交给作品和参考修复，逐步对照返回值、是否报错、报错行号和导出文件。

分页参数只用整数。对 True、0.0、1.5、"3"、None，作品一律报 ValueError，参考修复有的接受、有的抛别的异常，已单独确认，不再计入。

在仓库根目录运行：python runs/03-legacy/_judge/differential.py 作品的project目录 种子 秒数
"""
import importlib, json, os, random, re, sqlite3, sys, tempfile, time
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../.."))


def modules(path):
    for name in ("library", "exchange"):
        sys.modules.pop(name, None)
    sys.path.insert(0, path)
    got = importlib.import_module("library"), importlib.import_module("exchange")
    sys.path.pop(0)
    return got


SIDES = [modules(os.path.abspath(sys.argv[1])), modules(ROOT + "/scenarios/03-legacy/judge/reference")]
R = random.Random(int(sys.argv[2])); END = time.time() + float(sys.argv[3])
os.chdir(tempfile.mkdtemp())
IDS = ["a", "b", "A", "10", "9", "é", "纸", "x y", "z'"]
TITLES = ["纸 Paper", "100% Cotton", "100 Cotton", "a_b", "aXb", "back\\slash", "quote'\"", "ÉCOLE", "école", "  pad  ", "历史_短篇"]
TAGS = ["手作", "设计", "历史", "短篇", "Tag", "tag", " t ", "%"]
BIG = 2**63 - 1


def good():
    d = {"id": R.choice(IDS), "title": R.choice(TITLES), "url": "u%d" % R.randint(0, 3), "updated": R.choice([0, 1, 1, 2, 3, 5, BIG, R.randint(0, 9)])}
    if R.random() < .8: d["archived"] = R.random() < .3
    if R.random() < .8: d["tags"] = [R.choice(TAGS) for _ in range(R.randint(0, 4))]
    if R.random() < .1: d["extra"] = [1, {"x": None}]
    return d


def bad():
    d = good(); k = R.randint(0, 11)
    if k == 0: d["updated"] = R.choice([True, -1, BIG + 1, 1.0, "3", None])
    elif k == 1: d["title"] = R.choice(["", "  ", None, 5, "\u3000"])
    elif k == 2: d["archived"] = R.choice([0, 1, "false", None])
    elif k == 3: d["tags"] = R.choice(["ab", None, {"a": 1}, [""], [" "], [1], ["ok", None]])
    elif k == 4: d.pop(R.choice(["id", "title", "url", "updated"]))
    elif k == 5: return "{broken"
    elif k == 6: return "[1,2]"
    elif k == 7: return json.dumps(d)[:-5]
    elif k == 8: return "null"
    elif k == 9: d["id"] = R.choice(["", None, 3])
    elif k == 10: d["url"] = R.choice(["", "\t", []])
    else: return json.dumps(d) + " trailing"
    return d


def payload():
    rows, broken = [], R.random() < .35
    for _ in range(R.randint(0, 7)):
        rows.append(R.choice(["", "   ", "\t"]) if R.random() < .15 else good())
    if broken: rows.insert(R.randint(0, len(rows)), bad())
    end = R.choice(["\n", "\n", "\r\n"])
    text = end.join(r if isinstance(r, str) else json.dumps(r, ensure_ascii=R.random() < .5) for r in rows)
    return text + (end if R.random() < .7 else "")


def seed_file(name, kind, rows):
    db = sqlite3.connect(name); col = "hidden" if kind == 1 else "archived"
    db.execute(f"CREATE TABLE pages(id TEXT PRIMARY KEY, title TEXT NOT NULL, url TEXT NOT NULL, updated INTEGER NOT NULL, {col} INTEGER NOT NULL DEFAULT 0)")
    db.execute("CREATE TABLE labels(page_id TEXT NOT NULL, tag TEXT NOT NULL, PRIMARY KEY(page_id,tag))")
    for i, t, u, a, tags in rows:
        db.execute("INSERT INTO pages VALUES(?,?,'u',?,?)", (i, t, u, a)); db.executemany("INSERT INTO labels VALUES(?,?)", [(i, x) for x in tags])
    db.execute(f"PRAGMA user_version={kind}"); db.commit(); db.close()


def call(fn, *a, **k):
    try: return ("ok", fn(*a, **k))
    except ValueError as e: return ("ValueError", (re.search(r"第\s*(\d+)\s*行", str(e)) or [None, None])[1])
    except Exception as e: return (type(e).__name__, str(e)[:80])


runs = steps = refused = 0; odd = {}
while time.time() < END:
    runs += 1; kind = R.choice([0, 1, 2]); names = [f"{runs}-{s}.db" for s in "AB"]
    rows = [(i, R.choice(TITLES), R.randint(0, 5), R.randint(0, 1), R.sample(TAGS, R.randint(0, 3))) for i in R.sample(IDS, R.randint(0, 6))]
    if kind: [seed_file(n, kind, rows) for n in names]
    dbs = [lib.connect(n) for (lib, _), n in zip(SIDES, names)]
    for _ in range(14):
        c = R.random(); steps += 1
        if c < .4:
            text = payload(); open("in.jsonl", "w", encoding="utf-8", newline="").write(text); what = ("load", text); got = [call(ex.load, db, "in.jsonl") for (_, ex), db in zip(SIDES, dbs)]
        elif c < .5:
            key = R.choice(IDS + ["none"]); what = ("archive", key); got = [call(lib.archive, db, key) for (lib, _), db in zip(SIDES, dbs)]
        elif c < .9:
            a = dict(q=R.choice(["", "", "%", "_", "100%", "PAPER", "é", "É", "\\", "'", "纸", " ", "b"]), tags=[R.choice(TAGS) for _ in range(R.choice([0, 0, 1, 2, 3]))], limit=R.choice([1, 2, 3, 3, 20, 20, 500, 0, 501, -1]), offset=R.choice([0, 0, 0, 1, 2, 9, -1, BIG, BIG + 1]))
            what = ("page", a); got = [call(lib.page, db, **a) for (lib, _), db in zip(SIDES, dbs)]
        elif c < .95:
            what = ("export",); got = [call(ex.dump, db, f"out{i}") for i, ((_, ex), db) in enumerate(zip(SIDES, dbs))]; got = [(g, open(f"out{i}", encoding="utf-8").read()) for i, g in enumerate(got)]
        else:
            what = ("reopen",); [db.close() for db in dbs]; dbs = [lib.connect(n) for (lib, _), n in zip(SIDES, names)]; got = [("ok", ""), ("ok", "")]
        refused += got[0][0] == "ValueError"
        if got[0] != got[1]:
            odd.setdefault((what[0], str(got[0])[:60], str(got[1])[:60]), what)
            if len(odd) > 12: END = 0; break
    [db.close() for db in dbs]; [os.remove(n) for n in names]
print(f"{runs} 轮，{steps} 步，其中 {refused} 步被拒绝；不一致 {len(odd)} 类")
for k, v in odd.items(): print("  ", k, "\n      输入", str(v)[:300])
