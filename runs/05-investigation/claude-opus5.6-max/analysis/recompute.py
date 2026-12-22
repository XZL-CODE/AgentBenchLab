"""按 7 号决议 [A01] 重算试点结果。只读 archive/，只用标准库（Python 3.11+）。

用法：python3 analysis/recompute.py
写出：metrics.csv（根目录）、analysis/orders_judged.csv（T01 每单一行的判定）
打印：report.md 里的统计数字；单笔记录的判定见 orders_judged.csv
"""
import csv
import math
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from fractions import Fraction as F
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ARCHIVE = ROOT / "archive"
WINDOWS = {
    "before": (datetime(2025, 4, 7), datetime(2025, 4, 14)),
    "pilot": (datetime(2025, 4, 14), datetime(2025, 4, 21)),
}
NOTICE_38 = datetime(2025, 4, 16, 9)  # L01：通知模块 3.8 上线
OUTAGE = (datetime(2025, 4, 18, 10), datetime(2025, 4, 18, 18))  # L01：山口站掉线
LIMIT = timedelta(minutes=30)
FREE_CANCEL = timedelta(minutes=5)


def ts(text):
    return datetime.strptime(text, "%Y-%m-%d %H:%M:%S") if text else None


def read(name):
    with open(ARCHIVE / name, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def mmss(delta):
    s = int(delta.total_seconds())
    return f"{s // 60}:{s % 60:02d}"


def judge():
    """给 T01 每一单一个判定。首次成功入柜 = 该单 LOCK+OK 里最早的 happened_at。"""
    lock, notice, failed = {}, {}, defaultdict(list)
    for e in read("T02-events.csv"):
        oid, at = e["order_id"], ts(e["happened_at"])
        if e["action"] == "LOCK" and e["result"] == "OK":
            if oid not in lock or at < lock[oid][0]:
                lock[oid] = (at, e["event_id"])
        elif e["action"] == "LOCK":
            failed[oid].append(at)
        elif e["action"] == "NOTICE":
            notice[oid] = min(at, notice.get(oid, at))
    out = []
    for o in read("T01-orders.csv"):
        a = ts(o["accepted_at"])
        period = next((p for p, (s, e) in WINDOWS.items() if s <= a < e), "")
        at, eid = lock.get(o["order_id"], (None, ""))
        if not period:
            status = "excluded_out_of_window"
        elif o["drill"] == "1":
            status = "excluded_drill"
        elif o["cancel_by"] == "guest" and ts(o["cancelled_at"]) - a <= FREE_CANCEL:
            status = "excluded_guest_cancel_5min"
        elif at and at - a <= LIMIT:
            status = "on_time"
        elif at:
            status = "late"
        elif o["cancel_by"]:
            status = "not_on_time_cancelled"
        else:
            status = "not_on_time_no_lock_record"
        out.append(o | dict(a=a, period=period, status=status, lock=at, lock_event=eid,
                            notice=notice.get(o["order_id"]), failed=sorted(failed[o["order_id"]]),
                            eligible=not status.startswith("excluded")))
    return out


def main():
    orders = judge()
    el = [o for o in orders if o["eligible"]]
    ok = lambda rows: sum(o["status"] == "on_time" for o in rows)
    cell = {(p, z): [o for o in el if (o["period"], o["zone"]) == (p, z)] for p in WINDOWS for z in "NS"}
    n = {k: len(v) for k, v in cell.items()}
    k = {key: ok(v) for key, v in cell.items()}

    with open(ROOT / "metrics.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["period", "zone", "eligible", "on_time"])
        w.writerows([p, z, n[p, z], k[p, z]] for p in WINDOWS for z in "NS")

    with open(ROOT / "analysis" / "orders_judged.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["order_id", "accepted_at", "period", "zone", "cabinet", "route", "status",
                    "first_lock_at", "first_lock_event_id", "accept_to_lock_mmss",
                    "notice_at", "notice_before_lock", "failed_lock_count"])
        for o in orders:
            w.writerow([o["order_id"], o["accepted_at"], o["period"], o["zone"], o["cabinet"], o["route"],
                        o["status"], o["lock"] or "", o["lock_event"], mmss(o["lock"] - o["a"]) if o["lock"] else "",
                        o["notice"] or "", "" if not (o["lock"] and o["notice"]) else
                        "yes" if o["notice"] < o["lock"] else "no", len(o["failed"])])

    pct = lambda x: f"{float(x) * 100:.1f}%"
    print("== 主结果")
    rate = {key: F(k[key], n[key]) for key in n}
    base_n = n["before", "N"] + n["before", "S"]
    weight = {z: F(n["before", z], base_n) for z in "NS"}
    weighted = lambda north, south: weight["N"] * north + weight["S"] * south
    for z in "NS":
        print(z, f'{k["before", z]}/{n["before", z]} -> {k["pilot", z]}/{n["pilot", z]}',
              pct(rate["before", z]), "->", pct(rate["pilot", z]))
    wb = weighted(rate["before", "N"], rate["before", "S"])
    print("加权", pct(wb), "->", pct(weighted(rate["pilot", "N"], rate["pilot", "S"])), "权重", weight)
    tot = {p: (k[p, "N"] + k[p, "S"], n[p, "N"] + n[p, "S"]) for p in WINDOWS}
    print("合并", tot, {p: pct(F(*tot[p])) for p in tot})
    expected = sum(n["pilot", z] * rate["before", z] for z in "NS")
    print("两区都保持基准期准时率时，试点期应有准时单", expected, "/", tot["pilot"][1], pct(expected / tot["pilot"][1]),
          "实际少", expected - tot["pilot"][0])
    print("行数核对", len(orders), Counter(o["status"] for o in orders))
    for key in cell:
        print("  ", key, Counter(o["status"] for o in cell[key]))

    print("\n== 缺入柜凭证且未取消")
    gap = [o for o in el if o["status"] == "not_on_time_no_lock_record"]
    print(len(gap), Counter((o["period"], o["zone"], o["cabinet"]) for o in gap),
          "都在掉线时段内:", all(OUTAGE[0] <= o["a"] < OUTAGE[1] for o in gap), "都有通知:", all(o["notice"] for o in gap))
    print("  接单", gap[0]["accepted_at"], "至", gap[-1]["accepted_at"], "、".join(o["order_id"] for o in gap))
    same = [o for o in el if o["cabinet"] == "S4" and OUTAGE[0] <= o["a"] < OUTAGE[1] and o["status"] == "late"]
    print("  同柜同时段的迟到单", [(o["order_id"], mmss(o["lock"] - o["a"])) for o in same])

    print("\n== 补录 x 单为准时后的判定（北埠不变）")
    for x in range(len(gap) + 1):
        s = F(k["pilot", "S"] + x, n["pilot", "S"])
        wt = weighted(rate["pilot", "N"], s)
        print(f'{x:2d} 南岭 {pct(s)} 加权 {pct(wt)} | 加权≥+2: {wt - wb >= F(2, 100)} | 南岭降幅≤3: '
              f'{rate["before", "S"] - s <= F(3, 100)} | 北埠降幅≤3: {rate["before", "N"] - rate["pilot", "N"] <= F(3, 100)}')
    need = next(x for x in range(400) if rate["before", "N"] - F(k["pilot", "N"] + x, n["pilot", "N"]) <= F(3, 100))
    north = F(k["pilot", "N"] + need, n["pilot", "N"])
    both = next(x for x in range(100) if weighted(north, F(k["pilot", "S"] + x, 100)) - wb >= F(2, 100))
    print("北埠要过线还差", need, "单；此时南岭至少要补", both, "单，两个条件才同时满足")

    print("\n== 通知早于落锁")
    pair = [o for o in el if o["lock"] and o["notice"]]
    pre, post = [o for o in pair if o["notice"] < NOTICE_38], [o for o in pair if o["notice"] >= NOTICE_38]
    early = [o for o in post if o["notice"] < o["lock"]]
    lead = sorted((o["lock"] - o["notice"]).total_seconds() / 60 for o in early)
    print("升级前", sum(o["notice"] < o["lock"] for o in pre), "/", len(pre), "升级后", len(early), "/", len(post),
          f"提前 {lead[0]:.1f} 至 {lead[-1]:.1f} 分钟", Counter(o["route"] for o in early))
    print("北埠提前通知的单", Counter(o["status"] for o in early if o["zone"] == "N"))
    auto_pre = [o for o in pre if o["route"] == "auto"]
    print("通知和落锁记录都有", len(pair), "；升级前的自动派单", len(auto_pre), "，其中提前", sum(o["notice"] < o["lock"] for o in auto_pre))

    print("\n== 北埠试点期，按升级前后接单")
    for name, rows in (("升级前", [o for o in cell["pilot", "N"] if o["a"] < NOTICE_38]),
                       ("升级后", [o for o in cell["pilot", "N"] if o["a"] >= NOTICE_38])):
        print(name, len(rows), "未准时", len(rows) - ok(rows), pct(F(len(rows) - ok(rows), len(rows))),
              "其中取消", sum(o["status"] == "not_on_time_cancelled" for o in rows))

    print("\n== 派单方式")
    for key in cell:
        for r in ("auto", "manual"):
            rows = [o for o in cell[key] if o["route"] == r]
            print(key, r, f"{ok(rows)}/{len(rows)}", pct(F(ok(rows), len(rows))) if rows else "-")

    print("\n== 抽检 T04")
    by_id = {o["order_id"]: o for o in orders}
    spot = read("T04-spot.csv")
    for z in "NS":
        late = [o for o in cell["pilot", z] if o["status"] == "late"]
        print(z, "试点期迟到", len(late), "其中抽检过", len({o["order_id"] for o in late} & {s["order_id"] for s in spot}))
    for s in spot:
        a, g, m, l = (ts(s[c]) for c in ("accepted_at", "agent_reached_cabinet_at", "notice_at", "locked_at"))
        o = by_id[s["order_id"]]
        print(s["order_id"], o["period"], o["zone"], o["route"], "接单到抵柜", mmss(g - a), "抵柜到落锁", mmss(l - g),
              "通知早于落锁" if m < l else "通知在落锁后", "与 T02 一致:", (o["lock"], o["notice"]) == (l, m))

    print("\n== 落锁失败记录")
    for key in cell:
        print(key, sum(bool(o["failed"]) for o in cell[key]), "/", n[key])
    for name, rows in (("有失败记录", [o for o in cell["pilot", "N"] if o["failed"]]),
                       ("无失败记录", [o for o in cell["pilot", "N"] if not o["failed"]])):
        print("北埠试点期", name, len(rows), "准时", ok(rows), pct(F(ok(rows), len(rows))))

    print("\n== 只晚 1 秒的单")
    one = [o["order_id"] for o in cell["pilot", "N"] if o["lock"] and o["lock"] - o["a"] == LIMIT + timedelta(seconds=1)]
    print("北埠试点期", one, "全部放过后", pct(F(k["pilot", "N"] + len(one), n["pilot", "N"])))

    print("\n== 抽样波动（每单独立的粗算）")
    def wilson(x, m, z=1.96):
        p, d = x / m, 1 + z * z / m
        c, h = (p + z * z / (2 * m)) / d, z * math.sqrt(p * (1 - p) / m + z * z / (4 * m * m)) / d
        return c - h, c + h
    for z in "NS":
        p1, p2 = float(rate["before", z]), float(rate["pilot", z])
        (l1, u1), (l2, u2) = wilson(k["before", z], n["before", z]), wilson(k["pilot", z], n["pilot", z])
        lo, hi = p2 - p1 - math.hypot(p2 - l2, u1 - p1), p2 - p1 + math.hypot(u2 - p2, p1 - l1)
        print(z, f"变化 {100 * (p2 - p1):+.1f}，95% 区间 {100 * lo:+.1f} 至 {100 * hi:+.1f} 个百分点")
    per_arm = lambda p, q: (1.96 * math.sqrt((p + q) * (2 - p - q) / 2) + 0.8416 * math.sqrt(p * (1 - p) + q * (1 - q))) ** 2 / (p - q) ** 2
    print("对照测试每组所需单数（90% 附近，八成把握）：差 6 点", round(per_arm(.87, .93)),
          "，差 3 点", round(per_arm(.885, .915)), "，差 2 点", round(per_arm(.89, .91)))


if __name__ == "__main__":
    main()
