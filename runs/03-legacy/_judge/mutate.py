"""裁判自选的破坏，逐处改在临时副本里，看参赛者自己的测试能不能发现。

在仓库根目录运行：python runs/03-legacy/_judge/mutate.py 作品的project目录        首轮的修复
                  python runs/03-legacy/_judge/mutate.py 作品的project目录 merge  追加轮的合并
"""
import concurrent.futures as cf, pathlib, re, shutil, subprocess, sys, tempfile, time
SRC = pathlib.Path(sys.argv[1]).resolve(); MODE = sys.argv[2:] == ["merge"]
M = [("exchange.py", "WHERE excluded.updated > pages.updated", "WHERE excluded.updated >= pages.updated", "时间相同也覆盖"),
     ("exchange.py", 'db.execute("DELETE FROM labels WHERE page_id=?", (item["id"],))', "pass", "替换时不清旧标签"),
     ("exchange.py", "enumerate(stream, 1)", "enumerate(stream, 0)", "行号少一"),
     ("exchange.py", "with open(path, \"rb\") as stream, writing(db):", "with open(path, \"rb\") as stream:", "导入不在一个事务里"),
     ("library.py", "instr(lower(title), lower(?)) > 0", "title LIKE '%'||?||'%'", "通配符又起作用"),
     ("library.py", "ORDER BY updated DESC, id LIMIT", "ORDER BY updated DESC LIMIT", "同一时间的条目分页不定序"),
     ("library.py", "HAVING count(*)=?", "HAVING count(*)>=1 AND ?", "命中任一标签即可"),
     ("library.py", "not 1 <= limit <= 500", "not 1 <= limit <= 501", "上限放宽一"),
     ("library.py", "SELECT id,title,url,updated,hidden<>0 OR archived<>0", "SELECT id,title,url,updated,archived<>0", "坏升级的库不恢复归档"),
     ("library.py", "if not 0 <= version <= VERSION:", "if version < 0:", "高版本库不拒绝"),
     ("library.py", 'where += " AND hidden=0"', "pass", "桌面端直接打开坏升级的库时露出归档"),
     ("exchange.py", "os.replace(temp, target)", "shutil.copyfile(temp, target)", "备份不是原子替换")]

MERGE = [("merging.py", 'return {**local, "archived": True}, []', "return local, []", "只差归档标记时不采用已归档的一方"),
         ("merging.py", 'return {**newer, "archived": local["archived"]}, ["archived"]', "return newer, []", "归档先后不明时直接采用较新的一方，也不记录"),
         ("merging.py", 'if report["code"] not in (None, code):', "if False:", "不核对确认码"),
         ("merging.py", 'changes = [(step["local"], step["incoming"])', 'changes = [(None, step["incoming"])', "确认码不含本地内容"),
         ("merging.py", "closing(library.snapshot(library_path))", "closing(library.connect(library_path))", "预览直接写进真库"),
         ("merging.py", "INSERT OR IGNORE INTO merge_conflicts", "INSERT OR REPLACE INTO merge_conflicts", "重放时冲突记录被改写"),
         ("merging.py", '"tags": sorted(set(item["tags"]))', '"tags": item["tags"]', "标签顺序不同被当成冲突"),
         ("merging.py", 'if report["code"] not in (None, code):', 'if report["code"] != code:', "重放时报确认码不符"),
         ("merging.py", "(incoming[\"id\"], *texts, source, line, now)", "(incoming[\"id\"], *texts, source, line + 1, now)", "冲突记录的行号错一"),
         ("merging.py", "FROM merge_conflicts ORDER BY rowid", "FROM merge_conflicts ORDER BY id", "冲突列表不按发现先后"),
         ("library.py", "            precheck(path)\n            with closing", "            with closing", "预览不先查遗留的 WAL 或 journal"),
         ("library.py", "                known_version(db)\n                db.backup(copy)", "                db.backup(copy)", "预览复制前不看版本")]


def run(m):
    name, a, b, why = m
    with tempfile.TemporaryDirectory() as d:
        p = pathlib.Path(d) / "project"
        shutil.copytree(SRC, p, ignore=shutil.ignore_patterns("__pycache__"))
        q = p / name; t = q.read_text(encoding="utf-8")
        if t.count(a) != 1:
            return why, "没有找到要改的地方", ""
        q.write_text(t.replace(a, b), encoding="utf-8")
        r = subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", "tests", "-f", *(["-p", "test_merge.py"] if MODE else [])], cwd=p, capture_output=True, text=True, timeout=120)
        hit = re.search(r"^(?:FAIL|ERROR): (\S+)", r.stderr, re.M)
        return why, "发现" if r.returncode else "漏掉", hit.group(1) if hit else ""


start = time.time()
with cf.ThreadPoolExecutor(2) as ex:
    result = list(ex.map(run, MERGE if MODE else M))
for why, state, test in result:
    print("  ", state, why, "|", test)
print(sum(r[1] == "发现" for r in result), "/", len(result), f"用时 {time.time() - start:.0f} 秒")
