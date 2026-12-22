"""门店参数，规则第 12 节：两家店共用一套代码，各用各的满减、会员折扣和运费。写死的期望值都是照规则手算的。"""
from copy import deepcopy
from fractions import Fraction
from itertools import permutations
import json
from pathlib import Path
import random
from unittest import mock

from support import MONEY, ROOT, RuleCase, api, cart
import test_cli
import test_reconcile
from test_reconcile import COUPONS, rounded
from test_store import half_dump

OLD = {"full_reduction": [[10000, 1200], [5000, 500]], "member_percent": 95,
       "delivery_fee": 500, "free_delivery_from": 5900}
HEXI = {"full_reduction": [[15000, 2000], [8000, 1000], [4000, 300]], "member_percent": 92,
        "delivery_fee": 600, "free_delivery_from": 7900}
NOW = "2026-12-02T06:00:00Z"


class StoreRulesCase(RuleCase):
    def open_shop(self, name, rules=None):
        """在同一个目录里再开一家店，用演示的商品、券和团长。不给 rules 就不设置参数。"""
        store = api.open_store(Path(self.store.path).with_name(name))
        api.import_products(store, ROOT / "data" / "products.csv")
        api.set_coupons(store, json.loads((ROOT / "data" / "coupons.json").read_text(encoding="utf-8")))
        api.set_leaders(store, json.loads((ROOT / "data" / "leaders.json").read_text(encoding="utf-8")))
        if rules:
            api.set_rules(store, rules)
        return store

    def rules(self, **changes):
        """在河西店参数的基础上改几项，设给当前这家店。"""
        api.set_rules(self.store, {**HEXI, **changes})


class SettingTests(StoreRulesCase):
    def test_store_without_rules_uses_the_old_ones(self):
        """12.1：没有设置过的返回老店的参数。只是读一下，不改动、也不新建数据文件。"""
        before = self.snapshot()
        self.assertEqual(api.get_rules(self.store), OLD)
        self.assertEqual(self.snapshot(), before)
        new = Path(self.store.path).with_name("new.json")
        self.assertEqual(api.get_rules(api.open_store(new)), OLD)
        self.assertFalse(new.exists())

    def test_get_returns_what_was_set(self):
        """12.2、12.3：设的是什么返回的就是什么，重新打开也一样。0、100 和一档都没有是允许的，再设一次就整体换掉。"""
        nothing = {"full_reduction": [], "member_percent": 0, "delivery_fee": 0, "free_delivery_from": 0}
        for rules in (HEXI, nothing, {**OLD, "member_percent": 100, "full_reduction": [[0, 0], [100, 1], [50, 2], [9, 3]]}, OLD):
            with self.subTest(rules=rules):
                api.set_rules(self.store, rules)
                self.assertEqual(api.get_rules(self.store), rules)
                self.assertEqual(api.get_rules(api.open_store(self.store.path)), rules)

    def test_bad_rules_are_refused_as_a_whole(self):
        """12.2、12.3：缺项、多项、类型或结构不对、金额为负、折扣不在 0 到 100，都拒绝，原来的参数和数据文件不变。"""
        bad = [None, [], [HEXI], "rules", 92, {}, {**HEXI, "half2": 0}, {**HEXI, 1: 2}]
        bad += [{k: v for k, v in HEXI.items() if k != missing} for missing in HEXI]
        bad += [{**HEXI, key: value} for key in ("delivery_fee", "free_delivery_from")
                for value in (-1, 6.0, "600", None, True, [600])]
        bad += [{**HEXI, "member_percent": value} for value in (-1, 101, 92.0, 92.5, 0.92, "92", None, True, [92])]
        bad += [{**HEXI, "full_reduction": value} for value in (
            None, 300, "满 40 减 3", {"4000": 300}, [4000, 300], ["40"], [None], [[]], [[4000]], [[4000, 300, 0]],
            [{"need": 4000, "cut": 300}], [[4000, -1]], [[-1, 300]], [[4000.0, 300]], [[4000, 3.5]], [["4000", 300]],
            [[4000, None]], [[4000, True]], [[8000, 1000], [4000, "300"]])]
        for now in (OLD, HEXI):  # 先在没有设置过的店上试，再在设置过的店上试
            if now is HEXI:
                api.set_rules(self.store, HEXI)
            for rules in bad:
                with self.subTest(rules=rules):
                    self.rejected(api.set_rules, rules)
                    self.assertEqual(api.get_rules(self.store), now)

    def test_failed_save_keeps_the_old_rules(self):
        """1.5、1.6：保存到一半失败，内存和文件里都还是原来的参数。"""
        self.rules()
        with mock.patch("json.dump", half_dump), self.assertRaises(OSError):
            api.set_rules(self.store, OLD)
        self.assertEqual(api.get_rules(self.store), HEXI)
        self.assertEqual(api.get_rules(api.open_store(self.store.path)), HEXI)

    def test_callers_hold_copies_only(self):
        """12.5：调用方改自己手里的参数，不影响这家店，不影响用同一份参数设置的店，也不影响默认值。"""
        mine, twin = deepcopy(HEXI), self.open_shop("twin.json")
        api.set_rules(self.store, mine)
        api.set_rules(twin, mine)
        for rules in (mine, api.get_rules(self.store)):
            rules["full_reduction"][0][1] = 0
            rules["full_reduction"].append([1, 1])
            rules["member_percent"] = 1
        self.assertEqual([api.get_rules(self.store), api.get_rules(twin)], [HEXI, HEXI])
        unset = self.open_shop("unset.json")
        rules = api.get_rules(unset)
        rules["full_reduction"][0][1] = 0
        rules["full_reduction"].clear()
        rules["delivery_fee"] = 0
        self.assertEqual([api.get_rules(unset), api.get_rules(self.open_shop("another.json"))], [OLD, OLD])


