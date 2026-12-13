"""Single-turn reference policy: expand efficiently, route to nearest fronts, push."""
import sys, json

class Agent:
    def __init__(self, msg):
        self.me = msg['you']
        self.home = msg['bases'][self.me]
        self.goal = msg['bases'][1-self.me]
        self.v = [x['value'] for x in msg['nodes']]
        self.nodes = range(len(self.v))
        self.adj = [[] for i in self.nodes]
        for a,b in msg['edges']:
            self.adj[a].append(b)
            self.adj[b].append(a)
        self.dist = []
        for i in self.nodes:
            d = [99] * len(self.v)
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
        me, e = self.me, 1-self.me
        mine = [i for i in self.nodes if o[i]==me]
        front = {j for i in mine for j in self.adj[i] if o[j]!=me}
        attacks = {i:[j for j in self.adj[i] if o[j]==e] for i in mine}
        left = t.copy()
        orders = []
        def send(i,j,n):
            if n>0:
                orders.append((i,j,n))
                left[i]-=n
        def priority(j):
            if o[j]==e:
                return 100 if j==self.goal else 4 + self.v[j]*.35 - t[j]*.02
            return 1.65*self.v[j]-t[j]*.33+1.45+.25*len(self.adj[j])
        best = {i: (-1000,i) for i in mine}
        for j in sorted(front,key=priority,reverse=True):
            near = [i for i in self.adj[j] if o[i]==me]
            val = priority(j)
            dist = {i:1 for i in near}
            for i in near:
                if (val-2, j)>best[i]: best[i]=(val-2,j)
            q = near.copy()
            for i in q:
                for k in self.adj[i]:
                    if o[k]==me and k not in dist:
                        dist[k]=dist[i]+1
                        best[k]=max(best[k],(val-2*dist[k],i))
                        q.append(k)
            if o[j]<0:
                needed=t[j]+1
                sources = [i for i in near if not attacks[i]]
                if sum(left[i] for i in sources)>=needed:
                    for i in sorted(sources,key=lambda i:left[i]):
                        a=min(needed,left[i]); send(i,j,a);needed-=a
        for i in mine:
            if attacks[i]:
                j = max(attacks[i], key=lambda j:priority(j)-t[j]*.1)
                hold=sum(t[k] for k in attacks[i] if k!=j)
                if left[i]>hold and (left[i]>=t[j] or left[i]>30 or j==self.goal):
                    send(i,j,left[i]-hold)
            else:
                j=best[i][1]
                if j!=i and (o[j]==me or t[j]+1<=sum(n for _,k,n in orders if k==j)):
                    send(i,j,left[i])
        return orders

if __name__=='__main__':
    for line in sys.stdin:
        msg=json.loads(line)
        if msg['type']=='init':
            agent=Agent(msg); print('{"ready":true}',flush=True)
        elif msg['type']=='turn':
            print(json.dumps({'orders':agent.plan(msg)}),flush=True)
        else: break
