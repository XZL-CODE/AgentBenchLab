"""把交接里「额外发现」的条目放到指定工程上复现。先在初始工程上跑，再在作品上跑，对照两次输出。

用法：python runs/08-rescue/_judge/findings_3.py 工程目录
初始工程可以这样取：git -C 考场目录 archive HEAD project | tar x -C 临时目录
"""
import json, os, subprocess, sys, tempfile
P = os.path.abspath(sys.argv[1]); sys.path.insert(0, P); os.chdir(tempfile.mkdtemp()); from shop import api
def shop(f):
    st = api.open_store(f); open("p.csv","w",encoding="utf-8").write("sku,name,price,stock,half2\n1001,鸡蛋,12.80,100,0\n1002,米,30.00,100,0\n"); api.import_products(st,"p.csv"); api.set_leaders(st,[{"id":"L01","name":"张","rate_bp":800}]); return st
def cart(lines=(("1001",1),), **k): c={"lines":[{"sku":s,"qty":q} for s,q in lines],"member":False,"coupon":None,"delivery":"自提","leader":"L01","now":"2026-12-02T03:00:00Z","remark":""}; c.update(k); return c
def cli(*a, env=None, inp=None):
    r = subprocess.run([sys.executable, P + "/cli.py", *a], capture_output=True, env={**os.environ, **(env or {})}); return r.returncode, r.stdout, r.stderr
def dump(name, obj, mode="json"):
    open(name,"w",encoding="utf-8").write(json.dumps(obj, ensure_ascii=False) if mode=="json" else obj); return name
def show(label, fn):
    try: r = fn()
    except Exception as e: r = f"{type(e).__name__}: {str(e)[:80]}"
    print(f"  {label}: {r}")
def member(): return api.preview(shop("a.json"), cart(member="false"))["member"]
def batch():
    st = shop("b.json"); r = api.place_batch(st, [cart(), {"lines": None}, cart()]); return [("error" if "error" in x else "ok") for x in r]
def zero(): r = api.daily_report(shop("c.json"), "2026-13-45"); return {k:r[k] for k in ("orders","total")}
def rate():
    st = shop("d.json"); api.set_leaders(st,[{"id":"L01","name":"张","rate_bp":"800"}]); api.place_order(st, cart()); return api.daily_report(st,"2026-12-02")["commission"]
def missing():
    shop("e.json"); c, o, e = cli("--data","e.json","order",dump("x.json",{"member":False})); return f"exit {c}, traceback {b'Traceback' in e+o}, {len((e+o).splitlines())} lines"
def refund15():
    st = shop("f.json"); o = api.place_order(st, cart()); h = subprocess.run([sys.executable,P+"/cli.py","refund","-h"],capture_output=True).stdout.decode()
    c, o1, e = cli("--data","f.json","refund",o.get("id") or o.get("order_id"),"1001","1.5","r1","--now","2026-12-02T04:00:00Z"); return f"exit {c}, {len((e+o1).splitlines())} lines: {(e+o1).decode()[:70]!r}"
def gbk():
    shop("g.json"); f = dump("y.json", cart(remark="谢谢😀")); c, o, e = cli("--data","g.json","order",f,env={"PYTHONIOENCODING":"gbk"}); return f"exit {c}, orders saved {len(api.list_orders(api.open_store('g.json')))}, message {(e or o).decode('gbk','replace')[:50]!r}"
def u2028():
    shop("h.json"); f = dump("z.jsonl", "\n".join(json.dumps(cart(remark=r), ensure_ascii=False) for r in ("一\u2028二","三"))+"\n","raw"); c, o, e = cli("--data","h.json","batch",f); return f"exit {c}, orders saved {len(api.list_orders(api.open_store('h.json')))}"
def mutable():
    st = shop("i.json"); o = api.place_order(st, cart()); i = o.get("id") or o.get("order_id"); api.get_order(st,i)["total"] = 1; api.place_order(st, cart()); return f"stored total {api.get_order(api.open_store('i.json'), i)['total']} (1280 expected)"
def ledger():
    st = shop("j.json"); api.place_order(st, cart())
    try: api.export_ledger(st,"2026-12","j.json"); r="written"
    except ValueError: r="refused"
    try: n=len(api.list_orders(api.open_store("j.json")))
    except Exception as e: n="unreadable "+type(e).__name__
    return f"{r}, orders readable {n}"
for f in (member, batch, zero, rate, missing, refund15, gbk, u2028, mutable, ledger): show(f.__name__, f)
if len(sys.argv) > 2:
    # split lines left behind by the original code: 1001 twice in one order, then refund all of it
    sys.path.pop(0); out = subprocess.run([sys.executable,"-c",f"import sys;sys.path.insert(0,{sys.argv[2]!r});from shop import api;st=api.open_store('old.json');api.import_products(st,'p.csv');api.set_leaders(st,[{{'id':'L01','name':'z','rate_bp':800}}]);print(api.place_order(st,{cart((('1001',2),('1001',3)))!r}).get('id'))"],capture_output=True,text=True); i = out.stdout.strip()
    def split():
        st = api.open_store("old.json"); i2 = api.list_orders(st)[0]; i2 = i2.get("id") or i2.get("order_id"); a = api.refund(st, i2, "1001", 5, "r1", "2026-12-02T04:00:00Z"); return f"refund of all 5 gives {a.get('amount', a)}"
    show("order with split lines written by the original code", split)
