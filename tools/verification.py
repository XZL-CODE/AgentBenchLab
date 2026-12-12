"""Recheck submitted artifacts without trusting a participant's score."""
import json
from pathlib import Path
import subprocess
import sys

ROOT=Path(__file__).resolve().parents[1]


def invoke(relative, *argv):
    cmd=[sys.executable, '-B', str(ROOT/'judges'/relative), *map(str,argv)]
    p=subprocess.run(cmd, capture_output=True, encoding='utf-8', timeout=300)
    if p.returncode not in (0,1) or not p.stdout:
        raise ValueError('裁判未能运行，单独检查环境。'+p.stderr[-450:])
    return json.loads(p.stdout)


def objective(cid, work, state, code, phase, seed):
    if cid=='02':
        result=invoke('02-discovery/judge.py','grade','--state',state,'--team',code,'--submission',work)
        n=result['count']
        ratio=result.get('exact',0)/n
        cap=result['used']+result['remaining']
        accuracy=15/(1+result['total_absolute_error']/n/10) if result['valid'] else 0
        return result,{'预测准确':30*ratio, '预测误差':accuracy,
                       '样本效率':10*ratio*(1-0.5*result['used']/cap) if result['used'] else 0}
    if cid=='03':
        if not (work/'project'/'paper.py').is_file():
            return {'error':'缺少原项目入口'},{}
        r=invoke('03-legacy/verify.py',work/'project')
        fixes=[t for t in r['checks'] if t['id'] not in ('L01','L12')]
        return r,{'缺陷修复':30*sum(t['ok'] for t in fixes)/len(fixes)}
    if cid=='04':
        out,marks={},{}
        for name,weight,start,reduced in [('收益',40,0,False),('泛化',15,4,False),('压力适应',10,8,True)]:
            seeds=','.join(str(seed+i) for i in range(start,start+4))
            args=['grade','--submission',work,'--seeds',seeds]
            if reduced:
                args.append('--reduced-fleet')
            data=invoke('04-optimizer/judge.py',*args)
            out[name]=data
            marks[name]=weight*sum(min(1,max(0,t['profit'])/t['upper_bound'])
                    for t in data['cases'] if t['valid'] and t['upper_bound']>0)/data['count']
        return out,marks
    if cid=='05':
        r=invoke('05-investigation/verify.py',work,'--phase',phase)
        return r,{}
    raise ValueError('浏览器任务需亲自体验')
