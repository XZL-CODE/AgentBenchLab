"""打一对 bot，收集和首轮报告同口径的逐回合统计：据点、兵力、夺点、派兵、占营。

    python runs/07-arena/_judge/2026-12-22/pairstats.py 甲/bot 乙/bot 9001-9048 结果.json [并行局数，默认 3]
"""
import collections, json, shutil, sys, tempfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
ROOT = Path(__file__).resolve().parents[4] / 'scenarios/07-arena'
sys.path[:0] = [str(ROOT / 'judge'), str(ROOT / 'task')]
import replay, arena

def job(a):
    A, B, seed, swap = a
    world, frames, res = replay.record(B, A, seed) if swap else replay.record(A, B, seed)
    me = 1 if swap else 0
    out = dict(seed=seed, swap=swap, turns=res['turns'], reason=res['reason'], fault=[res['fault'][me], res['fault'][1-me]],
               clock=[res['clock_used'][me], res['clock_used'][1-me]], rejected=[res['rejected'][me], res['rejected'][1-me]],
               points=[res['points'][me], res['points'][1-me]],
               result='draw' if res['winner'] == 'draw' else 'win' if res['winner'] == me else 'loss')
    line = {}
    for f in frames:
        t = f['turn']
        own, tr = f['owner'], f['troops']
        line[t] = [[sum(o == p for o in own), sum(x for o, x in zip(own, tr) if o == p), max([x for o, x in zip(own, tr) if o == p], default=0)] for p in (me, 1-me)]
    out['line'] = {t: line[t] for t in (4, 8, 12, 16, 20, 24, 32, 48, 64, 80, 99) if t in line}
    ev = collections.Counter()
    for f, g in zip(frames, frames[1:]):
        t = f['turn']
        for i, (x, y) in enumerate(zip(f['owner'], g['owner'])):
            if y >= 0 and x != y:
                who = 'A' if y == me else 'B'
                kind = 'neutral' if x == -1 else 'enemy'
                ev[f'{who}:{kind}:{"0-8" if t < 8 else "9-16" if t < 16 else "17-24" if t < 24 else "25+"}'] += 1
        if t < 24:
            for p, who in ((me, 'A'), (1-me, 'B')):
                ev[f'{who}:sent'] += sum(o[2] for o in f['orders'][p] if f['owner'][o[1]] == 1 - p)
    out['ev'] = dict(ev)
    return out

def main():
    A, B, seeds, target = sys.argv[1:5]
    jobs = int(sys.argv[5]) if len(sys.argv) > 5 else 3
    with tempfile.TemporaryDirectory() as tmp:
        a, b = (str(shutil.copytree(src, Path(tmp) / n, ignore=shutil.ignore_patterns('__pycache__'))) for src, n in ((A, 'a'), (B, 'b')))
        todo = [(a, b, s, w) for s in arena.parse_seeds(seeds) for w in (False, True)]
        with ProcessPoolExecutor(jobs) as pool:
            games = list(pool.map(job, todo))
    json.dump(games, open(target, 'w'))
    show(games, A, B)

def show(games, A, B):
    n = len(games); c = collections.Counter(g['result'] for g in games)
    base = [g for g in games if g['reason'] == '占领对方大本营']
    print(f"{A} vs {B}: {n} games  {c['win']}-{c['draw']}-{c['loss']}  rate {(c['win']+c['draw']/2)/n:.1%}")
    print(f"  ended by base capture {len(base)}: A {sum(g['result']=='win' for g in base)} / B {sum(g['result']=='loss' for g in base)}; faults {[sum(bool(g['fault'][i]) for g in games) for i in (0,1)]}, rejected {[sum(g['rejected'][i] for g in games) for i in (0,1)]}, max clock {[max(g['clock'][i] for g in games) for i in (0,1)]}")
    by = collections.defaultdict(list)
    for g in games: by[g['seed']].append(g['result'])
    print(f"  both sides won by A {sum(v==['win','win'] for v in by.values())}, by B {sum(v==['loss','loss'] for v in by.values())} of {len(by)} maps")
    for t in (4, 8, 12, 16, 20, 24, 32, 48):
        rows = [g['line'].get(t) or g['line'].get(str(t)) for g in games]; rows = [r for r in rows if r]
        if rows:
            m = lambda i, j: sum(r[i][j] for r in rows) / len(rows)
            print(f"  turn {t:>2} (n={len(rows)}): nodes {m(0,0):.1f}/{m(1,0):.1f} troops {m(0,1):.0f}/{m(1,1):.0f} biggest {m(0,2):.1f}/{m(1,2):.1f}")
    e = lambda k: sum(g['ev'].get(k, 0) for g in games) / n
    print("  per game A/B: " + "; ".join(f"{lab} {e('A:'+k):.1f}/{e('B:'+k):.1f}" for lab, k in (("neutral t0-8", "neutral:0-8"), ("enemy taken t9-16", "enemy:9-16"), ("enemy taken t17-24", "enemy:17-24"), ("troops sent at enemy <t24", "sent"))))

if __name__ == '__main__':
    main()
