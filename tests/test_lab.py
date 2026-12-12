"""Black-box integration checks. All sessions and identities are synthetic."""
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import subprocess
import sys
import unittest


ROOT = Path(__file__).resolve().parents[1]


def read(path):
    return json.loads(path.read_text(encoding="utf8"))


def write(path, obj):
    path.write_text(json.dumps(obj, ensure_ascii=False), encoding="utf8")


def files(path):
    return {p.relative_to(path).as_posix(): p.read_bytes() for p in path.rglob("*")
            if p.is_file() and "__pycache__" not in p.parts and p.name != ".DS_Store"}


class LabIntegration(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.session = Path(temp.name) / "temporary run"

    def cli(self, command, *args, reject=False):
        r = subprocess.run([sys.executable, "-B", str(ROOT / "lab.py"), command, str(self.session), *args],
                           cwd=self.session.parent, capture_output=True, encoding="utf8", timeout=45)
        self.assertEqual(r.returncode == 0, not reject, r.stderr + r.stdout)
        if reject:
            self.assertNotIn("Traceback", r.stderr)
            self.assertTrue(r.stderr.strip())

    def test_all_scenarios_and_distribution(self):
        self.cli("prepare", "--teams", "2", "--cases", "all")
        run = self.session
        session = read(run / "private/session.json")
        self.assertEqual(set(session["cases"]), {f"{i:02}" for i in range(1, 7)})
        self.assertEqual(len({e["code"] for e in session["entries"]}), 12)
        for cid in session["cases"]:
            with self.subTest(case=cid):
                scenario, = (ROOT / "scenarios").glob(cid + "-*")
                spec = read(scenario / "manifest.json")
                self.assertEqual((spec["slug"], spec["id"]), (scenario.name, cid))
                judge = ROOT / "judges" / scenario.name
                for path in [*(scenario / "public" / n for n in ("TASK.md", "BASELINE.md", "DELIVERY.md")),
                             judge / "VERIFY.md", judge / "RUBRIC.md",
                             ROOT / "challenges" / scenario.name / "TASK.md",
                             ROOT / "prompts" / (scenario.name + ".md")]:
                    self.assertTrue(path.read_text(encoding="utf8").strip(), str(path))
                rules = read(judge / "rubric.json")
                self.assertEqual(sum(item["max"] for item in rules), 100)
                self.assertEqual(len({item["name"] for item in rules}), len(rules))
                entries = [e for e in session["entries"] if e["case"] == cid]
                self.assertEqual({e["team"] for e in entries}, {"A", "B"})
                self.assertEqual(len({e["input_sha256"] for e in entries}), 1)
                for team in "AB":
                    public = files(run / "work" / cid / team)
                    if cid == "02":
                        public.pop(".discovery.json")
                    self.assertEqual(public, files(scenario / "public"))
        keys = [read(run / "work/02" / t / ".discovery.json")["token"] for t in "AB"]
        self.assertNotEqual(*keys)
        self.cli("collect")
        self.assertFalse(list((run / "blind").rglob(".discovery.json")))
        self.cli("challenge")
        for t in "AB":
            self.assertNotIn(read(run / "next/02" / t / ".discovery.json")["token"], keys)

    def test_no_overwrite_or_private_files_and_challenge_from_snapshot(self):
        self.cli("prepare", "--cases", "05", "--teams", "1")
        run = self.session
        entry, = read(run / "private/session.json")["entries"]
        work = run / "work/05/A"
        (work / "report.md").write_text("first")
        for filename in (".env", ".env.local", "test.key", "test.pem", ".npmrc", ".discovery.json"):
            (work / filename).write_text("private-test-marker")
        self.cli("prepare", "--cases", "05", reject=True)
        self.cli("collect")
        blind = run / "blind/base/05" / entry["code"]
        self.assertEqual(set(files(blind)), set(files(ROOT / "scenarios/05-investigation/public")) | {"report.md"})
        self.assertNotIn(b"private-test-marker", b"".join(files(blind).values()))
        (work / "report.md").write_text("later edit")
        self.cli("collect", reject=True)
        self.cli("challenge")
        nxt = run / "next/05/A"
        self.assertEqual((nxt / "report.md").read_text(), "first")
        self.assertEqual(files(nxt / "UPDATE"), files(ROOT / "challenges/05-investigation"))
        (nxt / "report.md").write_text("revision")
        self.cli("challenge", reject=True)
        self.cli("collect", "--phase", "challenge")
        self.cli("collect", "--phase", "challenge", reject=True)
        self.assertEqual((run / "blind/challenge/05" / entry["code"] / "report.md").read_text(), "revision")
        self.assertEqual((blind / "report.md").read_text(), "first")
        self.cli("report", "--phase", "challenge")
        self.assertTrue((run / "reports/challenge/blind/report.html").is_file())

    def test_blind_reports_and_evidence_gate(self):
        run = self.session
        self.cli("prepare", "--cases", "05", "--teams", "1")
        ids = run / "private/identities.json"
        identities = read(ids)
        identities["A"].update(label="PrivateModel42", settings="DoNotPublish42")
        write(ids, identities)
        self.cli("collect")
        self.cli("report", "--reveal", reject=True)
        sheet, = (run / "scores/base/05").glob("*.json")
        d = read(sheet)
        self.assertNotIn("team", d)
        d.update(status="scored", evidence_summary="复核 <tag>", counterexample="反例", limitations="局限")
        for criterion in d["criteria"]:
            criterion.update(points=1, evidence="source")
        d["criteria"][0]["evidence"] = " "
        write(sheet, d)
        self.cli("report", "--reveal", reject=True)
        self.assertFalse((run / "reports/base/named").exists())
        d["criteria"][0]["evidence"] = "proof"
        write(sheet, d)
        self.cli("report")
        blind = run / "reports/base/blind"
        for name in ("report.html", "report.md", "scores.json"):
            content = (blind / name).read_text(encoding="utf8")
            self.assertIn(d["code"], content)
            self.assertNotIn("PrivateModel42", content)
            self.assertNotIn("DoNotPublish42", content)
        self.assertIn("&lt;tag&gt;", (blind / "report.html").read_text(encoding="utf8"))
        self.cli("report", "--reveal")
        named, = read(run / "reports/base/named/scores.json")["entries"]
        self.assertEqual(named["label"], "PrivateModel42")
        self.assertEqual(named["total"], len(d["criteria"]))
        (run / "blind/base/05" / d["code"] / "changed.txt").write_text("changed")
        self.cli("report", reject=True)
        self.cli("challenge", reject=True)
