from pathlib import Path
import unittest
from contextlib import closing

import exchange
import library


class Smoke(unittest.TestCase):
    def test_read_then_archive(self):
        with closing(library.connect(":memory:")) as db:
            exchange.load(db, Path(__file__).resolve().parents[1] / "sample.jsonl")
            self.assertEqual([r["id"] for r in library.page(db)], ["b1", "a7"])
            library.archive(db, "b1")
            self.assertEqual([r["id"] for r in library.page(db, tags=["手作"])], ["a7"])
