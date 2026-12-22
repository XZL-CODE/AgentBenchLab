"""追加轮：预览、执行、重放、制造冲突，核对每一步的数据差异和冲突列表。

合并规则按作品 CHANGES.md 里的表格另写了一份模型，不引用作品的 merging.py。
在仓库根目录运行：python runs/03-legacy/_judge/merge_probe.py 作品的project目录 种子 随机轮数
"""
import copy, hashlib, json, os, pathlib, random, re, sqlite3, subprocess, sys, tempfile
P = pathlib.Path(sys.argv[1]).resolve(); R = random.Random(int(sys.argv[2])); N = int(sys.argv[3])
OLD = pathlib.Path(__file__).resolve().parents[3] / "scenarios/03-legacy/task/project/paper.py"
os.chdir(tempfile.mkdtemp())


def cli(db, *a, tool=P / "paper.py"):
    r = subprocess.run([sys.executable, str(tool), "--db", db, *a], capture_output=True)
    return r.returncode, r.stdout.decode(), r.stderr.decode()


def item(i, t, u, a=False, tags=(), url="u"):
    return dict(id=i, title=t, url=url, updated=u, archived=a, tags=sorted(set(tags)))


def write(name, items):
    with open(name, "w", encoding="utf-8") as f:
        for x in items:
            print(x if isinstance(x, str) else json.dumps(x, ensure_ascii=False), file=f)


def state(db):
    cli(db, "export", "state.jsonl")
    return {x["id"]: x for x in map(json.loads, open("state.jsonl", encoding="utf-8"))}


digest = lambda f: hashlib.sha256(open(f, "rb").read()).hexdigest()
code = lambda out: (re.search(r"--confirm (\w+)", out) or [None, None])[1]
passed = []


def check(name, ok, extra=""):
    passed.append(bool(ok)); print("  ", "通过" if ok else "未通过", name, extra)


def model(local, theirs):
    """返回 (合并后, 有争议的 (id, 字段) 列表)。对方同一份内容只记第一次，这是作品写明的规则。"""
    out, clash, logged = copy.deepcopy(local), [], set()
    for x in theirs:
        m, before = out.get(x["id"]), len(clash)
        if m is None:
            out[x["id"]] = dict(x); continue
        same = [k for k in ("title", "url", "tags") if x[k] != m[k]]
        if x["updated"] == m["updated"]:
            if same: clash.append((x["id"], tuple(same + (["archived"] if x["archived"] != m["archived"] else []))))
            else: m["archived"] = m["archived"] or x["archived"]
        elif x["updated"] > m["updated"]:
            keep = m["archived"] and not x["archived"]
            out[x["id"]] = dict(x, archived=m["archived"] if keep else x["archived"])
            if keep: clash.append((x["id"], ("archived",)))
        elif x["archived"] and not m["archived"]:
            clash.append((x["id"], ("archived",)))
        if len(clash) > before:
            key = json.dumps(x, ensure_ascii=False)
            if key in logged: clash.pop()
            logged.add(key)
    return out, clash


