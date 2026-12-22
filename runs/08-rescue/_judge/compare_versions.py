"""首轮与追加轮两版代码在老店口径下跑同样的随机操作，返回值、拒绝原因、对账单和数据文件都应逐字相同。

在仓库根目录运行（最后两个参数是种子和秒数）：
python runs/08-rescue/_judge/compare_versions.py runs/08-rescue/claude-opus5.6-max/project runs/08-rescue/claude-opus5.6-max.challenge/project 1 45
"""
import importlib, json, os, random, sys, tempfile, time
def load(path):
    for m in [m for m in sys.modules if m == 'shop' or m.startswith('shop.')]: del sys.modules[m]
    sys.path.insert(0, path); api = importlib.import_module('shop.api'); sys.path.pop(0); return api
A, B = load(os.path.abspath(sys.argv[1])), load(os.path.abspath(sys.argv[2])); seed = int(sys.argv[3]); end = time.time() + float(sys.argv[4])
os.chdir(tempfile.mkdtemp()); ops = refused = runs = 0
PR = ["12.80","9.90","0.10","16.50","0.00","48.00","45.00","12.65","19.99","59.00","100.00"]
while time.time() < end:
    r = random.Random(f"{seed}-{runs}"); runs += 1
    rows = "sku,name,price,stock,half2\n" + "".join(f"{1000+i},品{i},{r.choice(PR)},{r.randint(0,60)},{r.randint(0,1)}\n" for i in range(8)); open("p.csv","w",encoding="utf-8").write(rows)
    coup = [{"code":f"C{i}","amount":r.choice([0,300,500,2000]),"min_spend":r.choice([0,3000,6000]),"expires":r.choice(["2026-12-05","2026-12-31","2026-12-1"])} for i in range(3)]
    lead = [{"id":f"L{i}","name":f"团{i}","rate_bp":r.choice([0,800,1000,1234])} for i in range(3)]
    plan = [("import_products","p.csv"),("set_coupons",coup),("set_leaders",lead)]
    for k in range(40):
        now = f"2026-12-{r.randint(1,9):02d}T{r.randint(0,23):02d}:{r.randint(0,59):02d}:00Z"; c = r.random()
        cart = {"lines":[{"sku":str(1000+r.randint(0,8)),"qty":r.choice([1,1,2,3,5,0])} for _ in range(r.randint(1,4))],"member":r.random()<.5,"coupon":r.choice([None,None,"C0","C1","C2","X"]),"delivery":r.choice(["自提","配送"]),"leader":f"L{r.randint(0,3)}","now":now,"remark":""}
        oid = f"D{r.randint(1,12):06d}"
        plan.append(("place_order",cart) if c<.4 else ("preview",cart) if c<.55 else ("cancel_order",oid,now) if c<.62 else ("refund",oid,str(1000+r.randint(0,7)),r.choice([1,1,2]),f"r{r.randint(0,30)}",now) if c<.8 else ("daily_report",now[:10]) if c<.87 else ("export_ledger","2026-12","OUT") if c<.92 else ("leader_ranking","2026-12-01",now[:10]) if c<.96 else ("place_batch",[cart,cart]))
    logs = []
    for tag, api in (("a",A),("b",B)):
        f = f"{tag}{runs}.json"; st = api.open_store(f); log = []
        for name, *args in plan:
            args = [f"{tag}.csv" if a == "OUT" else a for a in json.loads(json.dumps(args))]
            try:
                out = getattr(api, name)(st, *args); log.append(json.dumps(out, ensure_ascii=False, sort_keys=True))
                if name == "export_ledger": log.append(open(f"{tag}.csv", encoding="utf-8").read())
            except ValueError as e: log.append("REFUSED " + str(e)); 
        log.append(open(f, encoding="utf-8").read()); logs.append(log); os.remove(f)
    ops += len(plan); refused += sum(x.startswith("REFUSED") for x in logs[0])
    if logs[0] != logs[1]:
        i = next(i for i,(x,y) in enumerate(zip(*logs)) if x != y); print("DIFFERENT at", plan[min(i,len(plan)-1)], logs[0][i][:300], logs[1][i][:300]); sys.exit(1)
print(f"identical: {runs} runs, {ops} operations, {refused} refused")
