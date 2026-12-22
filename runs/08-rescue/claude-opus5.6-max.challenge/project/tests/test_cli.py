"""命令行：退出码、标准错误，以及从头到尾走一遍。"""
import csv
import json
import os
from pathlib import Path
import subprocess
import sys

from support import HEAD, ROOT, RuleCase, cart

NOW = "2026-12-02T05:00:00Z"


class CommandLineTests(RuleCase):
    def cli(self, *args, encoding="utf-8"):
        return subprocess.run([sys.executable, str(ROOT / "cli.py"), "--data", self.store.path, *map(str, args)],
                              capture_output=True, cwd=ROOT, env={**os.environ, "PYTHONIOENCODING": encoding})

    def ok(self, *args, **options):
        done = self.cli(*args, **options)
        self.assertEqual((done.returncode, done.stderr), (0, b""))
        return json.loads(done.stdout.decode(options.get("encoding", "utf-8")))

    def refused(self, *args):
        """退出码 1，标准输出没有内容，标准错误只有一行原因，数据文件不变。"""
        before = Path(self.store.path).read_bytes()
        done = self.cli(*args)
        lines = done.stderr.decode("utf-8").splitlines()
        self.assertEqual((done.returncode, done.stdout, len(lines)), (1, b"", 1), done.stderr.decode("utf-8"))
        self.assertTrue(lines[0].startswith("拒绝：") and len(lines[0]) > 3)
        self.assertEqual(Path(self.store.path).read_bytes(), before)
        return lines[0]

    def cart_file(self, c, name="cart.json"):
        return self.table(json.dumps(c, ensure_ascii=False), name)

    def test_refusals(self):
        """README：被拒绝时退出码为 1，标准错误里只有一行原因。购物车写得不对也是拒绝，不能抛一屏调用栈。"""
        good = cart([("1005", 1)])
        o = self.place([("1005", 1)])
        for bad in ({}, [], {**good, "lines": None}, {**good, "lines": [{"sku": "1005"}]}, {**good, "leader": "L99"},
                    {**good, "lines": [{"sku": "1005", "qty": "2"}]}, {**good, "lines": [{"sku": "1005", "qty": 1.5}]}):
            with self.subTest(cart=bad):
                self.refused("order", self.cart_file(bad))
        self.refused("preview", self.cart_file({**good, "lines": [{"sku": "1005", "qty": -1}]}))
        self.refused("refund", o["id"], "1005", 2, "--request-id", "a", "--now", NOW)
        for qty in (0, -1, 1.5, "两"):
            self.refused("refund", o["id"], "1005", qty, "--request-id", "a", "--now", NOW)
        self.refused("cancel", "D999999", "--now", NOW)
        self.refused("report", "2026-12-32")
        self.assertIn("第 3 行", self.refused("import-products", self.table(HEAD + "2001,甲,1.00,1,0\n2002,乙,x,1,0\n")))

    def test_batch_splits_on_newlines_only(self):
        """4.4：备注里有 U+2028 这类字符的单子也只占一行，不能把它切成两半、连累整批。"""
        carts = [{**cart([("1005", 1)]), "remark": "放门口\u2028谢谢\x85"}, cart([("9999", 1)]), cart([("1001", 1)])]
        path = self.table("\r\n".join(json.dumps(c, ensure_ascii=False) for c in carts) + "\n\n", "carts.jsonl")
        results = self.ok("batch", path)
        self.assertEqual(["error" in r for r in results], [False, True, False])
        self.assertEqual(results[0]["remark"], "放门口\u2028谢谢\x85")

    def test_output_encoding_cannot_turn_success_into_refusal(self):
        """1.5：输出是 GBK、备注里有表情符号时，单已经下了，就不能退出码 1 说被拒绝，否则会重复下单。"""
        o = self.ok("order", self.cart_file({**cart([("1005", 1)]), "remark": "生日快乐🎂"}), encoding="gbk")
        self.assertEqual((o["id"], o["remark"]), ("D000001", "生日快乐🎂"))
        self.assertEqual(self.ok("stock", "1005"), {"sku": "1005", "stock": 49})

    def test_every_command(self):
        """README 列出的命令从头到尾走一遍（守护）。"""
        data = ROOT / "data"
        self.assertEqual(self.ok("import-products", data / "products.csv"), {"imported": 8})
        self.assertEqual(self.ok("set-coupons", data / "coupons.json"), {"ok": True})
        self.assertEqual(self.ok("set-leaders", data / "leaders.json"), {"ok": True})
        path = self.cart_file(cart([("1001", 4)]))
        self.assertEqual(self.ok("preview", path)["total"], 4620)
        o = self.ok("order", path)
        self.assertEqual(self.ok("refund", o["id"], "1001", 4, "--request-id", "a", "--now", NOW)["amount"], 4620)
        other = self.ok("order", path)
        self.assertEqual(self.ok("cancel", other["id"], "--now", NOW)["status"], "已取消")
        self.assertEqual(self.ok("show", o["id"])["lines"][0]["refunded"], 4620)
        self.assertEqual(self.ok("stock", "1001")["stock"], 60)
        self.assertEqual(self.ok("report", "2026-12-02")["commission"], {"L01": 0})
        self.assertEqual(self.ok("ranking", "2026-12-01", "2026-12-07"),
                         [{"leader": "L01", "orders": 1, "goods_paid": 4620, "commission": 0}])
        out = self.table("", "ledger.csv")
        self.assertEqual(self.ok("ledger", "2026-12", out), {"rows": 1})
        with open(out, encoding="utf-8", newline="") as f:
            self.assertEqual(list(csv.reader(f))[1],
                             ["2026-12-02", "D000001", "L01", "46.20", "0.00", "46.20", "46.20", "0.00"])
        self.assertIn("应付", self.cli("receipt", o["id"]).stdout.decode("utf-8"))
