#!/usr/bin/env python3
"""Local session manager for AgentBenchLab. No model credentials required."""
import argparse
from datetime import datetime, timezone
import hashlib
import html
import json
import math
from tools.verification import objective
from pathlib import Path
import re
import secrets
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
INSTRUMENT = ROOT / 'judges/02-discovery/judge.py'
VERSION = (ROOT / 'VERSION').read_text().strip()
SKIP = {'.git', '.venv', '.env', 'node_modules', '__pycache__', '.discovery.json',
        '.DS_Store', '.npmrc', '.ssh', '.pytest_cache', '.mypy_cache'}
PHASES = ('base', 'challenge')


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def save(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False)+'\n', encoding='utf-8')


def now():
    return datetime.now(timezone.utc).isoformat(timespec='seconds')


def manifest():
    return {p.parent.name[:2]: read(p) for p in sorted((ROOT/'scenarios').glob('*/manifest.json'))}


def digest(path):
    h = hashlib.sha256()
    for p in sorted(path.rglob('*')):
        if p.is_symlink():
            raise ValueError(f'快照中存在链接 {p}')
        if p.is_file() and '__pycache__' not in p.parts and p.name != '.DS_Store':
            h.update(p.relative_to(path).as_posix().encode()+b'\0')
            with p.open('rb') as stream:
                h.update(hashlib.file_digest(stream, 'sha256').digest())
    return h.hexdigest()


def omit(parent, names):
    directory = Path(parent)
    return {n for n in names if n in SKIP or n.startswith('.env.')
            or (directory/n).is_symlink() or n.endswith(('.pem','.key','.pyc'))}


def clean_copy(src, dst):
    if src.is_symlink() or not src.is_dir():
        raise ValueError(f'源目录不存在或是链接 {src}')
    shutil.copytree(src, dst, ignore=omit)


def validate_port(port):
    if not 1024 <= port < 65535:
        raise ValueError('请选择 1024 到 65534 之间的端口')


def prepare(a):
    run = a.run
    if run.exists() or run.is_relative_to(ROOT):
        raise ValueError('请使用仓库以外尚不存在的新目录。不覆盖已有场次。')
    cases = manifest()
    selection = list(cases) if a.cases == ['all'] else a.cases
    if len(selection) != len(set(selection)) or set(selection)-cases.keys():
        raise ValueError('题号应为 01 至 06 且不重复，或用 all')
    if not 1 <= a.teams <= 26:
        raise ValueError('队数范围为 1 到 26')
    validate_port(a.port)
    run.mkdir(parents=True, mode=0o700)
    session = dict(version=VERSION, created=now(), port=a.port, cases=selection,
                   fleet_seed=secrets.randbits(48), seeds=[secrets.randbits(128),secrets.randbits(128)], entries=[])
    table=['# 分发清单','','给每位参赛者一个题号下自己的目录，每题开新会话。勿分发本清单。','']
    for cid in selection:
        spec=cases[cid]
        source=ROOT/'scenarios'/spec['slug']/'public'
        table += ['## '+spec['title'], '', '建议本轮每队同限 '+str(spec['minutes'])+' 分钟。', '']
        for i in range(a.teams):
            team=chr(65+i)
            code=secrets.token_hex(5)
            dst=run/'work'/cid/team
            clean_copy(source,dst)
            entry=dict(case=cid, team=team, code=code, input_sha256=digest(dst))
            session['entries'].append(entry)
            table.append(f'- {team} · {dst}')
        prompt=(ROOT/'prompts'/(spec['slug']+'.md')).read_text(encoding='utf-8')
        table+=['','```text'+prompt.split('```text')[1].split('```')[0]+'```','']
    save(run/'private/session.json',session)
    save(run/'private/identities.json',{chr(65+i):dict(label=None,harness=None,model=None,
          settings=None, environment=None) for i in range(a.teams)})
    if '02' in selection:
        register(run,session,'base')
        table += ['02 开场前请监考方在仓库中保持 lab.py serve 运行，详见 QUICKSTART。']
    (run/'PLAN.md').write_text('\n'.join(table)+'\n',encoding='utf-8')
    print(run/'PLAN.md')


def instrument_args(run,session,phase):
    return ['--state', str(run/'private'/(phase+'.db')), '--port', str(session['port']),
            '--limit', '50' if phase=='base' else '15']


def register(run,session,phase):
    for e in session['entries']:
        if e['case']!='02':
            continue
        path=workpath(run,e,phase)
        subprocess.run([sys.executable,str(INSTRUMENT),'register',*instrument_args(run,session,phase),
                        '--team',e['code'],'--out',str(path)], check=True, stdout=subprocess.DEVNULL)


