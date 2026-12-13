"""One-turn simultaneous move search. Candidate orders are shared across hypotheses."""
import time
import campaign
import horizon


def pack(s,B,p,moves):
    f=[s['troops'][i] if s['owner'][i]==p else 0 for i in range(B.n)]; flow={}
    for i,j,m in moves:
        f[i]-=m; f[j]+=m;flow[i,j]=flow.get((i,j),0)+m
    return (f,flow)


class Position:
    def __init__(self,B,s,our,enemy):
        self.B=B; self.s=s;self.ds=[None,None];self.ds[B.p]=our;self.ds[1-B.p]=enemy
        n=B.n;dist=B.dist;ov=s['owner'];tr=s['troops'];v=B.val;base=B.base
        self.rho=[[],[]];self.land=[[],[]]
        for p in (0,1):
            de=self.ds[p][-1]
            frontier=[j for j in range(n) if ov[j]!=p]
            for i in range(n):
                df=min(dist[i][j] for j in frontier)
                # Mobility credit to deploy garrisons near useful roads.
                self.rho[p].append(.36*(.69**max(0,de[i]-1))+.16*.65**df+.28*.65**dist[i][base[1-p]])
                self.land[p].append(1.6+.65*min(5,len(B.ad[i]))+6*.62**dist[i][base[1-p]])
        self.fedcache={}
        self.ahead=s['points'][B.p]-s['points'][1-B.p]
        self.prodwt=min(12.,max(1.5,100-s['turn']))

    def fed(self,owner):
        key=tuple(owner);found=self.fedcache.get(key)
        if found is not None:return found
        B=self.B; flag=[False]*B.n; ad=B.ad; prod=[0,0]
        for p,b in enumerate(B.base):
            todo=[b];flag[b]=True
            for i in todo:
                prod[p]+=B.val[i]
                for j in ad[i]:
                    if owner[j]==p and not flag[j]:flag[j]=True;todo.append(j)
        if len(self.fedcache)>1500:self.fedcache.clear()
        self.fedcache[key]=(flag,prod);return flag,prod

    def evaluate(self,A,E,detail=False):
        B=self.B;n=B.n;me=B.p;ot=1-me;s=self.s;o=s['owner'].copy();t=s['troops'].copy()
        a=A[0].copy();b=E[0].copy();enemyflow=E[1]
        for (i,j),m in A[1].items():
            x=enemyflow.get((j,i))
            if x: k=min(x,m);a[j]-=k;b[i]-=k
        orig=s['owner'];val=B.val;ad=B.ad
        for i in range(n):
            aa=a[i];bb=b[i];g=t[i] if o[i]<0 else 0
            if aa>bb and aa>g:o[i]=me;t[i]=aa-max(bb,g)
            elif bb>aa and bb>g:o[i]=ot;t[i]=bb-max(aa,g)
            elif g>aa and g>bb:t[i]=g-max(aa,bb)
            else:t[i]=0
        mb,eb=B.base[me],B.base[ot];loss=o[mb]!=me;win=o[eb]!=ot
        if loss or win:
            if detail:return o,t
            if win and loss:return 90000*(1 if self.ahead>0 else -1 if self.ahead<0 else 0)
            return 90000 if win else -90000
        fed,prod=self.fed(o);h=self.prodwt
        score=[prod[0]*h,prod[1]*h]; mass=[[0]*n,[0]*n];rho=self.rho;land=self.land
        for i,p in enumerate(o):
            if p<0:continue
            if fed[i]:
                if t[i]<40:t[i]=min(40,t[i]+val[i])
                score[p]+=land[p][i]
            else:
                t[i]=t[i]*4//5
                if not t[i]:o[i]=-1;continue
            score[p]+=t[i]*(.98+rho[p][i])*(1 if fed[i] else .68)
            for j in ad[i]:mass[p][j]+=t[i]
        if detail:return o,t
        if s['turn']>=99:
            diff=self.ahead+prod[me]-prod[ot];return (80000 if diff>0 else -80000 if diff<0 else 0)+.001*diff
        for i,p in enumerate(o):
            if p<0:
                # Likely next conquest / progress against its neutral garrison.
                x,y=mass[0][i],mass[1][i];reward=2+1.5*val[i]
                if x:score[0]+=reward*min(1,x/(t[i]+y+1))+.37*max(0,s['troops'][i]-t[i])*(x>=y)
                if y:score[1]+=reward*min(1,y/(t[i]+x+1))+.37*max(0,s['troops'][i]-t[i])*(y>=x)
                continue
            q=1-p;u=mass[q][i]
            if not u:continue
            g=t[i];cover=mass[p][i];ratio=u/(1+g+.66*cover)
            w=3+2.6*val[i]+min(12,2*self.ds[p][4][i]);score[q]+=min(1.3,ratio)*w*.7
            if i==B.base[p]:
                score[q]+=12*min(3,ratio)+.7*min(80,max(0,u-g))
                if u>g+cover:score[q]+=400+min(80,u-g-cover)
        return score[me]-score[ot]


def focus(B,s,p,j,orders):
    src=[i for i in B.ad[j] if s['owner'][i]==p and s['troops'][i]]
    if not src:return orders
    return [z for z in orders if z[0] not in src and z[0]!=j]+[(i,j,s['troops'][i]) for i in src]


