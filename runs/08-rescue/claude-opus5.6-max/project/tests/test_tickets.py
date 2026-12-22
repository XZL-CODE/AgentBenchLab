"""工单 1 到 9，用工单里的原始数字。工单 10 要线上数据，做不了，没有用例。

标着「守护」的几条现状本来就对，修之前也能通过，放在这里防止以后有人照着工单改错。
"""
import csv

from support import RuleCase, api, cart


class TicketTests(RuleCase):
    def test_1_member_price_is_the_same_on_both_pages(self):
        """工单 1，规则 1.2、1.4：16.50 的 95 折是 15.675，进成 15.68，下单页也要显示 15.68。"""
        self.assertEqual(self.both([("1002", 1)], member=True)["total"], 1568)

    def test_2_second_half_price(self):
        """工单 2，规则 3.3 第 2 步：贵的酸奶原价，便宜的吐司半价，优惠 6.30。"""
        o = self.both([("1003", 1), ("1007", 1)])
        self.assertEqual((o["half2"], o["total"]), (630, 3210))

    def test_3_refund_follows_what_was_paid(self):
        """工单 3，规则 6.2：4 盒实付 46.20，退 1 盒是 11.55，4 盒都退正好 46.20。"""
        o = self.place([("1001", 4)])
        self.assertEqual(o["total"], 4620)
        first = api.refund(self.store, o["id"], "1001", 1, "a", "2026-12-02T06:00:00Z")
        rest = api.refund(self.store, o["id"], "1001", 3, "b", "2026-12-02T07:00:00Z")
        self.assertEqual((first["amount"], first["amount"] + rest["amount"]), (1155, 4620))

    def test_4_same_product_twice_in_one_cart(self):
        """工单 4，规则 3.2、4.1：剩 5 桶，一单里加两次、每次 3 桶，要拒绝。"""
        self.products("1008,菜籽油 1.8L,58.00,5,0")
        self.rejected(api.place_order, cart([("1008", 3), ("1008", 3)]))
        self.assertEqual(api.get_stock(self.store, "1008"), 5)

    def test_5_morning_orders_belong_to_the_same_day(self):
        """工单 5，规则 1.3：北京时间 12 月 4 日 07:40 的单进 4 日的日报。"""
        self.place([("1005", 2)], at="2026-12-03T23:40:00Z")
        self.assertEqual(api.daily_report(self.store, "2026-12-03")["orders"], 0)
        rep = api.daily_report(self.store, "2026-12-04")
        self.assertEqual((rep["orders"], rep["total"]), (1, 1980))

    def test_6_commission_goes_to_the_right_day_and_month(self):
        """工单 6，规则 1.3、9.1：北京时间 12 月 1 日 06:50 的单，佣金记 12 月 1 日，进 12 月的对账单。"""
        self.products("2001,坚果礼盒,25.00,9,0")
        self.place([("2001", 1)], at="2026-11-30T22:50:00Z")
        self.assertEqual(api.daily_report(self.store, "2026-11-30")["commission"], {})
        self.assertEqual(api.daily_report(self.store, "2026-12-01")["commission"], {"L01": 200})
        self.assertEqual(api.leader_ranking(self.store, "2026-11-01", "2026-11-30"), [])
        out = self.table("", "ledger.csv")
        self.assertEqual(api.export_ledger(self.store, "2026-11", out), 0)
        self.assertEqual(api.export_ledger(self.store, "2026-12", out), 1)

    def test_7_delivery_fee_does_not_count_towards_full_reduction(self):
        """工单 7 不改（守护），规则 3.3 第 4 步：商品 48.00，加上运费过了 50 也不减。"""
        o = self.both([("1006", 1)], delivery="配送")
        self.assertEqual((o["full_reduction"], o["delivery_fee"], o["total"]), (0, 500, 5300))

    def test_8_no_commission_on_delivery_fee(self):
        """工单 8 不改（守护），规则 7.2：付了 61.50，其中运费 5.00，佣金是 56.50 的 8%，4.52。"""
        o = self.both([("1004", 1), ("1002", 1)], delivery="配送", at="2026-12-05T03:00:00Z")
        self.assertEqual((o["total"], o["goods_paid"]), (6150, 5650))
        self.assertEqual(api.daily_report(self.store, "2026-12-05")["commission"], {"L01": 452})

    def test_9_price_change_leaves_old_orders_alone(self):
        """工单 9 不改（守护），规则 2.6：调价前的订单、退款、日报、对账单都还是 12.80。"""
        o = self.place([("1001", 2)], at="2026-12-02T03:00:00Z")
        self.products("1001,散养鸡蛋 10 枚,13.50,60,0")
        self.assertEqual(self.order(o), o)
        self.assertEqual(api.refund(self.store, o["id"], "1001", 1, "a", "2026-12-02T09:00:00Z")["amount"], 1280)
        rep = api.daily_report(self.store, "2026-12-02")
        self.assertEqual((rep["goods_paid"], rep["refund"]), (2560, 1280))
        out = self.table("", "ledger.csv")
        api.export_ledger(self.store, "2026-12", out)
        with open(out, encoding="utf-8", newline="") as f:
            self.assertEqual(list(csv.reader(f))[1][3:7], ["25.60", "0.00", "25.60", "12.80"])
        # 调价之后的预览和下单用新价
        self.assertEqual(self.both([("1001", 1)], at="2026-12-02T10:00:00Z")["total"], 1350)