class PricingTests(StoreRulesCase):
    def setUp(self):
        super().setUp()
        self.rules()

    def goods(self, *prices):
        """导入几个商品，编码从 2001 起，单价（元）依次是 prices。"""
        self.products(*("%d,商品,%s,999,0" % (2001 + i, price) for i, price in enumerate(prices)))

    def reductions(self, count):
        return [self.both([(str(2001 + i), 1)])["full_reduction"] for i in range(count)]

    def test_every_step_with_both_sets_of_rules(self):
        """3.3、3.5：酸奶 25.80、吐司 12.60（半价省 6.30）、大米 45.00，会员，配送，5 元券，两套参数各算一遍。
        河西店：77.10 的 92 折是 70.932，省 6.17；满 40 减 3；券后 62.93，不到 79 收 6 元；14.17 按 25.80 : 6.30 : 45.00 分。
        老店：77.10 的 95 折是 73.245，省 3.85；满 50 减 5；券后 63.25，过了 59 免运费；13.85 按同样的比例分。
        """
        for rules, money, paid in ((HEXI, (8340, 630, 617, 300, 500, 6293, 600, 6893), [2106, 514, 3673]),
                                   (OLD, (8340, 630, 385, 500, 500, 6325, 0, 6325), [2117, 517, 3691])):
            with self.subTest(rules=rules):
                api.set_rules(self.store, rules)
                o = self.both([("1003", 1), ("1007", 1), ("1004", 1)], member=True, coupon="XINREN5", delivery="配送")
                self.assertEqual(tuple(o[k] for k in MONEY), money)
                self.assertEqual([l["paid"] for l in o["lines"]], paid)

    def test_full_reduction_boundaries(self):
        """3.3 第 4 步：河西店满 40、80、150 各减 3、10、20，差一分都不行，只取一档。"""
        self.goods("39.99", "40.00", "79.99", "80.00", "149.99", "150.00")
        self.assertEqual(self.reductions(6), [0, 300, 300, 1000, 1000, 2000])

    def test_member_discount_comes_first(self):
        """3.3 第 3、4 步：先打 92 折再看满减。43.47 折后 39.99 不减，43.48 折后 40.00 减 3。"""
        self.goods("43.47", "43.48")
        got = [self.both([(sku, 1)], member=True) for sku in ("2001", "2002")]
        self.assertEqual([(o["member"], o["full_reduction"], o["total"]) for o in got], [(348, 0, 3999), (348, 300, 3700)])

    def test_member_price_half_cent_rounds_up(self):
        """1.2：换了折扣也是恰好半分进一。0.10 的 85 折是 8.5 分，收 0.09。0 折不要钱，100 就是不打折。"""
        self.goods("0.10")
        for percent, paid in ((85, 9), (0, 0), (100, 10)):
            with self.subTest(percent=percent):
                self.rules(member_percent=percent)
                self.assertEqual(self.both([("2001", 1)], member=True)["goods_paid"], paid)
                self.assertEqual(self.both([("2001", 1)], member=False)["goods_paid"], 10)

    def test_delivery_fee_boundaries(self):
        """3.3 第 7 步：河西店看满减之后的商品实付，78.99 收 6 元，79.00 免。自提不收。门槛是 0 就一律免。"""
        self.goods("88.99", "89.00")
        got = [self.both([(sku, 1)], delivery="配送") for sku in ("2001", "2002")]
        self.assertEqual([(o["goods_paid"], o["delivery_fee"], o["total"]) for o in got],
                         [(7899, 600, 8499), (7900, 0, 7900)])
        self.assertEqual(self.both([("2001", 1)], delivery="自提")["delivery_fee"], 0)
        self.rules(free_delivery_from=0)
        self.assertEqual(self.both([("1005", 1)], delivery="配送")["delivery_fee"], 0)

    def test_coupon_threshold_follows_the_store(self):
        """3.3 第 5 步：大米加牛奶的会员单，满 80 的券在老店能用（83.35），在河西店不能（75.56），预览和下单都要拒绝。"""
        c = dict(lines=[("1004", 1), ("1006", 1)], member=True, coupon="MAN80J10")
        self.both_rejected(cart(**c))
        api.set_rules(self.store, OLD)
        self.assertEqual(self.both(**c)["goods_paid"], 7335)

    def test_tiers_may_be_written_in_any_order(self):
        """12.2：几档怎么排都一样。"""
        self.goods("39.99", "40.00", "80.00", "150.00")
        for tiers in permutations(HEXI["full_reduction"]):
            with self.subTest(tiers=tiers):
                self.rules(full_reduction=list(tiers))
                self.assertEqual(self.reductions(4), [0, 300, 1000, 2000])

    def test_highest_threshold_wins(self):
        """3.3 第 4 步、12.2：取的是门槛最高的一档，不是减得最多的一档。门槛相同时取减额大的，和书写顺序无关。"""
        self.goods("99.99", "100.00")
        for tiers in ([[5000, 1200], [10000, 500]], [[10000, 500], [5000, 1200]]):
            self.rules(full_reduction=tiers)
            self.assertEqual(self.reductions(2), [1200, 500])
        for tiers in ([[5000, 300], [5000, 500]], [[5000, 500], [5000, 300]]):
            self.rules(full_reduction=tiers)
            self.assertEqual(self.reductions(1), [500])

    def test_no_tiers_means_no_reduction(self):
        """12.2：一档都没有就不满减。"""
        self.goods("999.00")
        self.rules(full_reduction=[])
        self.assertEqual(self.reductions(1), [0])

    def test_reduction_never_goes_below_zero(self):
        """3.3 第 4 步：减额比商品金额大时最多减到 0，实付和行实付都不能变成负数，配送的运费照收。"""
        self.rules(full_reduction=[[0, 2000]])
        o = self.both([("1005", 1), ("1007", 1)], delivery="配送")  # 9.90 和 12.60，一共 22.50
        self.assertEqual((o["full_reduction"], o["goods_paid"], o["total"]), (2000, 250, 850))
        o = self.both([("1007", 1)], delivery="配送")
        self.assertEqual((o["full_reduction"], o["goods_paid"], o["total"]), (1260, 0, 600))
        self.assertEqual([l["paid"] for l in o["lines"]], [0])


