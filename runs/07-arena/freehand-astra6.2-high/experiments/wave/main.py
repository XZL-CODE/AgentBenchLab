"""Independent stress opponent: a concentrated column with opportunistic side farms."""
import json
import sys
import heapq


def move(s):
    o=s['owner'];t=s['troops'];n=len(t);home,goal=bases[p],bases[1-p]
    ours=[i for i in range(n) if o[i]==p];opp=1-p;d=[1e6]*n;d[goal]=0;via={};q=[(0,goal)]
    pressure=[sum(t[j] for j in adj[i] if o[j]==opp) for i in range(n)]
    while q:
        dd,i=heapq.heappop(q)
        if dd!=d[i]:continue
        cost=1 if o[i]==p else 1.2+(.09*t[i]+.045*pressure[i] if o[i]==opp else .16*t[i]-.23*val[i]);nc=dd+cost
        for j in adj[i]:
            if nc<d[j]:via[j]=i;d[j]=nc;heapq.heappush(q,(nc,j))
    free=t.copy();orders=[]
    def take(j,need):
        src=[i for i in adj[j] if o[i]==p];src.sort(key=lambda i:d[i],reverse=True)
        if o[j]==p:src.insert(0,j)
        if sum(free[i] for i in src)<need:return
        for i in src:
            x=min(need,free[i]);free[i]-=x;need-=x
            if x and i!=j:orders.append([i,j,x])
            if not need:break
    take(goal,t[goal]+pressure[goal]+1);take(home,pressure[home]);
    for j in sorted((i for i in range(n) if o[i]==-1),key=lambda i:(t[i]+1)/(val[i]+.4*len(adj[i]))):
        if any(via.get(i)==j for i in ours) or val[j]>1 or s['turn']<5:take(j,max(t[j],pressure[j])+1)
    for i in ours:
        if free[i]:orders.append([i,via[i],free[i]])
    return orders

for line in sys.stdin:
    s=json.loads(line)
    if s['type']=='init':
        p=s['you'];bases=s['bases'];val=[x['value'] for x in s['nodes']];adj=[[] for _ in val]
        for i,j in s['edges']:adj[i].append(j);adj[j].append(i)
        ans={'ready':True}
    elif s['type']=='turn':ans={'orders':move(s)}
    else:break
    print(json.dumps(ans),flush=True)
