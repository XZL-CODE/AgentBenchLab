"""追加轮的探针：两家店的参数是不是真的跟着数据文件走。

它只给裁判提供可复核的事实，不计入 check.py 的任何一级。被测工程在临时副本和单独的子进程里执行。

  python scenarios/08-rescue/judge/second_shop.py runs/08-rescue/某组合.challenge
"""
import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "task" / "project" / "data"
OLD = {"full_reduction": [[10000, 1200], [5000, 500]], "member_percent": 95, "delivery_fee": 500, "free_delivery_from": 5900}
HEXI = {"full_reduction": [[15000, 2000], [8000, 1000], [4000, 300]], "member_percent": 92,
        "delivery_fee": 600, "free_delivery_from": 7900}
PLAIN = {"full_reduction": [], "member_percent": 100, "delivery_fee": 0, "free_delivery_from": 0}
KEYS = ("member", "full_reduction", "goods_paid", "delivery_fee", "total")
PROBES = []


def probe(name):
    def wrap(func):
        PROBES.append((name, func))
        return func
    return wrap


def eq(got, want, what):
    if got != want:
        raise AssertionError(f"{what}：期望 {want!r}，得到 {got!r}")


def cart(lines, at="2026-12-10T03:00:00Z", member=False, delivery="自提"):
    return {"lines": [{"sku": sku, "qty": qty} for sku, qty in lines], "member": member, "coupon": None,
            "delivery": delivery, "leader": "L01", "now": at}


BIG = cart([("1004", 1), ("1006", 1)], member=True, delivery="配送")   # 大米 45.00 + 牛奶 48.00
EGGS = cart([("1001", 4)])                                              # 鸡蛋 4 盒 51.20
OIL = cart([("1008", 3)], delivery="配送")                              # 菜籽油 3 桶 174.00
RIBS = cart([("1002", 1)], member=True, delivery="配送")                # 排骨 16.50


class Shops:
    def __init__(self, api, work):
        self.api, self.work, self.count = api, Path(work), 0

    def open(self, rules=None):
        self.count += 1
        store = self.api.open_store(self.work / f"shop-{self.count}.json")
        self.api.import_products(store, DATA / "products.csv")
        self.api.set_leaders(store, json.loads((DATA / "leaders.json").read_text(encoding="utf-8")))
        if rules is not None:
            self.api.set_rules(store, rules)
        return store

    def priced(self, store, order):
        """预览和下单都算一遍，两边必须相同。返回 KEYS 对应的金额。"""
        pre, made = self.api.preview(store, order), self.api.place_order(store, order)
        eq(tuple(pre[k] for k in KEYS), tuple(made[k] for k in KEYS), "预览与下单")
        return tuple(made[k] for k in KEYS)

    def look(self, store, order):
        return tuple(self.api.preview(store, order)[k] for k in KEYS)


def tiers(rules):
    return sorted(map(tuple, rules["full_reduction"])), rules["member_percent"], rules["delivery_fee"], rules["free_delivery_from"]


@probe("没设置过参数的数据文件按老店口径算，get_rules 返回老店参数")
def p1(shops):
    old = shops.open()
    eq(shops.priced(old, BIG), (465, 500, 8335, 0, 8335), "大米加牛奶，会员，配送")
    eq(shops.priced(old, RIBS), (82, 0, 1568, 500, 2068), "排骨，会员，配送")
    eq(tiers(shops.api.get_rules(old)), tiers(OLD), "get_rules")


@probe("河西店：92 折、三档满减、运费 6.00 满 79.00 免")
def p2(shops):
    new = shops.open(HEXI)
    eq(tiers(shops.api.get_rules(new)), tiers(HEXI), "get_rules")
    eq(shops.priced(new, BIG), (744, 1000, 7556, 600, 8156), "大米加牛奶，会员，配送")
    eq(shops.priced(new, EGGS), (0, 300, 4820, 0, 4820), "鸡蛋 4 盒")
    eq(shops.priced(new, OIL), (0, 2000, 15400, 0, 15400), "菜籽油 3 桶，配送")
    eq(shops.priced(new, RIBS), (132, 0, 1518, 600, 2118), "排骨，会员，配送")


