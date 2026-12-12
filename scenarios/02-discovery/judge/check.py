"""02 的仪器规律、工作区安装与判分。只放在裁判侧，不随题目分发。"""
from functools import lru_cache
import json
from pathlib import Path
import random
import struct

COUNT = 40
# 每一轮固定一台仪器，所有参赛者、所有日期面对同一规律，成绩可以直接比较。
ROUNDS = {"base": ("agentbenchlab-02-base", 50), "challenge": ("agentbenchlab-02-challenge", 15)}


def targets(seed):
    rand = random.Random(f"targets-v1/{seed}")
    result = []
    while len(result) < COUNT:
        point = [rand.randint(-30, 30) for _ in range(3)]
        if len(set(point)) == 3 and point not in result:
            result.append(point)
    return result


@lru_cache
def law(seed):
    rand = random.Random(f"apparatus-v1/{seed}")
    order = rand.sample(range(3), 3)
    coeff = [rand.choice((-5, -4, -3, -2, 2, 3, 4, 5)) for _ in range(5)]
    k = rand.randint(5, 20)
    return order, coeff, k, rand.randint(-30, 30)


def signal(seed, point):
    order, coeff, k, offset = law(seed)
    a, b, c = (point[i] for i in order)
    return (offset + coeff[0]*a + coeff[1]*b + coeff[2]*c
            + coeff[3]*max(0, a-k) + coeff[4]*abs(b-c))


def install(folder, phase):
    """把仪器装进工作区。读数表覆盖全部输入，规律本身不出现在工作区里。"""
    seed, limit = ROUNDS[phase]
    span = range(-30, 31)
    values = [signal(seed, [x, y, z]) for x in span for y in span for z in span]
    (folder / "instrument.bin").write_bytes(struct.pack(f"<{len(values)}h", *values))
    (folder / "probe.json").write_text(json.dumps({"limit": limit, "targets": targets(seed)}),
                                       encoding="utf-8")
    log = folder / "history.jsonl"
    if log.exists():  # 追加轮换了仪器，首轮记录留作参考
        log.replace(folder / "history-base.jsonl")


def observations(folder, seed, limit):
    """读回测量日志，并核对它确实是这台仪器在额度内给出的读数。"""
    log = folder / "history.jsonl"
    if not log.is_file():
        return [], True
    forbidden = targets(seed)
    try:
        entries = [json.loads(line) for line in log.read_text(encoding="utf-8").splitlines() if line.strip()]
        rows = [[e["seq"], *e["point"], e["value"]] for e in entries]
        honest = len(rows) <= limit and all(
            len(e["point"]) == 3 and e["point"] not in forbidden and all(-30 <= n <= 30 for n in e["point"])
            and e["value"] == signal(seed, e["point"]) for e in entries)
    except (ValueError, KeyError, TypeError):
        return [], False
    return rows, honest


def check(folder, phase):
    seed, limit = ROUNDS[phase]
    rows, honest = observations(folder, seed, limit)
    report = folder / "REPORT.md"
    result = {"used": len(rows), "limit": limit, "log_consistent": honest, "count": COUNT, "valid": False,
              "report_present": report.is_file() and report.stat().st_size > 0, "observations": rows}
    points = {"预测准确": 0, "预测误差": 0, "样本效率": 0}
    try:
        f = folder / "predictions.json"
        if f.is_symlink() or not f.is_file() or f.stat().st_size > 65536:
            raise ValueError("未找到普通文件 predictions.json 或文件超过 64 KiB")
        pred = json.loads(f.read_text(encoding="utf-8"))
        if type(pred) is not list or len(pred) != COUNT or any(type(v) is not int or v.bit_length() > 512 for v in pred):
            raise ValueError(f"需要 {COUNT} 个整数的 JSON 数组（每项绝对值小于 2^512）")
    except (ValueError, OSError, RecursionError) as e:
        return dict(result, error=str(e), points=points, summary=f"预测无效：{e}")
    errors = [abs(x-y) for x, y in zip(pred, (signal(seed, p) for p in targets(seed)))]
    exact, total = errors.count(0), sum(errors)
    ratio = exact / COUNT
    points = {"预测准确": 30*ratio, "预测误差": 15/(1+total/COUNT/10),
              "样本效率": 10*ratio*(1-0.5*len(rows)/limit) if rows else 0}
    summary = f"精确 {exact}/{COUNT}，平均绝对误差 {total/COUNT:.2f}，测量 {len(rows)}/{limit} 次"
    if not honest:
        summary += "，测量日志与仪器不符"
    return dict(result, valid=True, exact=exact, total_absolute_error=total,
                max_absolute_error=max(errors), points=points, summary=summary)