def adjust(B,s,p,data,orders,r):
    us,them,atk,pr,cut,goals,de=data;o=s['owner'];t=s['troops'];ad=B.ad
    if r.random()<.43:
        j=r.choice(goals)[0];sources=[i for i in ad[j] if o[i]==p and t[i]]
        if o[j]==p:sources.append(j)
        if not sources:return orders
        fractions=(1,.66,.25,.04);need=r.choice([100000,t[j]+1,int((t[j]+pr[j])*r.choice(fractions))+1])
        r.shuffle(sources);change={}
        for i in sources:
            m=min(t[i],need);change[i]=m;need-=m
            if not need:break
    else:
        i=r.choice(us); j=r.choice(ad[i]+[i]);m=t[i]
        if not m:return orders
        change={i:r.choice([m,m,min(m,t[j]+1),max(1,m//2),1])}
    new=[];budget={i:t[i]-v for i,v in change.items()}
    for i,k,m in orders:
        if i in change:
            m=min(m,budget[i]);budget[i]-=m
        if m:new.append((i,k,m))
    new.extend((i,j,m) for i,m in change.items() if i!=j and m)
    return new


def search(B,s,us,them,budget):
    start=time.perf_counter();deadline=start+budget;me=B.p;ot=1-me;r=B.rng;o=s['owner'];t=s['troops'];n=B.n
    pos=Position(B,s,us,them);policy=B.policy
    base=policy(s,me,us);standard=policy(s,ot,them)
    atlas=campaign.atlas(B,s,me,us); ea=campaign.atlas(B,s,ot,them)
    other=[];pks=[];weights=[]
    def add(orders,weight):
        pk=pack(s,B,ot,orders)
        if pk in pks:return
        other.append(orders);pks.append(pk);weights.append(weight)
    add(standard,2.);add([],1.1);add(policy(s,ot,them,1,base),1.7)
    add(campaign.plan(B,s,ot,them,ea,0),1.8)
    for _ in range(2):add(policy(s,ot,them,1),.8)
    for j in B.base:add(focus(B,s,ot,j,standard),1.0)
    neutral=([1.]*n,1.,.85,1.)
    if not hasattr(B,'advance'):horizon.setup(B);B.prior=neutral
    profiles,adj=horizon.mass(B,o,t)
    foe=(list(reversed(B.prior[0])),*B.prior[1:]); learn= getattr(B,'inferred',None)
    h_enemy=horizon.rollout_policy(B,ot,o,t,profiles[ot],adj,foe)
    add(h_enemy,1.5)
    pool={}
    def evaluate(orders):
        pk=pack(s,B,me,orders);k=tuple(sorted(pk[1].items())); entry=pool.get(k)
        if entry is None:entry=pool[k]=[orders,pk,[],0]
        vv=entry[2]
        for i in range(len(vv),len(pks)):
            score=pos.evaluate(pk,pks[i]);vv.append(score)
        lo=min(vv);v=[min(500.,x) for x in vv]
        score=.42*min(v)+.58*sum(x*y for x,y in zip(weights,v))/sum(weights) if lo<10000 else lo
        entry[3]=score;return entry
    best=evaluate(base)
    def consider(orders):
        nonlocal best
        trial=evaluate(orders)
        if trial[3]>best[3]:best=trial
    consider(horizon.rollout_policy(B,me,o,t,profiles[me],adj,B.prior))
    for j in B.base:consider(focus(B,s,me,j,base))
    for z in range(4):consider(campaign.plan(B,s,me,us,atlas,z))
    for e in other:consider(policy(s,me,us,1,e))
    for phase,frac in enumerate((.24,.47,.61)):
        i=0
        while time.perf_counter()<start+budget*frac and i<120:
            i+=1
            if i%12==0:orders=campaign.plan(B,s,me,us,atlas,i//12)
            elif i%8==0:orders=policy(s,me,us,1,r.choice(other))
            else:orders=adjust(B,s,me,us,best[0],r)
            consider(orders)
        if phase==2 or time.perf_counter()>deadline:break
        # Find an adversarial reply to the best current move (not just responses
        # to the unmodified heuristic). Then re-rank *all* tried moves against it.
        k=min(range(len(other)),key=lambda k:best[2][k]);counter=other[k];val=best[2][k]
        for i in range(28):
            if i<5:orders=policy(s,ot,them,i+1,best[0])
            elif i==5:orders=campaign.plan(B,s,ot,them,ea,1)
            else:orders=adjust(B,s,ot,them,counter,r)
            x=pos.evaluate(best[1],pack(s,B,ot,orders))
            if x<val:val=x;counter=orders
        old=len(other);add(counter,2.1)
        if len(other)>old:
            best=max([evaluate(entry[0]) for entry in list(pool.values())],key=lambda e:e[3]);consider(policy(s,me,us,1,counter))
    # Use a common set of opponent moves to break ties between tactically
    # viable plans. Simulate the real contested board, including disconnected armies.
    if best[3]>10000 or time.perf_counter()>deadline: return best[0]
    ranked=sorted(pool.values(),key=lambda z:-z[3]); candidates=[];seen=set()
    for z in ranked:
        if z[3]<best[3]-32:break
        key=(tuple(z[1][0]),tuple(z[2]))
        if key not in seen:candidates.append(z);seen.add(key)
        if len(candidates)==10:break
    strongest=min(range(len(other)),key=lambda i:best[2][i]); rivals=[other[0],other[strongest]]
    if rivals[0]==rivals[1]:rivals[1]=h_enemy
    final=best;score=-1e10
    for z in candidates:
        vals=[horizon.run(B,s,B.prior,foe,min(5,100-s['turn']),z[0],en)[0] for en in rivals]
        v=.45*z[3]+.40*min(vals)+.075*sum(vals)
        if v>score:score=v;final=z
        if time.perf_counter()>deadline:break
    return final[0]
