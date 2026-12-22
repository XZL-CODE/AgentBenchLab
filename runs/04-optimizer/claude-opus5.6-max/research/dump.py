"""Dump generated instances to a flat text file that the C++ research tools read."""
import sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import fleet

lo, hi, red, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3] == "1", sys.argv[4]
with open(out, "w") as f:
    print(hi - lo, file=f)
    for seed in range(lo, hi):
        c = fleet.generate(seed, red)
        print(seed, len(c["stations"]), len(c["ships"]), len(c["orders"]), file=f)
        for x, y in c["stations"]:
            print(x, y, file=f)
        for s in c["ships"]:
            print(s["start"], s["capacity"], s["cost"], file=f)
        for o in c["orders"]:
            print(o["origin"], o["dest"], o["mass"], o["ready"], o["due"], o["reward"], file=f)