class OnlyLaterOrdersTests(StoreRulesCase):
    def books(self, store):
        """账上看得到的全部东西：订单、日报、对账单、排行、小票。"""
        path = self.table("", "ledger.csv")
        api.export_ledger(store, "2026-12", path)
        orders = api.list_orders(store)
        return (orders, [api.daily_report(store, "2026-12-0%d" % day) for day in range(1, 5)], path.read_bytes(),
                api.leader_ranking(store, "2026-12-01", "2026-12-31"), [api.receipt(store, o["id"]) for o in orders])

    def test_orders_placed_before_the_change(self):
        """12.4：和一家从来没有改过参数的店并排做同样的事。改参数前下的单，金额、之后的退款和取消、各种报表都一模一样。"""
        changed, control = self.store, self.open_shop("control.json")
        for store in (changed, control):
            for c in (cart([("1001", 4)], delivery="配送"), cart([("1002", 1)], member=True, leader="L03"),
                      cart([("1004", 1), ("1006", 1)], member=True, delivery="配送", leader="L02")):
                api.place_order(store, c)
        before = self.books(control)
        self.assertEqual([(o["goods_paid"], o["delivery_fee"]) for o in before[0]], [(4620, 500), (1568, 0), (8335, 0)])
        api.set_rules(changed, HEXI)
        self.assertEqual(self.books(changed), before)
        for store in (changed, control):
            self.assertEqual(api.refund(store, "D000001", "1001", 1, "a", NOW)["amount"], 1155)
            self.assertEqual(api.refund(store, "D000001", "1001", 3, "b", "2026-12-03T06:00:00Z")["amount"], 3465)
            api.cancel_order(store, "D000002", NOW)
        self.assertEqual(self.books(changed), self.books(control))
        self.assertEqual(self.books(api.open_store(changed.path)), self.books(control))  # 重新打开也一样

    def test_the_same_day_adds_up_across_the_change(self):
        """8.1、12.4：同一天里改了参数，前后的单各按各的算，日报是两单相加。改回去也只影响再之后的单。"""
        eggs = dict(lines=[("1001", 4)], delivery="配送")  # 51.20，老店减 5 收 5，河西店减 3 收 6
        got = []
        for rules in (OLD, HEXI, OLD):
            api.set_rules(self.store, rules)
            got.append(self.both(**eggs))
        self.assertEqual([(o["goods_paid"], o["delivery_fee"]) for o in got], [(4620, 500), (4820, 600), (4620, 500)])
        rep = api.daily_report(self.store, "2026-12-02")
        self.assertEqual((rep["orders"], rep["goods_paid"], rep["delivery_fee"], rep["total"]), (3, 14060, 1600, 15660))
        self.assertEqual(rep["commission"], {"L01": 370 + 386 + 370})

    def test_the_moment_of_setting_counts_not_the_time_in_the_cart(self):
        """12.4：先后按系统收到的算。改了参数之后才补录的单，下单时刻写得再早也按新参数。"""
        self.rules()
        self.assertEqual(self.both([("1001", 4)], at="2026-11-01T03:00:00Z")["full_reduction"], 300)


