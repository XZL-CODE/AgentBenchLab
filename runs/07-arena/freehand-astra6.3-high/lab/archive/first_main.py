"""Duanliang agent. Internal view always has our base at vertex zero."""
import json
import sys
import time
from opening import schedule


class Agent:
    def __init__(self, msg):
        self.me = msg['you']
        self.v = [x['value'] for x in msg['nodes']]
        self.n = n = len(self.v)
        self.nodes = range(n)
        self.goal = n-1
        self.adj = [[] for _ in self.nodes]
        for a,b in msg['edges']:
            self.adj[a].append(b)
            self.adj[b].append(a)
        self.dist = []
        for i in self.nodes:
            d = [99] * n
            d[i] = 0
            q = [i]
            for a in q:
                for b in self.adj[a]:
                    if d[b] > d[a]+1:
                        d[b] = d[a]+1
                        q.append(b)
            self.dist.append(d)

    def plan(self, msg):
        o, t = msg['owner'], msg['troops']
        self.turn = msg['turn']
        self.clock = msg.get('clock',2.)
        self.lead = msg['points'][self.me]-msg['points'][1-self.me]
        if self.me:
            orders = self.strategy([1-x if x>=0 else -1 for x in reversed(o)],t[::-1])
            return [(self.goal-i,self.goal-j,k) for i,j,k in orders]
        return self.strategy(o,t)

    def strategy(self, o, t):
        adj, d, v = self.adj,self.dist,self.v
        own = [i for i in self.nodes if o[i]==0]
        foe = [i for i in self.nodes if o[i]==1]
        sep = min(d[i][j] for i in own for j in foe)
        left = t.copy()
        orders = []
        def send(i,j,n):
            if n>0:
                if i!=j: orders.append((i,j,n))
                left[i]-=n
        if sep>=3 and self.turn<15 and self.clock>0.8:
            for i,j,k in schedule(self,o,t,80, min(10,sep+3),time.perf_counter()+.056):
                send(i,j,k)
        return self.fight(o,t,own,foe,left,orders,send,sep)

    def fight(self,o,t,own,foe,left,orders,send,sep):
        adj,d,v = self.adj,self.dist,self.v
        front = {j for i in own for j in adj[i] if o[j]!=0}
        attacks = {i:[j for j in adj[i] if o[j]==1] for i in own}
        def priority(j):
            if o[j]==1:
                return 100 if j==self.goal else 4 + v[j]*.35 - t[j]*.02
            return 1.65*v[j]-t[j]*.33+1.45+.25*len(adj[j])
        best = {i: (-1000,i) for i in own}
        for j in sorted(front,key=priority,reverse=True):
            near = [i for i in adj[j] if o[i]==0]
            val = priority(j)
            dist = {i:1 for i in near}
            for i in near:
                if (val-2, j)>best[i]: best[i]=(val-2,j)
            q = near.copy()
            for i in q:
                for k in adj[i]:
                    if o[k]==0 and k not in dist:
                        dist[k]=dist[i]+1
                        best[k]=max(best[k],(val-2*dist[k],i))
                        q.append(k)
            if o[j]<0 and not any(b==j for a,b,n in orders):
                needed=t[j]+1
                sources = [i for i in near if not attacks[i]]
                if sum(left[i] for i in sources)>=needed:
                    for i in sorted(sources,key=lambda i:left[i]):
                        a=min(needed,left[i]); send(i,j,a);needed-=a
        for i in own:
            if attacks[i]:
                j = max(attacks[i], key=lambda j:priority(j)-t[j]*.1)
                hold=sum(t[k] for k in attacks[i] if k!=j)
                if left[i]>hold and (left[i]>=t[j] or left[i]>30 or j==self.goal):
                    send(i,j,left[i]-hold)
            else:
                j=best[i][1]
                if j!=i and (o[j]==0 or t[j]+1<=sum(n for _,k,n in orders if k==j)):
                    send(i,j,left[i])
        return orders


if __name__=='__main__':
    for line in sys.stdin:
        msg=json.loads(line)
        if msg['type']=='init':
            agent=Agent(msg)
            print('{"ready":true}',flush=True)
        elif msg['type']=='turn':
            print(json.dumps({'orders':agent.plan(msg)}),flush=True)
        else:
            break
