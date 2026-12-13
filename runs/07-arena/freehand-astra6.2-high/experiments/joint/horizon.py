"""Short joint rollouts with strategic biases held fixed over several turns."""
import time


def setup(B):
    n=B.n; inf=1<<n
    B.routes=[[(k,j,B.dist[i][j]) for j in B.ids for k in B.ad[i] if B.dist[k][j]==B.dist[i][j]-1] for i in range(n)]
    B.advance=[[.75**max(0,B.dist[j][B.base[1-p]]-1) for j in range(n)] for p in (0,1)]


def genes(B,p,parent=None):
    r=B.rng;val=B.val;n=B.n
    if parent is not None and r.random()<.73:
        w,eco,agg,stage=parent; w=w.copy()
        for _ in range(r.randrange(1,n//2+1)): w[r.randrange(n)]*=r.uniform(.52,1.75)
        return w,eco*r.uniform(.85,1.18),agg,stage
    target=r.choice(B.ids);rad=r.uniform(.5,1.8)
    w=[r.uniform(.72,1.25)*(1+rad*.5**B.dist[i][target]) for i in range(n)]
    return w,r.uniform(.65,1.7),r.uniform(.38,1.1),r.uniform(.4,1.5)


def rollout_policy(B,p,o,t,us,adjmass,gene):
    n=B.n;ad=B.ad;val=B.val;dist=B.dist;base=B.base; b=base[p];e=base[1-p];q=1-p
    own,enemy=adjmass[p],adjmass[q];bias,econ,agg,stage=gene
    free=t.copy();pot=[0.]*n;nxt=list(range(n));jobs=[];orders=[];todo=[]
    for i in B.ids:
        if not own[i] and o[i]!=p:continue
        neu=o[i]<0
        if neu:
            w=(2.2+val[i]*1.45+.35*len(ad[i])+1.8*B.advance[p][i])*econ/(.65+.08*t[i]);need=max(t[i]+1,int(enemy[i]*agg)+1)
        elif o[i]==p:
            if not enemy[i]:continue
            w=(4+val[i])*(1.4 if i==b else .85);need=int(enemy[i]*(1 if i==b else .5*agg))
        else:
            w=(6+val[i]+5*B.advance[p][i])*(3 if i==e else 1);need=int(t[i]*agg+.27*enemy[i])+1
        w*=bias[i];power=own[i]+(t[i] if o[i]==p else 0)
        if power>=need>0:
            jobs.append(((100 if i in base and not neu else 0)+w/(3+need)**.59,i,need))
        if o[i]==p:w*=.8
        pot[i]=w;todo.append(i)
    for _,j,need in sorted(jobs,reverse=True):
        if o[j]==p:
            m=min(need,free[j]);free[j]-=m;need-=m
        if need and sum(free[i] for i in ad[j] if o[i]==p)>=need:
            for i in ad[j]:
                if o[i]==p and free[i]:
                    m=min(need,free[i]);orders.append((i,j,m));free[i]-=m;need-=m
                    if not need:break
            if o[j]<0:pot[j]*=.87 if any(o[k]!=p for k in ad[j]) else .25
    for j in todo:
        v=pot[j]*.73
        for i in ad[j]:
            if o[i]==p and v>pot[i]:pot[i]=v;nxt[i]=j;todo.append(i)
    for i in us:
        j=nxt[i]
        if free[i] and i!=j and (o[j]!=q or t[j]+enemy[j]<own[j]*stage):orders.append((i,j,free[i]))
    return orders


def simulate(B,o,t,orders):
    n=B.n;ad=B.ad;val=B.val; f=[[0]*n for _ in range(2)];arrival=[{},{}]
    for i,p in enumerate(o):
        if p>=0:f[p][i]=t[i]
    for p in (0,1):
        v=f[p];a=arrival[p];other=arrival[1-p]; w=f[1-p]
        for i,j,m in orders[p]:
            v[i]-=m;a[i,j]=a.get((i,j),0)+m;v[j]+=m
        if p:
            for (i,j),m in a.items():
                opp=other.get((j,i),0)
                if opp:x=min(m,opp);v[j]-=x;w[i]-=x
    aa,bb=f
    for i in range(n):
        a,b=aa[i],bb[i];g=t[i] if o[i]<0 else 0
        if a>b and a>g:o[i]=0;t[i]=a-max(b,g)
        elif b>a and b>g:o[i]=1;t[i]=b-max(a,g)
        elif g>a and g>b:t[i]=g-max(a,b)
        else:t[i]=0
    if any(o[b]!=p for p,b in enumerate(B.base)):return None
    fed=set();prod=[0,0]
    for p,b in enumerate(B.base):
        q=[b];fed.add(b)
        for i in q:
            prod[p]+=val[i]
            if t[i]<40:t[i]=min(40,t[i]+val[i])
            for j in ad[i]:
                if o[j]==p and j not in fed:fed.add(j);q.append(j)
    for i,p in enumerate(o):
        if p>=0 and i not in fed:
            t[i]=t[i]*4//5
            if not t[i]:o[i]=-1
    return prod


def mass(B,o,t):
    adj=[[0]*B.n,[0]*B.n];us=[[],[]]
    for i in B.ids:
        p=o[i]
        if p>=0:
            us[p].append(i);v=adj[p]
            for j in B.ad[i]:v[j]+=t[i]
    return us,adj


def run(B,s,g,h,depth,root=None):
    p=B.p;q=1-p;o=s['owner'].copy();t=s['troops'].copy();score=0;first=None;dv=0
    for d in range(depth):
        us,adj=mass(B,o,t);a=rollout_policy(B,p,o,t,us[p],adj,g) if d or root is None else root
        if not d:first=a
        b=rollout_policy(B,q,o,t,us[q],adj,h)
        prod=simulate(B,o,t,(b,a) if p else (a,b))
        if prod is None:
            win=int(o[B.base[q]]==p)-int(o[B.base[p]]==q)
            return score*.45+win*(180+12*(depth-d)),first
        dv=prod[p]-prod[q];score+=dv
    troop=0;outer=0
    for i,u in enumerate(o):
        if u>=0:
            sign=1 if u==p else -1;outer+=sign*(1.5+B.advance[u][i]*6);troop+=sign*t[i]*(1+.34*B.advance[u][i])
    return .72*score+6.5*dv+.8*troop+outer,first


def search(B,s,root,budget):
    end=time.perf_counter()+budget;r=B.rng;p=B.p;ot=1-p
    neutral=([1.]*B.n,1.,.88,1.)
    if not hasattr(B,'advance'):setup(B);B.prior=neutral
    mirror=lambda ge: (list(reversed(ge[0])),*ge[1:])
    # Enemy economic, direct, and mirror-of-best plans. Keep the comparison fair
    # (common enemy policies for all candidates), not a lucky random opponent.
    enemies=[neutral,mirror(B.prior),([1+x*.8 for x in B.advance[ot]],.78,.6,1.45)]
    depth=9;best=-1e10;winner=[];parents=[B.prior];rank=[]
    for i in range(150):
        g=parents[0] if i==0 else neutral if i==1 else genes(B,p,r.choice(parents) if i%3 else None)
        first=root if i<2 or i%7==0 else None
        a,orders=run(B,s,g,enemies[0],depth,first)
        if i>3 and a<best-28:continue
        b,_=run(B,s,g,enemies[2],depth,orders);c,_=run(B,s,g,enemies[1],depth,orders)
        value=.50*min(a,b,c)+(a+b+c)/6
        if value>best:best=value;winner=orders;B.prior=g
        rank.append((value,i,g));rank.sort(key=lambda x:-x[0]);del rank[5:];parents=[x[2] for x in rank]
        if time.perf_counter()>=end:break
    return winner
