"""把某个假设与全部已记账测量对比。读数一律来自免费的 history 操作。"""
import sys, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from probe import request  # noqa: E402

def h1(x, y, z):
    return 16 + 4*z - 4*min(x, y) + 5*max(0, z - 11)

if __name__ == "__main__":
    h = request("history")
    for r in h["history"]:
        x, y, z = r["point"]
        p = h1(x, y, z)
        d = r["value"] - p
        print(f'{r["seq"]:>3} ({x:>4},{y:>4},{z:>4}) obs={r["value"]:>6} H1={p:>6} diff={d:>5}', "" if d == 0 else "  <-- 不符")
