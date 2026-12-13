from policy import moves
from search import choose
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
        reserve = ()
        if sep>=3 and self.turn<15 and self.clock>0.8:
            reserve = schedule(self,o,t,110,min(9,sep+3),time.perf_counter()+.056)
        if (reserve and sep>3) or self.clock < .24:
            return moves(self,o,t,0,reserved=reserve)
        budget = min(.024,(self.clock-.22)/min(53,100-self.turn))
        return choose(self,o,t,time.perf_counter()+budget,reserve)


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
