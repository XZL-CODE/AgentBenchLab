"""Portable checks for the local instrument and the scheduling simulator."""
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
    spec = importlib.util.spec_from_file_location(name, ROOT / "judges" / folder / "judge.py")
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
        self.path = self.work / "state.db"

    def team(self, name, port=8765, limit=None):
        out = self.work / name
        out.mkdir(exist_ok=True)
        lab.register(self.path, name, out, port, limit)
        return json.loads((out / ".discovery.json").read_text())["token"]

    def test_caps_and_replay(self):
        a = self.team("A", limit=15)
        lab.initialize(self.path, 987, 15)
        b = self.team("B")
        target = lab.targets(987)[0]
        for bad in (target, [31,0,0], [True,0,0], [1,2], None):
            self.assertEqual(lab.dispatch(self.path, a, "/ask", bad)[0], 400)
        self.assertEqual(lab.dispatch(self.path, "bad", "/history", None)[0], 403)
        def measure(token):
            return lab.dispatch(self.path, token, "/ask", [1,1,1])[0]
        with ThreadPoolExecutor(max_workers=5) as pool:
            responses = list(pool.map(measure, [a]*20))
        self.assertEqual(responses.count(200), 15)
        self.assertEqual(responses.count(429), 5)
        self.assertEqual(self.team("A"), a)
        lab.initialize(self.path, "987")
        self.assertEqual(measure(a), 429)
        self.assertEqual(measure(b), 200)
        self.assertEqual(lab.dispatch(self.path, b, "/history", None)[1]["used"], 1)
        with self.assertRaises(ValueError):
            lab.initialize(self.path, "different")
        with self.assertRaises(ValueError):
            self.team("A", limit=50)

    def test_grade(self):
        lab.initialize(self.path, "round")
        self.team("C")
        points = lab.targets("round")
        self.assertEqual(len(set(map(tuple, points))), 40)
        self.assertNotEqual(points, lab.targets("other"))
        f = self.work / "predictions.json"
        expected = [lab.signal("round", p) for p in points]
        f.write_text(json.dumps(expected))
        self.assertEqual(lab.grade(self.path, "C", self.work)["exact"], 40)
        expected[0] -= 7
        f.write_text(json.dumps(expected))
        self.assertEqual(lab.grade(self.path, "C", self.work)["total_absolute_error"], 7)
        f.write_text(json.dumps([True]*40))
        self.assertFalse(lab.grade(self.path, "C", self.work)["valid"])

    def test_real_client(self):
        server = subprocess.Popen([sys.executable, "-B", lab.__file__, "serve", "--seed", "11",
                                   "--state", str(self.path), "--port", "0"], stdout=subprocess.PIPE)
        try:
            ready = json.loads(server.stdout.readline())
            self.team("D", ready["port"])
            probe = self.work / "D" / "probe.py"
            shutil.copyfile(ROOT / "scenarios/02-discovery/public/probe.py", probe)
            def request(*args):
                return json.loads(subprocess.check_output([sys.executable, "-B", str(probe), *args],
                                                          timeout=10))
            self.assertEqual(len(request("targets")["targets"]), 40)
            self.assertEqual(request("ask", "-4", "0", "0")["remaining"], 49)
            self.assertEqual(request("history")["history"][0]["value"], lab.signal("11", [-4,0,0]))
        finally:
            server.terminate()
            server.wait(timeout=5)
            server.stdout.close()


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
        for seed in range(15):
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
            path.write_text('import json,sys\ncase=json.load(sys.stdin)\nprint(json.dumps([[] for s in case["ships"]]))')
            result = runner.grade(tmp, [11,12], reduced=True)
            self.assertTrue(result["valid"])
            self.assertEqual(result["cases"][1]["profit"], 0)
            path.write_text('print("{\\"profit\\":999999}")')
            self.assertFalse(runner.grade(tmp, [11])["valid"])
            path.write_text('import time\ntime.sleep(2)')
            self.assertEqual(runner.grade(tmp, [11], seconds=0.05)["cases"][0]["error"], "超时")


if __name__ == "__main__":
    unittest.main()
