"""Differential checks, offline only. Run from repository root."""
import sys
sys.dont_write_bytecode = True
from pathlib import Path
import random

root = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(root / 'bot'), str(root)]
import engine
import main
import horizon
import tactics


def check():
    rng=random.Random(452943)
    draws=terminals=transitions=0
    for seed in range(800,900):
        w=engine.make_map(seed); g=engine.Game(w); p=seed%2
        b=main.Board(dict(w,you=p))
        for iteration in range(70):
            # Sample both reachable positions and arbitrary fragmented regions,
            # including >40 stacks, neutral ties and zero garrisons.
            if iteration%2==0 or g.winner is not None:
                g=engine.Game(w)
                if iteration:
                    g.owner=rng.choices([-1,0,1],k=g.n);g.owner[b.base[0]]=0;g.owner[b.base[1]]=1
                    g.troops=[rng.choice([0,1,2,5,39,40,85,rng.randrange(40)]) for _ in g.owner]
            s=g.view();orders=[[],[]]
            for i,side in enumerate(g.owner):
                if side<0:continue
                remaining=g.troops[i]
                for _ in range(rng.randrange(5)):
                    if remaining:
                        x=rng.randint(1,remaining); j=rng.choice(g.adj[i]); orders[side].append((i,j,x));remaining-=x
            o=s['owner'].copy();t=s['troops'].copy()
            prod=horizon.simulate(b,o,t,orders)
            pos=tactics.Position(b,s,b.prepare(s,p),b.prepare(s,1-p))
            got=pos.evaluate(tactics.pack(s,b,p,orders[p]),tactics.pack(s,b,1-p,orders[1-p]),True)
            g.step(*orders)
            assert (o,t)==(g.owner,g.troops)==got,(seed,iteration)
            assert not any(g.rejected)
            if prod is None:
                assert g.winner is not None;terminals+=1;draws+=g.winner=='draw'
            else:assert prod==[g.points[q]-s['points'][q] for q in (0,1)]
            transitions+=1
    print(f'{transitions} one-turn comparisons passed for both models; {terminals} base terminals ({draws} draws).')

if __name__=='__main__':check()