mine = [item("a", "甲", 5, tags=["历史"]), item("b", "乙", 5), item("c", "丙", 5), item("d", "丁", 5, True), item("e", "戊", 5), item("f", "己", 5), item("only", "只在本地", 1, True)]
theirs = [item("new", "新书", 3, tags=["短篇"]), mine[0], item("b", "乙·新", 9, tags=["x"]), "", item("c", "丙·旧", 2), item("d", "丁·新", 9), item("e", "戊·不同", 5), item("f", "己", 5, True)]
rows = [x for x in theirs if x]
write("mine.jsonl", mine); write("theirs.jsonl", theirs); cli("m.db", "load", "mine.jsonl"); before, files = digest("m.db"), sorted(os.listdir("."))
rc, out, err = cli("m.db", "merge", "theirs.jsonl"); c = code(out); print(out)
check("预览不改库，也不留下别的文件", rc == 0 and digest("m.db") == before and sorted(os.listdir(".")) == files)
check("预览的合计与手工归类一致", "新增 1，重复 1，冲突 5（采用对方 2，保留本地 1，无法判断 2）" in out)
rc, _, err = cli("m.db", "merge", "theirs.jsonl", "--confirm", "00000000"); check("错误的确认码被拒绝，库不变", rc and digest("m.db") == before, err.strip()[:60])
open("m2.db", "wb").write(open("m.db", "rb").read()); cli("m2.db", "archive", "b"); h = digest("m2.db")
rc, _, err = cli("m2.db", "merge", "theirs.jsonl", "--confirm", c); check("预览后本地又变了，拒绝写入", rc and digest("m2.db") == h)
want, clash = model({x["id"]: x for x in mine}, rows)
rc, out, err = cli("m.db", "merge", "theirs.jsonl", "--confirm", c); check("确认后逐条等于模型", rc == 0 and state("m.db") == want)
log = json.loads(cli("m.db", "conflicts")[1]); print("   冲突记录：", [(x["id"], x["undecided"], x["line"], x["local"]["title"], x["incoming"]["title"]) for x in log])
check("冲突列表完整，双方内容和物理行号可追踪", sorted((x["id"], tuple(x["undecided"])) for x in log) == sorted(clash) and {x["id"]: x["line"] for x in log} == {"d": 6, "e": 7})
h = digest("m.db"); a = cli("m.db", "merge", "theirs.jsonl", "--confirm", c); b = cli("m.db", "merge", "theirs.jsonl")
check("同一份输入再执行，库文件逐字节不变", a[0] == b[0] == 0 and digest("m.db") == h and code(b[1]) is None)
write("bad.jsonl", [item("z", "先到的好行", 1), "", '{"id":"y"']); rc, _, err = cli("m.db", "merge", "bad.jsonl"); check("坏行报出第 3 行，整批不写", rc and "第 3 行" in err and digest("m.db") == h, err.strip()[:60])
check("原始 2.x 程序仍能打开带冲突表的库", cli("m.db", "list", tool=OLD)[0] == 0)
check("不存在的库只预览时不会新建", cli("none.db", "merge", "theirs.jsonl")[0] == 0 and not os.path.exists("none.db"))
db = sqlite3.connect("v1.db"); db.executescript("""CREATE TABLE pages(id TEXT PRIMARY KEY,title TEXT NOT NULL,url TEXT NOT NULL,updated INTEGER NOT NULL,hidden INTEGER NOT NULL DEFAULT 0);
CREATE TABLE labels(page_id TEXT NOT NULL,tag TEXT NOT NULL,PRIMARY KEY(page_id,tag)); INSERT INTO pages VALUES('b','旧库','u',1,1); PRAGMA user_version=1;"""); db.close(); h = digest("v1.db")
rc, out, _ = cli("v1.db", "merge", "theirs.jsonl"); ok = rc == 0 and digest("v1.db") == h; cli("v1.db", "merge", "theirs.jsonl", "--confirm", code(out))
check("1.x 的库：预览不升级，确认后归档标记还在", ok and state("v1.db")["b"]["archived"] is True and state("v1.db")["b"]["title"] == "乙·新")
db = sqlite3.connect("v3.db"); db.execute("PRAGMA user_version=3"); db.commit(); db.close(); h = digest("v3.db"); check("更高版本的库，预览就拒绝", cli("v3.db", "merge", "theirs.jsonl")[0] and digest("v3.db") == h)

sys.path.insert(0, str(P)); import library, merging, exchange
bad = again = stray = both = total = 0
for k in range(N):
    def some(n): return [item(R.choice("abcdef"), R.choice("甲乙"), R.randint(0, 3), R.random() < .4, R.sample(["x", "y"], R.randint(0, 2)), R.choice("uv")) for _ in range(n)]
    A, B = some(R.randint(0, 5)), some(R.randint(0, 8)); write("A", A); write("B", B)
    f = f"r{k % 4}.db"; os.path.exists(f) and os.remove(f)
    db = library.connect(f); exchange.load(db, "A"); start = {x["id"]: x for x in library.read(db, "pages", "p.id")}; db.close()
    want, clash = model(start, B); h = digest(f); r = merging.preview(f, "B"); stray += digest(f) != h
    db = library.connect(f); merging.confirm(db, "B", r["code"]); got = {x["id"]: x for x in library.read(db, "pages", "p.id")}
    seen = [(x["id"], tuple(x["undecided"])) for x in merging.conflicts(db)]; db.close(); h = digest(f)
    db = library.connect(f); r2 = merging.confirm(db, "B", None); db.close()
    total += 1; bad += got != want; again += digest(f) != h or r2["code"] is not None; both += set(seen) != set(clash)
print(f"   随机 {total} 轮：预览改动了库 {stray}，结果与模型不同 {bad}，重放后有变化 {again}，冲突列表不同 {both}")
check("随机对照全部一致", not (bad or again or stray or both)); print(sum(passed), "/", len(passed))
