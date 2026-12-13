"""One-turn simultaneous move search. Candidate orders are shared across hypotheses."""
import time
import campaign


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


def search(B,s,us,them,budget):
    start=time.perf_counter(); deadline=start+budget; me=B.p;ot=1-me;r=B.rng;o=s['owner'];t=s['troops'];n=B.n
    pos=Position(B,s,us,them);policy=B.policy
    base=policy(s,me,us); standard=policy(s,ot,them);empty=[]
    other=[]; pks=[];weights=[]
    def addopp(orders,weight):
        pk=pack(s,B,ot,orders)
        if pk in pks:return
        other.append(orders);pks.append(pk);weights.append(weight)
    addopp(standard,2.2);addopp([],1.5);addopp(policy(s,ot,them,1,base),1.8)
    for j in range(3):addopp(policy(s,ot,them,1),1)
    if us[3][B.base[me]]:addopp(focus(B,s,ot,B.base[me],standard),1.6)
    if us[2][B.base[ot]]:addopp(focus(B,s,ot,B.base[ot],standard),1.3)
    # One force concentration on a non-base cut point or large stack.
    atlas=campaign.atlas(B,s,me,us); ea=campaign.atlas(B,s,ot,them)
    addopp(campaign.plan(B,s,ot,them,ea,0),1.7)
    hot=[(us[4][j]+us[3][j]/(2+t[j]),j) for j in us[0] if us[3][j] and j!=B.base[me]]
    if hot:addopp(focus(B,s,ot,max(hot)[1],standard),.7)
    seen={};best=-1e10;answer=base;total=sum(weights)
    def examine(orders):
        nonlocal best,answer
        key=tuple(sorted(orders))
        if key in seen:return seen[key]
        pk=pack(s,B,me,orders);v=[pos.evaluate(pk,e) for e in pks];lo=min(v)
        # Don't sacrifice a guaranteed win for a more spectacular one. Equally,
        # a speculative win should not swamp the positional alternatives.
        if lo>10000:sc=lo
        else:
            v=[min(600,x) for x in v];sc=.30*min(v)+.70*sum(x*y for x,y in zip(v,weights))/total
        if sc>best:best=sc;answer=orders
        seen[key]=sc;return sc
    examine(base)
    for orders in (focus(B,s,me,B.base[ot],base),focus(B,s,me,B.base[me],base),empty):examine(orders)
    for style in range(5):examine(campaign.plan(B,s,me,us,atlas,style))
    for e in other:
        examine(policy(s,me,us,1,e))
    it=0
    while time.perf_counter()<deadline and it<120:
        it+=1
        if it%9==0:orders=campaign.plan(B,s,me,us,atlas,it)
        elif it%5==0:orders=policy(s,me,us,1,r.choice(other))
        else:
            i=r.choice(us[0]);j=r.choice(B.ad[i]+[i]);m=t[i]
            if not m:continue
            if it%6==1:
                orders=focus(B,s,me,j,answer)
            else:
                orders=[z for z in answer if z[0]!=i]
                if i!=j:
                    m=r.choice([m,m,min(m,t[j]+1),max(1,m//2)])
                    orders.append((i,j,m))
                    for _,k,x in [z for z in answer if z[0]==i]:
                        amt=min(t[i]-m,x)
                        if amt:orders.append((i,k,amt));m+=amt
        examine(orders)
    return answer
