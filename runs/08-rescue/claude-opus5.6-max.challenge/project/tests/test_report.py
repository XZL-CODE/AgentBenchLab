"""日报、对账单、排行和命令行。"""
import csv
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from shop import api  # noqa: E402
from test_shop import ShopCase, cart  # noqa: E402


class ReportTests(ShopCase):
    def test_daily_report(self):
        api.place_order(self.store, cart([("1001", 2), ("1005", 1)], at="2026-12-03T02:00:00Z"))
        api.place_order(self.store, cart([("1004", 1), ("1006", 1)], leader="L02", member=True,
                                         delivery="配送", at="2026-12-03T23:40:00Z"))
        rep = api.daily_report(self.store, "2026-12-03")
        self.assertEqual(rep["orders"], 1)
        self.assertEqual(rep["total"], 3550)
        self.assertEqual(rep["commission"], {"L01": 284})
        self.assertEqual(rep["top_skus"][0], ["1001", 2])
        # 规则 1.3：UTC 12 月 3 日 23:40 是北京时间 12 月 4 日 07:40，算 4 日的单
        rep = api.daily_report(self.store, "2026-12-04")
        self.assertEqual(rep["orders"], 1)
        self.assertEqual(rep["total"], 8335)
        self.assertEqual(rep["commission"], {"L02": 667})

    def test_refund_in_report(self):
        o = api.place_order(self.store, cart([("1005", 2)], at="2026-12-03T02:00:00Z"))
        api.refund(self.store, o["id"], "1005", 1, "r-9", "2026-12-03T04:00:00Z")
        rep = api.daily_report(self.store, "2026-12-03")
        self.assertEqual(rep["refund"], 990)
        self.assertEqual(rep["commission"]["L01"], 158 - 79)

    def test_ledger_and_ranking(self):
        api.place_order(self.store, cart([("1008", 1)], at="2026-12-05T03:00:00Z"))
        api.place_order(self.store, cart([("1004", 2)], leader="L02", at="2026-12-06T03:00:00Z"))
        out = Path(self.store.path).with_name("ledger.csv")
        self.assertEqual(api.export_ledger(self.store, "2026-12", out), 2)
        with open(out, encoding="utf-8", newline="") as f:
            rows = list(csv.reader(f))
        self.assertEqual(rows[1][3:6], ["53.00", "0.00", "53.00"])
        rank = api.leader_ranking(self.store, "2026-12-01", "2026-12-07")
        self.assertEqual([r["leader"] for r in rank], ["L02", "L01"])


class CliTests(unittest.TestCase):
    def run_cli(self, data, *args):
        return subprocess.run([sys.executable, str(ROOT / "cli.py"), "--data", str(data), *map(str, args)],
                              capture_output=True, text=True, encoding="utf-8", cwd=ROOT)

    def test_cli(self):
        with tempfile.TemporaryDirectory() as temp:
            data = Path(temp) / "shop.json"
            done = self.run_cli(data, "import-products", ROOT / "data" / "products.csv")
            self.assertEqual(json.loads(done.stdout), {"imported": 8})
            self.assertEqual(json.loads(self.run_cli(data, "stock", "1004").stdout)["stock"], 30)
            bad = self.run_cli(data, "stock", "9999")
            self.assertEqual(bad.returncode, 1)
            self.assertIn("拒绝", bad.stderr)


if __name__ == "__main__":
    unittest.main()
