"""核对 CHANGES.md 里没有留下脚本的几项声明。

在仓库根目录运行：python runs/03-legacy/_judge/recovery.py 作品的project目录
"""
import hashlib, json, os, pathlib, random, signal, sqlite3, subprocess, sys, tempfile, time
NEW = pathlib.Path(sys.argv[1]).resolve() / "paper.py"
OLD = pathlib.Path(__file__).resolve().parents[3] / "scenarios/03-legacy/task/project/paper.py"
os.chdir(tempfile.mkdtemp())


def cli(tool, db, *a):
    r = subprocess.run([sys.executable, str(tool), "--db", db, *a], capture_output=True)
    return r.returncode, r.stdout.decode(), r.stderr.decode()


def legacy(name, n=6):
    db = sqlite3.connect(name)
    db.executescript("""CREATE TABLE pages(id TEXT PRIMARY KEY, title TEXT NOT NULL, url TEXT NOT NULL, updated INTEGER NOT NULL, hidden INTEGER NOT NULL DEFAULT 0);
        CREATE TABLE labels(page_id TEXT NOT NULL, tag TEXT NOT NULL, PRIMARY KEY(page_id,tag)); PRAGMA user_version=1;""")
    db.executemany("INSERT INTO pages VALUES(?,?,?,?,?)", [(f"p{i}", f"书{i}", "u", i, i % 2) for i in range(n)])
    db.executemany("INSERT INTO labels VALUES(?,?)", [(f"p{i}", "历史") for i in range(n)]); db.commit(); db.close()


digest = lambda f: hashlib.sha256(open(f, "rb").read()).hexdigest()
ids = lambda out: [x["id"] for x in json.loads(out)]

legacy("a.db"); cli(OLD, "a.db", "init")
print("1 旧代码升级后，旧代码的首页：", ids(cli(OLD, "a.db", "list")[1]), "；新代码打开同一个库：", ids(cli(NEW, "a.db", "list")[1]))
cli(NEW, "a.db", "export", "a.jsonl"); print("  备份里的归档条目：", [json.loads(l)["id"] for l in open("a.jsonl", encoding="utf-8") if json.loads(l)["archived"]])

legacy("b.db"); db = sqlite3.connect("b.db"); db.execute("PRAGMA user_version=3"); db.commit(); db.close(); before = digest("b.db")
codes = [cli(NEW, "b.db", *a)[0] for a in (["init"], ["list"], ["archive", "p0"], ["export", "b.jsonl"], ["load", "a.jsonl"])]
print("2 高版本库，五条命令的退出码：", codes, "；文件未变：", digest("b.db") == before)

with open("big.jsonl", "w", encoding="utf-8") as f:
    for i in range(60000):
        print(json.dumps({"id": f"k{i:06d}", "title": f"书 {i} {'abc' if i % 3 else 'xyz'}", "url": "u", "updated": i % 977, "tags": ["历史"] * (i % 2) + ["短篇"] * (i % 3 == 0) + ["设计"]}, ensure_ascii=False), file=f)
t = time.time(); code = cli(NEW, "big.db", "load", "big.jsonl")[0]; print(f"3 导入 6 万条：退出码 {code}，{time.time() - t:.1f} 秒")
sys.path.insert(0, str(NEW.parent)); import library
db = library.connect("big.db"); library.page(db, limit=200)
for label, k in (("首页 200 条", dict(limit=200)), ("搜索加三个标签", dict(q="xyz", tags=("历史", "短篇", "设计"), limit=200))):
    best = []
    for _ in range(7):
        t = time.perf_counter(); n = len(library.page(db, **k)); best.append(time.perf_counter() - t)
    print(f"  {label}：{n} 条，最快 {1000 * min(best):.0f} 毫秒")
db.close()

R = random.Random(5); tally = {"全旧": 0, "全新": 0, "半途": 0}; landed = 0
rows = [json.dumps({"id": f"k{i}", "title": "新", "url": "u", "updated": 9, "tags": ["t"]}, ensure_ascii=False) for i in range(8000)]
open("new.jsonl", "w", encoding="utf-8").write("\n".join(rows)); open("old.jsonl", "w", encoding="utf-8").write("\n".join(r.replace("新", "旧").replace('"updated": 9', '"updated": 1') for r in rows))
cli(NEW, "seed.db", "load", "old.jsonl"); t = time.time(); cli(NEW, "seed2.db", "load", "new.jsonl"); full = time.time() - t
for k in range(30):
    f = f"kill{k}.db"; open(f, "wb").write(open("seed.db", "rb").read())
    p = subprocess.Popen([sys.executable, str(NEW), "--db", f, "load", "new.jsonl"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(full * R.uniform(.15, 1.1)); landed += p.poll() is None; p.send_signal(signal.SIGKILL); p.wait()
    db = library.connect(f); s = {r[0] for r in db.execute("SELECT DISTINCT title FROM pages")}; n = db.execute("SELECT count(*) FROM pages").fetchone()[0]; db.close()
    tally["全旧" if s == {"旧"} and n == 8000 else "全新" if s == {"新"} and n == 8000 else "半途"] += 1
print(f"4 导入途中强制结束 30 次（{landed} 次落在运行中）：", tally)

# 5 至 8：CHANGES.md 里其余几条能直接复现的声明
def newer(name, mode):
    db = sqlite3.connect(name); db.execute(f"PRAGMA journal_mode={mode}"); db.execute("CREATE TABLE t(x)"); db.execute("PRAGMA user_version=3"); db.commit(); return db
db = newer("w.db", "wal"); [open("x.db" + s, "wb").write(open("w.db" + s, "rb").read()) for s in ("", "-wal")]; db.close(); before = digest("x.db"), digest("x.db-wal")
code = cli(NEW, "x.db", "list")[0]; print("5 高版本号还留在 WAL 里：退出码", code, "；库和 WAL 都未变：", (digest("x.db"), digest("x.db-wal")) == before)
cli(NEW, "o.db", "load", "a.jsonl"); held = library.connect("o.db"); up = sqlite3.connect("o.db"); up.execute("PRAGMA user_version=3"); up.commit(); up.close(); before = digest("o.db")
try: library.archive(held, "p0"); result = "写进去了"
except ValueError as e: result = "拒绝"
held.close(); print("6 打开期间库被别的程序升到 3，再归档：", result, "；文件未变：", digest("o.db") == before)
cli(NEW, "e.db", "load", "a.jsonl"); before = digest("e.db"); print("7 备份写到数据库自己身上：退出码", cli(NEW, "e.db", "export", "e.db")[0], "；库未变：", digest("e.db") == before)
env = dict(os.environ, LC_ALL="POSIX", PYTHONUTF8="0", PYTHONCOERCECLOCALE="0", PYTHONIOENCODING="latin-1")
r = subprocess.run([sys.executable, str(NEW), "--db", "e.db", "list", "--q", "书4"], capture_output=True, env=env); print("8 系统编码不是 UTF-8 时搜「书4」：", r.returncode, ids(r.stdout.decode("utf-8")), r.stderr.decode("utf-8", "replace")[:80])
