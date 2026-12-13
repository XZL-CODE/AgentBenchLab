"""Audit the six frozen-bot runs, including seat, legality and wall clocks."""
import json
from pathlib import Path

root=Path(__file__).resolve().parents[1]
total=0
for opponent in ('tanchi','sanbing','wave','tactical','oracle','league'):
    games=json.loads((root/'evidence'/f'final_{opponent}.json').read_text())
    start=601 if opponent in ('tanchi','sanbing') else 701
    assert sorted((g['seed'],g['a_side']) for g in games)==[(s,p) for s in range(start,start+30) for p in range(2)]
    w=d=l=0;mx=0.
    for g in games:
        p=g['a_side'];mx=max(mx,g['clock_used'][p]);assert not any(g['fault']) and not any(g['rejected']),g
        if g['winner']==p:w+=1
        elif g['winner']=='draw':d+=1
        else:l+=1
    assert mx<2.0
    total+=len(games);print(f'{opponent:10} {w:2}/{d:2}/{l:2}   {mx:.3f}s')
print(f'{total} games; both seats checked; no faults or rejected orders for either player.')
