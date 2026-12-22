"""裁判自选的 12 处破坏，逐处改在临时副本里，看参赛者自己的测试能不能发现。

在仓库根目录运行：python runs/08-rescue/_judge/mutate.py
"""
import concurrent.futures as cf, pathlib, re, shutil, subprocess, sys, tempfile, time
SRC = pathlib.Path(__file__).resolve().parents[1]/"claude-opus5.6-max"/"project"
M = [("promo.py","if amount >= need:","if amount > need:","full reduction exactly at the threshold"),
     ("promo.py","amount < config.FREE_DELIVERY_FROM","amount <= config.FREE_DELIVERY_FROM","free delivery exactly at the threshold"),
     ("promo.py","(unit - divide(unit, 2))","divide(unit, 2)","half price of an odd amount rounds the wrong way"),
     ("promo.py","(-lines[i][\"price\"], i)","(-lines[i][\"price\"], -i)","equal prices queue in reverse line order"),
     ("refund.py","divide(line[\"paid\"] * qty, line[\"qty\"])","divide(line[\"paid\"], line[\"qty\"]) * qty","refund rounds per piece before multiplying"),
     ("money.py","(2 * total + parts) // (2 * parts)","round(total / parts)","halves round to even"),
     ("timeutil.py","timedelta(hours=8)","timedelta(hours=7)","time zone one hour off"),
     ("report.py","if day_of(r[\"at\"]) == day)","if day_of(o[\"placed_at\"]) == day)","refunds booked on the order's day"),
     ("stock.py","line[\"qty\"] > p[\"stock\"]","line[\"qty\"] >= p[\"stock\"]","cannot sell the last piece"),
     ("report.py","(-kv[1], by_sku(kv[0]))","(-kv[1], kv[0])","best-seller ties sorted as text"),
     ("catalog.py","f.read().removeprefix(codecs.BOM_UTF8)","f.read()","files with a byte-order mark"),
     ("leaders.py","divide(amount_fen * rate_bp, 10000)","amount_fen * rate_bp // 10000","commission truncated")]
def run(m):
    f, a, b, why = m
    with tempfile.TemporaryDirectory() as d:
        p = pathlib.Path(d)/"project"; shutil.copytree(SRC, p, ignore=shutil.ignore_patterns("__pycache__")); q = p/"shop"/f; t = q.read_text(encoding="utf-8")
        if t.count(a) < 1: return why, "PATTERN NOT FOUND", ""
        q.write_text(t.replace(a, b, 1), encoding="utf-8")
        r = subprocess.run([sys.executable,"-m","unittest","discover","-s","tests","-f"],cwd=p,capture_output=True,text=True,timeout=120)
        hit = re.search(r"^(?:FAIL|ERROR): (\S+)", r.stderr, re.M); return why, "caught" if r.returncode else "MISSED", hit.group(1) if hit else ""
t0 = time.time()
with cf.ThreadPoolExecutor(3) as ex: res = list(ex.map(run, M))
for r in res: print("  ", r[1].ljust(8), r[0], "|", r[2])
print(sum(r[1]=="caught" for r in res), "of", len(res), f"caught in {time.time()-t0:.0f}s")
