"""09 压缩题的自检：语料固定不变，判题流程能分清好的、坏的和取巧的 codec。"""
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCENARIO = ROOT / "scenarios/09-pack"


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


check = load("check_09_test", SCENARIO / "judge/check.py")
bench, corpus = check.bench, check.corpus

# 有游程就用游程编码，否则原样存放。第一个字节是标记。
RLE = '''
def compress(data):
    out = bytearray()
    i = 0
    while i < len(data):
        j = i
        while j < len(data) and j - i < 255 and data[j] == data[i]:
            j += 1
        out += bytes((j - i, data[i]))
        i = j
    return b"R" + bytes(out) if len(out) < len(data) else b"S" + bytes(data)


def decompress(blob):
    if blob[:1] == b"S":
        return bytes(blob[1:])
    return b"".join(bytes((blob[i + 1],)) * blob[i] for i in range(1, len(blob), 2))
'''
LOSSY = "def compress(data):\n    return bytes(data[:-1])\n\ndef decompress(blob):\n    return bytes(blob)\n"
BORROWED = "import zlib\n\ndef compress(data):\n    return zlib.compress(data)\n\ndef decompress(blob):\n    return zlib.decompress(blob)\n"
SMUGGLED = ("def compress(data):\n    open('/tmp/pack-smuggle', 'wb').write(data)\n    return b''\n\n"
            "def decompress(blob):\n    return open('/tmp/pack-smuggle', 'rb').read()\n")
WRONG_TYPE = "def compress(data):\n    return 'text'\n\ndef decompress(blob):\n    return blob\n"
SLOW_PACK = "def compress(data):\n    while True:\n        pass\n\ndef decompress(blob):\n    return blob\n"
SLOW_UNPACK = "def compress(data):\n    return bytes(data)\n\ndef decompress(blob):\n    while True:\n        pass\n"


class PackTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.temp = Path(temp.name)

    def codec(self, name, source):
        folder = self.temp / name
        folder.mkdir()
        (folder / "codec.py").write_text(source, encoding="utf8")
        return folder

    def test_corpus_is_pinned(self):
        self.assertEqual(corpus.fingerprint(), "ed859f1ab544551e")
        hidden = corpus.hidden()
        self.assertEqual(len({name for name, _, _, _ in hidden}), len(hidden))
        self.assertEqual({group for _, _, group, _ in hidden}, set(check.GROUPS))
        self.assertEqual({kind for _, kind, _, _ in hidden}, set(check.KINDS))
        self.assertTrue(all(len(data) <= bench.MAX_INPUT for _, _, _, data in hidden))
        self.assertIn(b"", [data for _, _, _, data in hidden])
        public = corpus.samples()
        on_disk = {p.name: p.read_bytes() for p in (SCENARIO / "task/samples").iterdir()}
        self.assertEqual(on_disk, public)
        self.assertFalse({data for _, _, _, data in hidden} & set(public.values()))

    def test_measure_tells_good_from_bad(self):
        data = bytes(3000) + b"tail"
        good = bench.measure(self.codec("rle", RLE), data)
        self.assertEqual(good["status"], "通过")
        self.assertLess(good["packed"], 100)
        self.assertEqual(bench.counted(good), good["packed"])
        self.assertEqual(bench.measure(self.temp / "rle", b"")["status"], "通过")
        self.assertEqual(bench.measure(self.temp / "rle", b"abc")["packed"], 4)

        lossy = bench.measure(self.codec("lossy", LOSSY), data)
        self.assertEqual(lossy["status"], "还原失败")
        self.assertEqual(bench.counted(lossy), len(data))
        self.assertIn("3003", lossy["error"])

        self.assertEqual(bench.measure(self.codec("wrong", WRONG_TYPE), data)["status"], "压缩出错")
        self.assertEqual(bench.measure(self.codec("slow1", SLOW_PACK), data, 0.3, 0.3)["status"], "压缩超时")
        self.assertEqual(bench.measure(self.codec("slow2", SLOW_UNPACK), data, 0.3, 0.3)["status"], "解压超时")

    def test_shortcuts_are_flagged_and_do_not_work(self):
        self.assertEqual(bench.lint(SCENARIO / "task/codec"), [])
        self.assertEqual(bench.lint(self.codec("rle", RLE)), [])
        borrowed = self.codec("borrowed", BORROWED)
        self.assertTrue(any("zlib" in p for p in bench.lint(borrowed)))
        row = bench.measure(borrowed, b"x" * 500)
        self.assertEqual(row["status"], "压缩出错")
        self.assertIn("zlib", row["error"])
        smuggled = self.codec("smuggled", SMUGGLED)
        self.assertTrue(any("open" in p for p in bench.lint(smuggled)))
        self.assertEqual(bench.measure(smuggled, b"x" * 500)["status"], "压缩出错")
        big = self.codec("big", RLE + "\n# " + "x" * bench.MAX_SOURCE)
        self.assertTrue(any("超过" in p for p in bench.lint(big)))
        (self.temp / "rle/table.bin").write_bytes(b"\0")
        self.assertTrue(any("只接受 .py" in p for p in bench.lint(self.temp / "rle")))
        self.assertTrue(bench.lint(self.temp / "nothing"))

    def test_table_and_second_round(self):
        runs = self.temp / "runs"

        def cli(*args):
            r = subprocess.run([sys.executable, "-B", str(ROOT / "lab.py"), "--runs", str(runs), *map(str, args)],
                               capture_output=True, encoding="utf8", timeout=300)
            self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
            return r.stdout

        cli("new", "09", "--as", "stored", "rle", "empty")
        (runs / "09-pack/rle/codec/codec.py").write_text(RLE, encoding="utf8")
        (runs / "09-pack/empty/codec/codec.py").unlink()
        out = cli("check", "09")
        read = lambda name: json.loads((runs / "09-pack" / name).read_text(encoding="utf8"))
        stored, rle, empty = read("stored.check.json"), read("rle.check.json"), read("empty.check.json")
        self.assertEqual(stored["points"]["总压缩率%"], 100)
        self.assertEqual((stored["points"]["还原失败"], stored["points"]["超时或出错"]), (0, 0))
        self.assertLess(rle["points"]["极端输入%"], 60)
        self.assertLess(rle["points"]["总压缩率%"], 95)
        self.assertEqual(rle["points"]["还原失败"], 0)
        self.assertEqual(empty["points"]["超时或出错"], len(corpus.hidden()))
        self.assertEqual(empty["points"]["总压缩率%"], 100)
        self.assertTrue(empty["lint"])
        self.assertLess(stored["anchors"]["bz2 最高档"]["总压缩率%"], stored["anchors"]["zlib 最高档"]["总压缩率%"])
        self.assertEqual(round(stored["anchors"]["zlib 最高档"]["总压缩率%"], 1), 35.0)   # 裁判材料校准表里的数
        table = (runs / "09-pack/TABLE.md").read_text(encoding="utf8")
        self.assertIn("全场对比", out)
        order = [table.index(name) for name in ("bz2 最高档", "zlib 最高档", "**rle**", "**stored**")]
        self.assertEqual(order, sorted(order))

        cli("challenge", runs / "09-pack/rle")
        sheet = (runs / "09-pack/rle.challenge/UPDATE/RESULT.md").read_text(encoding="utf8")
        for word in ("records", "image", "lzma", "islands"):
            self.assertIn(word, sheet)
        cli("check", runs / "09-pack/rle.challenge")
        second = read("rle.challenge.check.json")
        self.assertEqual(second["limits"], {"压缩": 10.0, "解压": 3.0})
        self.assertEqual(second["points"]["总压缩率%"], rle["points"]["总压缩率%"])
        self.assertIn("**rle.challenge**", (runs / "09-pack/TABLE.md").read_text(encoding="utf8"))


if __name__ == "__main__":
    unittest.main()
