"""购物车与算价，规则第 3 节。期望值都是照规则手算的。"""
from support import RuleCase, api, cart


class Half2Tests(RuleCase):
    def test_flag_comes_from_the_product_table(self):
        """3.3 第 2 步：参不参加第二件半价只看商品表的 half2，新商品参加，取消了的就不参加。"""
        self.products("2001,新品酸奶,10.00,99,1", "1003,原味酸奶 4 连杯,25.80,40,0")
        self.assertEqual(self.both([("2001", 2)])["half2"], 500)
        self.assertEqual(self.both([("1003", 2)])["half2"], 0)

    def test_queue_runs_from_expensive_to_cheap_across_products(self):
        """3.3 第 2 步和 3.5。
        排队：30.01、20.00（半价）、20.00、9.99（半价）、9.99，省 10.00 + 4.99。
        满减 5.00 按 14.99 : 15.00 : 30.00 : 30.01 分，是 0.83、0.83、1.67，最后一行拿剩下的 1.67。
        """
        self.products("2001,甲,30.01,99,1", "2002,乙,20.00,99,1", "2003,丙,9.99,99,1", "2004,丁,15.00,99,0")
        o = self.both([("2003", 2), ("2004", 1), ("2002", 2), ("2001", 1)])
        self.assertEqual((o["goods"], o["half2"], o["full_reduction"], o["total"]), (10499, 1499, 500, 8500))
        self.assertEqual([l["paid"] for l in o["lines"]], [1416, 1417, 2833, 2834])

    def test_half_of_an_odd_price_rounds_up(self):
        """1.2、3.3 第 2 步：2.89 的一半 1.445 取 1.45，省 1.44；12.65 的一半取 6.33，省 6.32。"""
        self.products("2001,甲,2.89,99,1", "2002,乙,12.65,99,1")
        self.assertEqual(self.both([("2001", 2)])["half2"], 144)
        self.assertEqual(self.both([("2002", 5)])["half2"], 632 * 2)

    def test_same_price_follows_line_order(self):
        """3.3 第 2 步：单价相同按所在行的先后，后一行的那件半价（守护）。"""
        self.products("1003,甲,10.00,99,1", "1007,乙,10.00,99,1")
        o = self.both([("1007", 1), ("1003", 1)])
        self.assertEqual([(l["sku"], l["paid"]) for l in o["lines"]], [("1007", 1000), ("1003", 500)])


class OrderDiscountTests(RuleCase):
    def test_member_discount_comes_before_full_reduction(self):
        """3.3 第 3、4 步：满减看会员折后的金额。52.00 折后 49.40 不减，105.00 折后 99.75 只减 5 元。"""
        self.products("2001,甲,52.00,99,0", "2002,乙,105.00,99,0")
        o = self.both([("2001", 1)], member=True)
        self.assertEqual((o["member"], o["full_reduction"], o["total"]), (260, 0, 4940))
        o = self.both([("2002", 1)], member=True)
        self.assertEqual((o["member"], o["full_reduction"], o["total"]), (525, 500, 9475))

    def test_member_price_half_cent_rounds_up(self):
        """1.2：折后恰好半分时进一。0.10 -> 0.095 -> 0.10，0.30 -> 0.29，0.70 -> 0.67，9.90 -> 9.41。"""
        for fen, paid in ((10, 10), (30, 29), (50, 48), (70, 67), (990, 941), (1010, 960)):
            with self.subTest(fen=fen):
                self.products("2001,甲,%d.%02d,99,0" % divmod(fen, 100))
                self.assertEqual(self.both([("2001", 1)], member=True)["goods_paid"], paid)

    def test_full_reduction_boundaries(self):
        """3.3 第 4 步：满 50 减 5，满 100 减 12，只取一档，差一分都不行（守护）。"""
        self.products("2001,甲,49.99,99,0", "2002,乙,50.00,99,0", "2003,丙,99.99,99,0", "2004,丁,100.00,99,0")
        got = [self.both([(sku, 1)])["full_reduction"] for sku in ("2001", "2002", "2003", "2004")]
        self.assertEqual(got, [0, 500, 500, 1200])

    def test_delivery_fee_looks_at_goods_paid_after_the_coupon(self):
        """3.3 第 7 步：65.00 满减后 60.00，用 1 元券剩 59.00 免运费，用 5 元券剩 55.00 要收。"""
        self.products("2001,甲,65.00,99,0")
        self.coupon(100)
        o = self.both([("2001", 1)], coupon="C", delivery="配送")
        self.assertEqual((o["goods_paid"], o["delivery_fee"], o["total"]), (5900, 0, 5900))
        self.coupon(500)
        o = self.both([("2001", 1)], coupon="C", delivery="配送")
        self.assertEqual((o["goods_paid"], o["delivery_fee"], o["total"]), (5500, 500, 6000))
        o = self.both([("2001", 1)], coupon="C", delivery="自提")
        self.assertEqual((o["delivery_fee"], o["total"]), (0, 5500))

    def test_discount_split_leaves_the_rest_to_the_last_line(self):
        """3.5：10.00、20.00、21.00 三行减 5.00，分到 0.98、1.96，最后一行拿 2.06（守护）。"""
        self.products("2001,甲,10.00,99,0", "2002,乙,20.00,99,0", "2003,丙,21.00,99,0")
        o = self.both([("2001", 1), ("2002", 1), ("2003", 1)])
        self.assertEqual([l["paid"] for l in o["lines"]], [902, 1804, 1894])