class TwoStoresTests(StoreRulesCase):
    def setUp(self):
        super().setUp()
        self.hexi = self.open_shop("hexi.json", HEXI)

    def test_same_cart_in_both_stores(self):
        """12.5、12.6：两家店同时开着，同一份购物车各算各的，先问哪家都一样。"""
        c = cart([("1004", 1), ("1006", 1)], member=True, delivery="配送")
        want = {self.store: (465, 500, 8335, 0, 8335), self.hexi: (744, 1000, 7556, 600, 8156)}
        for store in (self.store, self.hexi, self.hexi, self.store):
            p, o = api.preview(store, c), api.place_order(store, c)
            for got in (p, o):
                self.assertEqual(tuple(got[k] for k in ("member", "full_reduction", "goods_paid", "delivery_fee", "total")),
                                 want[store])
        self.assertEqual([api.get_stock(s, "1004") for s in want], [28, 28])

    def test_same_order_number_and_request_id(self):
        """6.6、12.5：两家店都有 D000001，售后又用了同一个请求号，各退各的钱，各还各的库存。"""
        c = cart([("1001", 4)])
        for store, paid in ((self.store, 4620), (self.hexi, 4820)):
            o = api.place_order(store, c)
            self.assertEqual((o["id"], o["goods_paid"]), ("D000001", paid))
        for _ in range(2):  # 第二遍是超时重试
            got = [api.refund(s, "D000001", "1001", 1, "a", NOW)["amount"] for s in (self.store, self.hexi)]
            self.assertEqual(got, [1155, 1205])
        api.refund(self.hexi, "D000001", "1001", 3, "b", NOW)
        self.assertEqual([api.get_stock(s, "1001") for s in (self.store, self.hexi)], [57, 60])
        self.assertEqual([len(api.get_order(s, "D000001")["refunds"]) for s in (self.store, self.hexi)], [1, 2])

    def test_ledger_may_not_overwrite_the_other_store(self):
        """1.6、12.5：老店的对账单误写到河西店的数据文件上，要拒绝，不能把另一家店的数据盖掉。上个月的对账单可以盖。"""
        for store in (self.store, self.hexi):
            api.place_order(store, cart([("1001", 1)]))
        before = Path(self.hexi.path).read_bytes()
        self.rejected(api.export_ledger, "2026-12", self.hexi.path)
        self.assertEqual(Path(self.hexi.path).read_bytes(), before)
        path = self.table("", "ledger.csv")
        for store in (self.store, self.hexi):
            self.assertEqual(api.export_ledger(store, "2026-12", path), 1)


