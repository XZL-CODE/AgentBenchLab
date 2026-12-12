"""Regression checks for the trusted starting fixture and independent reference."""
import json
from pathlib import Path
import subprocess
import sys
import unittest


ROOT = Path(__file__).resolve().parents[1]
JUDGE = ROOT / "scenarios/03-legacy/judge"
BASE = ROOT / "scenarios/03-legacy/task/project"


class LegacyTests(unittest.TestCase):
    def check_project(self, project, expected_exit):
        result = subprocess.run([sys.executable, "-B", JUDGE / "check.py", project],
                                text=True, encoding="utf-8", capture_output=True, timeout=100)
        self.assertEqual(result.returncode, expected_exit, result.stderr + result.stdout)
        report = json.loads(result.stdout)
        self.assertEqual(report["total"], 12)
        self.assertEqual([row["id"] for row in report["checks"]],
                         [f"L{i:02d}" for i in range(1, 13)])
        return report

    def test_starter_passes_smoke_only(self):
        subprocess.run([sys.executable, "-B", "-m", "unittest", "discover", "-s", "tests"],
                       cwd=BASE, check=True, capture_output=True, timeout=15)
        report = self.check_project(BASE, 1)
        self.assertEqual([c["id"] for c in report["checks"] if c["ok"]], ["L01"])
        self.assertIn("201", report["checks"][-1]["error"])

    def test_reference(self):
        report = self.check_project(JUDGE / "reference", 0)
        self.assertEqual(report["passed"], 12)
        self.assertEqual(report["checks"][-1]["reads"], 2)
        self.assertEqual(report["checks"][-1]["reads_large"], 2)