class CouponTests(RuleCase):
    def test_threshold_uses_the_amount_after_full_reduction(self):
        """3.3 第 5 步：52.00 满减后是 47.00，够 47 元的门槛，不够 47.01 的。预览和下单都一样。"""
        self.products("2001,甲,52.00,99,0")
        self.coupon(500, min_spend=4700)
        self.assertEqual(self.both([("2001", 1)], coupon="C")["total"], 4200)
        self.coupon(500, min_spend=4701)
        self.both_rejected(cart([("2001", 1)], coupon="C"))

    def test_coupon_never_goes_below_zero(self):
        """3.3 第 5 步：20 元券买 9.90 的东西只抵 9.90；配送的运费照收。"""
        self.coupon(2000)
        o = self.both([("1005", 1)], coupon="C")
        self.assertEqual((o["coupon"], o["goods_paid"], o["total"]), (990, 0, 0))
        o = self.both([("1005", 1)], coupon="C", delivery="配送")
        self.assertEqual((o["coupon"], o["goods_paid"], o["delivery_fee"], o["total"]), (990, 0, 500, 500))

    def test_expiry_date_without_leading_zero(self):
        """3.4：到期日写成 2026-12-9 或 2026-9-30 都按日期理解。"""
        for expires, last, after in (("2026-12-9", "2026-12-09", "2026-12-10"),
                                     ("2026-12-09", "2026-12-09", "2026-12-10"),
                                     ("2026-9-30", "2026-09-30", "2026-10-01"),
                                     ("2027-1-5", "2026-12-31", "2027-01-06")):
            with self.subTest(expires=expires):
                self.coupon(100, expires=expires)
                self.assertEqual(self.both([("1005", 1)], coupon="C", at=last + "T03:00:00Z")["coupon"], 100)
                self.both_rejected(cart([("1005", 1)], coupon="C", at=after + "T03:00:00Z"))

    def test_expiry_follows_beijing_time(self):
        """3.4：到期日 12 月 9 日，北京时间当天 23:59:59 还能用，过了零点就不行。"""
        self.coupon(100, expires="2026-12-09")
        self.assertEqual(self.both([("1005", 1)], coupon="C", at="2026-12-09T15:59:59Z")["coupon"], 100)
        self.both_rejected(cart([("1005", 1)], coupon="C", at="2026-12-09T16:00:00Z"))

    def test_unusable_coupon_is_never_ignored(self):
        """3.3 第 5 步：券不存在时预览和下单都要拒绝（守护预览）。"""
        self.both_rejected(cart([("1005", 1)], coupon="没有这张"))

    def test_bad_coupon_list_is_refused_as_a_whole(self):
        """1.1、3.4：面额、门槛不是整数分，或到期日认不出来的，设置时就拒绝，原来的券不动。"""
        good = {"code": "A", "amount": 100, "min_spend": 0, "expires": "2026-12-31"}
        for change in ({"amount": "100"}, {"amount": -100}, {"amount": 1.5}, {"min_spend": None},
                       {"expires": "年底"}, {"expires": "2026-12-32"}, {"expires": None}, {"code": ""}):
            with self.subTest(change=change):
                self.rejected(api.set_coupons, [good, {**good, "code": "B", **change}])
        self.rejected(api.set_coupons, good)  # 忘了写成列表
        self.rejected(api.set_coupons, [good, None])
        self.assertEqual(self.both([("1003", 2)], coupon="XINREN5")["coupon"], 500)


