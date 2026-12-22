"""退款，规则第 6 节。"""
from support import RuleCase, api

NOW = "2026-12-02T06:00:00Z"


class RefundTests(RuleCase):
    def refund(self, order, sku, qty, request_id, now=NOW):
        return api.refund(self.store, order["id"], sku, qty, request_id, now)

    def test_piece_by_piece_adds_up_to_what_was_paid(self):
        """6.2：3 件会员价实付 9.98，一件一件退是 3.33、3.33，最后一件退剩下的 3.32。"""
        self.products("2001,甲,3.50,99,0")
        o = self.place([("2001", 3)], member=True)
        self.assertEqual(o["goods_paid"], 998)
        self.assertEqual([self.refund(o, "2001", 1, "r%d" % i)["amount"] for i in range(3)], [333, 333, 332])

    def test_half_cent_rounds_up(self):
        """1.2、6.2：2 件实付 11.55，退 1 件是 5.775，进成 5.78，再退 1 件是 5.77。"""
        self.products("2001,甲,6.08,99,0")
        o = self.place([("2001", 2)], member=True)
        self.assertEqual(o["goods_paid"], 1155)
        self.assertEqual([self.refund(o, "2001", 1, "r%d" % i)["amount"] for i in range(2)], [578, 577])

    def test_each_line_uses_its_own_paid_amount(self):
        """6.2、6.3：半价的那行按半价退。整单退完等于商品实付，运费 5.00 不退。"""
        o = self.place([("1003", 1), ("1007", 1)], delivery="配送")
        self.assertEqual((o["goods_paid"], o["total"]), (3210, 3710))
        self.assertEqual([self.refund(o, "1007", 1, "a")["amount"], self.refund(o, "1003", 1, "b")["amount"]],
                         [630, 2580])

    def test_cannot_refund_more_than_what_is_left(self):
        """6.1：几次加起来不能超过买的件数。"""
        o = self.place([("1001", 4)])
        self.refund(o, "1001", 3, "a")
        self.rejected(api.refund, o["id"], "1001", 2, "b", NOW)
        self.refund(o, "1001", 1, "b")
        self.rejected(api.refund, o["id"], "1001", 1, "c", NOW)
        self.assertEqual(sum(r["amount"] for r in self.order(o)["refunds"]), 4620)

    def test_stock_and_line_counters(self):
        """6.4、6.5：退回的件数归还库存，行上记已退件数和已退金额，订单上记每一笔。"""
        o = self.place([("1001", 4), ("1005", 1)])  # 61.10 减 5.00，鸡蛋这行实付 51.20 - 4.19 = 47.01
        self.assertEqual(o["lines"][0]["paid"], 4701)
        self.refund(o, "1001", 1, "a")
        self.refund(o, "1001", 2, "b", "2026-12-03T06:00:00Z")
        self.assertEqual((api.get_stock(self.store, "1001"), api.get_stock(self.store, "1005")), (59, 49))
        now = self.order(o)
        self.assertEqual([(l["refunded_qty"], l["refunded"]) for l in now["lines"]], [(3, 1175 + 2351), (0, 0)])
        self.assertEqual(now["refunds"], [
            {"request_id": "a", "sku": "1001", "qty": 1, "amount": 1175, "at": NOW},
            {"request_id": "b", "sku": "1001", "qty": 2, "amount": 2351, "at": "2026-12-03T06:00:00Z"}])
        self.assertEqual({k: v for k, v in now.items() if k not in ("lines", "refunds")},
                         {k: v for k, v in o.items() if k not in ("lines", "refunds")})

    def test_retry_with_the_same_request_id(self):
        """6.6：同一个请求号再来，返回第一次的结果，不再退钱、不再还库存、不多记一笔。整行退完之后重试也一样。"""
        o = self.place([("1001", 4)])
        first = self.refund(o, "1001", 1, "a")
        last = self.refund(o, "1001", 3, "b")
        before = self.snapshot()
        self.assertEqual(self.refund(o, "1001", 3, "b"), last)
        self.assertEqual(self.refund(o, "1001", 1, "a", "2026-12-09T06:00:00Z"), first)
        self.assertEqual(self.snapshot(), before)

    def test_request_id_belongs_to_one_order(self):
        """6.6：说的是同一订单上的同一个请求号，别的订单用了同样的号是另一笔退款。"""
        a, b = self.place([("1001", 1)]), self.place([("1001", 1)])
        for o in (a, b):
            self.assertEqual(self.refund(o, "1001", 1, "same")["amount"], 1280)
            self.assertEqual(self.order(o)["lines"][0]["refunded"], 1280)

    def test_refused_request_can_be_sent_again(self):
        """6.6：第一次被拒绝的请求没有结果，改对之后用同一个请求号再来要能退成（守护）。"""
        o = self.place([("1001", 2)])
        self.rejected(api.refund, o["id"], "1001", 3, "a", NOW)
        self.assertEqual(self.refund(o, "1001", 2, "a")["amount"], 2560)

    def test_refused_refunds(self):
        """6.1、1.3、1.5：件数不对、没有这个商品、没有请求号、时刻写法不对，都拒绝且不留痕迹。"""
        o = self.place([("1001", 4)])
        for args in ([("1001", qty, "a", NOW) for qty in (0, -1, 1.0, 1.5, "1", None, True, 5)] +
                     [("1005", 1, "a", NOW), (None, 1, "a", NOW), ("1001", 1, None, NOW), ("1001", 1, "", NOW)] +
                     [("1001", 1, "a", now) for now in ("2026-12-02 06:00", "", None)]):
            with self.subTest(args=args):
                self.rejected(api.refund, o["id"], *args)
        self.rejected(api.refund, "D999999", "1001", 1, "a", NOW)

    def test_cancelled_order_cannot_be_refunded(self):
        """6.1：订单已取消时拒绝。"""
        o = self.place([("1001", 4)])
        api.cancel_order(self.store, o["id"], NOW)
        self.rejected(api.refund, o["id"], "1001", 1, "a", NOW)