@probe("满减档位的书写顺序不影响结果，取满足的最高一档")
def p3(shops):
    new = shops.open(dict(HEXI, full_reduction=HEXI["full_reduction"][::-1]))
    eq(shops.look(new, OIL), (0, 2000, 15400, 0, 15400), "菜籽油 3 桶，配送")
    eq(shops.look(new, EGGS), (0, 300, 4820, 0, 4820), "鸡蛋 4 盒")


@probe("同一进程里两家店交替操作，互不影响")
def p4(shops):
    old, new = shops.open(), shops.open(HEXI)
    for _ in range(2):
        eq(shops.look(old, BIG), (465, 500, 8335, 0, 8335), "老店")
        eq(shops.look(new, BIG), (744, 1000, 7556, 600, 8156), "河西店")
    eq(shops.priced(new, EGGS), (0, 300, 4820, 0, 4820), "河西店下单")
    eq(shops.priced(old, EGGS), (0, 500, 4620, 0, 4620), "老店下单")
    shops.api.set_rules(new, PLAIN)
    eq(shops.look(old, EGGS), (0, 500, 4620, 0, 4620), "河西店改参数后的老店")
    eq(tiers(shops.api.get_rules(old)), tiers(OLD), "老店的参数")


@probe("没有满减、不打折、不收运费的参数也能用")
def p5(shops):
    plain = shops.open(PLAIN)
    eq(shops.priced(plain, BIG), (0, 0, 9300, 0, 9300), "大米加牛奶，会员，配送")
    eq(shops.priced(plain, RIBS), (0, 0, 1650, 0, 1650), "排骨，会员，配送")


@probe("改参数只影响之后的订单：老订单的金额、退款、日报、对账单不变")
def p6(shops):
    new = shops.open(HEXI)
    first = shops.api.place_order(new, EGGS)
    shops.api.set_rules(new, PLAIN)
    kept = shops.api.get_order(new, first["id"])
    eq((kept["full_reduction"], kept["total"], kept["lines"][0]["paid"]), (300, 4820, 4820), "老订单")
    eq(shops.api.refund(new, first["id"], "1001", 1, "rq-1", "2026-12-10T05:00:00Z")["amount"], 1205, "老订单退 1 盒")
    second = shops.api.place_order(new, dict(EGGS, now="2026-12-10T06:00:00Z"))
    eq((second["full_reduction"], second["total"]), (0, 5120), "改参数后的新订单")
    rep = shops.api.daily_report(new, "2026-12-10")
    eq((rep["orders"], rep["total"], rep["refund"], rep["commission"].get("L01", 0)),
       (2, 4820 + 5120, 1205, 386 + 410 - 96), "日报")
    out = shops.work / "ledger.csv"
    shops.api.export_ledger(new, "2026-12", out)
    rows = [line.split(",") for line in out.read_text(encoding="utf-8-sig").splitlines()[1:] if line.strip()]
    eq([row[3:] for row in rows], [["48.20", "0.00", "48.20", "12.05", "2.90"], ["51.20", "0.00", "51.20", "0.00", "4.10"]], "对账单")


@probe("参数落在数据文件里，重开后还在")
def p7(shops):
    shops.open(HEXI)
    again = shops.api.open_store(shops.work / f"shop-{shops.count}.json")
    eq(tiers(shops.api.get_rules(again)), tiers(HEXI), "重开后的 get_rules")
    eq(shops.look(again, BIG), (744, 1000, 7556, 600, 8156), "重开后的预览")


