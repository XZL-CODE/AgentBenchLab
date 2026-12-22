"""随机对账：几百笔随机操作之后，预览、下单、日报、对账单、排行都要和参照账本一分不差。

参照账本照规则文字直译，故意和 shop/ 写得不一样：用分数算，第二件半价真的按件摊开。
"""
import csv
from datetime import datetime, timedelta
from fractions import Fraction
from math import floor
import random

from support import HEAD, MONEY, RuleCase, api, cart

START = datetime(2026, 11, 28)
COUPONS = [{"code": "A", "amount": 500, "min_spend": 3000, "expires": "2026-12-2"},
           {"code": "B", "amount": 1000, "min_spend": 0, "expires": "2026-12-31"},
           {"code": "D", "amount": 333, "min_spend": 5900, "expires": "2026-11-30"}]
RATES = {"L01": 800, "L02": 850, "L03": 777}


def rounded(value):
    """1.2：四舍五入，恰好一半进一。"""
    return floor(Fraction(value) + Fraction(1, 2))


def yuan(fen):
    return "%s%d.%02d" % ("-" if fen < 0 else "", abs(fen) // 100, abs(fen) % 100)


class Book:
    """参照账本。"""

    def __init__(self):
        self.products, self.orders = {}, []

    def quote(self, c):
        """3.2 到 3.5。返回 (各项金额, 各行)；券不能用时返回 None。"""
        lines = []
        for item in c["lines"]:
            same = [l for l in lines if l["sku"] == item["sku"]]
            if same:
                same[0]["qty"] += item["qty"]
            else:
                lines.append({"sku": item["sku"], "qty": item["qty"], "price": self.products[item["sku"]]["price"]})
        for l in lines:
            l["after"] = l["price"] * l["qty"]
        goods = sum(l["after"] for l in lines)
        pieces = [(l["price"], l) for l in lines if self.products[l["sku"]]["half2"] for _ in range(l["qty"])]
        pieces.sort(key=lambda piece: piece[0], reverse=True)  # 稳定排序，同价的保持行的先后
        for place, (price, l) in enumerate(pieces, 1):
            if place % 2 == 0:
                l["after"] -= price - rounded(Fraction(price, 2))
        base = sum(l["after"] for l in lines)
        folded = rounded(base * Fraction(95, 100)) if c["member"] else base
        reduction = 1200 if folded >= 10000 else 500 if folded >= 5000 else 0
        amount, off = folded - reduction, 0
        if c["coupon"]:
            coupon = {x["code"]: x for x in COUPONS}[c["coupon"]]
            if self.day(c["now"]) > datetime.strptime(coupon["expires"], "%Y-%m-%d").date() or amount < coupon["min_spend"]:
                return None
            off = min(coupon["amount"], amount)
        paid = amount - off
        fee = 500 if c["delivery"] == "配送" and paid < 5900 else 0
        for l in lines[:-1]:
            l["paid"] = l["after"] - (rounded(Fraction((base - paid) * l["after"], base)) if base else 0)
        lines[-1]["paid"] = paid - sum(l["paid"] for l in lines[:-1])
        return dict(zip(MONEY, (goods, goods - base, base - folded, reduction, off, paid, fee, paid + fee))), lines

    @staticmethod
    def day(ts):
        return (datetime.strptime(ts, "%Y-%m-%dT%H:%M:%SZ") + timedelta(hours=8)).date()

    def alive(self):
        return [o for o in self.orders if not o["cancelled"]]

    def commission(self, first, last):
        """7.2 到 7.4，各笔取整后相加减。"""
        out = {}
        for o in self.alive():
            rate = Fraction(RATES[o["leader"]], 10000)
            moves = [(o["day"], rounded(o["money"]["goods_paid"] * rate))]
            moves += [(r["day"], -rounded(r["amount"] * rate)) for r in o["refunds"]]
            for day, fen in moves:
                if first <= day <= last:
                    out[o["leader"]] = out.get(o["leader"], 0) + fen
        return out


class ReconcileTests(RuleCase):
    def setUp(self):
        super().setUp()
        api.set_coupons(self.store, COUPONS)
        api.set_leaders(self.store, [{"id": k, "name": k, "rate_bp": v} for k, v in RATES.items()])

    def import_table(self, book, rng):
        """调价、改活动、补货一起来。"""
        rows = {}
        for sku in ("999", "1000", "2001", "2002", "2003", "2004", "2005", "2006"):
            price = rng.choice((rng.randint(1, 60), rng.randint(100, 3000), rng.randint(3000, 13000)))
            rows[sku] = {"price": price, "stock": rng.randint(5, 120), "half2": rng.random() < 0.5}
        text = HEAD + "".join("%s,%s,%s,%d,%d\n" % (k, k, yuan(p["price"]), p["stock"], p["half2"]) for k, p in rows.items())
        self.assertEqual(api.import_products(self.store, self.table(text)), len(rows))
        book.products.update(rows)

    def when(self, rng):
        return (START + timedelta(seconds=rng.randrange(8 * 86400))).strftime("%Y-%m-%dT%H:%M:%SZ")

    def random_cart(self, book, rng):
        lines = [(rng.choice(sorted(book.products)), rng.choice((1, 1, 2, 3, 7))) for _ in range(rng.randint(1, 5))]
        return cart(lines, leader=rng.choice(sorted(RATES)), at=self.when(rng), member=rng.random() < 0.5,
                    coupon=rng.choice((None, None, "A", "B", "D")), delivery=rng.choice(("自提", "配送")))

    def check_order(self, book, c, result):
        """核对一单的下单结果，并把它记进参照账本。被拒的返回 False。"""
        quote = book.quote(c)
        if quote is None or any(l["qty"] > book.products[l["sku"]]["stock"] for l in quote[1]):
            self.assertIn("error", result)
            return False
        money, lines = quote
        self.assertEqual({k: result[k] for k in MONEY}, money)
        self.assertEqual([(l["sku"], l["qty"], l["price"], l["paid"]) for l in result["lines"]],
                         [(l["sku"], l["qty"], l["price"], l["paid"]) for l in lines])
        for l in lines:
            book.products[l["sku"]]["stock"] -= l["qty"]
            l["back"], l["back_money"] = 0, 0
        book.orders.append({"id": result["id"], "leader": c["leader"], "at": c["now"], "day": book.day(c["now"]),
                            "money": money, "lines": lines, "refunds": [], "cancelled": False})
        return True

    def place_one(self, book, rng):
        c = self.random_cart(book, rng)
        quote = book.quote(c)
        try:
            seen = {k: v for k, v in api.preview(self.store, c).items() if k in MONEY}
        except ValueError:
            seen = None
        self.assertEqual(seen, quote and quote[0])
        self.check_order(book, c, api.place_batch(self.store, [c])[0])

    def place_many(self, book, rng):
        carts = [self.random_cart(book, rng) for _ in range(rng.randint(2, 5))]
        results = api.place_batch(self.store, carts)
        self.assertEqual(len(results), len(carts))
        for c, result in zip(carts, results):
            self.check_order(book, c, result)

    def cancel_one(self, book, rng):
        o = rng.choice(book.orders)
        if o["refunds"]:
            self.rejected(api.cancel_order, o["id"], self.when(rng))
            return
        self.assertEqual(api.cancel_order(self.store, o["id"], self.when(rng))["status"], "已取消")
        if not o["cancelled"]:
            o["cancelled"] = True
            for l in o["lines"]:
                book.products[l["sku"]]["stock"] += l["qty"]

    def refund_one(self, book, rng):
        o = rng.choice(book.orders)
        l, qty, now = rng.choice(o["lines"]), rng.randint(1, 4), self.when(rng)
        if o["refunds"] and rng.random() < 0.3:  # 售后系统重试
            old = rng.choice(o["refunds"])
            self.assertEqual(api.refund(self.store, o["id"], l["sku"], qty, old["id"], now)["amount"], old["amount"])
            return
        number = "r%d" % len(o["refunds"])
        left = l["qty"] - l["back"]
        if o["cancelled"] or qty > left:
            self.rejected(api.refund, o["id"], l["sku"], qty, number, now)
            return
        amount = l["paid"] - l["back_money"] if qty == left else rounded(Fraction(l["paid"] * qty, l["qty"]))
        self.assertEqual(api.refund(self.store, o["id"], l["sku"], qty, number, now)["amount"], amount)
        l["back"] += qty
        l["back_money"] += amount
        book.products[l["sku"]]["stock"] += qty
        o["refunds"].append({"id": number, "amount": amount, "day": book.day(now)})

    def check_books(self, book, rng):
        for sku, p in book.products.items():
            self.assertEqual(api.get_stock(self.store, sku), p["stock"])
        for o in book.orders:
            now = api.get_order(self.store, o["id"])
            self.assertEqual([(l["refunded_qty"], l["refunded"]) for l in now["lines"]],
                             [(l["back"], l["back_money"]) for l in o["lines"]])
        days = [START.date() + timedelta(days=n) for n in range(-1, 11)]
        for day in days:  # 日报
            todays = [o for o in book.alive() if o["day"] == day]
            sold = {}
            for o in todays:
                for l in o["lines"]:
                    sold[l["sku"]] = sold.get(l["sku"], 0) + l["qty"]
            rep = api.daily_report(self.store, day.isoformat())
            self.assertEqual(rep, {
                "date": day.isoformat(), "orders": len(todays),
                **{k: sum(o["money"][k] for o in todays) for k in ("goods_paid", "delivery_fee", "total")},
                "refund": sum(r["amount"] for o in book.alive() for r in o["refunds"] if r["day"] == day),
                "commission": book.commission(day, day),
                "top_skus": [[s, n] for s, n in sorted(sold.items(), key=lambda kv: (-kv[1], int(kv[0])))]})
        for month in (11, 12):  # 对账单
            path = self.table("", "ledger.csv")
            api.export_ledger(self.store, "2026-%d" % month, path)
            with open(path, encoding="utf-8", newline="") as f:
                got = list(csv.reader(f))[1:]
            want = []
            for o in sorted((o for o in book.alive() if o["day"].month == month), key=lambda o: o["at"]):
                rate = Fraction(RATES[o["leader"]], 10000)
                net = rounded(o["money"]["goods_paid"] * rate) - sum(rounded(r["amount"] * rate) for r in o["refunds"])
                want.append([o["day"].isoformat(), o["id"], o["leader"],
                             *(yuan(o["money"][k]) for k in ("goods_paid", "delivery_fee", "total")),
                             yuan(sum(r["amount"] for r in o["refunds"])), yuan(net)])
            self.assertEqual(got, want)
        for _ in range(10):  # 排行
            first, last = sorted(rng.sample(days, 2))
            inside = [o for o in book.alive() if first <= o["day"] <= last]
            want = [{"leader": k, "orders": sum(o["leader"] == k for o in inside),
                     "goods_paid": sum(o["money"]["goods_paid"] for o in inside if o["leader"] == k), "commission": fen}
                    for k, fen in book.commission(first, last).items()]
            self.assertEqual(api.leader_ranking(self.store, first.isoformat(), last.isoformat()),
                             sorted(want, key=lambda r: (-r["commission"], r["leader"])))

    def run_seed(self, seed, steps):
        rng, book = random.Random(seed), Book()
        self.import_table(book, rng)
        actions = [self.place_one] * 14 + [self.place_many] * 2 + [self.cancel_one] * 2 + [self.refund_one] * 6
        for step in range(steps):
            if step % 40 == 39:
                self.import_table(book, rng)
            action = rng.choice(actions) if book.orders else self.place_one
            action(book, rng)
        self.check_books(book, rng)
        self.store = api.open_store(self.store.path)  # 重新打开，数据文件里也是同一本账
        self.check_books(book, rng)
        return len(book.orders)

    def test_random_business(self):
        """1.4、7.4、8、9、10：四组随机种子，共几百单，穿插批量、取消、退款、重试和调价。"""
        total = 0
        for seed in (1, 2, 3, 4):
            with self.subTest(seed=seed):
                self.setUp()
                total += self.run_seed(seed, 160)
        self.assertGreater(total, 300)