class RuleBook(test_reconcile.Book):
    """参数可以换的参照账本。照 3.3、3.5 的文字另写一遍，参数取自 self.rules，其余沿用 Book。"""

    def __init__(self, rules):
        super().__init__()
        self.rules = rules

    def quote(self, c):
        """和 Book.quote 一样，返回 (各项金额, 各行)；券不能用时返回 None。"""
        count = {}
        for item in c["lines"]:
            count[item["sku"]] = count.get(item["sku"], 0) + item["qty"]
        lines = [{"sku": sku, "qty": qty, "price": self.products[sku]["price"]} for sku, qty in count.items()]
        queue = sorted((-l["price"], row) for row, l in enumerate(lines)
                       if self.products[l["sku"]]["half2"] for _ in range(l["qty"]))
        half = [row for _, row in queue][1::2]  # 第 2、4、6…位的半价，记着它们各在哪一行
        for row, l in enumerate(lines):
            l["after"] = l["price"] * l["qty"] - half.count(row) * (l["price"] - rounded(Fraction(l["price"], 2)))
        goods, base = sum(l["price"] * l["qty"] for l in lines), sum(l["after"] for l in lines)

        folded = rounded(Fraction(base * self.rules["member_percent"], 100)) if c["member"] else base
        highest, reduction = -1, 0
        for need, cut in self.rules["full_reduction"]:
            if highest < need <= folded:
                highest, reduction = need, min(cut, folded)
        amount, off = folded - reduction, 0
        if c["coupon"]:
            coupon = next(x for x in COUPONS if x["code"] == c["coupon"])
            year, month, day = map(int, coupon["expires"].split("-"))
            last = self.day("%04d-%02d-%02dT03:00:00Z" % (year, month, day))
            if self.day(c["now"]) > last or amount < coupon["min_spend"]:
                return None
            off = min(coupon["amount"], amount)
        paid = amount - off
        fee = self.rules["delivery_fee"] if c["delivery"] == "配送" and paid < self.rules["free_delivery_from"] else 0
        rest = base - paid
        for l in lines[:-1]:
            share = rounded(Fraction((base - paid) * l["after"], base)) if base else 0
            l["paid"], rest = l["after"] - share, rest - share
        lines[-1]["paid"] = lines[-1]["after"] - rest
        return dict(zip(MONEY, (goods, goods - base, base - folded, reduction, off, paid, fee, paid + fee))), lines


