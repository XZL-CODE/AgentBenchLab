"""07 断粮：规则、裁判程序和评测流程的自检。"""
import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCENARIO = ROOT / "scenarios/07-arena"
sys.path.insert(0, str(SCENARIO / "task"))
import arena    # noqa: E402
import engine   # noqa: E402


def world(owner, troops, edges, value=None, bases=(0, None)):
    n = len(owner)
    return {"nodes": [{"id": i, "x": 0, "y": 0, "value": (value or [1] * n)[i]} for i in range(n)],
            "edges": edges, "bases": [bases[0], n - 1 if bases[1] is None else bases[1]],
            "owner": owner, "troops": troops}


class RuleTests(unittest.TestCase):
    def test_maps_are_symmetric_and_connected(self):
        for seed in range(60):
            w = engine.make_map(seed)
            n = len(w["nodes"])
            edges = {tuple(e) for e in w["edges"]}
            self.assertEqual(edges, {(min(n - 1 - a, n - 1 - b), max(n - 1 - a, n - 1 - b)) for a, b in edges})
            for i in range(n):
                self.assertEqual(w["troops"][i], w["troops"][n - 1 - i])
                self.assertEqual(w["nodes"][i]["value"], w["nodes"][n - 1 - i]["value"])
            game = engine.Game(w)
            game.owner = [0] * n
            self.assertEqual(len(game.supplied(0)), n)
            self.assertEqual(w, engine.make_map(seed))

    def test_capture_leaves_the_difference(self):
        g = engine.Game(world([0, -1, 1], [10, 4, 10], [(0, 1), (1, 2)]))
        g.step([[0, 1, 7]], [])
        self.assertEqual((g.owner[1], g.troops[1], g.troops[0]), (0, 3 + 1, 3 + 1))  # 7 打 4 剩 3，两处各增兵 1

    def test_equal_forces_wipe_out_and_keep_owner(self):
        g = engine.Game(world([0, -1, 1], [10, 4, 10], [(0, 1), (1, 2)]))
        g.step([[0, 1, 4]], [])
        self.assertEqual((g.owner[1], g.troops[1]), (-1, 0))

    def test_three_way_fight_ignores_the_weakest(self):
        g = engine.Game(world([0, -1, 1], [10, 2, 10], [(0, 1), (1, 2)]))
        g.step([[0, 1, 9]], [[2, 1, 5]])
        self.assertEqual((g.owner[1], g.troops[1]), (0, 9 - 5 + 1))  # 中立守军 2 最弱，不参与差额

    def test_head_on_meeting_is_fought_on_the_road(self):
        g = engine.Game(world([0, 0, 1, 1], [9, 9, 6, 9], [(0, 1), (1, 2), (2, 3)]))
        g.step([[1, 2, 9]], [[2, 1, 6]])
        # 路上 9 对 6，剩 3 到达已经空了的 2 号据点并占领；1 号据点没有被对方走进来
        self.assertEqual((g.owner[2], g.troops[2], g.owner[1], g.troops[1]), (0, 3 + 1, 0, 0 + 1))
        g = engine.Game(world([0, 0, 1, 1], [9, 9, 9, 9], [(0, 1), (1, 2), (2, 3)]))
        g.step([[1, 2, 9]], [[2, 1, 9]])
        self.assertEqual((g.owner[1], g.troops[1], g.owner[2], g.troops[2]), (0, 1, 1, 1))  # 路上同归于尽

    def test_cut_off_posts_starve_and_score_nothing(self):
        g = engine.Game(world([0, 1, 0, 1], [5, 5, 10, 5], [(0, 1), (1, 2), (2, 3)], value=[1, 1, 3, 1],
                              bases=(0, 3)))
        g.step([], [])
        self.assertEqual((g.troops[2], g.troops[1]), (8, 4))   # 两个被隔开的据点各损失五分之一
        self.assertEqual(g.points, [1, 1])                     # 双方都只有大本营有补给
        for _ in range(30):
            g.step([], [])
        self.assertEqual((g.owner[2], g.troops[2]), (-1, 0))

    def test_growth_stops_at_cap_but_still_scores(self):
        g = engine.Game(world([0, 1], [39, 5], [(0, 1)], value=[3, 1]))
        g.step([], [])
        g.step([], [])
        self.assertEqual((g.troops[0], g.points[0]), (engine.CAP, 6))

    def test_taking_the_base_ends_the_game(self):
        g = engine.Game(world([0, 1], [9, 5], [(0, 1)]))
        g.step([[0, 1, 9]], [])
        self.assertEqual((g.winner, g.reason, g.turn), (0, "占领对方大本营", 1))

    def test_bad_orders_are_dropped_one_by_one(self):
        g = engine.Game(world([0, -1, 1], [10, 0, 10], [(0, 1), (1, 2)]))
        g.step([[0, 2, 1], [0, 1, 0], [0, 1, True], [1, 0, 1], [0, 1, 6], [0, 1, 6], "x"], {"orders": []})
        self.assertEqual((g.troops[1], g.rejected), (6 + 1, [6, 1]))

    def test_points_decide_after_the_last_turn(self):
        g = engine.Game(world([0, -1, 1], [10, 0, 10], [(0, 1), (1, 2)], value=[1, 2, 1]))
        g.step([[0, 1, 1]], [])
        while g.winner is None:
            g.step([], [])
        self.assertEqual((g.turn, g.winner, g.reason), (engine.TURNS, 0, "回合用完"))


class RefereeTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.tmp = Path(temp.name)

    def bot(self, name, body):
        folder = self.tmp / name
        folder.mkdir()
        (folder / "main.py").write_text(body, encoding="utf8")
        return folder

    def test_samples_and_starter_play_clean_games(self):
        tally, games = arena.match(SCENARIO / "task/samples/tanchi", SCENARIO / "task/samples/sanbing", range(1, 4))
        self.assertEqual((tally["win"], tally["a_faults"], tally["b_faults"], tally["a_rejected"]), (6, 0, 0, 0))
        tally, _ = arena.match(SCENARIO / "task/bot", SCENARIO / "task/samples/tanchi", [1])
        self.assertEqual((tally["loss"], tally["a_faults"]), (2, 0))

    def test_a_stalled_or_crashed_bot_stops_ordering_and_the_game_goes_on(self):
        slow = self.bot("slow", "import sys, json, time\nfor line in sys.stdin:\n"
                                " m = json.loads(line)\n"
                                " if m['type'] == 'init': print('{\"ready\": true}', flush=True)\n"
                                " elif m['type'] == 'turn':\n"
                                "  if m['turn'] == 3: time.sleep(30)\n"
                                "  print('{\"orders\": []}', flush=True)\n")
        dead = self.bot("dead", "import sys\nsys.stdin.readline()\nprint('{\"ready\": true}', flush=True)\n"
                                "sys.stdin.readline()\nraise SystemExit(3)\n")
        for folder, fault in ((slow, "超时"), (dead, "进程已退出")):
            result = arena.play(folder, SCENARIO / "task/samples/tanchi", 2)
            self.assertEqual(result["fault"], [fault, ""])
            self.assertEqual(result["winner"], 1)

    def test_lint_rejects_what_the_task_forbids(self):
        self.assertEqual(arena.lint(SCENARIO / "task/bot"), [])
        for body, word in (("import os\n", "os"), ("from subprocess import run\n", "subprocess"),
                           ("data = open('x').read()\n", "open"), ("eval('1')\n", "eval")):
            folder = self.bot("b" + word, body)
            self.assertIn(word, "".join(arena.lint(folder)))
        helper = self.bot("ok", "import helper\nfrom collections import deque\n")
        (helper / "helper.py").write_text("import math\n")
        self.assertEqual(arena.lint(helper), [])
        (helper / "table.json").write_text("{}")
        self.assertTrue(arena.lint(helper))


class JudgeTests(unittest.TestCase):
    def test_ladder_league_and_second_round(self):
        with TemporaryDirectory() as temp:
            runs = Path(temp) / "runs"
            cli = lambda *args: subprocess.run([sys.executable, "-B", str(ROOT / "lab.py"), "--runs", str(runs), *map(str, args)],
                                               capture_output=True, encoding="utf8", timeout=600, check=True).stdout
            cli("new", "07", "--as", "weak", "strong", "broken")
            arena_dir = runs / "07-arena"
            ladder = sorted(p for p in (SCENARIO / "judge/ladder").iterdir() if (p / "main.py").is_file())
            for name, source in (("weak", ladder[0]), ("strong", ladder[2])):
                shutil.rmtree(arena_dir / name / "bot")
                shutil.copytree(source, arena_dir / name / "bot")
            (arena_dir / "broken/bot/main.py").write_text("import socket\n")
            out = cli("check", "07")
            read = lambda name: json.loads((arena_dir / name).read_text(encoding="utf8"))
            self.assertTrue(read("broken.check.json")["lint"])
            weak, strong = read("weak.check.json")["points"], read("strong.check.json")["points"]
            self.assertEqual(len(weak), len(ladder))
            self.assertGreater(sum(strong.values()), sum(weak.values()) + 1)
            self.assertIn("全场对比", out)
            league = read("league.json")
            self.assertEqual(league["order"], ["strong", "weak"])
            self.assertGreater(league["table"]["strong"]["weak"]["win"], 80)
            self.assertIn("strong", (arena_dir / "LEAGUE.md").read_text(encoding="utf8"))
            cli("challenge", arena_dir / "weak")
            update = arena_dir / "weak.challenge/UPDATE"
            self.assertEqual(sorted(p.name for p in (update / "rivals").iterdir()), ["broken", "strong"])
            self.assertTrue((update / "LEAGUE.md").is_file())
            self.assertTrue((update / "TASK.md").is_file())


class ReplayTests(unittest.TestCase):
    def test_replay_page_holds_the_whole_game(self):
        with TemporaryDirectory() as temp:
            out = Path(temp) / "replay.html"
            done = subprocess.run([sys.executable, "-B", str(SCENARIO / "judge/replay.py"), str(SCENARIO / "task/samples/tanchi"),
                                   str(SCENARIO / "task/samples/sanbing"), "--seed", "7", "-o", str(out)],
                                  capture_output=True, encoding="utf8", timeout=120)
            self.assertEqual(done.returncode, 0, done.stderr)
            page = out.read_text(encoding="utf8")
            data = json.loads(page.split("const DATA = ", 1)[1].split(";\nconst NS", 1)[0])
            self.assertEqual(data["names"], ["tanchi", "sanbing"])
            self.assertEqual(data["frames"][0]["turn"], 0)
            self.assertEqual(len(data["frames"]), data["frames"][-1]["turn"] + 1)
            self.assertTrue(any(frame["orders"][0] for frame in data["frames"]))
            self.assertIn("获胜", data["verdict"])
            self.assertNotIn("http://", page.replace("http://www.w3.org/2000/svg", ""))
            self.assertNotIn("https://", page)


if __name__ == "__main__":
    unittest.main()
