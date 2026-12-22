"""Benchmark many files through bench.py's own process runner with a generous wall limit; writes a table and per-class totals.
usage: bench_all.py out.txt jobs files..."""
import sys,os,time,zlib,bz2,lzma; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,ROOT); import bench
from concurrent.futures import ThreadPoolExecutor
out,J=sys.argv[1],int(sys.argv[2]); F=sys.argv[3:]
def go(f):
    d=open(f,'rb').read(); r=bench.measure(os.path.join(ROOT,'codec'),d,100,100); r['f']=os.path.basename(f); r['std']=[len(zlib.compress(d,9)),len(bz2.compress(d,9)),len(lzma.compress(d,preset=9|lzma.PRESET_EXTREME))]; return r
with ThreadPoolExecutor(J) as ex, open(out,'w') as o:
    G={}
    for r in ex.map(go,F):
        g=r['f'].split('_')[0] if r['f'][:2] in('c1','c2') else 'samples'
        p=r['packed'] if r['status']=='通过' else r['size']
        o.write(f"{r['f']:24}{r['size']:8}{p:8}{100*p/max(1,r['size']):7.2f}%  xz {100*r['std'][2]/max(1,r['size']):6.2f}%  bz2 {100*r['std'][1]/max(1,r['size']):6.2f}%  C {r['cpu_compress']:5.2f} D {r['cpu_decompress']:5.2f} {r['status']} {r['error']}\n"); o.flush()
        a=G.setdefault(g,[0]*7); a[0]+=r['size']; a[1]+=p; a[2]+=r['std'][0]; a[3]+=r['std'][1]; a[4]+=r['std'][2]; a[5]=max(a[5],r['cpu_compress']); a[6]=max(a[6],r['cpu_decompress'])
    for g,a in sorted(G.items()): o.write(f"== {g:8} {a[0]:8} -> {a[1]:8} {100*a[1]/a[0]:6.2f}%   zlib {100*a[2]/a[0]:.2f}%  bz2 {100*a[3]/a[0]:.2f}%  xz {100*a[4]/a[0]:.2f}%   max C {a[5]:.2f}s D {a[6]:.2f}s\n")
    o.write("done\n")
