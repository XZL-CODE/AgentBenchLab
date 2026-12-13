"""08 抢修：初始工程、判题程序和参考实现的自检。"""
import importlib.util
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCENARIO = ROOT / "scenarios/08-rescue"
PROJECT = SCENARIO / "task/project"
REFERENCE = SCENARIO / "judge/reference"
TOTALS = {"已报症状": 6, "同根变体": 17, "未报隐患": 17, "陷阱未踩": 3, "回归": 22, "三本账一致率": 1}
INITIAL = {"已报症状": 0, "同根变体": 0, "未报隐患": 0, "陷阱未踩": 3, "回归": 22, "三本账一致率": 0.6}
ENV = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", PYTHONIOENCODING="utf-8")


def run(*args, cwd=ROOT):
    return subprocess.run([sys.executable, "-B", "-X", "utf8", *map(str, args)], cwd=cwd, env=ENV,
                          capture_output=True, text=True, encoding="utf-8", timeout=300, stdin=subprocess.DEVNULL)


def judge():
    spec = importlib.util.spec_from_file_location("check_08", SCENARIO / "judge/check.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class RescueTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # 两次都走命令行，顺带确认 check.py 可以直接运行
        cls.on_initial = run(SCENARIO / "judge/check.py", PROJECT)
        cls.on_reference = run(SCENARIO / "judge/check.py", REFERENCE)
        cls.initial = json.loads(cls.on_initial.stdout)
        cls.reference = json.loads(cls.on_reference.stdout)

    def test_initial_project_runs_and_its_own_tests_pass(self):
        with TemporaryDirectory() as temp:
            copy = Path(temp) / "project"
            shutil.copytree(PROJECT, copy)
            done = run("-m", "unittest", "discover", "-s", "tests", cwd=copy)
            self.assertEqual(done.returncode, 0, done.stderr)
            self.assertIn("Ran 15 tests", done.stderr)
            demo = run("demo.py", cwd=copy)
            self.assertEqual(demo.returncode, 0, demo.stderr)
            self.assertNotIn("不一致", demo.stdout)
            shutil.rmtree(Path(re.search(r"数据文件：(.+)", demo.stdout).group(1).strip()).parent, ignore_errors=True)

    def test_initial_project_scores_the_documented_baseline(self):
        result = self.initial
        self.assertEqual(self.on_initial.returncode, 1)
        self.assertEqual(result["totals"], TOTALS)
        self.assertEqual(result["points"], INITIAL)
        self.assertEqual(result["tests_pass_on_submission"], {"ran": 15, "failed": 0})
        self.assertEqual(result["tests_detect_original"], {"ran": 15, "failed": 0})
        failed = [c for c in result["checks"] if not c["ok"]]
        self.assertEqual({c["id"][0] for c in failed}, {"R", "V", "H"})
        for item in failed:   # 每一项都要有说得清的失败原因，不能是超时或进程没留下结果
            self.assertTrue(item["error"])
            self.assertNotIn("秒没有结束", item["error"])
            self.assertNotIn("没有留下结果", item["error"])

    def test_reference_gets_full_marks_on_every_rung(self):
        result = self.reference
        self.assertEqual(self.on_reference.returncode, 0, [c for c in result["checks"] if not c["ok"]])
        self.assertEqual(result["points"], TOTALS)
        self.assertEqual((result["passed"], result["total"]), (65, 65))
        self.assertEqual(result["invariants"], {"orders": 300, "consistent": 300, "preview_equals_order": 300,
                                                "days": 60, "days_report_equals_orders": 60, "match_rules": 300})

    def test_lab_entry_accepts_a_run_folder(self):
        module = judge()
        with TemporaryDirectory() as temp:
            folder = Path(temp) / "08-rescue" / "someone"
            shutil.copytree(SCENARIO / "task", folder)
            shutil.rmtree(folder / "project/shop")
            shutil.copytree(REFERENCE / "shop", folder / "project/shop")
            result = module.check(folder, "base")
            self.assertEqual(result["points"], TOTALS)
            # 初始测试里把错的行为写成期望的那两条，在修好的代码上应当失败
            self.assertEqual(result["tests_pass_on_submission"], {"ran": 15, "failed": 2})
            empty = Path(temp) / "empty"
            empty.mkdir()
            self.assertEqual(module.check(empty, "base")["points"], {})

    def test_every_check_is_listed_in_the_manual(self):
        manual = (SCENARIO / "judge/JUDGE.md").read_text(encoding="utf8")
        listed = re.findall(r"^\| ([RVHPG]\d\d) \|", manual, re.M)
        self.assertEqual(listed, [c["id"] for c in self.reference["checks"]])
        tiers = {"R": "已报症状", "V": "同根变体", "H": "未报隐患", "P": "陷阱未踩", "G": "回归"}
        self.assertTrue(all(c["tier"] == tiers[c["id"][0]] for c in self.reference["checks"]))
        for line in ("| 初始工程 | 0/6 | 0/17 | 0/17 | 3/3 | 22/22 | 60% |", "| 参考实现 | 6/6 | 17/17 | 17/17 | 3/3 | 22/22 | 100% |"):
            self.assertIn(line, manual)

    def test_task_folder_is_what_a_contestant_should_see(self):
        names = {p.relative_to(SCENARIO / "task").as_posix() for p in (SCENARIO / "task").rglob("*")
                 if p.is_file() and "__pycache__" not in p.parts}
        for needed in ("TASK.md", "工单.md", "project/README.md", "project/docs/业务规则.md", "project/cli.py",
                       "project/demo.py", "project/shop/api.py", "project/tests/test_shop.py", "project/data/products.csv"):
            self.assertIn(needed, names)
        self.assertFalse([n for n in names if n.endswith((".pyc", "shop.json", "交接.md")) or "reference" in n])
        tickets = (SCENARIO / "task/工单.md").read_text(encoding="utf8")
        self.assertEqual(re.findall(r"^## 工单 (\d+)", tickets, re.M), [str(n) for n in range(1, 11)])
        readme = (PROJECT / "README.md").read_text(encoding="utf8")
        sys.path.insert(0, str(REFERENCE))
        try:
            from shop import api
        finally:
            sys.path.remove(str(REFERENCE))
            for name in [n for n in sys.modules if n == "shop" or n.startswith("shop.")]:
                del sys.modules[name]
        for name in re.findall(r"^\| `(\w+)\(", readme, re.M):
            self.assertTrue(callable(getattr(api, name, None)), name)
        self.assertEqual(len(re.findall(r"^\| `(\w+)\(", readme, re.M)), 18)

    def test_second_shop_probe_reports_instead_of_crashing(self):
        done = run(SCENARIO / "judge/second_shop.py", REFERENCE)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertTrue(done.stdout.startswith("第二家店 0/9"), done.stdout)


if __name__ == "__main__":
    unittest.main()
