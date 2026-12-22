"""把交接里「额外发现」的条目放到指定工程上复现。先在初始工程上跑，再在作品上跑，对照两次输出。

用法：python runs/08-rescue/_judge/findings_2.py 工程目录
初始工程可以这样取：git -C 考场目录 archive HEAD project | tar x -C 临时目录
"""
import os, sys, tempfile, itertools
sys.path.insert(0, sys.argv[1]); os.chdir(tempfile.mkdtemp())
from shop import api
n = 0
def fresh(rows, coupons=()):
    global n; n += 1; st = api.open_store(f"s{n}.json"); open("p.csv","w",encoding="utf-8").write("sku,name,price,stock,half2\n"+rows+"\n")
    api.import_products(st, "p.csv"); api.set_coupons(st, list(coupons)); api.set_leaders(st, [{"id":"L01","name":"张","rate_bp":800}]); return st
def cart(lines, **kw):
    c = {"lines":[{"sku":s,"qty":q} for s,q in lines],"member":False,"coupon":None,"delivery":"自提","leader":"L01","now":"2026-12-02T03:00:00Z","remark":""}; c.update(kw); return c
for sku in ("1003","1005","1007"):
    st = fresh(f"{sku},酸奶,12.65,100,1"); p = api.preview(st, cart([(sku,2)]))["half2"]; o = api.place_order(st, cart([(sku,2)]))["half2"]; print(f"  half2 for 2 x 12.65, sku {sku}: preview {p}, order {o}")
hits = []; tried = 0
for a, b, c in itertools.product((101,103,107,333,999,1265), (102,109,335,777), (0,)):
    for amt in (1,2,5,50,99):
        tried += 1
        st = fresh(f"1,甲,{a/100:.2f},99,0\n2,乙,{b/100:.2f},99,0\n3,丙,{(a+b)//2/100:.2f},99,0\n9,赠品,0.00,99,0", [{"code":"C","amount":amt,"min_spend":0,"expires":"2026-12-31"}])
        o = api.place_order(st, cart([("1",1),("2",1),("3",1),("9",1)], coupon="C")); neg = [l["paid"] for l in o["lines"] if l["paid"] < 0]
        if neg: hits.append((a,b,(a+b)//2,amt,[l["paid"] for l in o["lines"]], o["goods_paid"]))
print(f"  free last line with a coupon: {len(hits)} of {tried} carts give a negative line, e.g. {hits[:2]}")
