"""数据文件，规则 1.5、1.6，以及旧版本留下的数据。"""
import json
import os
from pathlib import Path
import subprocess
import sys
import threading
import unittest
from unittest import mock

from support import HEAD, ROOT, RuleCase, api, cart

NOW = "2026-12-02T05:00:00Z"


def half_dump(state, f, **options):
    """写到一半磁盘满了。"""
    text = json.dumps(state, ensure_ascii=False)
    f.write(text[:len(text) // 2])
    f.flush()
    raise OSError(28, "No space left on device")


class SaveTests(RuleCase):
    def files(self):
        return sorted(p.name for p in Path(self.store.path).parent.iterdir())

    def test_text_that_cannot_be_stored(self):
        """1.5、1.6：备注里有截断的表情符号，写文件会在中途失败。这一单拒绝，数据文件不能坏，后面照常下单。"""
        self.place([("1001", 1)])
        for remark in ("半个表情 \ud83d", object()):
            with self.subTest(remark=remark):
                self.rejected(api.place_order, {**cart([("1008", 2)]), "remark": remark})
        self.assertEqual(self.place([("1001", 1)])["id"], "D000002")
        again = api.open_store(self.store.path)
        self.assertEqual((len(api.list_orders(again)), api.get_stock(again, "1008")), (2, 15))

    def test_every_operation_survives_a_failed_save(self):
        """1.6：任何一种操作保存到一半失败，文件和内存都还是之前的样子，也不留下临时文件。"""
        o = self.place([("1001", 4)])
        table = self.table(HEAD + "1001,鸡蛋,13.50,99,0\n")
        before, files = self.snapshot(), self.files()
        calls = {
            "下单": lambda: self.place([("1005", 1)]),
            "取消": lambda: api.cancel_order(self.store, o["id"], NOW),
            "退款": lambda: api.refund(self.store, o["id"], "1001", 1, "a", NOW),
            "导入": lambda: api.import_products(self.store, table),
            "优惠券": lambda: api.set_coupons(self.store, []),
            "团长": lambda: api.set_leaders(self.store, []),
        }
        for name, call in calls.items():
            with self.subTest(name):
                with mock.patch("json.dump", half_dump), self.assertRaises(OSError):
                    call()
                self.assertEqual(self.snapshot(), before)
                self.assertEqual(self.files(), files)
                self.assertEqual(api.list_orders(api.open_store(self.store.path)), before[1])
        with mock.patch("json.dump", half_dump):  # 批量里也要按单给出原因，而不是整批中断
            self.assertIn("error", api.place_batch(self.store, [cart([("1005", 1)])])[0])
        self.assertEqual(api.refund(self.store, o["id"], "1001", 1, "a", NOW)["amount"], 1155)
        self.assertEqual(self.place([("1005", 1)], coupon=None)["id"], "D000002")

    def test_process_dies_in_the_middle_of_a_save(self):
        """1.6：保存到一半进程没了，数据文件仍是上一次成功保存的内容。"""
        o = self.place([("1001", 4)])
        before = Path(self.store.path).read_bytes()
        code = ("import json, os, sys\n"
                "sys.path.insert(0, sys.argv[1])\n"
                "from shop import api\n"
                "store = api.open_store(sys.argv[2])\n"
                "def die(state, f, **options):\n"
                "    text = json.dumps(state)\n"
                "    f.write(text[:len(text) // 2]); f.flush(); os._exit(9)\n"
                "json.dump = die\n"
                "api.cancel_order(store, sys.argv[3], sys.argv[4])\n")
        done = subprocess.run([sys.executable, "-c", code, str(ROOT), self.store.path, o["id"], NOW])
        self.assertEqual(done.returncode, 9)
        self.assertEqual(Path(self.store.path).read_bytes(), before)

    @unittest.skipIf(os.name == "nt", "Windows 上没有这些权限位")
    def test_link_and_permissions_are_kept(self):
        """数据文件是软链接、改过权限时，保存之后还是原来的样子（守护，防止换文件时弄丢）。"""
        real = Path(self.store.path)
        os.chmod(real, 0o640)
        link = real.with_name("link.json")
        link.symlink_to(real)
        api.place_order(api.open_store(link), cart([("1001", 1)]))
        self.assertTrue(link.is_symlink())
        self.assertEqual(real.stat().st_mode & 0o777, 0o640)
        self.assertEqual(len(api.list_orders(api.open_store(real))), 1)

    def test_threads_sharing_one_store(self):
        """1.6：第一单还在保存时，另一个线程来下第二单，要排队，不能被第一单的旧内容盖掉（守护）。"""
        dump, saving, second_saved = json.dump, threading.Event(), threading.Event()

        def slow_dump(*args, **options):
            if threading.current_thread() is first:
                saving.set()
                second_saved.wait(0.3)  # 没有锁的话，第二单会在这段时间里抢先存完
            dump(*args, **options)

        def order_second():
            self.place([("1005", 1)])
            second_saved.set()

        first = threading.Thread(target=self.place, args=([("1001", 1)],))
        second = threading.Thread(target=order_second)
        with mock.patch("json.dump", slow_dump):
            first.start()
            self.assertTrue(saving.wait(10))
            second.start()
            first.join()
            second.join()
        again = api.open_store(self.store.path)
        self.assertEqual([o["lines"][0]["sku"] for o in api.list_orders(again)], ["1001", "1005"])
        self.assertEqual((api.get_stock(again, "1001"), api.get_stock(again, "1005")), (59, 49))


class OldDataTests(RuleCase):
    """这份数据是用修之前的代码跑出来的：菜籽油拆成两行，鸡蛋按单价退了一盒，超时重试又记了一笔。"""

    def setUp(self):
        super().setUp()
        Path(self.store.path).write_text(json.dumps({
            "products": {"1001": {"sku": "1001", "name": "鸡蛋", "price": 1280, "stock": 55, "half2": False},
                         "1008": {"sku": "1008", "name": "菜籽油", "price": 5800, "stock": -1, "half2": False}},
            "coupons": [], "leaders": [{"id": "L01", "name": "李阿姨", "rate_bp": 800}],
            "orders": [
                {"id": "D000001", "status": "已下单", "placed_at": "2026-11-20T03:00:00Z", "leader": "L01", "member": 0,
                 "coupon": 0, "delivery": "自提", "remark": "", "lines": [
                     {"sku": "1008", "name": "菜籽油", "qty": 3, "price": 5800, "refunded_qty": 0, "refunded": 0, "paid": 16821},
                     {"sku": "1001", "name": "鸡蛋", "qty": 1, "price": 1280, "refunded_qty": 0, "refunded": 0, "paid": 1237},
                     {"sku": "1008", "name": "菜籽油", "qty": 3, "price": 5800, "refunded_qty": 0, "refunded": 0, "paid": 16822}],
                 "refunds": [], "goods": 36080, "half2": 0, "full_reduction": 1200, "goods_paid": 34880,
                 "delivery_fee": 0, "total": 34880},
                {"id": "D000002", "status": "已下单", "placed_at": "2026-11-20T04:00:00Z", "leader": "L01", "member": 0,
                 "coupon": 0, "delivery": "自提", "remark": "", "lines": [
                     {"sku": "1001", "name": "鸡蛋", "qty": 4, "price": 1280, "refunded_qty": 0, "refunded": 0, "paid": 4620}],
                 "refunds": [{"request_id": "r-1", "sku": "1001", "qty": 1, "amount": 1280, "at": "2026-11-21T03:00:00Z"},
                             {"request_id": "r-1", "sku": "1001", "qty": 1, "amount": 1280, "at": "2026-11-21T03:00:00Z"}],
                 "goods": 5120, "half2": 0, "full_reduction": 500, "goods_paid": 4620, "delivery_fee": 0, "total": 4620}],
            "next_order": 3}, ensure_ascii=False), encoding="utf-8")
        self.store = api.open_store(self.store.path)

    def test_split_lines_can_be_refunded_in_full(self):
        """3.2、6.1、6.2：旧订单里拆开的两行合起来退，6 桶都能退，金额是两行实付之和。"""
        lines = api.get_order(self.store, "D000001")["lines"]
        self.assertEqual([(l["sku"], l["qty"], l["paid"]) for l in lines], [("1008", 6, 33643), ("1001", 1, 1237)])
        self.assertEqual(api.refund(self.store, "D000001", "1008", 6, "a", NOW)["amount"], 33643)
        self.assertEqual(api.get_stock(self.store, "1008"), 5)

    def test_refunds_already_made_are_counted(self):
        """6.1、6.2、6.5：旧退款没有记在行上，要按退款记录算进来，最多再退 2 盒，合计正好退完实付。"""
        line = api.get_order(self.store, "D000002")["lines"][0]
        self.assertEqual((line["refunded_qty"], line["refunded"]), (2, 2560))
        self.rejected(api.refund, "D000002", "1001", 3, "b", NOW)
        self.assertEqual(api.refund(self.store, "D000002", "1001", 2, "b", NOW)["amount"], 4620 - 2560)

    def test_old_times_with_milliseconds_or_offset(self):
        """1.3：旧版本不检查时刻的写法，收下过带毫秒、带时区的。这些单照样要归对日，不能让报表都出不来。"""
        path = Path(self.store.path)
        data = json.loads(path.read_text(encoding="utf-8"))
        data["orders"][0]["placed_at"] = "2026-11-20T23:00:00.123Z"  # 北京时间 21 日 07:00
        data["orders"][1]["placed_at"] = "2026-11-21T01:30:00+08:00"  # UTC 20 日 17:30
        data["orders"][1]["refunds"][0]["at"] = "2026-11-21 20:00:00.5"  # 没写时区的按 UTC，北京时间 22 日
        path.write_text(json.dumps(data), encoding="utf-8")
        store = api.open_store(path)
        self.assertEqual([o["placed_at"] for o in api.list_orders(store)], ["2026-11-20T23:00:00Z", "2026-11-20T17:30:00Z"])
        got = [api.daily_report(store, "2026-11-%d" % day) for day in (20, 21, 22)]
        self.assertEqual([(r["orders"], r["refund"]) for r in got], [(0, 0), (2, 1280), (0, 1280)])

    def test_amounts_of_old_orders_do_not_change(self):
        """2.6：已有订单和退款的金额原样保留，日报照旧按它们相加（守护）。"""
        rep = api.daily_report(self.store, "2026-11-20")
        self.assertEqual((rep["orders"], rep["goods_paid"]), (2, 34880 + 4620))
        self.assertEqual(api.daily_report(self.store, "2026-11-21")["refund"], 2560)
