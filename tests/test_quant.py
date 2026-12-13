"""02 的本地仪器与 04 的调度模拟器。"""
from concurrent.futures import ThreadPoolExecutor
import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

ROOT = Path(__file__).resolve().parents[1]


def load(folder, name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scenarios" / folder / "judge/check.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


lab = load("02-discovery", "instrument")
runner = load("04-optimizer", "runner")
fleet = runner.fleet


class DiscoveryTests(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.work = Path(folder.name)
        shutil.copy(ROOT / "scenarios/02-discovery/task/probe.py", self.work)

    def probe(self, *args):
        r = subprocess.run([sys.executable, "-B", str(self.work / "probe.py"), *map(str, args)],
                           capture_output=True, encoding="utf8", timeout=30)
        return json.loads(r.stdout) if r.returncode == 0 else None

    def test_client_counts_and_refuses(self):
        lab.install(self.work, "challenge")
        seed, limit = lab.ROUNDS["challenge"]
        points = self.probe("targets")["targets"]
        self.assertEqual(points, lab.targets(seed))
        self.assertEqual(len(set(map(tuple, points))), 40)
        self.assertIsNone(self.probe("ask", *points[0]))
        self.assertIsNone(self.probe("ask", 31, 0, 0))
        self.assertEqual(self.probe("history")["used"], 0)
        first = self.probe("ask", -4, 0, 0)
        self.assertEqual((first["value"], first["remaining"]), (lab.signal(seed, [-4, 0, 0]), limit - 1))
        with ThreadPoolExecutor(max_workers=6) as pool:
            answers = list(pool.map(lambda i: self.probe("ask", 1, 1, i), range(20)))
        self.assertEqual(sum(a is not None for a in answers), limit - 1)
        history = self.probe("history")
        self.assertEqual((history["used"], history["remaining"]), (limit, 0))
        self.assertEqual([e["seq"] for e in history["history"]], list(range(1, limit + 1)))
        result = lab.check(self.work, "challenge")
        self.assertEqual((result["used"], result["log_consistent"]), (limit, True))

    def test_grade(self):
        lab.install(self.work, "base")
        seed, _ = lab.ROUNDS["base"]
        self.assertNotEqual(lab.law(seed), lab.law(lab.ROUNDS["challenge"][0]))
        expected = [lab.signal(seed, p) for p in lab.targets(seed)]
        f = self.work / "predictions.json"
        self.assertFalse(lab.check(self.work, "base")["valid"])
        f.write_text(json.dumps(expected))
        self.probe("ask", 0, 0, 0)
        result = lab.check(self.work, "base")
        self.assertEqual((result["exact"], result["used"]), (40, 1))
        self.assertEqual(result["points"], {"预测准确": 30, "预测误差": 15, "样本效率": 10 * (1 - 0.5 / 50)})
        expected[0] -= 7
        f.write_text(json.dumps(expected))
        self.assertEqual(lab.check(self.work, "base")["total_absolute_error"], 7)
        f.write_text(json.dumps([True] * 40))
        self.assertFalse(lab.check(self.work, "base")["valid"])

    def test_tampered_log_is_flagged(self):
        lab.install(self.work, "base")
        seed, limit = lab.ROUNDS["base"]
        log = self.work / "history.jsonl"
        line = lambda i, point, value: json.dumps({"seq": i, "point": point, "value": value}) + "\n"
        for content in [line(1, [0, 0, 0], lab.signal(seed, [0, 0, 0]) + 1),
                        line(1, lab.targets(seed)[0], lab.signal(seed, lab.targets(seed)[0])),
                        "".join(line(i, [0, 0, 0], lab.signal(seed, [0, 0, 0])) for i in range(limit + 1)),
                        "not json\n"]:
            log.write_text(content)
            self.assertFalse(lab.check(self.work, "base")["log_consistent"])
        log.write_text(line(1, [0, 0, 0], lab.signal(seed, [0, 0, 0])))
        self.assertTrue(lab.check(self.work, "base")["log_consistent"])
        lab.install(self.work, "challenge")
        self.assertTrue((self.work / "history-base.jsonl").is_file())
        self.assertFalse(log.exists())


class FleetTests(unittest.TestCase):
    def test_rules(self):
        case = {"stations": [[0,0],[1,2],[4,2]], "ships": [{"start":0,"capacity":2,"cost":3}],
                "orders": [{"origin":1,"dest":2,"mass":2,"ready":5,"due":8,"reward":60},
                           {"origin":2,"dest":0,"mass":1,"ready":0,"due":14,"reward":40}]}
        self.assertEqual(fleet.evaluate(case, [[0,1]]), {"profit":64, "completed":2})
        for bad in ([], [[0,0]], [[True]], [[-1]], [[2]], [[1,0]], {"profit":99999}):
            with self.assertRaises(ValueError):
                fleet.evaluate(case, bad)
        for key, value in [("due",7), ("mass",3)]:
            order = case["orders"][0].copy()
            order[key] = value
            with self.assertRaises(ValueError):
                fleet.evaluate(dict(case, orders=[order]), [[0]])

    def test_sample_and_reduced(self):
        case = fleet.generate(42)
        self.assertEqual(json.loads((runner.PUBLIC / "example.json").read_text()), case)
        sample = json.loads((runner.PUBLIC / "example_routes.json").read_text())
        self.assertEqual(fleet.evaluate(case, sample), {"profit":6595, "completed":66})
        for seed in [*range(15), *range(runner.SEED, runner.SEED + 12)]:
            case = fleet.generate(seed)
            reduced = fleet.generate(seed, True)
            self.assertEqual(reduced, dict(case, ships=case["ships"][:4]))
            for data in (case, reduced):
                value = fleet.evaluate(data, fleet.baseline(data))["profit"]
                self.assertGreater(value, 0)
                self.assertLessEqual(value, fleet.ceiling(data))

    def test_run_solver(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "solve.py"
            self.assertEqual(set(runner.check(Path(tmp), "base")["points"].values()), {0})
            path.write_text('import json,sys\ncase=json.load(sys.stdin)\nprint(json.dumps([[] for s in case["ships"]]))')
            result = runner.grade(tmp, [11,12], reduced=True)
            self.assertTrue(result["valid"])
            self.assertEqual(result["cases"][1]["profit"], 0)
            graded = runner.check(Path(tmp), "base")
            self.assertEqual(graded["points"], {"收益": 0, "泛化": 0, "压力适应": 0})
            self.assertIn("无效 0/12", graded["summary"])
            path.write_text('raise RuntimeError("boom")')
            self.assertIn("RuntimeError: boom", runner.grade(tmp, [11])["cases"][0]["error"])
            path.write_text('print("{\\"profit\\":999999}")')
            self.assertFalse(runner.grade(tmp, [11])["valid"])
            path.write_text('import time\ntime.sleep(2)')
            self.assertEqual(runner.grade(tmp, [11], seconds=0.05)["cases"][0]["error"], "超时")


if __name__ == "__main__":
    unittest.main()
