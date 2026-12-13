"""Fit last turn's hidden orders to the resulting public board.
Only a hypothesis: the inverse problem has many equivalent solutions.
"""
import horizon


def infer(B,s):
    memo=getattr(B,'last',None)
    if not memo:return [],0.
    old,ours,models=memo;p=B.p;q=1-p;ov=old['owner'];tr=old['troops'];o=s['owner'];t=s['troops'];r=B.rng
    def dist(orders):
        v=ov.copy();u=tr.copy();horizon.simulate(B,v,u,(orders,ours) if p else (ours,orders))
        return sum(abs(b-y) if a==x else b+y+3 for a,b,x,y in zip(v,u,o,t))
    errors=[dist(m) for m in models];k=min(range(len(models)),key=errors.__getitem__);score=errors[k];guess=models[k]
    original=score;src=[i for i in B.ids if ov[i]==q and tr[i]>0]
    # Coordinate descent over a single source's alternative routes. Preserve all
    # other hypotheses' flows; stop when they exactly explain the observation.
    r.shuffle(src)
    for i in src:
        if score==0:break
        fixed=[z for z in guess if z[0]!=i];local=[z for z in guess if z[0]==i];save=local
        for j in B.ad[i]+[i]:
            m=tr[i]
            for x in (m,min(tr[j]+1,m),max(1,m//2)) if j!=i else (0,):
                alt=[(i,j,x)] if x else [];v=dist(fixed+alt)
                if v<score:score=v;save=alt
                if score==0:break
            if score==0:break
        guess=fixed+save
    predicted=[];free=t.copy()
    for i,j,m in guess:
        if o[i]!=q or not tr[i]:continue
        x=min(free[i],round(t[i]*m/tr[i]));free[i]-=x
        if x:predicted.append((i,j,x))
    return predicted,3.0/(1+.12*score)+.2
