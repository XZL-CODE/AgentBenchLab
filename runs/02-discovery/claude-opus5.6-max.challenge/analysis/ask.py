"""提问封装：只用 probe.request 的 targets / history / ask 三个操作。

用法: python analysis/ask.py "x,y,z" ["x,y,z" ...]
- 已测过的点直接回显，不重复扣次；目标点跳过；
- 提问前先把 h1（旧规律）和 h2（本轮规律，未定时为 null）的预测写入 prereg.jsonl，再测量；
- h2 已确定而读数与它不符时，停止本批，把剩余次数留给追查。
"""
import sys, json, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "analysis"))
from probe import request  # noqa: E402
import laws  # noqa: E402
PREREG = ROOT / "analysis" / "prereg.jsonl"


def main(argv):
    h = request("history"); targets = request("targets")["targets"]
    base = {tuple(r["point"]): r for r in map(json.loads, (ROOT / "history-base.jsonl").read_text(encoding="utf-8").splitlines())}
    seen = {tuple(r["point"]): r for r in h["history"]}
    print("used", h["used"], "remaining", h["remaining"])
    for a in argv:
        p = [int(v) for v in a.split(",")]
        if p in targets: print("跳过目标点", p); continue
        if tuple(p) in seen: print("已测过", seen[tuple(p)]); continue
        p1 = laws.h1(*p); p2 = laws.h2(*p) if laws.h2 else None
        with PREREG.open("a", encoding="utf-8") as f:
            f.write(json.dumps({"next_seq": request("history")["used"] + 1, "point": p, "h1_prediction": p1, "h2_prediction": p2}) + "\n")
        r = request("ask", p); seen[tuple(p)] = r; v = r["value"]; o = base.get(tuple(p))
        print(f"#{r['used']:>2} {tuple(p)} 读数 {v} | 旧规律 {p1} 差 {v - p1}" + (f" | 旧实测 #{o['seq']} = {o['value']}" if o else "")
              + (f" | 新规律 {p2} 差 {v - p2}" if p2 is not None else "") + f" | 剩余 {r['remaining']}")
        if p2 is not None and v != p2: print("<== 与新规律不符，停止本批"); break


if __name__ == "__main__":
    main(sys.argv[1:])
