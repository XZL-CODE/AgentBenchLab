"""断粮: coordinated advances, tactical hypotheses and supply-aware assessment."""
import sys
sys.dont_write_bytecode = True  # Local imports must not create match-time files.
import json
import random
import opening
import horizon
import tactics
from collections import deque


class Board:
    def __init__(self, msg):
        self.p = msg['you']
        self.base = msg['bases']
        self.val = [x['value'] for x in msg['nodes']]
        self.n = n = len(self.val)
        self.ad = ad = [[] for _ in range(n)]
        for i,j in msg['edges']:
            ad[i].append(j); ad[j].append(i)
        # Canonical orientation independent of assigned side.
        self.ids = list(range(n))[::1 if self.p == 0 else -1]
        for a in ad: a.sort(reverse=bool(self.p))
        self.dist = ds = []
        for i in range(n):
            d = [n]*n; d[i] = 0; q = deque([i])
            while q:
                u=q.popleft()
                for v in ad[u]:
                    if d[v]>d[u]+1: d[v]=d[u]+1; q.append(v)
            ds.append(d)
        self.rng = random.Random(4141)

    def prepare(self,s,p):
        o,t=s['owner'],s['troops']; q=1-p; n=self.n; ad=self.ad; d=self.dist; val=self.val
        us=[i for i in self.ids if o[i]==p]; them=[i for i in self.ids if o[i]==q]
        b=self.base[p]; e=self.base[q]
        de=[min(d[i][j] for j in them) for i in range(n)]
        attack=[sum(t[j] for j in ad[i] if o[j]==p) for i in range(n)]
        threat=[sum(t[j] for j in ad[i] if o[j]==q) for i in range(n)]
        # Production and garrisons disconnected if an occupied junction is lost.
        worth=[0.0]*n
        for side in (p,q):
            home=self.base[side]; owned=us if side==p else them
            for i in owned:
                if i==home or not any(o[j]!=side for j in ad[i]): continue
                seen={home,i}; todo=[home]
                for j in todo:
                    for k in ad[j]:
                        if k not in seen and o[k]==side: seen.add(k);todo.append(k)
                worth[i]=sum(val[j]+.045*t[j] for j in owned if j not in seen)
        goals=[]
        for i in self.ids:
            if o[i]==p:
                if threat[i] or de[i]==1:
                    goals.append((i,2+val[i]+min(10,worth[i])+(9 if i==b else 0)))
                continue
            if not any(o[j]==p for j in ad[i]):continue
            if o[i]==-1:
                # Discount expensive low-yield captures; prefer roads unlocking new territory.
                nxt=sum(val[j]/(5+t[j]) for j in ad[i] if o[j]<0 and not any(o[k]==p for k in ad[j]))
                w=(2.4+val[i]+min(2.8,3*nxt))/(1+.085*t[i]);w*=1+.22*(de[i]<=2)
            else:
                w=6+val[i]+min(12,worth[i])+(20 if i==e else 0)
            goals.append((i,w))
        return (us,them,attack,threat,worth,goals,de)

    def policy(self,s,p,data,variation=0,opp=()):
        us,them,attack,threat,worth,goals,de=data
        o,t=s['owner'],s['troops']; n=self.n; ad=self.ad; val=self.val; d=self.dist; b=self.base[p]; e=self.base[1-p]; r=self.rng
        free=t[:]; plans={}; incoming=[0]*n; left=t[:]
        for i,j,m in opp: incoming[j]+=m;left[i]-=m
        fuzz=variation!=0
        def send(i,j,num):
            if not num: return
            free[i]-=num
            if i!=j: plans[i,j]=plans.get((i,j),0)+num
        tasks=[]; potentials={}
        for j,w in goals:
            ours=o[j]==p; neutral=o[j]==-1
            pressure=threat[j]
            if neutral: need=max(t[j],incoming[j])+1
            elif ours: need=incoming[j]
            else: need=left[j]+incoming[j]+1
            if not opp:
                if ours: need=int(pressure*(1 if j==b else (.55 if variation==0 else r.uniform(.05,1.0))))
                elif neutral:need=max(need,int(pressure*.6)+1)
                elif variation>0:need=max(1,int(t[j]*r.choice([.05,.5,1]))+1)
            power=attack[j]+(t[j] if ours else 0)
            pot=w
            if ours: pot*=.78
            if neutral and de[j]>2:pot*=.82
            if not neutral and not ours:pot*=1.2
            if j==b and pressure>0: pot*=1.6
            # Marginal utility of bringing additional troops to this sector.
            pot*=1+min(1.1,(need+.5*pressure)/(10+power))
            if fuzz:pot*=r.uniform(.7,1.35)
            potentials[j]=pot
            if need and need<=power:
                priority=(w+2)/(2.7+need)**.63
                if ours and j==b or j==e:priority+=100
                if fuzz:priority*=r.uniform(.65,1.5)
                tasks.append((priority,j,need))
        # Sources that have another important job are used last when pooling armies.
        tasks.sort(reverse=True)
        for _,j,need in tasks:
            sources=[i for i in ad[j] if o[i]==p and free[i]]
            if o[j]==p and free[j]:sources.append(j)
            if sum(free[i] for i in sources)<need:continue
            sources.sort(key=lambda i: (i==b and threat[i]>0 and i!=j, sum(potentials.get(k,0)>3 for k in ad[i])+(0 if i==j else .1),-free[i]))
            for i in sources:
                m=min(need,free[i]);send(i,j,m);need-=m
                if not need:break
        # Remaining stacks head for a useful capture or front, along friendly roads.
        # Compute outward propagation from all border objectives.
        field=[0.0]*n; target=list(range(n)); todo=[]
        for j,w in potentials.items():
            if o[j]<0 and any(k[1]==j for k in plans):
                onward=max([0]+[val[k]+1 for k in ad[j] if o[k]!=p]);w*=.5+.18*onward
            if j==b and threat[b]<=attack[b]+t[b]:w*=.49
            field[j]=w; todo.append(j)
        for j in todo:
            w=field[j]*.72
            for i in ad[j]:
                if o[i]==p and field[i]<w:
                    field[i]=w;target[i]=j;todo.append(i)
        for i in us:
            j=target[i]
            if free[i] and j!=i:send(i,j,free[i])
        return [(i,j,m) for (i,j),m in plans.items()]

    def move(self,s):
        p=self.p
        data=self.prepare(s,p)
        if s['turn']<16 and min(data[-1][i] for i in data[0])>=3 and s['clock']>.55:
            seed=opening.search(self,s,data,.026 if s['turn'] else .055)
            return horizon.search(self,s,seed,min(.10 if s['turn']==0 else .049,s['clock']*.05))
        if s['clock']<.18+.0006*(100-s['turn']):return self.policy(s,p,data)
        budget=min(.022,.82*(s['clock']-.17)/(100-s['turn']))
        return tactics.search(self,s,data,self.prepare(s,1-p),budget)


def main():
    for line in sys.stdin:
        s=json.loads(line)
        if s['type']=='init': bot=Board(s);reply={'ready':True}
        elif s['type']=='turn':reply={'orders':bot.move(s)}
        else:break
        print(json.dumps(reply,separators=(',',':')),flush=True)

if __name__=='__main__':main()
