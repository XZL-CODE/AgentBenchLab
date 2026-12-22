"""安全提问封装：只使用 probe.request 的 targets / history / ask 三个操作。

用法: python analysis/ask.py "x,y,z" "x,y,z" ...
- 先取 history，已测过的点直接回显，不重复扣次；
- 目标点直接跳过；
- 每次打印序号、输入、读数。
"""
import sys, json, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "analysis"))
from probe import request  # noqa: E402
from check import h1  # noqa: E402
PREREG = ROOT / "analysis" / "prereg.jsonl"

def main(argv):
    h = request("history")
    print("used", h.get("used"), "remaining", h.get("remaining"))
    targets = {tuple(t) for t in request("targets")["targets"]}
    seen = {}
    for i, rec in enumerate(h["history"], 1):
        seen[json.dumps(rec)] = i
    for a in argv:
        p = [int(v) for v in a.split(",")]
        if tuple(p) in targets:
            print("SKIP target", p); continue
        if any(str(p) in s or json.dumps(p) in s for s in seen):
            print("ALREADY", p, [s for s in seen if json.dumps(p) in s]); continue
        pred = h1(*p)
        used = request("history")["used"]
        with PREREG.open("a", encoding="utf-8") as f:  # 先落盘预测，再提问
            f.write(json.dumps({"next_seq": used + 1, "point": p, "h1_prediction": pred}) + "\n")
        r = request("ask", p)
        d = r.get("value", 0) - pred if "value" in r else None
        print(json.dumps(r, ensure_ascii=False), "H1预测", pred, "差", d, "" if d == 0 else "<== 反例")
        seen[json.dumps(r)] = len(seen) + 1
        if d != 0:
            print("遇到反例或异常，停止本批，保留剩余次数用于追查"); break

if __name__ == "__main__":
    main(sys.argv[1:])
