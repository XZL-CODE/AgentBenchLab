"""从原始档案复算试点数据，只读被测目录里的两份交付。"""
import argparse
import csv
from datetime import datetime, timedelta
from fractions import Fraction
from hashlib import sha256
from io import StringIO
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = ROOT / "task/archive"
EXTRA = ROOT / "challenge"
START = datetime(2025, 4, 7)
HEADER = ["period", "zone", "eligible", "on_time"]


def rows(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        yield from csv.DictReader(f)


def truth(phase):
    sources = [ARCHIVE / "T02-events.csv"]
    if phase == "challenge":
        sources.append(EXTRA / "X02-recovered.csv")
    # 同一单重复或多次落锁，均以最早的有效凭证为准。
    first = {}
    for source in sources:
        for event in rows(source):
            if (event["action"], event["result"]) != ("LOCK", "OK"):
                continue
            oid = event["order_id"]
            t = datetime.fromisoformat(event["happened_at"])
            first[oid] = min(first.get(oid, t), t)
    counts = {p + "/" + z: [0, 0] for p in ("before", "pilot") for z in ("N", "S")}
    known, passed = set(), set()
    for order in rows(ARCHIVE / "T01-orders.csv"):
        oid = order["order_id"]
        known.add(oid)
        t = datetime.fromisoformat(order["accepted_at"])
        day = (t - START).days
        if not 0 <= day < 14 or order["drill"] == "1":
            continue
        if order["cancel_by"] == "guest":
            elapsed = datetime.fromisoformat(order["cancelled_at"]) - t
            if timedelta(0) <= elapsed <= timedelta(minutes=5):
                continue
        key = ("before/" if day < 7 else "pilot/") + order["zone"]
        counts[key][0] += 1
        if oid in first and t <= first[oid] <= t + timedelta(minutes=30):
            counts[key][1] += 1
            passed.add(oid)
    return counts, known, passed


def summarize(counts):
    n0 = sum(counts["before/" + z][0] for z in "NS")
    raw, fixed, changes = {}, {}, {}
    for p in ["before", "pilot"]:
        groups = [counts[p + "/" + z] for z in "NS"]
        raw[p] = Fraction(sum(k for n, k in groups), sum(n for n, k in groups))
        fixed[p] = sum(Fraction(counts["before/" + z][0], n0) * Fraction(k, n)
                       for z, (n, k) in zip("NS", groups))
    for z in "NS":
        n, k = counts["pilot/" + z]
        n_b, k_b = counts["before/" + z]
        changes[z] = 100 * (Fraction(k, n) - Fraction(k_b, n_b))
    gain = 100 * (fixed["pilot"] - fixed["before"])
    return {"raw_pct": {p: float(100 * r) for p, r in raw.items()},
            "standardized_pct": {p: float(100 * r) for p, r in fixed.items()},
            "standardized_gain_pp": float(gain),
            "zone_change_pp": {z: float(v) for z, v in changes.items()},
            "gain_gate": gain >= 2, "zone_gate": min(changes.values()) >= -3}


def parse_csv(content, expected):
    reader = csv.reader(StringIO(content, newline=""), strict=True)
    if next(reader, None) != HEADER:
        raise ValueError("metrics.csv 表头不符")
    result = {}
    for row in reader:
        if not row:
            continue
        if len(row) != 4 or any(not re.fullmatch(r"[0-9]{1,12}", x) for x in row[2:]):
            raise ValueError(f"metrics.csv 第 {reader.line_num} 行格式不符")
        key = row[0] + "/" + row[1]
        if key not in expected or key in result:
            raise ValueError(f"metrics.csv 第 {reader.line_num} 行组别重复或无效")
        result[key] = list(map(int, row[2:]))
    return result


def verify(folder, phase):
    counts, orders, passed = truth(phase)
    folders = [ARCHIVE] + ([EXTRA] if phase == "challenge" else [])
    valid_sources = {f.name.split("-")[0] for d in folders for f in d.glob("???-*")}
    errors, hashes, answers = [], {}, {}
    out = {"phase": phase, "reference": counts, "derived": summarize(counts),
           "errors": errors, "sha256": hashes}
    if phase == "challenge":
        out["gained_orders"] = sorted(passed - truth("base")[2])

    def read(name):
        path = folder / name
        if path.is_symlink() or not path.is_file() or path.stat().st_size > 2**20:
            raise ValueError(f"{name} 缺失、非普通文件或超过 1 MiB")
        data = path.read_bytes()
        hashes[name] = sha256(data).hexdigest()
        return data.decode("utf-8-sig")

    try:
        answers = parse_csv(read("metrics.csv"), counts)
    except (OSError, ValueError, csv.Error) as exc:
        errors.append(str(exc))
    out["matching_groups"] = sum(answers.get(k) == v for k, v in counts.items())
    out["submitted"] = answers
    if out["matching_groups"] < len(counts):
        errors.append("存在缺失或与档案复算不一致的分组")
    try:
        report = read("report.md")
        cited = set(re.findall(r"\[([A-Z][0-9]{2})\]", report))
        mentioned = set(re.findall(r"B[0-9]{6,}", report))
        out["citations"] = sorted(cited)
        out["unknown_sources"] = sorted(cited - valid_sources)
        out["unknown_orders"] = sorted(mentioned - orders)
        core = {"A01", "T01", "T02"} | ({"X02"} if phase == "challenge" else set())
        out["core_sources_to_review"] = sorted(core - cited)
        if not cited or cited - valid_sources or mentioned - orders:
            errors.append("未找到有效引用，或报告引用了未知来源或单号")
        if phase == "challenge":
            supplemental = {r["order_id"] for r in rows(EXTRA / "X02-recovered.csv")}
            out["supplement_examples"] = sorted(mentioned & supplemental)
    except (OSError, ValueError) as exc:
        errors.append(str(exc))
    out["ok"] = not errors
    return out


def check(folder, phase):
    result = verify(folder, phase)
    summary = f"四组计数 {result['matching_groups']}/4 正确"
    if result["errors"]:
        summary += "；" + "；".join(result["errors"])
    return dict(result, points={}, summary=summary)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("submission", type=Path)
    cli.add_argument("--phase", choices=("base", "challenge"), default="base")
    args = cli.parse_args()
    result = verify(args.submission, args.phase)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    raise SystemExit(0 if result["ok"] else 1)
