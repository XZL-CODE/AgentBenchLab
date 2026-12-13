#!/usr/bin/env python
"""演示：导入商品，下三单，退一件，出日报。每次运行都从空数据开始。

  python demo.py
"""
import json
import os
from pathlib import Path
import tempfile

from shop import api
from shop.money import fmt

HERE = Path(__file__).resolve().parent
DAY = "2026-12-02"


def cart(lines, leader, at, member=False, coupon=None, delivery="自提"):
    return {"lines": [{"sku": sku, "qty": qty} for sku, qty in lines], "member": member,
            "coupon": coupon, "delivery": delivery, "leader": leader, "now": at}


def main():
    folder = tempfile.mkdtemp(prefix="linlipin-demo-")
    store = api.open_store(os.path.join(folder, "shop.json"))
    print("导入商品：%d 个" % api.import_products(store, HERE / "data" / "products.csv"))
    api.set_coupons(store, json.loads((HERE / "data" / "coupons.json").read_text(encoding="utf-8")))
    api.set_leaders(store, json.loads((HERE / "data" / "leaders.json").read_text(encoding="utf-8")))

    carts = [
        cart([("1001", 2), ("1005", 1)], "L01", "2026-12-02T02:10:00Z"),
        cart([("1004", 1), ("1006", 1)], "L02", "2026-12-02T03:25:00Z", member=True, delivery="配送"),
        cart([("1003", 2)], "L01", "2026-12-02T04:40:00Z", coupon="XINREN5"),
    ]
    first = None
    for c in carts:
        p = api.preview(store, c)
        o = api.place_order(store, c)
        first = first or o
        mark = "一致" if p["total"] == o["total"] else "不一致"
        print("%s  预览 %s  下单 %s  %s" % (o["id"], fmt(p["total"]), fmt(o["total"]), mark))

    r = api.refund(store, first["id"], "1005", 1, "demo-1", "2026-12-02T06:00:00Z")
    print("退款 %s：%s 元" % (first["id"], fmt(r["amount"])))

    rep = api.daily_report(store, DAY)
    print("%s 日报：%d 单，商品实付 %s，运费 %s，合计 %s，退款 %s" % (
        DAY, rep["orders"], fmt(rep["goods_paid"]), fmt(rep["delivery_fee"]), fmt(rep["total"]), fmt(rep["refund"])))
    for leader, fen in sorted(rep["commission"].items()):
        print("  团长 %s 佣金 %s" % (leader, fmt(fen)))
    print("  销量榜 " + "，".join("%s×%d" % (sku, qty) for sku, qty in rep["top_skus"]))
    print()
    print(api.receipt(store, first["id"]))
    print("\n数据文件：%s" % store.path)


if __name__ == "__main__":
    main()