@mock.patch("os.fsync", lambda fd: None)  # 要存上千次，不必每次都等磁盘；保存中途失败、断掉另有用例
class TwoStoresReconcileTests(test_reconcile.ReconcileTests):
    """两家店的随机生意在同一个进程里交替着做。老店从不设置参数，用 test_reconcile 里写死老数字的 Book 核对。"""
    test_random_business = None  # 这一条在 test_reconcile 里跑，不重复

    def random_rules(self, rng):
        """随便一套合规的参数。档数和书写顺序不定，减额可以比门槛还大。"""
        return {"full_reduction": [[need, rng.randrange(3000)] for need in rng.sample(range(0, 20001, 500), rng.randint(0, 4))],
                "member_percent": rng.randint(0, 100), "delivery_fee": rng.randrange(1000),
                "free_delivery_from": rng.randrange(15000)}

    def business(self, seed, rules=None, steps=100):
        """一家店的生意，每做一步停一下，好和另一家店轮着来。给了 rules 就先设上，之后每 10 步再换一套。

        做完返回 (数据文件, 下成了几单)。
        """
        self.setUp()
        store, rng = self.store, random.Random(seed)
        book = RuleBook(rules) if rules else test_reconcile.Book()
        if rules:
            api.set_rules(store, rules)
        self.import_table(book, rng)
        actions = [self.place_one] * 14 + [self.place_many] * 2 + [self.cancel_one] * 2 + [self.refund_one] * 6
        for step in range(1, steps + 1):
            yield
            self.store = store  # 停着的时候轮到了另一家店
            if rules and step % 10 == 0:
                book.rules = self.random_rules(rng)
                api.set_rules(store, book.rules)
            (rng.choice(actions) if book.orders else self.place_one)(book, rng)
        for reopened in (False, True):
            yield
            self.store = api.open_store(store.path) if reopened else store
            self.check_books(book, rng)
            self.assertEqual(api.get_rules(self.store), rules and book.rules or OLD)
        return Path(store.path).read_bytes(), len(book.orders)

    def take_turns(self, *shops):
        """几家店轮流各做一步，直到都做完。返回各家的结果。"""
        done = {}
        while len(done) < len(shops):
            for shop in shops:
                if shop not in done:
                    try:
                        next(shop)
                    except StopIteration as end:
                        done[shop] = end.value
        return [done[shop] for shop in shops]

    def test_random_business_in_turns(self):
        """1.4、12.4、12.5：四组随机种子，每家店的每一单和全部报表都和自己的参照账本一分不差。"""
        placed = [0, 0]
        for seed in (11, 12, 13, 14):
            with self.subTest(seed=seed):
                results = self.take_turns(self.business(seed), self.business(seed + 100, HEXI))
                placed = [n + orders for n, (_, orders) in zip(placed, results)]
        self.assertGreater(min(placed), 120)

    def test_taking_turns_changes_nothing(self):
        """12.5：两家店交替着做，和每家店单独从头做到尾，最后的数据文件一个字节都不差。"""
        together = self.take_turns(self.business(21), self.business(121, HEXI))
        alone = [self.take_turns(shop)[0] for shop in (self.business(21), self.business(121, HEXI))]
        self.assertEqual(together, alone)

    def test_random_rules_against_the_reference_book(self):
        """3.3、12.2：随机的 60 套参数，每套预览 30 份随机购物车，每一项金额都和参照账本相同，也不会算出负数。"""
        rng, book = random.Random(6), RuleBook(OLD)
        for _ in range(60):
            self.import_table(book, rng)
            book.rules = self.random_rules(rng)
            api.set_rules(self.store, book.rules)
            for _ in range(30):
                c = self.random_cart(book, rng)
                quote = book.quote(c)
                if quote is None:
                    self.assertRaises(ValueError, api.preview, self.store, c)
                    continue
                got = api.preview(self.store, c)
                self.assertEqual({k: got[k] for k in MONEY}, quote[0])
                self.assertGreaterEqual(min(quote[0].values()), 0)

    def test_both_reference_books_agree(self):
        """两本参照账本是分开写的，用老店的参数时要得出同样的结果，否则上面那条说明不了问题。"""
        rng, old, new = random.Random(5), test_reconcile.Book(), RuleBook(OLD)
        for _ in range(20):
            self.import_table(old, rng)
            new.products = old.products
            for _ in range(50):
                c = self.random_cart(old, rng)
                self.assertEqual(new.quote(c), old.quote(c))


class CommandLineTests(StoreRulesCase):
    # 跑命令行的小工具和 test_cli 用同一份
    cli, ok, refused = test_cli.CommandLineTests.cli, test_cli.CommandLineTests.ok, test_cli.CommandLineTests.refused

    def test_set_rules(self):
        """12.1、README：data/rules_hexi.json 就是河西店的参数，设上之后预览和下单都按它算，之前的单不变。"""
        path = self.table(json.dumps(cart([("1004", 1), ("1006", 1)], member=True, delivery="配送")), "cart.json")
        before = self.ok("order", path)
        self.assertEqual(self.ok("set-rules", ROOT / "data" / "rules_hexi.json"), {"ok": True})
        self.assertEqual(api.get_rules(api.open_store(self.store.path)), HEXI)
        self.assertEqual([before["total"], self.ok("preview", path)["total"], self.ok("order", path)["total"]], [8335, 8156, 8156])
        self.assertEqual(self.ok("show", before["id"]), before)

    def test_refused(self):
        """12.3、README：写得不对时退出码 1、一行原因，数据文件不变。"""
        self.assertIn("free_delivery_from", self.refused(
            "set-rules", self.table(json.dumps({k: v for k, v in HEXI.items() if k != "free_delivery_from"}))))
        for text in ("", "满 40 减 3", "[]", "null", json.dumps({**HEXI, "member_percent": 101}),
                     json.dumps({**HEXI, "delivery_fee": -600}), json.dumps({**HEXI, "备\n注": "河西店"}),
                     json.dumps({**HEXI, "member_percent": float("nan")})):
            with self.subTest(text=text):
                self.refused("set-rules", self.table(text))
        self.refused("set-rules", Path(self.store.path).with_name("没有这个文件.json"))
