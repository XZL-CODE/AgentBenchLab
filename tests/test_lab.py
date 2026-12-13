"""lab.py 的端到端检查：开考场、发追加题、跑客观验收。全部在临时目录里进行。"""
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCENARIOS = sorted(p for p in (ROOT / "scenarios").iterdir() if p.is_dir())


def files(path):
    return {p.relative_to(path).as_posix(): p.read_bytes() for p in path.rglob("*")
            if p.is_file() and ".git" not in p.parts and "__pycache__" not in p.parts}


class LabTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.runs = Path(temp.name) / "runs"

    def cli(self, *args, reject=False):
        r = subprocess.run([sys.executable, "-B", str(ROOT / "lab.py"), "--runs", str(self.runs), *map(str, args)],
                           capture_output=True, encoding="utf8", timeout=120)
        self.assertEqual(r.returncode == 0, not reject, r.stderr + r.stdout)
        if reject:
            self.assertNotIn("Traceback", r.stderr)
            self.assertTrue(r.stderr.strip())
        return r.stdout

    def test_every_scenario_is_complete(self):
        self.assertEqual([p.name[:2] for p in SCENARIOS], [f"{i:02}" for i in range(1, len(SCENARIOS) + 1)])
        self.assertGreaterEqual(len(SCENARIOS), 7)
        for scenario in SCENARIOS:
            with self.subTest(scenario=scenario.name):
                task = (scenario / "task/TASK.md").read_text(encoding="utf8")
                self.assertIn("## 技术基线", task)
                self.assertIn("## 交付", task)
                self.assertTrue((scenario / "challenge/TASK.md").read_text(encoding="utf8").strip())
                manual = (scenario / "judge/JUDGE.md").read_text(encoding="utf8")
                self.assertIn("## 追加轮", manual)
                if scenario.name[:2] >= "07":   # 07、08 不设百分制，报战绩和各级阶梯的数量
                    self.assertTrue((scenario / "judge/check.py").is_file())
                    continue
                rows = re.findall(r"^\|([^|]+)\|(\d+)\|", manual, re.M)
                self.assertEqual(sum(int(points) for _, points in rows), 100)
                self.assertEqual(len({name for name, _ in rows}), len(rows))
                self.assertIn("## 复核步骤", manual)

    def test_new_gives_each_combo_the_same_clean_copy(self):
        out = self.cli("new", "all", "--as", "alpha", "beta-1.0")
        self.assertIn("TASK.md", out)
        for scenario in SCENARIOS:
            with self.subTest(scenario=scenario.name):
                first, second = (files(self.runs / scenario.name / n) for n in ("alpha", "beta-1.0"))
                self.assertEqual(first, second)
                expected = files(scenario / "task")
                if scenario.name.startswith("02"):
                    self.assertEqual(set(first) - set(expected), {"instrument.bin", "probe.json"})
                    first = {k: v for k, v in first.items() if k in expected}
                self.assertEqual(first, expected)
        if shutil.which("git"):
            log = subprocess.check_output(["git", "log", "--oneline"], cwd=self.runs / "03-legacy/alpha", encoding="utf8")
            self.assertEqual(len(log.splitlines()), 1)
        self.cli("new", "03", "--as", "alpha", reject=True)
        self.cli("new", "99", "--as", "gamma", reject=True)
        self.cli("new", "03", "--as", "../escape", reject=True)

    def test_challenge_keeps_the_first_round(self):
        self.cli("new", "05", "02", "--as", "alpha")
        work = self.runs / "05-investigation/alpha"
        (work / "report.md").write_text("first")
        self.cli("challenge", work, self.runs / "02-discovery/alpha")
        follow = self.runs / "05-investigation/alpha.challenge"
        self.assertEqual((follow / "report.md").read_text(), "first")
        self.assertEqual(files(follow / "UPDATE"), files(ROOT / "scenarios/05-investigation/challenge"))
        (follow / "report.md").write_text("revision")
        self.assertEqual((work / "report.md").read_text(), "first")
        self.assertFalse((work / "UPDATE").exists())
        probe = json.loads((self.runs / "02-discovery/alpha.challenge/probe.json").read_text())
        self.assertEqual(probe["limit"], 15)
        self.assertNotEqual(probe["targets"], json.loads((self.runs / "02-discovery/alpha/probe.json").read_text())["targets"])
        self.cli("challenge", work, reject=True)
        self.cli("challenge", follow, reject=True)

    def test_check_tells_fixed_from_broken(self):
        self.cli("new", "03", "05", "01", "--as", "starter", "fixed")
        for source in (ROOT / "scenarios/03-legacy/judge/reference").glob("*.py"):
            shutil.copy(source, self.runs / "03-legacy/fixed/project" / source.name)
        (self.runs / "05-investigation/fixed/metrics.csv").write_text(
            "period,zone,eligible,on_time\nbefore,N,100,95\nbefore,S,400,300\npilot,N,400,360\npilot,S,100,70\n")
        (self.runs / "05-investigation/fixed/report.md").write_text("决议 [A01]，按单复算 [T01] [T02]。")
        shutil.rmtree(self.runs / "03-legacy/starter/project/tests")
        out = self.cli("check")
        self.assertIn("没有程序化验收", out)
        read = lambda name: json.loads((self.runs / name).read_text(encoding="utf8"))
        self.assertEqual(read("03-legacy/starter.check.json")["passed"], 1)
        self.assertEqual(read("03-legacy/starter.check.json")["points"], {"缺陷修复": 0})
        self.assertEqual(read("03-legacy/fixed.check.json")["passed"], 12)
        self.assertEqual(read("03-legacy/fixed.check.json")["points"], {"缺陷修复": 30})
        self.assertTrue(read("05-investigation/fixed.check.json")["ok"])
        self.assertFalse(read("05-investigation/starter.check.json")["ok"])
        self.assertFalse((self.runs / "01-genesis/fixed.check.json").exists())
        only = self.cli("check", "05", self.runs / "03-legacy/fixed")
        self.assertEqual(only.count("明细"), 3)


if __name__ == "__main__":
    unittest.main()
