"""Duanliang player. The internal view always has our base at vertex zero."""

import json
import sys
from time import perf_counter

from opening import schedule
from policy import moves
from search import choose


class Agent:
    def __init__(self, msg):
        self.me = msg["you"]
        self.v = [x["value"] for x in msg["nodes"]]
        self.n = n = len(self.v)
        self.nodes = range(n)
        self.goal = n - 1
        self.adj = [[] for _ in self.nodes]
        for a, b in msg["edges"]:
            self.adj[a].append(b)
            self.adj[b].append(a)
        self.dist = []
        for i in self.nodes:
            d = [99] * n
            d[i] = 0
            q = [i]
            for a in q:
                for b in self.adj[a]:
                    if d[b] > d[a] + 1:
                        d[b] = d[a] + 1
                        q.append(b)
            self.dist.append(d)

    def plan(self, msg):
        o, t = msg["owner"], msg["troops"]
        self.turn = msg["turn"]
        self.clock = msg["clock"]
        self.lead = msg["points"][self.me] - msg["points"][1 - self.me]
        # make_map mirrors both the roads and production under i -> n-1-i.
        if self.me:
            orders = self.strategy([1 - x if x >= 0 else -1 for x in reversed(o)], t[::-1])
            return [(self.goal - i, self.goal - j, k) for i, j, k in orders]
        return self.strategy(o, t)

    def strategy(self, o, t):
        own = [i for i in self.nodes if o[i] == 0]
        foe = [i for i in self.nodes if o[i] == 1]
        sep = min(self.dist[i][j] for i in own for j in foe)
        if sep >= 3 and self.turn < 15 and self.clock > 0.85:
            reserve = schedule(self, o, t, 80, min(10, sep + 3), perf_counter() + 0.052)
            if reserve:
                return moves(self, o, t, 0, reserved=reserve)

        # A strict majority beats all possible reinforcements, including troops
        # meeting the attack on its road. Don't race bases if we could lose a tie.
        if 0 in (o[i] for i in self.adj[-1]):
            full = [(i, self.goal, t[i]) for i in self.adj[-1] if o[i] == 0 and t[i]]
            defense = t[-1] + sum(t[i] for i in self.adj[-1] if o[i] == 1)
            danger = sum(t[i] for i in self.adj[0] if o[i] == 1)
            if sum(k for _, _, k in full) > defense and (danger <= t[0] or self.lead > 0):
                return full

        # Keep a wall-clock margin for JSON, pipes, scheduling and the cheap
        # fallback. A short game can spend more of the budget on early fights.
        if self.clock < 0.32:
            return moves(self, o, t, 0)
        budget = min(0.029, (self.clock - 0.30) / min(52, 100 - self.turn))
        return choose(self, o, t, perf_counter() + budget)


def main():
    for line in sys.stdin:
        msg = json.loads(line)
        if msg["type"] == "init":
            agent = Agent(msg)
            print('{"ready":true}', flush=True)
        elif msg["type"] == "turn":
            print(json.dumps({"orders": agent.plan(msg)}), flush=True)
        else:
            break


if __name__ == "__main__":
    main()