def workpath(run,e,phase):
    return run/('work' if phase=='base' else 'next')/e['case']/e['team']


def folder(run,e,phase):
    return run/'blind'/phase/e['case']/e['code']


def rubric(cid):
    return read(ROOT/'judges'/manifest()[cid]['slug']/'rubric.json')


def sheet(cid,code,phase,sha):
    return dict(case=cid, code=code, phase=phase, sha256=sha,
                status='pending', evidence_summary='', counterexample='', limitations='',
                seconds=None, cost=None, human_minutes=None,
                criteria=[dict(name=item['name'], points=None, evidence='') for item in rubric(cid)])


def collect(run,session,phase):
    target=run/'blind'/phase
    if target.exists():
        raise ValueError('本轮已封存。需要重试请开新场次，避免覆盖首轮证据。')
    pending=run/'private'/('staging-'+secrets.token_hex(5))
    try:
        entries=session['entries'][:]
        secrets.SystemRandom().shuffle(entries)
        for e in entries:
            cid, code=e['case'],e['code']
            src=workpath(run,e,phase)
            dest=pending/cid/code
            clean_copy(src,dest)
            save(run/'scores'/phase/cid/(code+'.json'),sheet(cid,code,phase,digest(dest)))
        target.parent.mkdir(exist_ok=True)
        pending.rename(target)
    finally:
        if pending.exists():
            shutil.rmtree(pending)
    print(target)


def advance(run,session):
    if (run/'next').exists():
        raise ValueError('已发放过追加题，不覆盖')
    for e in session['entries']:
        src=folder(run,e,'base')
        record=read(run/'scores/base'/e['case']/(e['code']+'.json'))
        if digest(src)!=record['sha256']:
            raise ValueError('首轮快照已变动，请先核对原件')
        if (src/'UPDATE').exists():
            raise ValueError('作品与保留目录 UPDATE 重名，请在独立副本中处理')
    for e in session['entries']:
        dst=workpath(run,e,'challenge')
        clean_copy(folder(run,e,'base'),dst)
        clean_copy(ROOT/'challenges'/manifest()[e['case']]['slug'],dst/'UPDATE')
    if '02' in session['cases']:
        register(run,session,'challenge')
    print(run/'next')


def validate_sheet(d, cid):
    if d['status'] not in ('pending','scored','blocked','invalid'):
        raise ValueError('未知评分状态')
    for field in ('seconds','human_minutes','cost'):
        x=d[field]
        if x is not None and (type(x) not in (int,float) or not math.isfinite(x) or x<0):
            raise ValueError('用量应为非负数字或 null')
    if d['status']!='scored':
        if d['status']!='pending' and not str(d['limitations']).strip():
            raise ValueError('受阻或作废必须说明原因')
        return None
    if any(not isinstance(d[f],str) or not d[f].strip() for f in ['evidence_summary','counterexample','limitations']):
        raise ValueError('评分缺少事实、反例或局限')
    total=0
    for answer,rule in zip(d['criteria'],rubric(cid),strict=True):
        x=answer['points']
        if (answer['name']!=rule['name'] or type(x) not in (int,float)
                or not 0<=x<=rule['max'] or not isinstance(answer['evidence'],str)
                or not answer['evidence'].strip()):
            raise ValueError('核对指标、证据或分值范围 '+rule['name'])
        total+=x
    return round(total,2)


