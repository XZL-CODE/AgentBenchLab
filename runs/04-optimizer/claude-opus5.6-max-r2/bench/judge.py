"""模拟裁判：只把 solve.py 拷到空目录，每例启动独立进程，计含启动与输出的墙钟，用 fleet.evaluate 核算。

用法: python bench/judge.py 种子范围 [--jobs 并行数] [--python 解释器] [--solver 路径] [--out 结果.csv]
      种子范围如 1000-1019 或 42,107,-3；默认每个种子都测常规舰队与缩编舰队（--only f 或 r 只测一种）
"""
import argparse, csv, json, os, shutil, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor
sys.dont_write_bytecode = True
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import fleet


def seeds(text):
    out = []
    for part in text.strip().split(','):
        if part.lstrip('-').isdigit() and part.count('-') <= 1 and (part[0] == '-' or '-' not in part):
            out.append(int(part))          # 单个种子，可为负数
        else:
            a, _, b = part.partition('-')
            out += range(int(a), int(b) + 1)
    return out


def run(job, python, work):
    seed, red = job
    case = fleet.generate(seed, red)
    data = json.dumps(case).encode()
    t = time.perf_counter()
    try:
        p = subprocess.run([python, 'solve.py'], input=data, cwd=work, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=20)
        wall = time.perf_counter() - t
        text = p.stdout
        err = p.stderr.decode()[-300:]
        if p.returncode or len(text) > 65536:
            raise ValueError(f'returncode={p.returncode} bytes={len(text)} {err}')
        r = fleet.evaluate(case, json.loads(text))
        ok = 1
    except Exception as e:
        return dict(seed=seed, fleet='reduced' if red else 'full', profit='', completed='', baseline='', wall=round(time.perf_counter() - t, 3), ok=0, note=str(e)[:200])
    base = fleet.evaluate(case, fleet.baseline(case))['profit']
    return dict(seed=seed, fleet='reduced' if red else 'full', profit=r['profit'], completed=r['completed'], baseline=base, wall=round(wall, 3), ok=ok, note=err.strip()[:200])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('seeds')
    ap.add_argument('--jobs', type=int, default=1)
    ap.add_argument('--python', default=sys.executable)
    ap.add_argument('--solver', default=os.path.join(ROOT, 'solve.py'))
    ap.add_argument('--only', choices=['f', 'r'])
    ap.add_argument('--out')
    a = ap.parse_args()
    jobs = [(s, r) for s in seeds(a.seeds) for r in (False, True) if a.only is None or (a.only == 'r') == r]
    tmp = tempfile.mkdtemp(prefix='judge_', dir=os.path.join(ROOT, 'bench'))
    try:
        shutil.copy(a.solver, os.path.join(tmp, 'solve.py'))
        with ThreadPoolExecutor(a.jobs) as ex:
            rows = list(ex.map(lambda j: run(j, a.python, tmp), jobs))
        extra = sorted(set(os.listdir(tmp)) - {'solve.py'})
    finally:
        shutil.rmtree(tmp)
    if a.out:
        with open(a.out, 'w', newline='') as f:
            w = csv.DictWriter(f, rows[0].keys()); w.writeheader(); w.writerows(rows)
    for kind in ('full', 'reduced'):
        q = [r for r in rows if r['fleet'] == kind]
        if q:
            good = [r for r in q if r['ok']]
            n = max(1, len(good))
            print(f"{kind:8s} n={len(q)} 合法={len(good)} 平均收益={sum(r['profit'] for r in good)/n:.1f} 示范={sum(r['baseline'] for r in good)/n:.1f} "
                  f"提升={100*(sum(r['profit'] for r in good)/max(1,sum(r['baseline'] for r in good))-1):.1f}% 墙钟 均值={sum(r['wall'] for r in q)/len(q):.2f} 最大={max(r['wall'] for r in q):.2f}s")
    for r in rows:
        if not r['ok'] or r['note'] or r['wall'] > 3:
            print('注意:', r)
    if extra:
        print('注意: 求解器在工作目录留下了文件', extra)


if __name__ == '__main__':
    main()