class CartTests(RuleCase):
    def test_same_product_is_merged_into_the_first_line(self):
        """3.2：数量相加，位置取第一次出现的位置，预览和订单里都是合并后的行。"""
        o = self.both([("1005", 1), ("1001", 2), ("1005", 3)])
        self.assertEqual([(l["sku"], l["qty"]) for l in o["lines"]], [("1005", 4), ("1001", 2)])
        self.assertEqual(o["goods"], 990 * 4 + 1280 * 2)

    def test_quantity_must_be_a_positive_integer(self):
        """3.1：0、负数、小数、字符串都拒绝，预览和下单一样。加起来是正数也不行，要逐行看。"""
        for qty in (0, -1, 1.5, 2.0, "2", None, True, [1]):
            with self.subTest(qty=qty):
                self.both_rejected(cart([("1005", qty)]))
                self.both_rejected(cart([("1005", 3), ("1005", qty)]))

    def test_member_flag_must_be_a_boolean(self):
        """第 3 节「是否会员」：写成字符串 "false" 的不能当成会员打折，拒绝。没写的算非会员。"""
        for member in ("false", "否", "0", "true", "", 2, []):
            with self.subTest(member=member):
                self.both_rejected(cart([("1002", 1)], member=member))
        self.assertEqual([self.both([("1002", 1)], member=m)["member"] for m in (True, False, None)], [82, 0, 0])

    def test_unknown_product(self):
        """3.1：编码必须存在。"""
        for sku in ("9999", "", None, 1001, ["1001"]):
            with self.subTest(sku=sku):
                self.both_rejected(cart([("1005", 1), (sku, 1)]))

    def test_malformed_cart_is_a_rejection_not_a_crash(self):
        """第 3 节开头：购物车要有商品行、取货方式和下单时刻。README：被拒绝的操作抛 ValueError。"""
        good = cart([("1005", 1)])
        bad = [{**good, "lines": x} for x in (None, [], {}, "1005", ["1005"], [None], [{"sku": "1005"}], [{"qty": 1}])]
        bad += [{k: v for k, v in good.items() if k != missing} for missing in ("lines", "delivery", "now")]
        bad += [None, [], "购物车", {**good, "delivery": "快递"}]
        for c in bad:
            with self.subTest(cart=c):
                self.both_rejected(c)

    def test_badly_written_time(self):
        """1.3：时刻只认 2026-12-03T23:40:00Z 这一种写法。写得不对的单子归不了日，不能收。"""
        for now in ("", "2026-12-03", "2026-12-03 23:40:00", "2026-12-03T23:40:00", "2026-12-03T23:40:00+08:00",
                    "2026-12-3T23:40:00Z", "2026-13-03T23:40:00Z", "2026-12-03T24:40:00Z",
                    "9999-12-31T23:00:00Z", 1796341200, None):
            with self.subTest(now=now):
                self.both_rejected(cart([("1005", 1)], at=now))

    def test_preview_ignores_stock_and_leader(self):
        """3.6：预览不检查库存和团长，也不改任何数据（守护）。"""
        before = self.snapshot()
        p = api.preview(self.store, cart([("1005", 5000)], leader="L99"))
        self.assertEqual(p["goods"], 990 * 5000)
        self.assertEqual(self.snapshot(), before)
