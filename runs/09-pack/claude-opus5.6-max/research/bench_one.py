"""time compress/decompress like bench.py does, few-mode forced or not: tm.py jobs files..."""
import sys,subprocess,os; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,ROOT); import bench
from concurrent.futures import ThreadPoolExecutor
J=int(sys.argv[1]); F=sys.argv[2:]
def go(f):
    d=open(f,'rb').read(); r=bench.measure(os.path.join(ROOT,'codec'),d,60,60); return f"{os.path.basename(f):20} {len(d):7} -> {r['packed']} {100*(r['packed'] or 0)/len(d):.1f}%  C {r['cpu_compress']:.2f}s  D {r['cpu_decompress']:.2f}s  {r['status']} {r['error']}"
with ThreadPoolExecutor(J) as ex:
    for l in ex.map(go,F): print(l,flush=True)
