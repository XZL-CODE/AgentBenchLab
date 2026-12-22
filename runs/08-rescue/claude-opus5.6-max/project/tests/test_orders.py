"""下单、批量下单、取消，规则第 1.5、4、5 节。"""
from copy import deepcopy

from support import RuleCase, api, cart

NOW = "2026-12-02T05:00:00Z"


class PlaceTests(RuleCase):
    def test_rejected_order_leaves_no_trace(self):
        """1.5：不管因为什么被拒，库存、订单、数据文件都不变，单号也不跳。"""
        good = self.place([("1001", 1)])
        for bad in (cart([("1008", 2)], leader="L99"), cart([("1008", 2)], leader=None),
                    cart([("1008", 2)], coupon="没有这张"), cart([("1008", 1)], coupon="MAN80J10"),
                    cart([("1008", 2)], coupon="XINREN5", at="2027-02-01T03:00:00Z"),
                    cart([("1008", 2), ("1006", 21)]), cart([("1008", 2), ("9999", 1)])):
            with self.subTest(cart=bad):
                self.rejected(api.place_order, bad)
        # 被拒的单子也不能混进下一次保存
        after = self.place([("1001", 1)])
        self.assertEqual((good["id"], after["id"]), ("D000001", "D000002"))
        self.assertEqual(api.get_stock(api.open_store(self.store.path), "1008"), 15)

    def test_stock_is_checked_on_the_merged_quantity(self):
        """3.2、4.1：同一商品分几行，按合计的数量看库存，刚好用完可以，多一件不行。"""
        self.products("2001,甲,1.00,6,0")
        self.rejected(api.place_order, cart([("2001", 3), ("1005", 1), ("2001", 4)]))
        self.place([("2001", 3), ("1005", 1), ("2001", 3)])
        self.assertEqual(api.get_stock(self.store, "2001"), 0)
        self.rejected(api.place_order, cart([("2001", 1)]))

    def test_changing_a_returned_order_does_not_touch_the_books(self):
        """2.6：订单的金额记下来就不变。调用方改自己手里的返回值，不能改到账本里去。"""
        o = self.place([("1001", 4)])
        r = api.refund(self.store, o["id"], "1001", 1, "a", NOW)
        want = deepcopy(self.order(o))
        batch = api.place_batch(self.store, [cart([("1005", 1)])])
        for mine in (o, self.order(o), api.list_orders(self.store)[0]):
            mine["total"] = mine["total"] / 100
            mine["lines"][0]["paid"] = 0
            mine["refunds"].clear()
        r["amount"] = 0
        batch[0]["lines"].clear()
        self.place([("1005", 1)])  # 触发一次保存
        again = api.open_store(self.store.path)
        self.assertEqual(api.get_order(again, o["id"]), want)
        self.assertEqual(len(api.list_orders(again)[1]["lines"]), 1)


class BatchTests(RuleCase):
    def test_result_belongs_to_this_batch_only(self):
        """4.4：返回的结果与这一批输入一一对应，不能带上前几批的。"""
        self.assertEqual(len(api.place_batch(self.store, [cart([("1005", 1)]), cart([("1005", 2)])])), 2)
        second = api.place_batch(self.store, [cart([("1001", 1)])])
        self.assertEqual([r["lines"][0]["sku"] for r in second], ["1001"])
        self.assertEqual(api.place_batch(self.store, []), [])

    def test_bad_carts_do_not_affect_the_others(self):
        """4.4、1.5：坏单在自己的位置上给出原因，前后的单照常下，坏单不占库存。"""
        good = cart([("1008", 7)])
        bad = [cart([("1008", 1)], leader="L99"), cart([("1008", "1")]), {}, None, {**good, "lines": None},
               cart([("1008", 1)], at="昨天"), cart([("1008", 9)])]
        results = api.place_batch(self.store, [good, *bad, good, good])
        self.assertEqual(len(results), 10)
        self.assertEqual([i for i, r in enumerate(results) if "error" not in r], [0, 8])
        self.assertTrue(all(isinstance(r["error"], str) and r["error"] for r in results if "error" in r))
        self.assertEqual(api.get_stock(self.store, "1008"), 1)
        self.assertEqual([o["id"] for o in api.list_orders(self.store)], ["D000001", "D000002"])


class CancelTests(RuleCase):
    def test_cancel_twice_returns_the_stock_once(self):
        """5.1、5.2：再次取消不报错，直接返回该订单，库存只还一次，什么都不再变。"""
        o = self.place([("1008", 2), ("1005", 3)])
        first = api.cancel_order(self.store, o["id"], NOW)
        before = self.snapshot()
        self.assertEqual(api.cancel_order(self.store, o["id"], "2026-12-05T05:00:00Z"), first)
        self.assertEqual(self.snapshot(), before)
        self.assertEqual((api.get_stock(self.store, "1008"), api.get_stock(self.store, "1005")), (15, 50))

    def test_order_with_refund_cannot_be_cancelled(self):
        """5.3：退过款的订单不能取消，哪怕只退了一件。"""
        o = self.place([("1008", 2)])
        api.refund(self.store, o["id"], "1008", 1, "a", NOW)
        self.rejected(api.cancel_order, o["id"], NOW)
        self.assertEqual(self.order(o)["status"], "已下单")

    def test_cancel_checks_order_and_time(self):
        """1.3、1.5：没有的订单、写法不对的时刻都拒绝，不留痕迹。"""
        o = self.place([("1008", 2)])
        self.rejected(api.cancel_order, "D999999", NOW)
        self.rejected(api.cancel_order, o["id"], "2026-12-02 05:00")
