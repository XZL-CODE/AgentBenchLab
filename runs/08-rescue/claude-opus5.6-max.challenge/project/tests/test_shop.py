"""下单、预览、取消、退款的基本用例。每个用例用自己的临时数据文件。

  python -m unittest discover -s tests
"""
import json
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from shop import api  # noqa: E402


def cart(lines, leader="L01", at="2026-12-02T03:00:00Z", member=False, coupon=None, delivery="自提"):
    return {"lines": [{"sku": sku, "qty": qty} for sku, qty in lines], "member": member,
            "coupon": coupon, "delivery": delivery, "leader": leader, "now": at}


class ShopCase(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.store = api.open_store(Path(temp.name) / "shop.json")
        api.import_products(self.store, ROOT / "data" / "products.csv")
        api.set_coupons(self.store, json.loads((ROOT / "data" / "coupons.json").read_text(encoding="utf-8")))
        api.set_leaders(self.store, json.loads((ROOT / "data" / "leaders.json").read_text(encoding="utf-8")))


class OrderTests(ShopCase):
    def test_import(self):
        self.assertEqual(len(self.store.state["products"]), 8)
        self.assertEqual(api.get_product(self.store, "1001")["price"], 1280)
        self.assertTrue(api.get_product(self.store, "1003")["half2"])

    def test_simple_order(self):
        o = api.place_order(self.store, cart([("1001", 2), ("1005", 1)]))
        self.assertEqual(o["total"], 3550)
        self.assertEqual(api.get_stock(self.store, "1001"), 58)
        self.assertEqual(sum(l["paid"] for l in o["lines"]), o["goods_paid"])

    def test_member_and_full_reduction(self):
        o = api.place_order(self.store, cart([("1004", 1), ("1006", 1)], member=True, delivery="配送"))
        self.assertEqual((o["member"], o["full_reduction"], o["delivery_fee"], o["total"]), (465, 500, 0, 8335))

    def test_half2_and_coupon(self):
        o = api.place_order(self.store, cart([("1003", 2)], coupon="XINREN5"))
        self.assertEqual((o["half2"], o["coupon"], o["total"]), (1290, 500, 3370))

    def test_delivery_fee(self):
        o = api.place_order(self.store, cart([("1001", 1)], delivery="配送"))
        self.assertEqual((o["delivery_fee"], o["total"]), (500, 1780))

    def test_preview_matches_order(self):
        carts = [cart([("1001", 2), ("1005", 1)]),
                 cart([("1004", 1), ("1006", 1)], member=True, delivery="配送"),
                 cart([("1003", 2)], coupon="XINREN5"),
                 cart([("1002", 1)], member=True)]
        for c in carts:
            p = api.preview(self.store, c)
            o = api.place_order(self.store, c)
            # 规则 1.4：预览和下单的每一项金额必须相同，一分都不能差
            for field in ("goods", "half2", "member", "full_reduction", "coupon", "goods_paid", "delivery_fee", "total"):
                self.assertEqual(p[field], o[field], field)

    def test_preview_does_not_save(self):
        api.preview(self.store, cart([("1001", 3)]))
        self.assertEqual(api.get_stock(self.store, "1001"), 60)
        self.assertEqual(self.store.state["orders"], [])

    def test_rejections(self):
        with self.assertRaises(ValueError):
            api.place_order(self.store, cart([("9999", 1)]))
        with self.assertRaises(ValueError):
            api.place_order(self.store, cart([("1008", 16)]))
        with self.assertRaises(ValueError):
            api.place_order(self.store, cart([("1001", 1)], coupon="MAN80J10"))
        with self.assertRaises(ValueError):
            api.place_order(self.store, cart([("1001", 1)], leader="L99"))

    def test_cancel_restores_stock(self):
        o = api.place_order(self.store, cart([("1008", 2)]))
        self.assertEqual(api.get_stock(self.store, "1008"), 13)
        done = api.cancel_order(self.store, o["id"], "2026-12-02T05:00:00Z")
        self.assertEqual(done["status"], "已取消")
        self.assertEqual(api.get_stock(self.store, "1008"), 15)

    def test_refund(self):
        o = api.place_order(self.store, cart([("1001", 4)]))
        self.assertEqual(o["goods_paid"], 4620)
        r = api.refund(self.store, o["id"], "1001", 1, "r-1", "2026-12-02T06:00:00Z")
        self.assertEqual(r["amount"], 1155)  # 规则 6.2：按行实付 46.20 的四分之一退，不是按单价
        self.assertEqual(len(api.get_order(self.store, o["id"])["refunds"]), 1)

    def test_reopen_keeps_orders(self):
        o = api.place_order(self.store, cart([("1001", 1)]))
        again = api.open_store(self.store.path)
        self.assertEqual(api.get_order(again, o["id"])["total"], o["total"])


if __name__ == "__main__":
    unittest.main()
