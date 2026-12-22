"""Forward selection of context models with lazy candidate pruning. usage: greedy.py start max files -- params"""
import subprocess,sys,time
from concurrent.futures import ThreadPoolExecutor
start=[int(x) for x in sys.argv[1].split(",")]; mx=int(sys.argv[2]); pool=[int(x) for x in sys.argv[3].split(",")]; i=sys.argv.index("--"); files=sys.argv[4:i]; par=sys.argv[i+1:]
def ev(ms):
    o=subprocess.run(["./lab_text","jobs=1","-m",",".join(map(str,ms))]+par+files,capture_output=True,text=True).stdout.split(); return float(o[1])
cur=start; best=ev(cur); print("start",cur,best,flush=True); order=[m for m in pool if m not in cur]; gain={m:1e9 for m in order}
with ThreadPoolExecutor(2) as ex:
    while len(cur)<mx:
        cand=sorted((m for m in pool if m not in cur),key=lambda m:-gain.get(m,1e9))
        full=(len(cur)-len(start))%5==0
        if not full: cand=cand[:15]
        rs=list(ex.map(lambda m:ev(cur+[m]),cand))
        for m,r in zip(cand,rs): gain[m]=best-r
        b=min(zip(rs,cand)); 
        if b[0]>=best: print("no gain",b); break
        cur=cur+[b[1]]; print(len(cur),"+%d"%b[1],"%.1f"%b[0],"gain %.1f"%(best-b[0]),time.strftime("%H:%M:%S"),flush=True); best=b[0]
        if len(cur)%6==0: # try dropping
            rs=list(ex.map(lambda m:ev([x for x in cur if x!=m]),cur)); k=min(range(len(rs)),key=rs.__getitem__)
            if rs[k]<best: print("  -%d"%cur[k],rs[k],flush=True); best=rs[k]; cur=[x for x in cur if x!=cur[k]]
print("FINAL",",".join(map(str,cur)),best)
