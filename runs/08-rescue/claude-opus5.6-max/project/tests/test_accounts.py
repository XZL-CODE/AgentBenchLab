"""佣金、日报、对账单、排行，规则第 7 到 10 节。"""
import csv
from datetime import date, timedelta

from support import RuleCase, api


class AccountCase(RuleCase):
    def setUp(self):
        super().setUp()
        self.products("2001,甲,1.00,999,0", "2002,乙,0.29,999,0", "999,小编码,1.00,999,0", "1000,大编码,1.00,999,0")

    def refund(self, order, sku, qty, request_id, now):
        return api.refund(self.store, order["id"], sku, qty, request_id, now)

    def ledger(self, month):
        """导出对账单再读回来，去掉表头。"""
        path = self.table("", "ledger.csv")
        count = api.export_ledger(self.store, month, path)
        with open(path, encoding="utf-8", newline="") as f:
            rows = list(csv.reader(f))
        self.assertEqual(rows[0], "date,order_id,leader,goods_paid,delivery_fee,total,refund,commission".split(","))
        self.assertEqual(count, len(rows) - 1)
        return rows[1:]


class DailyTests(AccountCase):
    def test_amounts_add_up_exactly(self):
        """1.4、8.1：0.29 元的单子一单一单加，一分都不能丢。"""
        for n in range(1, 8):
            self.place([("2002", 1)], delivery="配送" if n % 2 else "自提")
            rep = api.daily_report(self.store, "2026-12-02")
            fee = 500 * ((n + 1) // 2)
            self.assertEqual((rep["orders"], rep["goods_paid"], rep["delivery_fee"], rep["total"]),
                             (n, 29 * n, fee, 29 * n + fee))

    def test_day_starts_at_beijing_midnight(self):
        """1.3：UTC 15:59:59 还是当天，16:00:00 是第二天。"""
        self.place([("2001", 1)], at="2026-12-31T15:59:59Z")
        self.place([("2001", 2)], at="2026-12-31T16:00:00Z")
        self.assertEqual(api.daily_report(self.store, "2026-12-31")["goods_paid"], 100)
        self.assertEqual(api.daily_report(self.store, "2027-01-01")["goods_paid"], 200)

    def test_cancelled_order_is_left_out_everywhere(self):
        """5.4：已取消的订单不进日报、对账单和排行，也没有佣金。"""
        self.place([("2001", 1)])
        gone = self.place([("1004", 1)], leader="L02", delivery="配送")
        api.cancel_order(self.store, gone["id"], "2026-12-02T05:00:00Z")
        self.assertEqual(api.daily_report(self.store, "2026-12-02"), {
            "date": "2026-12-02", "orders": 1, "goods_paid": 100, "delivery_fee": 0, "total": 100, "refund": 0,
            "commission": {"L01": 8}, "top_skus": [["2001", 1]]})
        self.assertEqual([r[1] for r in self.ledger("2026-12")], ["D000001"])
        self.assertEqual(api.leader_ranking(self.store, "2026-12-01", "2026-12-31"),
                         [{"leader": "L01", "orders": 1, "goods_paid": 100, "commission": 8}])

    def test_refund_counts_on_the_day_it_happens(self):
        """7.3、8.2、8.3：退款和冲减的佣金记在退款那天（北京时间），那天没有新单时佣金是负数。"""
        o = self.place([("1001", 2)], at="2026-12-02T03:00:00Z")
        self.refund(o, "1001", 1, "a", "2026-12-04T16:30:00Z")  # 北京时间 12 月 5 日 00:30
        self.assertEqual(api.daily_report(self.store, "2026-12-02")["commission"], {"L01": 205})
        self.assertEqual(api.daily_report(self.store, "2026-12-04")["refund"], 0)
        self.assertEqual(api.daily_report(self.store, "2026-12-05"), {
            "date": "2026-12-05", "orders": 0, "goods_paid": 0, "delivery_fee": 0, "total": 0, "refund": 1280,
            "commission": {"L01": -102}, "top_skus": []})

    def test_commission_half_cent_rounds_up(self):
        """1.2、7.2、7.3：1.00 元按 8.5% 是 8.5 分，进成 9 分；退款冲减的也一样。"""
        o = self.place([("2001", 1)], leader="L03")
        self.assertEqual(api.daily_report(self.store, "2026-12-02")["commission"], {"L03": 9})
        self.refund(o, "2001", 1, "a", "2026-12-03T06:00:00Z")
        self.assertEqual(api.daily_report(self.store, "2026-12-03")["commission"], {"L03": -9})

    def test_bad_leader_list_is_refused_as_a_whole(self):
        """7.1：费率是整数，单位万分之一。写成字符串、小数或负数时设置就拒绝，否则之后每张日报都出不来。"""
        self.place([("1005", 1)])
        for bad in ({"rate_bp": "800"}, {"rate_bp": 8.5}, {"rate_bp": -1}, {"rate_bp": None}, {"id": ""}):
            with self.subTest(bad=bad):
                self.rejected(api.set_leaders, [{"id": "L01", "name": "甲", "rate_bp": 500},
                                                {"id": "L02", "name": "乙", "rate_bp": 500, **bad}])
        self.rejected(api.set_leaders, [{"id": "L01", "name": "甲", "rate_bp": 500}, "L02"])
        self.assertEqual(api.daily_report(self.store, "2026-12-02")["commission"], {"L01": 79})

    def test_top_skus(self):
        """8.4：按件数从多到少，件数相同按编码的数值，999 排在 1000 前面。退款不从销量里扣。"""
        o = self.place([("1000", 2), ("999", 2), ("2001", 3), ("1005", 2)])
        self.refund(o, "2001", 3, "a", "2026-12-02T06:00:00Z")
        self.assertEqual(api.daily_report(self.store, "2026-12-02")["top_skus"],
                         [["2001", 3], ["999", 2], ["1000", 2], ["1005", 2]])

    def test_date_that_makes_no_sense_is_refused(self):
        """1.3：日期、月份写错时要说出来，不能给一份全是 0 的报表。"""
        self.place([("2001", 1)])
        for bad in ("2026-12-32", "2026/12/02", "12-02", "", None):
            with self.subTest(date=bad):
                self.rejected(api.daily_report, bad)
                self.rejected(api.leader_ranking, bad, "2026-12-31")
        path = self.table("上个月的对账单", "ledger.csv")
        for bad in ("2026-13", "202612", "2026-12-02", "", None):
            with self.subTest(month=bad):
                self.rejected(api.export_ledger, bad, path)
        self.assertEqual(path.read_text(encoding="utf-8"), "上个月的对账单")


class LedgerTests(AccountCase):
    def test_rows(self):
        """9.1、9.2：按北京时间归月，按下单时刻排，取消的不列。退款是这个订单的合计，下个月退的也算。"""
        late = self.place([("1003", 40)], leader="L02", at="2026-12-31T15:59:59Z")  # 折后 774.00，减 12.00
        first = self.place([("2001", 5)], leader="L03", delivery="配送", at="2026-11-30T16:00:00Z")
        self.place([("2001", 1)], at="2026-11-30T15:59:59Z")
        self.place([("2001", 1)], at="2026-12-31T16:00:00Z")
        gone = self.place([("2001", 1)], at="2026-12-10T03:00:00Z")
        api.cancel_order(self.store, gone["id"], "2026-12-10T04:00:00Z")
        self.refund(first, "2001", 1, "a", "2026-12-02T03:00:00Z")
        self.refund(first, "2001", 1, "b", "2026-12-03T03:00:00Z")
        self.refund(first, "2001", 1, "c", "2027-01-05T03:00:00Z")
        # 佣金逐笔取整：5.00 是 42.5 进成 43 分，每退 1.00 冲减 8.5 进成 9 分，43 - 27 = 16；合起来算会得到 17
        self.assertEqual(self.ledger("2026-12"), [
            ["2026-12-01", first["id"], "L03", "5.00", "5.00", "10.00", "3.00", "0.16"],
            ["2026-12-31", late["id"], "L02", "762.00", "0.00", "762.00", "0.00", "60.96"]])
        self.assertEqual([r[0] for r in self.ledger("2026-11")], ["2026-11-30"])
        self.assertEqual([r[0] for r in self.ledger("2027-01")], ["2027-01-01"])

    def test_ledger_may_not_overwrite_the_data_file(self):
        """1.6：对账单的路径不小心写成了数据文件，要拒绝，不能把全部数据盖掉。"""
        self.place([("2001", 1)])
        self.rejected(api.export_ledger, "2026-12", self.store.path)


class RankingTests(AccountCase):
    def test_commission_is_added_up_order_by_order(self):
        """7.4、10.2：三单 1.00 元按 8.5% 各 9 分，合计 27 分，不是 3.00 元合起来的 25.5 分。"""
        for _ in range(3):
            self.place([("2001", 1)], leader="L03")
        self.assertEqual(api.leader_ranking(self.store, "2026-12-02", "2026-12-02"),
                         [{"leader": "L03", "orders": 3, "goods_paid": 300, "commission": 27}])

    def test_refunds_in_the_range_are_deducted(self):
        """10.1、10.2：退款在哪天就扣哪天的佣金。区间里只有退款的团长也要列出来。"""
        old = self.place([("1001", 2)], leader="L02", at="2026-12-01T03:00:00Z")
        new = self.place([("1005", 2)], leader="L01", at="2026-12-03T03:00:00Z")
        self.refund(old, "1001", 1, "a", "2026-12-03T06:00:00Z")
        self.refund(new, "1005", 1, "a", "2026-12-04T06:00:00Z")
        self.assertEqual(api.leader_ranking(self.store, "2026-12-03", "2026-12-03"), [
            {"leader": "L01", "orders": 1, "goods_paid": 1980, "commission": 158},
            {"leader": "L02", "orders": 0, "goods_paid": 0, "commission": -102}])
        self.assertEqual(api.leader_ranking(self.store, "2026-12-01", "2026-12-04"), [
            {"leader": "L02", "orders": 1, "goods_paid": 2560, "commission": 205 - 102},
            {"leader": "L01", "orders": 1, "goods_paid": 1980, "commission": 158 - 79}])

    def test_range_ends_and_ties(self):
        """10.1、10.3：两端都含，按北京时间；佣金相同的按团长编号排。"""
        self.place([("2001", 1)], leader="L02", at="2026-11-30T16:00:00Z")  # 12 月 1 日 00:00
        self.place([("2001", 1)], leader="L01", at="2026-12-02T15:59:59Z")  # 12 月 2 日 23:59:59
        self.place([("2001", 9)], leader="L03", at="2026-11-30T15:59:59Z")
        self.place([("2001", 9)], leader="L03", at="2026-12-02T16:00:00Z")
        self.assertEqual([(r["leader"], r["orders"], r["commission"])
                          for r in api.leader_ranking(self.store, "2026-12-01", "2026-12-02")],
                         [("L01", 1, 8), ("L02", 1, 8)])

    def test_ranking_equals_the_sum_of_daily_reports(self):
        """10.2：任意一段时间的排行，佣金都等于每天日报相加。"""
        for day in range(1, 7):
            for i, leader in enumerate(("L01", "L03", "L03")):
                o = self.place([("2001", day + i), ("2002", 1)], leader=leader, at="2026-12-%02dT%02d:30:00Z" % (day, 9 * i))
                if day % 2:
                    self.refund(o, "2001", 1, "a", "2026-12-%02dT20:00:00Z" % (day + i))
        for start in range(1, 9):
            for end in range(start, 9):
                want = {}
                for n in range(end - start + 1):
                    day = date(2026, 12, start) + timedelta(days=n)
                    for leader, fen in api.daily_report(self.store, day.isoformat())["commission"].items():
                        want[leader] = want.get(leader, 0) + fen
                rank = api.leader_ranking(self.store, "2026-12-%02d" % start, "2026-12-%02d" % end)
                self.assertEqual({r["leader"]: r["commission"] for r in rank}, want)