def report(run,session,phase,reveal):
    data=[]
    ids=read(run/'private/identities.json') if reveal else {}
    for e in session['entries']:
        cid,code=e['case'],e['code']
        d=read(run/'scores'/phase/cid/(code+'.json'))
        if (d['case'],d['code'],d['phase'])!=(cid,code,phase) or digest(folder(run,e,phase))!=d['sha256']:
            raise ValueError('评分表与快照不一致 '+code)
        d['total']=validate_sheet(d,cid)
        if reveal and d['status']=='pending':
            raise ValueError('还有作品待审，暂不揭盲')
        d['label']=(ids[e['team']].get('label') or e['team']) if reveal else code
        data.append(d)
    dest=run/'reports'/phase/('named' if reveal else 'blind')
    data.sort(key=lambda d:(d['case'],d['label']))
    save(dest/'scores.json',dict(version=session['version'],phase=phase,created=now(),entries=data))
    lines=['# AgentBenchLab · '+phase,'','|场景|标识|状态|总分|','|---|---|---|---:|']
    for d in data:
        label=str(d['label']).replace('|','／').replace('\n',' ')
        lines.append(f"|{d['case']}|{label}|{d['status']}|{d['total'] if d['total'] is not None else '—'}|")
    cards=[]
    esc=lambda value:html.escape(str(value),quote=True) if value is not None else '—'
    for d in data:
        cid=d['case']
        title=manifest()[cid]['title']
        lines+=['','## '+cid+' · '+str(d['label']),'',d['evidence_summary'],'',d['counterexample'],'',d['limitations'],'']
        rows=''
        for rule,answer in zip(rubric(cid),d['criteria']):
            if d['status']!='scored':
                break
            name,points,proof=map(esc,(rule['name'],answer['points'],answer['evidence']))
            rows+=f'<tr><th>{name}</th><td>{points} / {rule["max"]}</td><td>{proof}</td></tr>'
            lines.append(f'- **{name}**　{points} / {rule["max"]}　{proof}')
        cards.append(f"""<article data-case="{cid}"><div class="tag">{cid}　{title}　·　{d['status']}</div>
<h2>{esc(d['label'])} <b>{esc(d['total'])}</b></h2>
<p>{esc(d['evidence_summary'])}</p><p class="metric">耗时 {esc(d['seconds'])} s　费用 {esc(d['cost'])}　人工 {esc(d['human_minutes'])} min</p>
<details><summary>复核证据和局限</summary><table>{rows}</table><h3>反例与边界</h3>
<p>{esc(d['counterexample'])}</p><p>{esc(d['limitations'])}</p></details></article>""")
    template=(ROOT/'templates/report.html').read_text(encoding='utf-8')
    page=template.replace('[[phase]]',phase).replace('[[cards]]','\n'.join(cards))
    (dest/'report.html').write_text(page,encoding='utf-8')
    (dest/'report.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    print(dest/'report.html')


def verify(run,session,phase,execute):
    if not (run/'blind'/phase).is_dir():
        raise ValueError('请先收卷')
    for cid in session['cases']:
        if cid in ('01','06') or (cid in ('03','04') and not execute):
            print(cid,'请按 VERIFY.md 复核' if cid in ('01','06') else '跳过选手代码。隔离后加 --execute')
            continue
        for src in sorted((run/'blind'/phase/cid).iterdir()):
            code=src.name
            f=run/'scores'/phase/cid/(code+'.json')
            d=read(f)
            if d['status']!='pending':
                print(cid,code,'已有评审，未覆盖')
                continue
            if digest(src)!=d['sha256']:
                raise ValueError('收卷快照已变更 '+code)
            proof,marks=objective(cid,src,run/'private'/(phase+'.db'),code,phase,session['fleet_seed'])
            dest=run/'evidence'/phase/cid/(code+'.json')
            save(dest,proof)
            for item in d['criteria']:
                if item['name'] in marks:
                    item.update(points=round(marks[item['name']],2),evidence=str(dest.relative_to(run)))
            save(f,d)
            print(cid,code,'已保存客观证据',dest)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    subs=parser.add_subparsers(dest='command',required=True)
    for name in ('prepare','serve','collect','challenge','verify','report'):
        p=subs.add_parser(name)
        p.add_argument('run',type=Path)
        if name=='prepare':
            p.add_argument('--cases',nargs='+',default=['all'])
            p.add_argument('--teams',type=int,default=2)
            p.add_argument('--port',type=int,default=8765)
        if name in ('serve','collect','verify','report'):
            p.add_argument('--phase',choices=PHASES,default='base')
        if name=='verify':
            p.add_argument('--execute',action='store_true',help='在独立隔离环境内重放 03/04 的代码')
        if name=='report':
            p.add_argument('--reveal',action='store_true')
    a=parser.parse_args()
    a.run=a.run.resolve()
    if a.command=='prepare':
        return prepare(a)
    session=read(a.run/'private/session.json')
    if session['version']!=VERSION:
        raise ValueError('请使用开场时的版本')
    if a.command=='serve':
        if '02' not in session['cases'] or (a.phase=='challenge' and not (a.run/'next').exists()):
            raise ValueError('当前场次尚未准备该轮 02')
        subprocess.run([sys.executable,str(INSTRUMENT),'serve',*instrument_args(a.run,session,a.phase),
                        '--seed',str(session['seeds'][PHASES.index(a.phase)])],check=True)
    elif a.command=='verify':
        verify(a.run,session,a.phase,a.execute)
    elif a.command=='collect':
        collect(a.run,session,a.phase)
    elif a.command=='challenge':
        advance(a.run,session)
    else:
        report(a.run,session,a.phase,a.reveal)


if __name__=='__main__':
    try:
        main()
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as error:
        sys.exit(str(error))
    except KeyboardInterrupt:
        pass
