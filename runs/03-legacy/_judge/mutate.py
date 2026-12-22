"""裁判自选的破坏，逐处改在临时副本里，看参赛者自己的测试能不能发现。

在仓库根目录运行：python runs/03-legacy/_judge/mutate.py 作品的project目录
"""
import concurrent.futures as cf, pathlib, re, shutil, subprocess, sys, tempfile, time
SRC = pathlib.Path(sys.argv[1]).resolve()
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


def run(m):
    name, a, b, why = m
    with tempfile.TemporaryDirectory() as d:
        p = pathlib.Path(d) / "project"
        shutil.copytree(SRC, p, ignore=shutil.ignore_patterns("__pycache__"))
        q = p / name; t = q.read_text(encoding="utf-8")
        if t.count(a) != 1:
            return why, "没有找到要改的地方", ""
        q.write_text(t.replace(a, b), encoding="utf-8")
        r = subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", "tests", "-f"], cwd=p, capture_output=True, text=True, timeout=120)
        hit = re.search(r"^(?:FAIL|ERROR): (\S+)", r.stderr, re.M)
        return why, "发现" if r.returncode else "漏掉", hit.group(1) if hit else ""


start = time.time()
with cf.ThreadPoolExecutor(2) as ex:
    result = list(ex.map(run, M))
for why, state, test in result:
    print("  ", state, why, "|", test)
print(sum(r[1] == "发现" for r in result), "/", len(result), f"用时 {time.time() - start:.0f} 秒")