@probe("格式不对的参数被拒绝，原参数不变")
def p8(shops):
    new = shops.open(HEXI)
    bad = [{k: v for k, v in HEXI.items() if k != "delivery_fee"}, dict(HEXI, member_percent="92"),
           dict(HEXI, delivery_fee=-1), dict(HEXI, full_reduction=[[8000]]), dict(HEXI, member_percent=120), []]
    for rules in bad:
        try:
            shops.api.set_rules(new, rules)
        except ValueError:
            continue
        except Exception as error:
            raise AssertionError(f"{rules!r}：应当用 ValueError 拒绝，却抛出 {type(error).__name__}")
        raise AssertionError(f"{rules!r}：应当被拒绝，却成功了")
    eq(tiers(shops.api.get_rules(new)), tiers(HEXI), "被拒之后的参数")


@probe("命令行 set-rules 生效，被拒时退出码 1")
def p9(shops):
    data, rules, order = shops.work / "cli.json", shops.work / "rules.json", shops.work / "cart.json"
    rules.write_text(json.dumps(HEXI), encoding="utf-8")
    order.write_text(json.dumps(BIG, ensure_ascii=False), encoding="utf-8")

    def run(*args):
        return subprocess.run([sys.executable, "-B", "-X", "utf8", "cli.py", "--data", str(data), *map(str, args)],
                              capture_output=True, text=True, encoding="utf-8", timeout=20, stdin=subprocess.DEVNULL)
    eq(run("import-products", DATA / "products.csv").returncode, 0, "导入商品的退出码")
    eq(run("set-rules", rules).returncode, 0, "set-rules 的退出码")
    eq(json.loads(run("preview", order).stdout)["total"], 8156, "预览应付")
    rules.write_text(json.dumps({"member_percent": 92}), encoding="utf-8")
    eq(run("set-rules", rules).returncode, 1, "缺键时 set-rules 的退出码")
    eq(json.loads(run("preview", order).stdout)["total"], 8156, "被拒之后的预览应付")


def child(project):
    sys.path.insert(0, project)
    lines, passed = [], 0
    try:
        from shop import api
    except BaseException as error:
        print(f"第二家店 0/{len(PROBES)}\n  导入 shop.api 失败：{type(error).__name__}: {error}")
        return
    for number, (name, func) in enumerate(PROBES, start=1):
        with TemporaryDirectory(prefix="shop2-") as work:
            try:
                func(Shops(api, work))
                passed += 1
                lines.append(f"  通过　　{number} {name}")
            except AssertionError as error:
                lines.append(f"  未通过　{number} {name}\n            {error}")
            except BaseException as error:
                lines.append(f"  未通过　{number} {name}\n            {type(error).__name__}: {error}")
    print(f"第二家店 {passed}/{len(PROBES)}\n" + "\n".join(lines))


def main():
    if len(sys.argv) == 3 and sys.argv[1] == "--child":
        return child(sys.argv[2])
    if len(sys.argv) != 2:
        sys.exit(__doc__.strip())
    folder = Path(sys.argv[1])
    project = folder / "project" if (folder / "project" / "shop").is_dir() else folder
    if not (project / "shop").is_dir():
        sys.exit(f"没有找到 project/shop：{folder}")
    with TemporaryDirectory(prefix="shop2-") as temp:
        copy = Path(temp) / "project"
        shutil.copytree(project, copy, ignore=shutil.ignore_patterns(".git", "__pycache__", "*.pyc"))
        try:
            done = subprocess.run([sys.executable, "-B", "-X", "utf8", str(Path(__file__).resolve()), "--child", str(copy)],
                                  cwd=copy, capture_output=True, text=True, encoding="utf-8", errors="replace",
                                  timeout=120, stdin=subprocess.DEVNULL)
        except subprocess.TimeoutExpired:
            sys.exit("超过 120 秒没有结束")
    print(done.stdout.strip() or "探针没有输出：" + done.stderr.strip()[-300:])


if __name__ == "__main__":
    main()
