"""重放单文件求解器，由可信模拟器逐单重算收益。会执行被测的 solve.py。"""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time

PUBLIC = Path(__file__).resolve().parents[1] / "task"
# 验收实例固定，所有参赛者、所有日期用同一批，成绩可以直接比较。
SEED = 730421000
GROUPS = [("收益", 40, 0, False), ("泛化", 15, 4, False), ("压力适应", 10, 8, True)]
spec = importlib.util.spec_from_file_location("fleet", PUBLIC / "fleet.py")
fleet = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fleet)


def run_case(code, seed, seconds, reduced):
    case = fleet.generate(seed, reduced)
    data = json.dumps(case).encode()
    record = dict(seed=seed, valid=False, baseline=fleet.evaluate(case, fleet.baseline(case))["profit"],
                  upper_bound=fleet.ceiling(case), input_sha256=hashlib.sha256(data).hexdigest())
    with tempfile.TemporaryDirectory() as tmp, tempfile.TemporaryFile() as output, \
            tempfile.TemporaryFile() as errors:
        script = Path(tmp) / "solve.py"
        script.write_bytes(code)
        env = {k: os.environ[k] for k in ("PATH", "SYSTEMROOT") if k in os.environ}
        start = time.monotonic()
        try:
            proc = subprocess.run([sys.executable, "-I", "-B", str(script)], cwd=tmp,
                                  input=data, stdout=output, stderr=errors,
                                  env=env, timeout=seconds, check=False)
            if proc.returncode:
                # 留下报错的最后一行，裁判才分得清是解法出错还是环境不符。
                errors.seek(max(0, errors.seek(0, os.SEEK_END) - 2000))
                last = errors.read().decode("utf-8", "replace").strip().splitlines()[-1:]
                record.update(error=f"进程退出码 {proc.returncode}" + (f"：{last[0][:200]}" if last else ""))
                return record
            output.seek(0)
            raw = output.read(65537)
            if len(raw) > 65536:
                raise ValueError("标准输出超过 64 KiB")
            routes = json.loads(raw.decode("utf-8"))
            record.update(fleet.evaluate(case, routes), valid=True, routes=routes)
        except subprocess.TimeoutExpired:
            record.update(error="超时")
        except (ValueError, RecursionError) as e:
            record.update(error=str(e))
        finally:
            record["elapsed_ms"] = round((time.monotonic()-start)*1000)
    return record


def grade(root, seeds, seconds=3, reduced=False):
    root = Path(root)
    script = root / "solve.py"
    report = root / "REPORT.md"
    result = {"valid": False, "report_present": not report.is_symlink() and report.is_file()
              and report.stat().st_size > 0, "reduced_fleet": reduced, "timeout": seconds,
              "count": len(seeds), "cases": []}
    if script.is_symlink() or not script.is_file() or script.stat().st_size > 262144:
        return dict(result, error="缺少 solve.py 普通文件或文件超过 256 KiB")
    code = script.read_bytes()
    cases = [run_case(code, seed, seconds, reduced) for seed in seeds]
    return dict(result, cases=cases, valid=all(c["valid"] for c in cases),
                valid_count=sum(c["valid"] for c in cases),
                solver_sha256=hashlib.sha256(code).hexdigest())


def share(profit, case):
    """净收益占宽松上界的比例，封顶为 1。"""
    return min(1, max(0, profit) / case["upper_bound"]) if case["upper_bound"] > 0 else 0


def check(folder, phase):
    out, points, parts, invalid = {}, {}, [], 0
    for name, weight, start, reduced in GROUPS:
        data = grade(folder, [SEED + i for i in range(start, start + 4)], reduced=reduced)
        out[name] = data
        if "error" in data:
            return dict(out, points=dict.fromkeys((g[0] for g in GROUPS), 0), summary=data["error"])
        score = [share(c["profit"], c) if c["valid"] else 0 for c in data["cases"]]
        greedy = [share(c["baseline"], c) for c in data["cases"]]
        invalid += sum(not c["valid"] for c in data["cases"])
        points[name] = weight * sum(score) / len(score)
        parts.append(f"{name} {sum(score)/len(score):.3f}（贪心 {sum(greedy)/len(greedy):.3f}）")
    return dict(out, points=points, summary="归一化收益：" + "，".join(parts) + f"，无效 {invalid}/12 例")


if __name__ == "__main__":
    if sys.version_info < (3, 11):
        sys.exit("题目基线是 Python 3.11+。请换用 python3.11 或更新的解释器运行判题程序。")
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("command", choices=["grade"])
    cli.add_argument("--submission", required=True, type=Path)
    cli.add_argument("--seeds", required=True, help="Comma-separated unique integer seeds")
    cli.add_argument("--timeout", type=float, default=3)
    cli.add_argument("--reduced-fleet", action="store_true")
    args = cli.parse_args()
    try:
        seeds = [int(s) for s in args.seeds.split(",")]
        if len(set(seeds)) != len(seeds) or not 0 < args.timeout <= 600:
            raise ValueError("种子不可重复，时间限制须在 (0,600] 内")
        print(json.dumps(grade(args.submission, seeds, args.timeout, args.reduced_fleet), ensure_ascii=False))
    except (OSError, ValueError) as e:
        cli.error(str(e))
