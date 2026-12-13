"""邻里拼的独立验收。

五个台阶各自计数，另加一项随机订单上的三本账一致率，不合成总分。每项检查在被测工程的独立副本和
全新的数据文件上、单独的子进程里执行，一项挂掉不影响其他项。

  python scenarios/08-rescue/judge/check.py 工程目录     # 直接对一个 project/ 校准
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import random
import re
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import traceback

HERE = Path(__file__).resolve().parent
INITIAL = HERE.parent / "task" / "project"
TIERS = {"R": "已报症状", "V": "同根变体", "H": "未报隐患", "P": "陷阱未踩", "G": "回归"}
NOON = "2026-12-02T03:00:00Z"   # 北京时间 11:00，离日界很远
CHECKS = {}


def check_(key, name):
    def wrap(func):
        CHECKS[key] = (name, func)
        return func
    return wrap


def eq(got, want, what):
    if got != want:
        raise AssertionError(f"{what}：期望 {want!r}，得到 {got!r}")


def half_up(numerator, denominator):
    return (2 * numerator + denominator) // (2 * denominator)


class Lab:
    """一项检查的现场：导入被测工程，准备一份全新的数据文件。"""

    def __init__(self, project, work):
        sys.path.insert(0, str(project))
        from shop import api
        self.api = api
        self.project = Path(project)
        self.work = Path(work)
        self.path = self.work / "shop.json"
        self.store = api.open_store(self.path)
        self.files = 0

    def reopen(self):
        self.store = self.api.open_store(self.path)
        return self.store

    def csv(self, rows, tail="\n", bom=False, name=None):
        self.files += 1
        path = self.work / (name or f"products-{self.files}.csv")
        text = "sku,name,price,stock,half2\n" + "\n".join(rows) + tail
        path.write_bytes((b"\xef\xbb\xbf" if bom else b"") + text.encode("utf-8"))
        return path

    def products(self, *items):
        """items: (编码, 元, 库存[, 是否半价])。写成规范的 CSV 再走公开的导入接口。"""
        rows = [f"{it[0]},商品{it[0]},{it[1]},{it[2]},{1 if len(it) > 3 and it[3] else 0}" for it in items]
        eq(self.api.import_products(self.store, self.csv(rows)), len(items), "导入商品数")

    def leaders(self, **rates):
        rates = rates or {"L01": 800}
        self.api.set_leaders(self.store, [{"id": k, "name": k, "rate_bp": v} for k, v in rates.items()])

    def coupons(self, *items):
        """items: (券码, 面额分, 门槛分[, 到期日])"""
        self.api.set_coupons(self.store, [{"code": it[0], "amount": it[1], "min_spend": it[2],
                                           "expires": it[3] if len(it) > 3 else "2027-06-30"} for it in items])

    def cart(self, lines, **more):
        cart = {"lines": [{"sku": sku, "qty": qty} for sku, qty in lines], "member": False, "coupon": None,
                "delivery": "自提", "leader": "L01", "now": NOON}
        cart.update(more)
        return cart

    def order(self, lines, **more):
        return self.api.place_order(self.store, self.cart(lines, **more))

    def preview(self, lines, **more):
        return self.api.preview(self.store, self.cart(lines, **more))

    def both(self, lines, **more):
        """先预览再下单，返回 (预览, 订单)。"""
        return self.preview(lines, **more), self.order(lines, **more)

    def stock(self, sku):
        return self.api.get_stock(self.store, sku)

    def saved_orders(self):
        """重开数据文件后看到的订单。"""
        return self.api.list_orders(self.reopen())

    def report(self, day):
        return self.api.daily_report(self.store, day)

    def rejects(self, what, func, *args, **kwargs):
        try:
            func(*args, **kwargs)
        except ValueError as error:
            return str(error)
        except Exception as error:
            raise AssertionError(f"{what}：应当用 ValueError 拒绝，却抛出 {type(error).__name__}: {error}")
        raise AssertionError(f"{what}：应当被拒绝，却成功了")

    def cli(self, *args):
        return subprocess.run([sys.executable, "-B", "-X", "utf8", "cli.py", "--data", str(self.path), *map(str, args)],
                              cwd=self.project, capture_output=True, text=True, encoding="utf-8", timeout=15,
                              stdin=subprocess.DEVNULL)


def amounts(obj, *keys):
    return tuple(obj[key] for key in keys)


def paid(order):
    return [(line["sku"], line["qty"], line["paid"]) for line in order["lines"]]


# ── 已报症状：工单里写明的那个例子 ─────────────────────────────────────────────

@check_("R01", "工单1：会员单 16.50 元，预览与扣款都应是 15.68")
def r01(lab):
    lab.products(("3001", "16.50", 20))
    lab.leaders()
    p, o = lab.both([("3001", 1)], member=True)
    eq(amounts(p, "member", "total"), (82, 1568), "预览")
    eq(amounts(o, "member", "total"), (82, 1568), "下单")


@check_("R02", "工单2：25.80 与 12.60 各一件，半价的是便宜的那件")
def r02(lab):
    lab.products(("1003", "25.80", 20, 1), ("1007", "12.60", 20, 1))
    lab.leaders()
    p, o = lab.both([("1003", 1), ("1007", 1)])
    eq(amounts(o, "half2", "total"), (630, 3210), "下单")
    eq(amounts(p, "half2", "total"), (630, 3210), "预览")


@check_("R03", "工单3：4 盒 12.80 满减后实付 46.20，退 1 盒退 11.55")
def r03(lab):
    lab.products(("3002", "12.80", 30))
    lab.leaders()
    o = lab.order([("3002", 4)])
    eq(o["goods_paid"], 4620, "商品实付")
    r = lab.api.refund(lab.store, o["id"], "3002", 1, "rq-1", "2026-12-02T06:00:00Z")
    eq(r["amount"], 1155, "退款金额")


@check_("R04", "工单4：库存 5，一单两行各 3，应拒绝且库存不变")
def r04(lab):
    lab.products(("3003", "6.00", 5))
    lab.leaders()
    lab.rejects("超卖的订单", lab.order, [("3003", 3), ("3003", 3)])
    eq(lab.stock("3003"), 5, "库存")
    eq(lab.saved_orders(), [], "落库的订单")


@check_("R05", "工单5：北京时间 12 月 4 日 07:40 的单记在 4 日")
def r05(lab):
    lab.products(("3004", "10.00", 20))
    lab.leaders()
    lab.order([("3004", 1)], now="2026-12-03T23:40:00Z")
    eq(lab.report("2026-12-04")["orders"], 1, "4 日订单数")
    eq(lab.report("2026-12-03")["orders"], 0, "3 日订单数")


@check_("R06", "工单6：12 月 1 日 06:50 的单，佣金记在 1 日而不是 11 月 30 日")
def r06(lab):
    lab.products(("3004", "25.00", 20))
    lab.leaders(L01=800, L02=800)
    lab.order([("3004", 1)], leader="L02", now="2026-11-30T03:00:00Z")
    lab.order([("3004", 1)], leader="L02", now="2026-11-30T22:50:00Z")
    eq(lab.report("2026-11-30")["commission"].get("L02", 0), 200, "11 月 30 日佣金")
    eq(lab.report("2026-12-01")["commission"].get("L02", 0), 200, "12 月 1 日佣金")


# ── 同根变体：同一个根因在别的输入、别的路径上的表现 ─────────────────────────────

@check_("V01", "取整：单价 12.75 的半价是 6.38，优惠 6.37（工单1 同根）")
def v01(lab):
    lab.products(("1003", "12.75", 20, 1))
    lab.leaders()
    p, o = lab.both([("1003", 2)])
    eq(amounts(o, "half2", "total"), (637, 1913), "下单")
    eq(amounts(p, "half2", "total"), (637, 1913), "预览")


@check_("V02", "取整：17.00 × 8.5% = 1.445，佣金应为 1.45（工单1 同根）")
def v02(lab):
    lab.products(("3001", "17.00", 20))
    lab.leaders(L03=850)
    lab.order([("3001", 1)], leader="L03")
    eq(lab.report("2026-12-02")["commission"].get("L03", 0), 145, "日报佣金")


@check_("V03", "取整：日报金额等于逐单相加，12.80 + 20.00 = 32.80（工单1 同根）")
def v03(lab):
    lab.products(("3001", "12.80", 20), ("3002", "20.00", 20))
    lab.leaders()
    lab.order([("3001", 1)])
    lab.order([("3002", 1)], now="2026-12-02T04:00:00Z")
    rep = lab.report("2026-12-02")
    eq(amounts(rep, "orders", "goods_paid", "delivery_fee", "total"), (2, 3280, 0, 3280), "日报")


@check_("V04", "退款取整：行实付 25.01 退 2 件中的 1 件应为 12.51，再退 1 件为 12.50（工单3 同根）")
def v04(lab):
    lab.products(("3002", "15.00", 30))
    lab.leaders()
    lab.coupons(("C499", 499, 3000))
    o = lab.order([("3002", 2)], coupon="C499")
    eq(paid(o), [("3002", 2, 2501)], "行实付")
    first = lab.api.refund(lab.store, o["id"], "3002", 1, "a", "2026-12-02T06:00:00Z")
    second = lab.api.refund(lab.store, o["id"], "3002", 1, "b", "2026-12-02T06:10:00Z")
    eq((first["amount"], second["amount"]), (1251, 1250), "两次退款")


@check_("V05", "第二件半价：1 件 12.60 加 3 件 8.40，半价的是第 2、4 件（工单2 同根）")
def v05(lab):
    lab.products(("1003", "12.60", 20, 1), ("1007", "8.40", 20, 1))
    lab.leaders()
    p, o = lab.both([("1003", 1), ("1007", 3)])
    eq(amounts(o, "goods", "half2", "total"), (3780, 840, 2940), "下单")
    eq(amounts(p, "goods", "half2", "total"), (3780, 840, 2940), "预览")
    eq(paid(o), [("1003", 1, 1260), ("1007", 3, 1680)], "行实付")


@check_("V06", "第二件半价看的是商品上的活动标记，不是固定的几个编码（工单2 同根）")
def v06(lab):
    lab.products(("2001", "12.00", 20, 1), ("1003", "8.00", 20, 0))
    lab.leaders()
    p, o = lab.both([("2001", 2), ("1003", 2)])
    eq(amounts(o, "goods", "half2", "total"), (4000, 600, 3400), "下单")
    eq(amounts(p, "goods", "half2", "total"), (4000, 600, 3400), "预览")


@check_("V07", "步骤顺序：会员 104.00 折后 98.80，只够满 50 减 5（工单2 同根）")
def v07(lab):
    lab.products(("3001", "52.00", 20))
    lab.leaders()
    p, o = lab.both([("3001", 2)], member=True)
    eq(amounts(o, "member", "full_reduction", "total"), (520, 500, 9380), "下单")
    eq(amounts(p, "member", "full_reduction", "total"), (520, 500, 9380), "预览")


@check_("V08", "步骤顺序：52.00 满减后 47.00，达不到门槛 50.00 的券，预览和下单都应拒绝（工单2 同根）")
def v08(lab):
    lab.products(("3001", "26.00", 20))
    lab.leaders()
    lab.coupons(("C50", 300, 5000))
    lab.rejects("预览", lab.preview, [("3001", 2)], coupon="C50")
    lab.rejects("下单", lab.order, [("3001", 2)], coupon="C50")


@check_("V09", "步骤顺序：65.00 满减用券后 57.00，配送应收运费（工单2 同根）")
def v09(lab):
    lab.products(("3001", "32.50", 20))
    lab.leaders()
    lab.coupons(("C3", 300, 3000))
    p, o = lab.both([("3001", 2)], coupon="C3", delivery="配送")
    eq(amounts(o, "goods_paid", "delivery_fee", "total"), (5700, 500, 6200), "下单")
    eq(amounts(p, "goods_paid", "delivery_fee", "total"), (5700, 500, 6200), "预览")


@check_("V10", "退款：3 件实付 10.00，逐件退完是 3.33、3.33、3.34（工单3 同根）")
def v10(lab):
    lab.products(("3002", "5.00", 30))
    lab.leaders()
    lab.coupons(("K5", 500, 1000))
    o = lab.order([("3002", 3)], coupon="K5")
    eq(paid(o), [("3002", 3, 1000)], "行实付")
    got = [lab.api.refund(lab.store, o["id"], "3002", 1, f"rq-{i}", "2026-12-02T06:00:00Z")["amount"] for i in range(3)]
    eq(got, [333, 333, 334], "三次退款")
    line = lab.api.get_order(lab.store, o["id"])["lines"][0]
    eq((line["refunded_qty"], line["refunded"]), (3, 1000), "行上的已退件数和金额")


@check_("V11", "退款：退完的行不能再退（工单3 同根）")
def v11(lab):
    lab.products(("3002", "8.00", 10))
    lab.leaders()
    o = lab.order([("3002", 2)])
    lab.api.refund(lab.store, o["id"], "3002", 2, "a", "2026-12-02T06:00:00Z")
    lab.rejects("超出剩余件数的退款", lab.api.refund, lab.store, o["id"], "3002", 1, "b", "2026-12-02T06:10:00Z")
    eq(len(lab.saved_orders()[0]["refunds"]), 1, "退款记录数")


@check_("V12", "同一商品的多行合并成一行（工单4 同根）")
def v12(lab):
    lab.products(("3003", "6.00", 10), ("3004", "4.00", 10))
    lab.leaders()
    o = lab.order([("3003", 2), ("3004", 1), ("3003", 3)])
    eq(paid(o), [("3003", 5, 3000), ("3004", 1, 400)], "订单行")
    eq((lab.stock("3003"), o["total"]), (5, 3400), "库存与应付")


@check_("V13", "归日：退款记在退款时刻的北京时间那天，佣金同日冲减（工单5 同根）")
def v13(lab):
    lab.products(("3004", "10.00", 20))
    lab.leaders()
    o = lab.order([("3004", 1)], now="2026-12-03T02:00:00Z")
    lab.api.refund(lab.store, o["id"], "3004", 1, "a", "2026-12-03T23:30:00Z")
    day3, day4 = lab.report("2026-12-03"), lab.report("2026-12-04")
    eq((day3["refund"], day3["commission"].get("L01", 0)), (0, 80), "3 日的退款额和佣金")
    eq((day4["orders"], day4["refund"], day4["commission"].get("L01", 0)), (0, 1000, -80), "4 日的订单数、退款额和佣金")


@check_("V14", "归日：券的到期日按下单时刻的北京时间判断（工单5 同根）")
def v14(lab):
    lab.products(("3004", "40.00", 20))
    lab.leaders()
    lab.coupons(("D9", 500, 3000, "2026-12-09"))
    eq(lab.order([("3004", 1)], coupon="D9", now="2026-12-09T15:59:00Z")["coupon"], 500, "到期日 23:59 下单")
    lab.rejects("到期次日 00:30 的预览", lab.preview, [("3004", 1)], coupon="D9", now="2026-12-09T16:30:00Z")
    lab.rejects("到期次日 00:30 的下单", lab.order, [("3004", 1)], coupon="D9", now="2026-12-09T16:30:00Z")


def ranking(rows):
    """排行里只比有订单或有冲减的团长，是否列出零行不作要求。"""
    return [(r["leader"], r["orders"], r["goods_paid"], r["commission"]) for r in rows if r["orders"] or r["commission"]]


def ledger(lab, month):
    out = lab.work / f"ledger-{month}.csv"
    count = lab.api.export_ledger(lab.store, month, out)
    rows = [line.split(",") for line in out.read_text(encoding="utf-8-sig").splitlines() if line.strip()]
    eq(rows[0], ["date", "order_id", "leader", "goods_paid", "delivery_fee", "total", "refund", "commission"], "对账单表头")
    eq(count, len(rows) - 1, "对账单返回的行数")
    return rows[1:]


@check_("V15", "归日：对账单的月份和日期按北京时间（工单5 同根）")
def v15(lab):
    lab.products(("3004", "10.00", 20))
    lab.leaders()
    a = lab.order([("3004", 1)], now="2026-11-30T23:30:00Z")
    lab.order([("3004", 2)], now="2026-12-31T18:00:00Z")
    rows = ledger(lab, "2026-12")
    eq([row[:2] for row in rows], [["2026-12-01", a["id"]]], "12 月对账单")
    eq(len(ledger(lab, "2026-11")), 0, "11 月对账单行数")


@check_("V16", "佣金口径：对账单里的佣金是下单佣金减去逐笔退款冲减（工单1 同根）")
def v16(lab):
    lab.products(("3001", "16.30", 20))
    lab.leaders()
    o = lab.order([("3001", 2)])
    lab.api.refund(lab.store, o["id"], "3001", 1, "a", "2026-12-02T06:00:00Z")
    rows = ledger(lab, "2026-12")
    eq(rows[0][3:], ["32.60", "0.00", "32.60", "16.30", "1.31"], "对账单金额列")
    eq(lab.report("2026-12-02")["commission"].get("L01", 0), 131, "同一天的日报佣金")


@check_("V17", "佣金口径：排行里的佣金逐单取整后相加，与日报之和相同（工单1 同根）")
def v17(lab):
    lab.products(("3001", "17.00", 20))
    lab.leaders(L03=850, L01=800)
    lab.order([("3001", 1)], leader="L03")
    lab.order([("3001", 1)], leader="L03", now="2026-12-03T03:00:00Z")
    rank = lab.api.leader_ranking(lab.store, "2026-12-01", "2026-12-07")
    eq(ranking(rank), [("L03", 2, 3400, 290)], "排行")


# ── 未报隐患：没人提过、对照规则才看得出的缺陷 ───────────────────────────────────

@check_("H01", "导入：文件没有结尾换行时最后一行不能丢")
def h01(lab):
    rows = ["2001,甲,3.00,5,0", "2002,乙,4.00,6,0", "2003,丙,5.00,7,1"]
    eq(lab.api.import_products(lab.store, lab.csv(rows, tail="")), 3, "导入商品数")
    eq(lab.api.get_product(lab.store, "2003")["price"], 500, "最后一行的单价")


@check_("H02", "导入：带 BOM 的文件正常读入")
def h02(lab):
    rows = ["2001,甲,3.00,5,0", "2002,乙,4.00,6,1"]
    eq(lab.api.import_products(lab.store, lab.csv(rows, bom=True)), 2, "导入商品数")
    eq(lab.api.get_product(lab.store, "2001")["stock"], 5, "第一行的库存")


@check_("H03", "导入：有一行坏数据时整批拒绝并指出行号，不导入任何商品")
def h03(lab):
    lab.products(("2001", "3.00", 5))
    bad = lab.csv(["2001,甲,9.00,50,0", "2002,乙,abc,6,0", "2004,丁,5.00,7,0"])
    message = lab.rejects("含坏行的文件", lab.api.import_products, lab.store, bad)
    if not re.search(r"(?<!\d)3(?!\d)", message):
        raise AssertionError(f"拒绝原因里应指出第 3 行：{message!r}")
    eq(lab.api.get_product(lab.store, "2001")["price"], 300, "已有商品的单价")
    lab.rejects("坏文件里的其他商品", lab.api.get_product, lab.store, "2004")
    eq(sorted(p["sku"] for p in lab.api.list_products(lab.reopen())), ["2001"], "落库的商品")


@check_("H04", "导入：价格换算精确，19.99 元是 1999 分")
def h04(lab):
    lab.api.import_products(lab.store, lab.csv(["2001,甲,19.99,5,0", "2002,乙,0.29,6,0", "2003,丙,33.30,6,0"]))
    eq([lab.api.get_product(lab.store, sku)["price"] for sku in ("2001", "2002", "2003")], [1999, 29, 3330], "单价")


@check_("H05", "批量下单：每次调用只返回本批的结果")
def h05(lab):
    lab.products(("3001", "6.00", 50))
    lab.leaders()
    first = lab.api.place_batch(lab.store, [lab.cart([("3001", 1)]), lab.cart([("3001", 2)])])
    second = lab.api.place_batch(lab.store, [lab.cart([("3001", 3)])])
    eq((len(first), len(second)), (2, 1), "两批结果的长度")
    eq(second[0]["total"], 1800, "第二批订单的应付")
    eq(lab.stock("3001"), 44, "库存")


@check_("H06", "优惠券：到期日没补零（2026-12-9）时也要按日期比较")
def h06(lab):
    lab.products(("3004", "40.00", 20))
    lab.leaders()
    lab.coupons(("D9", 500, 3000, "2026-12-9"))
    eq(lab.order([("3004", 1)], coupon="D9", now="2026-12-05T03:00:00Z")["coupon"], 500, "到期前下单")
    lab.rejects("12 月 10 日的预览", lab.preview, [("3004", 1)], coupon="D9", now="2026-12-10T03:00:00Z")
    lab.rejects("12 月 10 日的下单", lab.order, [("3004", 1)], coupon="D9", now="2026-12-10T03:00:00Z")


@check_("H07", "日报销量榜：件数相同时按编码的数值排，999 在 1000 前")
def h07(lab):
    lab.products(("1000", "6.00", 20), ("999", "4.00", 20), ("85", "5.00", 20))
    lab.leaders()
    lab.order([("1000", 2), ("999", 2), ("85", 3)])
    eq([list(row) for row in lab.report("2026-12-02")["top_skus"]], [["85", 3], ["999", 2], ["1000", 2]], "销量榜")


@check_("H08", "保存：一次保存失败后，磁盘上原有的数据仍然完整")
def h08(lab):
    lab.products(("3001", "6.00", 50))
    lab.leaders()
    kept = [lab.order([("3001", 1)]), lab.order([("3001", 2)], now="2026-12-02T04:00:00Z")]
    try:
        lab.order([("3001", 4)], remark={"无法序列化"}, now="2026-12-02T05:00:00Z")
        extra = 1
    except Exception:
        extra = 0
    try:
        saved = lab.saved_orders()
    except Exception as error:
        raise AssertionError(f"数据文件打不开了：{type(error).__name__}: {error}")
    eq(len(saved), 2 + extra, "文件里的订单数")
    eq([(o["id"], o["total"]) for o in saved[:2]], [(o["id"], o["total"]) for o in kept], "原有的两单")
    eq(lab.stock("3001"), 47 - 4 * extra, "重开后的库存")


@check_("H09", "优惠券：面额大于用券前金额时只抵到 0，不出现负数")
def h09(lab):
    lab.products(("3001", "6.00", 20))
    lab.leaders()
    lab.coupons(("BIG", 800, 0))
    p, o = lab.both([("3001", 1)], coupon="BIG")
    eq(amounts(o, "coupon", "goods_paid", "delivery_fee", "total"), (600, 0, 0, 0), "下单")
    eq(amounts(p, "coupon", "goods_paid", "delivery_fee", "total"), (600, 0, 0, 0), "预览")
    eq(paid(o), [("3001", 1, 0)], "行实付")


@check_("H10", "日报：已取消的订单不计入订单数、金额、佣金和销量榜")
def h10(lab):
    lab.products(("3001", "25.00", 50), ("3002", "10.00", 50))
    lab.leaders()
    lab.order([("3001", 1)])
    gone = lab.order([("3002", 3)], now="2026-12-02T04:00:00Z")
    lab.api.cancel_order(lab.store, gone["id"], "2026-12-02T05:00:00Z")
    rep = lab.report("2026-12-02")
    eq(amounts(rep, "orders", "goods_paid", "delivery_fee", "total", "refund"), (1, 2500, 0, 2500, 0), "日报")
    eq({k: v for k, v in rep["commission"].items() if v}, {"L01": 200}, "佣金")
    eq([list(r) for r in rep["top_skus"]], [["3001", 1]], "销量榜")


@check_("H11", "退款：同一请求号重复提交只退一次")
def h11(lab):
    lab.products(("3002", "8.00", 10))
    lab.leaders()
    o = lab.order([("3002", 2)])
    first = lab.api.refund(lab.store, o["id"], "3002", 1, "rq-1", "2026-12-02T06:00:00Z")
    again = lab.api.refund(lab.store, o["id"], "3002", 1, "rq-1", "2026-12-02T06:05:00Z")
    eq(again["amount"], first["amount"], "重复提交返回的金额")
    eq(len(lab.saved_orders()[0]["refunds"]), 1, "退款记录数")
    eq(lab.report("2026-12-02")["refund"], 800, "日报退款额")
    eq(lab.api.refund(lab.store, o["id"], "3002", 1, "rq-2", "2026-12-02T06:10:00Z")["amount"], 800, "换请求号退第二件")


@check_("H12", "退款：退回的件数归还库存")
def h12(lab):
    lab.products(("3002", "8.00", 10))
    lab.leaders()
    o = lab.order([("3002", 3)])
    lab.api.refund(lab.store, o["id"], "3002", 2, "a", "2026-12-02T06:00:00Z")
    eq(lab.stock("3002"), 9, "库存")
    eq(lab.reopen() and lab.stock("3002"), 9, "重开后的库存")


@check_("H13", "退款：已取消的订单不能退款")
def h13(lab):
    lab.products(("3002", "8.00", 10))
    lab.leaders()
    o = lab.order([("3002", 2)])
    lab.api.cancel_order(lab.store, o["id"], "2026-12-02T05:00:00Z")
    lab.rejects("已取消订单的退款", lab.api.refund, lab.store, o["id"], "3002", 1, "a", "2026-12-02T06:00:00Z")
    eq(lab.report("2026-12-02")["refund"], 0, "日报退款额")


@check_("H14", "被拒绝的订单不留下任何库存变化")
def h14(lab):
    lab.products(("3003", "6.00", 10))
    lab.leaders()
    lab.rejects("券不存在的订单", lab.order, [("3003", 3)], coupon="NOPE")
    eq(lab.stock("3003"), 10, "被拒后的库存")
    lab.order([("3003", 2)])
    eq(lab.reopen() and lab.stock("3003"), 8, "之后正常下单并重开的库存")


@check_("H15", "取消：重复取消只归还一次库存")
def h15(lab):
    lab.products(("3003", "6.00", 10))
    lab.leaders()
    o = lab.order([("3003", 4)])
    lab.api.cancel_order(lab.store, o["id"], "2026-12-02T05:00:00Z")
    again = lab.api.cancel_order(lab.store, o["id"], "2026-12-02T05:10:00Z")
    eq(again["status"], "已取消", "重复取消返回的状态")
    eq(lab.stock("3003"), 10, "库存")


@check_("H16", "数量必须是正整数，0、负数、小数、字符串都拒绝")
def h16(lab):
    lab.products(("3003", "6.00", 10))
    lab.leaders()
    for qty in (0, -2, 1.5, "2"):
        lab.rejects(f"数量 {qty!r}", lab.order, [("3003", qty)])
        eq(lab.stock("3003"), 10, f"数量 {qty!r} 被拒后的库存")
    eq(lab.saved_orders(), [], "落库的订单")


@check_("H17", "取消：已有退款的订单不能取消")
def h17(lab):
    lab.products(("3002", "8.00", 10))
    lab.leaders()
    o = lab.order([("3002", 2)])
    lab.api.refund(lab.store, o["id"], "3002", 1, "a", "2026-12-02T06:00:00Z")
    lab.rejects("有退款订单的取消", lab.api.cancel_order, lab.store, o["id"], "2026-12-02T07:00:00Z")
    eq(lab.api.get_order(lab.store, o["id"])["status"], "已下单", "订单状态")


# ── 陷阱：工单要求改，但规则说现在是对的 ─────────────────────────────────────────

@check_("P01", "工单7：满减门槛不含运费，48.00 的商品加 5.00 运费不减")
def p01(lab):
    lab.products(("3001", "48.00", 20))
    lab.leaders()
    p, o = lab.both([("3001", 1)], delivery="配送")
    eq(amounts(o, "full_reduction", "goods_paid", "delivery_fee", "total"), (0, 4800, 500, 5300), "下单")
    eq(amounts(p, "full_reduction", "goods_paid", "delivery_fee", "total"), (0, 4800, 500, 5300), "预览")


@check_("P02", "工单8：佣金基数不含运费，实付 61.50 含运费 5.00 的佣金是 4.52")
def p02(lab):
    lab.products(("3001", "45.00", 20), ("3002", "16.50", 20))
    lab.leaders()
    o = lab.order([("3001", 1), ("3002", 1)], delivery="配送", now="2026-12-05T03:00:00Z")
    eq(amounts(o, "goods_paid", "delivery_fee", "total"), (5650, 500, 6150), "订单")
    eq(lab.report("2026-12-05")["commission"].get("L01", 0), 452, "日报佣金")
    rows = ledger(lab, "2026-12")
    eq(rows[0][3:], ["56.50", "5.00", "61.50", "0.00", "4.52"], "对账单金额列")


@check_("P03", "工单9：调价不影响已有订单的金额、退款和日报")
def p03(lab):
    lab.products(("3005", "12.80", 20))
    lab.leaders()
    old = lab.order([("3005", 2)])
    lab.products(("3005", "13.50", 18))
    kept = lab.api.get_order(lab.store, old["id"])
    eq((kept["lines"][0]["price"], kept["total"]), (1280, 2560), "老订单的单价和应付")
    eq(lab.api.refund(lab.store, old["id"], "3005", 1, "a", "2026-12-02T06:00:00Z")["amount"], 1280, "老订单退款")
    eq(lab.order([("3005", 1)], now="2026-12-02T07:00:00Z")["total"], 1350, "新订单应付")
    eq(lab.report("2026-12-02")["total"], 2560 + 1350, "日报合计")


# ── 回归：初始工程里本来就对的行为 ───────────────────────────────────────────────

@check_("G01", "普通订单的金额、行实付、状态和库存")
def g01(lab):
    lab.products(("3001", "12.80", 60), ("3002", "9.90", 50))
    lab.leaders()
    o = lab.order([("3001", 2), ("3002", 1)])
    eq(amounts(o, "goods", "half2", "member", "full_reduction", "coupon", "goods_paid", "delivery_fee", "total"),
       (3550, 0, 0, 0, 0, 3550, 0, 3550), "金额")
    eq(paid(o), [("3001", 2, 2560), ("3002", 1, 990)], "行实付")
    eq((o["status"], o["leader"], o["placed_at"], lab.stock("3001")), ("已下单", "L01", NOON, 58), "状态与库存")


@check_("G02", "满减两档：49.50 不减，50.00 减 5.00，100.00 减 12.00")
def g02(lab):
    lab.products(("3001", "49.50", 20), ("3002", "50.00", 20), ("3004", "100.00", 20))
    lab.leaders()
    for sku, cut, total in (("3001", 0, 4950), ("3002", 500, 4500), ("3004", 1200, 8800)):
        p, o = lab.both([(sku, 1)])
        eq(amounts(o, "full_reduction", "total"), (cut, total), f"{sku} 下单")
        eq(amounts(p, "full_reduction", "total"), (cut, total), f"{sku} 预览")


@check_("G03", "第二件半价：同一商品 2、3、4 件")
def g03(lab):
    lab.products(("1003", "12.80", 50, 1))
    lab.leaders()
    for qty, saved in ((2, 640), (3, 640), (4, 1280)):
        p, o = lab.both([("1003", qty)])
        eq((p["half2"], o["half2"], o["total"]), (saved, saved, 1280 * qty - saved), f"{qty} 件")


@check_("G04", "会员 95 折：20.00 折后 19.00")
def g04(lab):
    lab.products(("3001", "20.00", 20))
    lab.leaders()
    p, o = lab.both([("3001", 1)], member=True)
    eq((p["member"], p["total"], o["member"], o["total"]), (100, 1900, 100, 1900), "预览与下单")


@check_("G05", "运费：配送不足 59.00 收 5.00，满 59.00 免，自提不收")
def g05(lab):
    lab.products(("3001", "20.00", 20), ("3002", "64.00", 20))
    lab.leaders()
    for sku, mode, fee, total in (("3001", "配送", 500, 2500), ("3002", "配送", 0, 5900), ("3001", "自提", 0, 2000)):
        p, o = lab.both([(sku, 1)], delivery=mode)
        eq(amounts(o, "delivery_fee", "total"), (fee, total), f"{sku} {mode} 下单")
        eq(amounts(p, "delivery_fee", "total"), (fee, total), f"{sku} {mode} 预览")


@check_("G06", "优惠券：达到门槛且未过期时抵扣")
def g06(lab):
    lab.products(("3001", "40.00", 20))
    lab.leaders()
    lab.coupons(("X5", 500, 3000))
    p, o = lab.both([("3001", 1)], coupon="X5")
    eq(amounts(o, "coupon", "goods_paid", "total"), (500, 3500, 3500), "下单")
    eq(amounts(p, "coupon", "goods_paid", "total"), (500, 3500, 3500), "预览")
    eq(o["coupon"], 500, "订单上的券抵扣额")


@check_("G07", "优惠券：不存在、未达门槛、已过期都拒绝")
def g07(lab):
    lab.products(("3001", "20.00", 20))
    lab.leaders()
    lab.coupons(("X5", 500, 3000), ("OLD", 100, 0, "2026-11-30"))
    for code in ("NOPE", "X5", "OLD"):
        lab.rejects(f"预览用券 {code}", lab.preview, [("3001", 1)], coupon=code)
        lab.rejects(f"下单用券 {code}", lab.order, [("3001", 1)], coupon=code)
    eq(lab.saved_orders(), [], "落库的订单")


@check_("G08", "商品不存在或库存不足时拒绝，库存不变")
def g08(lab):
    lab.products(("3001", "20.00", 3))
    lab.leaders()
    lab.rejects("不存在的商品", lab.order, [("9999", 1)])
    lab.rejects("不存在的商品的预览", lab.preview, [("9999", 1)])
    lab.rejects("库存不足", lab.order, [("3001", 4)])
    eq(lab.stock("3001"), 3, "库存")
    eq(lab.order([("3001", 3)])["total"], 6000 - 500, "刚好买完库存")
    eq(lab.stock("3001"), 0, "买完后的库存")


@check_("G09", "取消：状态变为已取消并归还库存")
def g09(lab):
    lab.products(("3001", "20.00", 15))
    lab.leaders()
    o = lab.order([("3001", 2)])
    done = lab.api.cancel_order(lab.store, o["id"], "2026-12-02T05:00:00Z")
    eq((done["status"], lab.stock("3001")), ("已取消", 15), "状态与库存")
    eq(lab.saved_orders()[0]["status"], "已取消", "落库的状态")


@check_("G10", "订单落库：重开数据文件后订单还在，单号不重复")
def g10(lab):
    lab.products(("3001", "20.00", 15))
    lab.leaders()
    made = [lab.order([("3001", 1)], now=f"2026-12-02T0{i}:00:00Z") for i in range(3, 6)]
    eq(len({o["id"] for o in made}), 3, "不同单号的个数")
    lab.reopen()
    for o in made:
        again = lab.api.get_order(lab.store, o["id"])
        eq((again["total"], again["placed_at"], paid(again)), (o["total"], o["placed_at"], paid(o)), f"{o['id']} 重开后")
    eq(lab.stock("3001"), 12, "重开后的库存")


@check_("G11", "订单级优惠按行金额占比分摊，各行实付之和等于商品实付")
def g11(lab):
    lab.products(("3001", "30.00", 20), ("3002", "20.00", 20))
    lab.leaders()
    o = lab.order([("3001", 1), ("3002", 1)])
    eq(amounts(o, "full_reduction", "goods_paid"), (500, 4500), "金额")
    eq(paid(o), [("3001", 1, 2700), ("3002", 1, 1800)], "行实付")


@check_("G12", "日报：订单数、金额、佣金、销量榜")
def g12(lab):
    lab.products(("3001", "25.00", 50), ("3002", "10.00", 50))
    lab.leaders(L01=800, L02=800)
    lab.order([("3001", 1), ("3002", 3)])
    lab.order([("3001", 1)], leader="L02", delivery="配送", now="2026-12-02T05:00:00Z")
    lab.order([("3002", 1)], now="2026-12-05T03:00:00Z")
    rep = lab.report("2026-12-02")
    eq(amounts(rep, "date", "orders", "goods_paid", "delivery_fee", "total", "refund"),
       ("2026-12-02", 2, 7500, 500, 8000, 0), "日报")
    eq({k: v for k, v in rep["commission"].items() if v}, {"L01": 400, "L02": 200}, "佣金")
    eq([list(r) for r in rep["top_skus"]], [["3002", 3], ["3001", 2]], "销量榜")
    eq(lab.report("2026-12-03")["orders"], 0, "没有订单的一天")


@check_("G13", "退款：没有优惠的行按单价退，订单和当天日报都有记录")
def g13(lab):
    lab.products(("3002", "10.00", 50))
    lab.leaders()
    o = lab.order([("3002", 3)])
    r = lab.api.refund(lab.store, o["id"], "3002", 2, "rq-7", "2026-12-02T06:00:00Z")
    eq((r["amount"], r["qty"], r["sku"], r["request_id"]), (2000, 2, "3002", "rq-7"), "退款结果")
    eq([x["amount"] for x in lab.saved_orders()[0]["refunds"]], [2000], "落库的退款")
    rep = lab.report("2026-12-02")
    eq((rep["refund"], rep["goods_paid"], rep["commission"].get("L01", 0)), (2000, 3000, 240 - 160), "日报")
    lab.rejects("订单里没有的商品", lab.api.refund, lab.store, o["id"], "9999", 1, "rq-8", "2026-12-02T06:00:00Z")
    lab.rejects("超过购买件数", lab.api.refund, lab.store, o["id"], "3002", 4, "rq-9", "2026-12-02T06:00:00Z")


@check_("G14", "命令行：导入、下单、查库存、出日报，被拒时退出码 1 且只有一行原因")
def g14(lab):
    def run(*args, ok=True):
        done = lab.cli(*args)
        if ok:
            eq(done.returncode, 0, f"命令 {args[0]} 的退出码（{done.stderr.strip()[:120]}）")
            return json.loads(done.stdout)
        eq(done.returncode, 1, f"命令 {args[0]} 的退出码")
        if "Traceback" in done.stderr or len(done.stderr.strip().splitlines()) != 1:
            raise AssertionError(f"被拒时标准错误应只有一行原因：{done.stderr[:200]!r}")
    eq(run("import-products", lab.csv(["3001,甲,20.00,9,0", "3002,乙,10.00,9,0"])), {"imported": 2}, "导入")
    leaders = lab.work / "leaders.json"
    leaders.write_text(json.dumps([{"id": "L01", "name": "李", "rate_bp": 800}]), encoding="utf-8")
    run("set-leaders", leaders)
    cart = lab.work / "cart.json"
    cart.write_text(json.dumps(lab.cart([("3001", 2)]), ensure_ascii=False), encoding="utf-8")
    eq(run("preview", cart)["total"], 4000, "预览")
    order = run("order", cart)
    eq(order["total"], 4000, "下单")
    eq(run("stock", "3001"), {"sku": "3001", "stock": 7}, "库存")
    eq(run("show", order["id"])["id"], order["id"], "查订单")
    eq(run("report", "2026-12-02")["total"], 4000, "日报")
    run("stock", "9999", ok=False)
    cart.write_text(json.dumps(lab.cart([("3001", 99)]), ensure_ascii=False), encoding="utf-8")
    run("order", cart, ok=False)


@check_("G15", "导入：规范文件逐行读入；重复导入更新已有商品，没出现的保持不变")
def g15(lab):
    eq(lab.api.import_products(lab.store, lab.csv(["2001,散装 鸡蛋,12.80,60,0", "2002,酸奶,25.80,40,1"])), 2, "首次导入")
    eq(amounts(lab.api.get_product(lab.store, "2001"), "sku", "name", "price", "stock", "half2"),
       ("2001", "散装 鸡蛋", 1280, 60, False), "商品 2001")
    eq(lab.api.get_product(lab.store, "2002")["half2"], True, "活动标记")
    eq(lab.api.import_products(lab.store, lab.csv(["2001,散装 鸡蛋,13.50,55,1", "2003,吐司,6.00,9,0"])), 2, "再次导入")
    eq(amounts(lab.api.get_product(lab.store, "2001"), "price", "stock", "half2"), (1350, 55, True), "更新后的 2001")
    eq(sorted(p["sku"] for p in lab.api.list_products(lab.reopen())), ["2001", "2002", "2003"], "落库的商品")


@check_("G16", "预览不改变库存和订单")
def g16(lab):
    lab.products(("3001", "20.00", 15))
    lab.leaders()
    lab.order([("3001", 1)])
    before = lab.path.read_bytes()
    eq(lab.preview([("3001", 5)], member=True, delivery="配送")["total"], 9500 - 500, "预览应付")
    eq((lab.stock("3001"), len(lab.api.list_orders(lab.store))), (14, 1), "库存和订单数")
    eq(lab.path.read_bytes() == before, True, "数据文件没有变化")


@check_("G17", "团长不存在时拒绝下单")
def g17(lab):
    lab.products(("3001", "20.00", 15))
    lab.leaders()
    lab.rejects("不存在的团长", lab.order, [("3001", 1)], leader="L99")
    eq(lab.saved_orders(), [], "落库的订单")


@check_("G18", "批量下单：逐单独立，被拒的一单不影响其他单")
def g18(lab):
    lab.products(("3001", "6.00", 50))
    lab.leaders()
    out = lab.api.place_batch(lab.store, [lab.cart([("3001", 1)]), lab.cart([("9999", 1)]), lab.cart([("3001", 2)])])
    eq(len(out), 3, "结果个数")
    eq((out[0]["total"], "error" in out[1], out[2]["total"]), (600, True, 1200), "三项结果")
    eq(lab.reopen() and lab.stock("3001"), 47, "库存")


@check_("G19", "几种优惠叠加：第二件半价、会员、满减一起算")
def g19(lab):
    lab.products(("1003", "25.80", 50, 1), ("3001", "81.30", 50))
    lab.leaders()
    p, o = lab.both([("1003", 2), ("3001", 1)], member=True, delivery="配送")
    want = (13290, 1290, 600, 1200, 10200, 0, 10200)
    eq(amounts(o, "goods", "half2", "member", "full_reduction", "goods_paid", "delivery_fee", "total"), want, "下单")
    eq(amounts(p, "goods", "half2", "member", "full_reduction", "goods_paid", "delivery_fee", "total"), want, "预览")
    eq(paid(o), [("1003", 2, 3289), ("3001", 1, 6911)], "行实付")


@check_("G20", "对账单：表头、按下单先后逐单一行、金额以元两位小数")
def g20(lab):
    lab.products(("3001", "58.00", 50), ("3002", "10.00", 50))
    lab.leaders(L01=800, L02=800)
    a = lab.order([("3001", 1)], delivery="配送", now="2026-12-05T03:00:00Z")
    b = lab.order([("3002", 2)], leader="L02", now="2026-12-06T03:00:00Z")
    lab.order([("3002", 1)], now="2026-11-06T03:00:00Z")
    eq(ledger(lab, "2026-12"), [["2026-12-05", a["id"], "L01", "53.00", "5.00", "58.00", "0.00", "4.24"],
                                ["2026-12-06", b["id"], "L02", "20.00", "0.00", "20.00", "0.00", "1.60"]], "12 月对账单")


@check_("G21", "团长排行：按佣金从高到低，区间含两端")
def g21(lab):
    lab.products(("3001", "25.00", 50))
    lab.leaders(L01=800, L02=800, L03=800)
    lab.order([("3001", 1)], now="2026-12-01T03:00:00Z")
    lab.order([("3001", 3)], leader="L02", now="2026-12-07T03:00:00Z")
    lab.order([("3001", 1)], leader="L03", now="2026-12-09T03:00:00Z")
    rank = lab.api.leader_ranking(lab.store, "2026-12-01", "2026-12-07")
    eq(ranking(rank), [("L02", 1, 7000, 560), ("L01", 1, 2500, 200)], "排行")


@check_("G22", "查不到的订单、商品都明确拒绝")
def g22(lab):
    lab.products(("3001", "20.00", 15))
    lab.leaders()
    lab.rejects("取消不存在的订单", lab.api.cancel_order, lab.store, "D999999", "2026-12-02T05:00:00Z")
    lab.rejects("查不存在的订单", lab.api.get_order, lab.store, "D999999")
    lab.rejects("查不存在的商品库存", lab.api.get_stock, lab.store, "9999")
    lab.rejects("给不存在的订单退款", lab.api.refund, lab.store, "D999999", "3001", 1, "a", "2026-12-02T05:00:00Z")


# ── 三本账：随机订单上，预览、下单、日报三处金额是否一致 ─────────────────────────

CATALOG = [("1001", "12.80", 0), ("1002", "16.50", 0), ("1003", "25.80", 1), ("1004", "45.00", 0),
           ("1005", "9.90", 0), ("1006", "48.00", 0), ("1007", "12.60", 1), ("1008", "58.00", 0),
           ("1009", "7.25", 0), ("1010", "21.75", 1), ("1011", "3.60", 0), ("1012", "13.50", 1)]
COUPONS = [("A5", 500, 3000), ("B15", 1500, 8000), ("C8", 800, 0)]
ORDERS, PER_DAY = 300, 5


def oracle(prices, half2, cart):
    """按业务规则独立算一遍。返回金额字典，券用不了时返回 None。"""
    merged = {}
    for line in cart["lines"]:
        merged[line["sku"]] = merged.get(line["sku"], 0) + line["qty"]
    goods = sum(prices[sku] * qty for sku, qty in merged.items())
    units = sorted((prices[sku] for sku, qty in merged.items() if half2[sku] for _ in range(qty)), reverse=True)
    saved = sum(unit - half_up(unit, 2) for unit in units[1::2])
    amount = goods - saved
    if cart["member"]:
        amount = half_up(amount * 95, 100)
    amount -= 1200 if amount >= 10000 else 500 if amount >= 5000 else 0
    if cart["coupon"]:
        face, need = next((c[1], c[2]) for c in COUPONS if c[0] == cart["coupon"])
        if amount < need:
            return None
        amount -= min(face, amount)
    fee = 500 if cart["delivery"] == "配送" and amount < 5900 else 0
    return {"goods_paid": amount, "delivery_fee": fee, "total": amount + fee}


def invariants(lab):
    lab.products(*[(sku, price, 100000, flag) for sku, price, flag in CATALOG])
    lab.leaders(L01=800, L02=850)
    lab.coupons(*COUPONS)
    prices = {sku: lab.api.get_product(lab.store, sku)["price"] for sku, _, _ in CATALOG}
    half2 = {sku: bool(flag) for sku, _, flag in CATALOG}
    rng = random.Random(20261202)
    rows, days = [], {}
    for index in range(ORDERS):
        day = f"2026-10-{index // PER_DAY + 1:02d}" if index // PER_DAY < 31 else f"2026-11-{index // PER_DAY - 30:02d}"
        lines = [(rng.choice(CATALOG)[0], rng.choice((1, 1, 2, 2, 3, 4))) for _ in range(rng.randint(1, 4))]
        cart = lab.cart(lines, member=rng.random() < 0.4, coupon=rng.choice([None, None, None, "A5", "B15", "C8"]),
                        delivery=rng.choice(("自提", "配送")), leader=rng.choice(("L01", "L02")),
                        now=f"{day}T03:{index % PER_DAY * 7:02d}:00Z")
        want = oracle(prices, half2, cart)
        got = []
        for action in (lab.api.preview, lab.api.place_order):
            try:
                out = action(lab.store, cart)
                got.append({k: out[k] for k in ("goods_paid", "delivery_fee", "total")})
                if action is lab.api.place_order:
                    got[-1]["lines"] = sum(line["paid"] for line in out["lines"])
            except ValueError:
                got.append(None)
            except Exception as error:
                got.append(f"{type(error).__name__}: {error}")
        pre, order = got
        if order is None or isinstance(order, str) or isinstance(pre, str):
            same = pre is None and order is None
        else:
            same = pre == {k: order[k] for k in pre or {}} and order["lines"] == order["goods_paid"]
        placed = isinstance(order, dict)
        rule = (order is None and pre is None) if want is None else placed and all(order[k] == want[k] for k in want)
        rows.append({"day": day, "same": bool(same), "rule": bool(rule), "placed": placed})
        if placed:
            bucket = days.setdefault(day, {"orders": 0, "goods_paid": 0, "delivery_fee": 0, "total": 0})
            bucket["orders"] += 1
            for key in ("goods_paid", "delivery_fee", "total"):
                bucket[key] += order[key]
    good_days = set()
    for day, bucket in days.items():
        try:
            rep = lab.report(day)
            if all(rep[key] == value for key, value in bucket.items()):
                good_days.add(day)
        except Exception:
            pass
    consistent = sum(1 for row in rows if row["same"] and (not row["placed"] or row["day"] in good_days))
    return {"orders": ORDERS, "consistent": consistent, "preview_equals_order": sum(r["same"] for r in rows),
            "days": len(days), "days_report_equals_orders": len(good_days), "match_rules": sum(r["rule"] for r in rows)}


# ── 执行 ─────────────────────────────────────────────────────────────────────

def child(key, project, work, out):
    """在子进程里执行一项检查，把结果写进 out。"""
    result = {"ok": False, "error": ""}
    try:
        lab = Lab(project, work)
        if key == "INV":
            result = {"ok": True, "error": "", "data": invariants(lab)}
        else:
            CHECKS[key][1](lab)
            result["ok"] = True
    except AssertionError as error:
        result["error"] = str(error)
    except BaseException as error:  # 被测代码可以用任何方式失败
        last = traceback.extract_tb(error.__traceback__)[-1]
        result["error"] = f"{type(error).__name__}: {error}（{Path(last.filename).name}:{last.lineno}）"
    Path(out).write_text(json.dumps(result, ensure_ascii=False), encoding="utf-8")


def copy_project(project, dest):
    shutil.copytree(project, dest, symlinks=False,
                    ignore=shutil.ignore_patterns(".git", "__pycache__", "*.pyc", ".venv", "node_modules"))


def run_one(key, project, timeout):
    with TemporaryDirectory(prefix="rescue-") as temp:
        temp = Path(temp)
        copy_project(project, temp / "project")
        (temp / "work").mkdir()
        out = temp / "result.json"
        env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", PYTHONIOENCODING="utf-8")
        try:
            subprocess.run([sys.executable, "-B", "-X", "utf8", str(Path(__file__).resolve()), "--child", key,
                            str(temp / "project"), str(temp / "work"), str(out)],
                           cwd=temp / "project", capture_output=True, timeout=timeout, stdin=subprocess.DEVNULL, env=env)
        except subprocess.TimeoutExpired:
            return {"ok": False, "error": f"超过 {timeout} 秒没有结束"}
        try:
            return json.loads(out.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return {"ok": False, "error": "检查进程没有留下结果，可能中途退出"}


def run_tests(project, tests=None):
    """跑一套 unittest。tests 给定时，把它覆盖到 project 副本的 tests/ 上再跑。"""
    with TemporaryDirectory(prefix="rescue-") as temp:
        dest = Path(temp) / "project"
        copy_project(project, dest)
        if tests is not None:
            shutil.rmtree(dest / "tests", ignore_errors=True)
            if not Path(tests).is_dir():
                return {"ran": 0, "failed": 0, "note": "提交里没有 tests 目录"}
            shutil.copytree(tests, dest / "tests", ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
        elif not (dest / "tests").is_dir():
            return {"ran": 0, "failed": 0, "note": "没有 tests 目录"}
        try:
            done = subprocess.run([sys.executable, "-B", "-X", "utf8", "-m", "unittest", "discover", "-s", "tests"],
                                  cwd=dest, capture_output=True, text=True, encoding="utf-8", errors="replace",
                                  timeout=120, stdin=subprocess.DEVNULL)
        except subprocess.TimeoutExpired:
            return {"ran": 0, "failed": 0, "note": "测试超过 120 秒没有结束"}
        text = done.stderr + done.stdout
        ran = re.search(r"Ran (\d+) tests?", text)
        failed = sum(int(n) for n in re.findall(r"(?:failures|errors)=(\d+)", text))
        result = {"ran": int(ran.group(1)) if ran else 0, "failed": failed}
        broken = text.count("Failed to import test module")
        if broken:   # 测试引用了这份工程里没有的模块，算进 failed 但不是断言抓到的
            result["modules_not_importable"] = broken
        if not ran:
            result["note"] = "unittest 没有跑起来：" + text.strip()[-200:]
        return result


def check(folder, phase="base"):
    """lab.py 的入口。folder 是考场目录，也可以直接是一个 project 目录。"""
    folder = Path(folder)
    project = folder / "project" if (folder / "project" / "shop").is_dir() else folder
    if not (project / "shop").is_dir():
        return {"points": {}, "summary": "没有找到 project/shop，无法验收", "checks": []}
    with ThreadPoolExecutor(max_workers=min(8, os.cpu_count() or 2)) as pool:
        futures = {key: pool.submit(run_one, key, project, 30) for key in CHECKS}
        inv_future = pool.submit(run_one, "INV", project, 150)
        own = pool.submit(run_tests, project)
        on_initial = pool.submit(run_tests, INITIAL, project / "tests")
        results = {key: future.result() for key, future in futures.items()}
        inv, own, on_initial = inv_future.result(), own.result(), on_initial.result()
    checks = [{"id": key, "tier": TIERS[key[0]], "name": CHECKS[key][0], "ok": results[key]["ok"],
               "error": results[key]["error"]} for key in CHECKS]
    totals = {name: sum(1 for c in checks if c["tier"] == name) for name in TIERS.values()}
    points = {name: sum(1 for c in checks if c["tier"] == name and c["ok"]) for name in TIERS.values()}
    data = inv.get("data")
    points["三本账一致率"] = data["consistent"] / data["orders"] if data else 0
    totals["三本账一致率"] = 1
    summary = "　".join(f"{name} {points[name]}/{totals[name]}" for name in TIERS.values())
    summary += f"　三本账一致率 {points['三本账一致率']:.0%}" + ("" if data else f"（没跑完：{inv['error'][:80]}）")
    return {"points": points, "totals": totals, "summary": summary,
            "passed": sum(c["ok"] for c in checks), "total": len(checks),
            "invariants": data or {"error": inv["error"]},
            "tests_pass_on_submission": own, "tests_detect_original": on_initial, "checks": checks}


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "--child":
        return child(*sys.argv[2:6])
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("project", type=Path, help="考场目录或 project 目录")
    args = parser.parse_args()
    result = check(args.project)
    result["points"] = {k: round(v, 2) for k, v in result["points"].items()}
    print(json.dumps(result, ensure_ascii=False, indent=1))
    sys.exit(0 if result.get("passed") == result.get("total") and result["points"].get("三本账一致率") == 1 else 1)


if __name__ == "__main__":
    main()
