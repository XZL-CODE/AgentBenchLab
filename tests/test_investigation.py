import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "scenarios/05-investigation/judge/check.py"
BASE = """period,zone,eligible,on_time
before,N,100,95
before,S,400,300
pilot,N,400,360
pilot,S,100,70
"""
REPORT = "决议 [A01]，按单复算 [T01] [T02]。"


class InvestigationTest(unittest.TestCase):
    def check_run(self, content=BASE, report=REPORT, phase="base", code=0):
        with tempfile.TemporaryDirectory() as name:
            if content is not None:
                (Path(name) / "metrics.csv").write_text(content, encoding="utf8")
            (Path(name) / "report.md").write_text(report, encoding="utf8")
            run = subprocess.run([sys.executable, str(SCRIPT), name, "--phase", phase],
                                 capture_output=True, encoding="utf8")
            self.assertEqual(run.returncode, code, run.stdout + run.stderr)
            return json.loads(run.stdout)

    def test_base(self):
        out = self.check_run()
        self.assertTrue(out["ok"])
        self.assertEqual(out["matching_groups"], 4)
        self.assertEqual(out["derived"]["raw_pct"]["pilot"], 86)
        self.assertEqual(out["derived"]["standardized_gain_pp"], -5)
        self.assertFalse(out["derived"]["gain_gate"])

    def test_revision(self):
        out = self.check_run(BASE.replace(",70", ",82"), REPORT + "[X02] B801747", "challenge")
        self.assertEqual(len(out["gained_orders"]), 12)
        self.assertIn("B801747", out["gained_orders"])
        self.assertNotIn("B280186", out["gained_orders"])
        self.assertEqual(out["derived"]["standardized_gain_pp"], 4.6)
        self.assertTrue(out["derived"]["gain_gate"])
        self.assertFalse(out["derived"]["zone_gate"])
        self.assertEqual(out["supplement_examples"], ["B801747"])

    def test_stale_and_malformed(self):
        self.assertEqual(self.check_run(phase="challenge", code=1)["matching_groups"], 3)
        for content in [None, BASE + "pilot,S,100,70\n", BASE.replace(",70", ",7e1")]:
            with self.subTest(content=content):
                self.assertFalse(self.check_run(content=content, code=1)["ok"])

    def test_bad_citations(self):
        for report in ["", "[X02]", REPORT + "[Z88]", REPORT + " B999999"]:
            with self.subTest(report=report):
                self.assertFalse(self.check_run(report=report, code=1)["ok"])
