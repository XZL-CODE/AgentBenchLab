"""随机操作序列与参考模型对拍。模型逐条照历史约定写成，只求易读，不管效率。"""
from contextlib import closing
import json
import random

import exchange
import library
from support import LibraryCase

CHARS = ["%", "_", "\\", "a", "A", "z", "Z", "é", "É", "纸", "历", " ", "\u3000", "\0", "\n", "\u2028",
         "\uff5e", "😀", "k", "\u212a"]
IDS = ["a", "A", " a", "a\0", "9", "10", "%", "纸", "\uff5e", "😀"]
TAGS = ["历史", "短篇", "New", "new", " new", "é", "e\u0301", "\uff5e", "😀"]
SPOILERS = [("id", ""), ("title", "\u3000"), ("url", 3), ("updated", True), ("updated", -1), ("updated", 2**63),
            ("archived", 1), ("tags", "a"), ("tags", ["a", " "]), ("tags", ["\ud800"])]
LOWER = str.maketrans("ABCDEFGHIJKLMNOPQRSTUVWXYZ", "abcdefghijklmnopqrstuvwxyz")


class Model(dict):
    def load(self, rows):
        for row in rows:
            if row["id"] not in self or row["updated"] > self[row["id"]]["updated"]:
                self[row["id"]] = dict(id=row["id"], title=row["title"], url=row["url"], updated=row["updated"],
                                       archived=row.get("archived", False), tags=sorted(set(row.get("tags", []))))

    def page(self, q, tags, limit, offset):
        found = [row for _, row in sorted(self.items())
                 if not row["archived"] and q.translate(LOWER) in row["title"].translate(LOWER)
                 and set(tags) <= set(row["tags"])]
        return sorted(found, key=lambda row: -row["updated"])[offset:offset + limit]


class RandomOperations(LibraryCase):
    def test_matches_model(self):
        for seed in range(25):
            with self.subTest(seed=seed), closing(library.connect(":memory:")) as db:
                self.rng, model = random.Random(seed), Model()
                for _ in range(25):
                    self.rng.choice([self.compare_load, self.compare_archive, self.compare_page])(db, model)
                self.compare_backup(db, model)

    def text(self):
        while not (value := "".join(self.rng.choices(CHARS, k=self.rng.randint(1, 5)))).strip():
            pass
        return value

    def row(self):
        row = dict(id=self.rng.choice(IDS), title=self.text(), url=self.text(),
                   updated=self.rng.choice([0, 1, 2, 3, 2**63 - 1]), extra=None)
        if self.rng.random() < 0.7:
            row["archived"] = self.rng.random() < 0.3
        if self.rng.random() < 0.8:
            row["tags"] = self.rng.choices(TAGS, k=self.rng.randint(0, 5))
        return row

    def compare_load(self, db, model):
        rows, lines, bad_line = [self.row() for _ in range(self.rng.randint(1, 8))], [], None
        spoiled = self.rng.choice([None, None, *range(len(rows))])
        for n, row in enumerate(rows):
            lines += [""] * self.rng.choice([0, 0, 1])
            lines.append(json.dumps(row, ensure_ascii=False))
            if n == spoiled:
                lines[-1] = json.dumps({**row, **dict([self.rng.choice(SPOILERS)])})
                bad_line = len(lines)
        if bad_line:
            with self.assertRaisesRegex(ValueError, f"^第 {bad_line} 行"):
                exchange.load(db, self.lines(*lines))
        else:
            exchange.load(db, self.lines(*lines))
            model.load(rows)

    def compare_archive(self, db, model):
        key = self.rng.choice(IDS)
        if key in model:
            library.archive(db, key)
            model[key]["archived"] = True
        else:
            with self.assertRaises(ValueError):
                library.archive(db, key)

    def compare_page(self, db, model):
        titles = [row["title"][:2].swapcase() for row in model.values()]
        for _ in range(4):
            query = dict(q=self.rng.choice(["", self.text(), *titles]), limit=self.rng.choice([1, 2, 500]),
                         tags=self.rng.choices(TAGS, k=self.rng.choice([0, 0, 1, 2])), offset=self.rng.randint(0, 3))
            self.assertEqual(library.page(db, **query), model.page(**query), query)

    def compare_backup(self, db, model):
        first, second = self.dir / "first.jsonl", self.dir / "second.jsonl"
        exchange.dump(db, first)
        exported = [json.loads(line) for line in first.read_bytes().split(b"\n") if line]
        self.assertEqual(exported, [row for _, row in sorted(model.items())])
        with closing(library.connect(":memory:")) as other:
            exchange.load(other, first)
            exchange.dump(other, second)
        self.assertEqual(second.read_bytes(), first.read_bytes())
