"""Strategic routes: occupy useful interior resources and stage at a contested crossing."""

def atlas(B,s,p,data):
    us,them,atk,enemy,cut,goals,de=data;n=B.n;val=B.val;ad=B.ad;o=s['owner'];t=s['troops']; b=B.base[p];e=B.base[1-p];ds=B.dist
    econ=sum(val[i] for i in us); goals=[]
    for j in B.ids:
        if o[j]==p:continue
        neutral=o[j]<0
        exposed=enemy[j];power=atk[j]
        if neutral:
            high=val[j]*1.65+2.2+min(3,sum(.45*val[k] for k in ad[j] if o[k]<0 and not atk[k]))
            w=high/(.56+.065*t[j])
        else:
            w=8.6+1.25*val[j]+.8*min(12,cut[j])+10*.68**ds[j][e]+(30 if j==e else 0)
        w*=1+.25*.7**ds[j][e]
        # Walk outward from objective, entering friendly nodes only.
        dd={j:0};todo=[j];nxt={}
        for v in todo:
            for i in ad[v]:
                if o[i]==p and i not in dd:
                    dd[i]=dd[v]+1;todo.append(i);nxt[i]=v
        if len(dd)>1:goals.append((j,w,nxt,dd))
    return goals


def plan(B,s,p,data,goals,style):
    us,them,atk,pressure,cut,_,de=data; o=s['owner'];t=s['troops'];val=B.val;r=B.rng;ad=B.ad;b=B.base[p];e=B.base[1-p]
    free=t[:];orders={}; claim={};cover={}; strength=style%4
    def send(i,j,m):
        if i!=j and m:orders[i,j]=orders.get((i,j),0)+m
        free[i]-=m
    if pressure[b]:
        # The base is never lost on a tie.
        need=pressure[b]
        for i in [b]+[k for k in ad[b] if o[k]==p]:
            m=min(need,free[i]);send(i,b,m);need-=m
    jobs=[]; prospect={}; choices={i:[] for i in us}
    for j,w,nxt,ds in goals:
        neutral=o[j]<0
        if neutral:w*= (1.6,1.05,1.2,.70)[strength]
        elif j==e:w*=(.95,1.,1.4,1.6)[strength]
        else:w*=r.uniform(.6,1.3) if style else 1
        if style:w*=r.uniform(.74,1.31)
        need=t[j]+1
        if not neutral:
            need=max(1,int(t[j]*(1,.82,.48,.96)[strength])+1)
        if j==e:need=t[j]+1
        weight=w/(1+.028*(need+pressure[j]))
        if atk[j]>=need:jobs.append((weight*(2.1 if neutral else 1.0)*(1+4*(j==e)),j,need))
        prospect[j]=weight
        for i,k in nxt.items():choices[i].append((weight*.73**(ds[i]-1),j,k))
    for _,j,need in sorted(jobs,reverse=True):
        src=[i for i in ad[j] if o[i]==p and free[i]]
        if sum(free[i] for i in src)<need:continue
        for i in sorted(src,key=lambda i:pressure[i]-.12*free[i]):
            m=min(need,free[i]);send(i,j,m);need-=m
            if not need:break
        claim[j]=True
    # Each interior source routes to a campaign. Avoid oversaturating isolated
    # farms; keep the vanguard together just outside a heavily defended node.
    load={}
    for i in sorted(us,key=lambda i:-free[i]):
        if not free[i] or not choices[i]:continue
        top=-1;jbest=i
        for w,j,k in choices[i]:
            neu=o[j]<0
            w/=1+(.09 if neu else .013)*load.get(j,0)
            if neu and j in claim:
                w*=.23 if all(o[v]==p for v in ad[j]) else .72
            if k==j and not neu and j!=e and free[i]+atk[j]*.35<.90*(t[j]+pressure[j]):
                # Store front troops instead of feeding them into superior reinforcements.
                if strength in (0,1,3):k=i
            if w>top:top=w;jbest=k;goal=j
        m=free[i];send(i,jbest,m);load[goal]=load.get(goal,0)+m
    return [(i,j,m) for (i,j),m in orders.items()]


def column(B,s,p,data,style):
    """Build a supply column along cheap routes through the opposing front."""
    from heapq import heappop,heappush
    us,them,atk,th,cut,_,de=data;ad=B.ad;o=s['owner'];t=s['troops'];n=B.n;b=B.base[p];e=B.base[1-p];q=1-p;r=B.rng
    cost=[];free=t[:];orders=[];val=B.val
    for i,u in enumerate(o):
        if u==p:c=1.
        elif u==q:c=1.55+max(0,t[i]+.27*th[i]-.4*atk[i])*.09
        else:c=1.5+.13*t[i]-.14*val[i]
        cost.append(c*(r.uniform(.78,1.22) if style else 1.))
    goal=e
    if style==1 and them:
        goal=max(them,key=lambda j: min(15,cut[j])*1.8+3*val[j]-2*min(B.dist[i][j] for i in us)+r.uniform(-2,2))
    elif style==2 and any(u<0 for u in o):
        goal=max((j for j in B.ids if o[j]<0),key=lambda j:val[j]*2.8-t[j]*.18-1.8*min(B.dist[i][j] for i in us)+r.uniform(-2,2))
    d=[999.]*n;way=list(range(n));d[goal]=0;todo=[(0.,goal)]
    while todo:
        dd,j=heappop(todo)
        if d[j]!=dd:continue
        nd=dd+cost[j]
        for i in ad[j]:
            if d[i]>nd:d[i]=nd;way[i]=j;heappush(todo,(nd,i))
    # Keep efficient conquests on the way; avoid parking small units in the rear.
    jobs=[]
    for j in B.ids:
        if o[j]<0 and atk[j]>t[j] and (style!=3 or d[j]<=d[b]):jobs.append((val[j]/(3+t[j]),j,t[j]+1))
    if th[b]:jobs.append((100,b,th[b]))
    for _,j,need in sorted(jobs,reverse=True):
        src=([b] if j==b else [])+[i for i in ad[j] if o[i]==p and free[i]]
        if sum(free[i] for i in src)<need and j!=b:continue
        for i in src:
            m=min(need,free[i]);free[i]-=m;need-=m
            if i!=j and m:orders.append((i,j,m))
            if not need:break
    for i in us:
        j=way[i]
        if not free[i] or i==j:continue
        if o[j]==q and atk[j]<t[j]+th[j]*(.8 if style%2 else .42) and style!=3:continue
        orders.append((i,j,free[i]))
    return orders
