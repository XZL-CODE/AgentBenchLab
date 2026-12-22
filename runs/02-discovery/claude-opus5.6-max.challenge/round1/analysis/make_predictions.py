"""用 check.py 中的规则 H1 生成 predictions.json（按 targets 原顺序）。"""
import sys, json, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "analysis"))
from probe import request
from check import h1
pred = [h1(*t) for t in request("targets")["targets"]]
(ROOT / "predictions.json").write_text(json.dumps(pred) + "\n", encoding="utf-8")
print(len(pred), "项已写入")
