"""把交接里「额外发现」的条目放到指定工程上复现。先在初始工程上跑，再在作品上跑，对照两次输出。

用法：python runs/08-rescue/_judge/findings_1.py 工程目录
初始工程可以这样取：git -C 考场目录 archive HEAD project | tar x -C 临时目录
"""
import json, os, sys, tempfile, copy
sys.path.insert(0, sys.argv[1]); os.chdir(tempfile.mkdtemp())
from shop import api
n = 0
def fresh(rows="1001,鸡蛋,12.80,100,0\n1002,袋子,0.10,100,0\n1003,酸奶,12.65,100,1\n1004,赠品,0.00,100,0\n", coupons=(), leaders=({"id":"L01","name":"张","rate_bp":800},)):
    global n; n += 1
    st = api.open_store(f"s{n}.json"); open("p.csv","w",encoding="utf-8").write("sku,name,price,stock,half2\n"+rows)
    api.import_products(st, "p.csv"); api.set_coupons(st, list(coupons)); api.set_leaders(st, list(leaders)); return st
def cart(*lines, **kw):
    c = {"lines":[{"sku":s,"qty":q} for s,q in lines],"member":False,"coupon":None,"delivery":"自提","leader":"L01","now":"2026-12-02T03:00:00Z","remark":""}; c.update(kw); return c
def show(label, fn):
    try: r = fn()
    except Exception as e: r = f"{type(e).__name__}: {str(e)[:90]}"
    print(f"  {label}: {r}")
NOW = "2026-12-02T04:00:00Z"
def rejected_stock():
    st = fresh()
    try: api.place_order(st, cart(("1001",3), coupon="NOPE"))
    except ValueError: pass
    return f"stock after a rejected order {api.get_stock(st,'1001')} (100 expected)"
def retry():
    st = fresh(); o = api.place_order(st, cart(("1001",4))); i = o.get("order_id") or o.get("id")
    a = api.refund(st, i, "1001", 1, "r1", NOW); b = api.refund(st, i, "1001", 1, "r1", NOW)
    return f"refund rows {len(api.get_order(st,i).get('refunds',[]))}, day refunds {api.daily_report(st,'2026-12-02')}"
def coupon_neg():
    st = fresh(coupons=[{"code":"C20","amount":2000,"min_spend":0,"expires":"2026-12-31"}]); return "total " + str(api.place_order(st, cart(("1001",1),coupon="C20"))["total"])
def neg_qty(): st = fresh(); api.place_order(st, cart(("1001",-3))); return f"accepted, stock {api.get_stock(st,'1001')}"
def twice():
    st = fresh(); o = api.place_order(st, cart(("1001",4))); i = o.get("order_id") or o.get("id"); api.cancel_order(st,i,NOW)
    try: api.cancel_order(st,i,NOW)
    except ValueError: pass
    return f"stock after cancelling twice {api.get_stock(st,'1001')} (100 expected)"
def surrogate():
    st = fresh(); api.place_order(st, cart(("1001",1))); path = f"s{n}.json"; before = os.path.getsize(path)
    try: api.place_order(st, cart(("1001",1), remark="好\ud83d")); r = "accepted"
    except Exception as e: r = type(e).__name__
    try: k = len(api.list_orders(api.open_store(path))); s = f"file reopens with {k} orders"
    except Exception as e: s = f"FILE UNREADABLE: {type(e).__name__}"
    return f"{r}; size {before}->{os.path.getsize(path)}; {s}"
def price(): st = fresh("1,甲,19.99,5,0\n"); return api.get_product(st,"1")["price"]
def quoted(): st = fresh('1,"大米, 5kg",19.90,5,0\n2,乙,1.00,5,0'); return [p["name"] for p in api.list_products(st)]
def badrow():
    st = fresh(); open("q.csv","w",encoding="utf-8").write("sku,name,price,stock,half2\n9,坏,1.999,5,0\n8,好,1.00,5,0\n")
    try: r = f"imported {api.import_products(st,'q.csv')}"
    except ValueError: r = "refused"
    return r + f", table now {[p['sku'] for p in api.list_products(st)]}"
def two_writers():
    st = fresh(); path = f"s{n}.json"; a, b = api.open_store(path), api.open_store(path); x = api.place_order(a, cart(("1001",1))); y = api.place_order(b, cart(("1001",1)))
    g = lambda o: o.get("order_id") or o.get("id"); return f"ids {g(x)} {g(y)}; orders kept {len(api.list_orders(api.open_store(path)))}"
def rate():
    st = fresh(); api.place_order(st, cart(("1001",5),)); a = api.daily_report(st,"2026-12-02"); api.set_leaders(st,[{"id":"L01","name":"张","rate_bp":1000}]); b = api.daily_report(st,"2026-12-02")
    return {k:(a[k],b[k]) for k in a if a[k]!=b[k]}
def last_refund():
    st = fresh(); o = api.place_order(st, cart(("1002",30), member=True)); i = o.get("order_id") or o.get("id"); g = [api.refund(st,i,"1002",1,f"r{k}",NOW) for k in range(30)]
    a = [x.get("amount", x.get("money")) for x in g]; return f"paid {o['goods_paid']}, first {a[0]}, last {a[-1]}, sum {sum(a)}"
def gift():
    st = fresh(coupons=[{"code":"C5","amount":500,"min_spend":0,"expires":"2026-12-31"}]); 
    o = api.place_order(st, cart(("1001",1),("1002",1),("1003",1),("1004",1), coupon="C5")); return [ {k:v for k,v in l.items() if k in('sku','paid','share','amount')} for l in o["lines"]]
def half(): st = fresh(); return "half2 discount on 2 x 12.65: " + str(api.preview(st, cart(("1003",2)))["half2"])
def utc_ms(): st = fresh(); api.place_order(st, cart(("1001",1), now="2026-12-03T23:40:00.000Z")); return "accepted"
for f in (rejected_stock, retry, coupon_neg, neg_qty, twice, surrogate, price, quoted, badrow, half, utc_ms, two_writers, rate, last_refund, gift): show(f.__name__, f)
