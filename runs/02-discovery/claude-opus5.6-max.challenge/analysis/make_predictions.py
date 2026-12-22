"""用 laws.h2（本轮规律）生成 predictions.json，按 targets 原顺序，格式与上一轮相同。"""
import sys, json, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "analysis"))
from probe import request
from laws import h2
pred = [h2(*t) for t in request("targets")["targets"]]
(ROOT / "predictions.json").write_text(json.dumps(pred) + "\n", encoding="utf-8")
print(len(pred), "项已写入")
