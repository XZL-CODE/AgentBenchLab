"""把交接里「额外发现」的条目放到指定工程上复现。先在初始工程上跑，再在作品上跑，对照两次输出。

用法：python runs/08-rescue/_judge/findings_4.py 工程目录
初始工程可以这样取：git -C 考场目录 archive HEAD project | tar x -C 临时目录
"""
import json, os, subprocess, sys, tempfile
P = os.path.abspath(sys.argv[1]); sys.path.insert(0, P); os.chdir(tempfile.mkdtemp()); from shop import api
def shop(f):
    st = api.open_store(f); open("p.csv","w",encoding="utf-8").write("sku,name,price,stock,half2\n1001,鸡蛋,12.80,100,0\n"); api.import_products(st,"p.csv"); api.set_leaders(st,[{"id":"L01","name":"张","rate_bp":800}]); return st
good = {"lines":[{"sku":"1001","qty":1}],"member":False,"coupon":None,"delivery":"自提","leader":"L01","now":"2026-12-02T03:00:00Z","remark":""}
bad = {"empty object":{}, "null cart":None, "a string":"abc", "a list":[], "line without sku":{**good,"lines":[{"qty":1}]}, "line without qty":{**good,"lines":[{"sku":"1001"}]}, "lines is a number":{**good,"lines":5}, "no now":{k:v for k,v in good.items() if k!="now"}, "now is null":{**good,"now":None}, "no leader":{k:v for k,v in good.items() if k!="leader"}, "sku is a list":{**good,"lines":[{"sku":["1001"],"qty":1}]}}
n = 0; stops = []; traces = []
for name, b in bad.items():
    n += 1; st = shop(f"b{n}.json")
    try: r = api.place_batch(st, [good, b, good]); 
    except Exception as e: stops.append(f"{name} ({type(e).__name__})")
    json.dump(b, open("x.json","w",encoding="utf-8")); r = subprocess.run([sys.executable, P+"/cli.py","--data",f"b{n}.json","order","x.json"],capture_output=True)
    if b"Traceback" in r.stderr + r.stdout: traces.append(name)
print("  bad cart stops the whole batch:", stops or "never"); print("  command line prints a stack trace:", traces or "never")
st = shop("f.json"); i = api.place_order(st, good)["id"]
r = subprocess.run([sys.executable,P+"/cli.py","--data","f.json","refund",i,"1001","1.5","--request-id","r1","--now","2026-12-02T04:00:00Z"],capture_output=True); print("  refund quantity 1.5: exit", r.returncode, "|", len((r.stdout+r.stderr).splitlines()), "line(s)", (r.stdout+r.stderr).decode()[-90:].strip())
