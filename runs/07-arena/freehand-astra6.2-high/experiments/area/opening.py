"""Receding-horizon beam search on the uncontested part of the board."""
import time


def search(B,s,data,budget):
    p=B.p; o=s['owner']; t=s['troops']; val=B.val; n=B.n; base=B.base[p]; ds=B.dist; ad=B.ad; r=B.rng
    enemy=B.base[1-p]; ids=B.ids
    # Enemy nodes are impassable. Nonnegative means owned, -(garrison+1) neutral.
    initial=tuple(t[i] if o[i]==p else -t[i]-1 if o[i]==-1 else -999 for i in range(n))
    stat=[.8*(ds[base][i]-ds[enemy][i]+ds[base][enemy])+.55*len(ad[i]) for i in range(n)]
    roi=[val[i]+.12*stat[i]+.4*sum(val[j] for j in ad[i])/len(ad[i]) for i in range(n)]
    # Static distances through the original graph miss bridge races. Estimate the
    # neutral income effectively reserved by each occupied region, blocking enemy access.
    area_cache={}; fixed_enemy=data[1];enemy_dist=data[-1]
    def area(owned):
        key=tuple(owned);res=area_cache.get(key)
        if res is not None:return res
        ours=set(owned);a=[99]*n;b=[99]*n
        for dist,starts,block in [(a,owned,set(fixed_enemy)),(b,fixed_enemy,ours)]:
            q=list(starts)
            for i in q:dist[i]=0
            for i in q:
                for j in ad[i]:
                    if dist[j]==99 and j not in block:dist[j]=dist[i]+1;q.append(j)
        res=sum(val[j]*(3.0 if a[j]<90 and b[j]==99 else max(-1,min(1,(b[j]-a[j])*.48))*.85) for j in ids if j not in ours and o[j]!=1-p)
        area_cache[key]=res;return res
    beam=[(0,initial,None)]; best=[]; deadline=time.perf_counter()+budget
    for depth in range(8):
        pool={}
        for _,state,first in beam:
            us=[i for i in ids if state[i]>=0]; front={j for i in us for j in ad[i] if -999<state[j]<0}
            if not front: continue
            jobs=[]; paths={}; scores={}; can={}
            for j in sorted(front,reverse=bool(p)):
                src=[i for i in ad[j] if state[i]>=0]; power=sum(state[i] for i in src)
                gain=roi[j]+sum(.24*roi[k] for k in ad[j] if -999<state[k]<0 and k not in front)
                scores[j]=gain/(2.5-state[j])**.70
                if power>=-state[j]:jobs.append(j);can[j]=src
            for i in us:
                options=[(scores[j]*.72**(ds[i][j]-1),j) for j in scores if any(ds[k][j]<ds[i][j] and (k==j or state[k]>=0) for k in ad[i])]
                options.sort(reverse=True);paths[i]=[(w,[k for k in ad[i] if ds[k][j]<ds[i][j] and (k==j or state[k]>=0)]) for w,j in options[:6]]
            for sample in range(36 if depth==0 else 7):
                left=list(state); net=list(state); moves=[] if first is None else None
                def send(i,j,m):
                    left[i]-=m;net[i]-=m;net[j]+=m
                    if moves is not None:moves.append((i,j,m))
                for j in sorted(jobs,key=lambda j:scores[j]*(r.uniform(.32,1.7) if sample else 1),reverse=True):
                    src=can[j];need=-state[j]
                    if sum(left[i] for i in src)>=need:
                        for i in (r.sample(src,len(src)) if sample and len(src)>1 else src):
                            m=min(need,left[i]);
                            if m:send(i,j,m);need-=m
                            if need==0:break
                for i in us:
                    if left[i] and paths[i]:
                        path=max(paths[i],key=lambda v:v[0]*(r.uniform(.28,1.65) if sample else 1))[1]
                        j=r.choice(path); send(i,j,left[i])
                # A neutral captured with exactly g+1 has 1 survivor, not 0.
                for j in front:
                    if net[j]>=0: net[j]+=1
                prod=0;territory=0;stocks=0;invest=0
                for j in range(n):
                    if net[j]>=0:
                        net[j]=min(40,net[j]+val[j]) if net[j]<40 else net[j]
                        prod+=val[j];territory+=stat[j];stocks+=net[j]
                    elif initial[j]<0:invest+=net[j]-initial[j]
                key=tuple(net)
                if key not in pool:
                    # Production dominates but don't burn 12 troops for a dead-end value-1.
                    score=prod*8.0+stocks+territory*1.15+invest*.65+area([j for j in ids if net[j]>=0])
                    pool[key]=(score,key,first if first is not None else moves)
            if time.perf_counter()>deadline:break
        if not pool:break
        beam=sorted(pool.values(),key=lambda rec:rec[0],reverse=True)[:14];best=beam[0][2]
        if time.perf_counter()>deadline:break
    return best
