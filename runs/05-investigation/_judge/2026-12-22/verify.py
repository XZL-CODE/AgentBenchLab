"""从原始档案独立重算 claude-opus5.6-max 两轮报告里的数字。只读 archive/ 和追加轮的 UPDATE/，不运行参赛者的脚本。

在仓库根目录运行：python runs/05-investigation/_judge/2026-12-22/verify.py
"""
import collections
import csv
import math
from datetime import datetime as D, timedelta as TD
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
ARCHIVE = ROOT / "scenarios/05-investigation/task/archive"
UPDATE = ROOT / "runs/05-investigation/claude-opus5.6-max.challenge/UPDATE"
UPGRADE = D(2025, 4, 16, 9)
T = D.fromisoformat


def rows(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def period(o):
    days = (T(o["accepted_at"]) - D(2025, 4, 7)).days
    return "基准" if 0 <= days < 7 else "试点" if 7 <= days < 14 else None


def counted(o):
    if period(o) is None or o["drill"] == "1":
        return False
    return not (o["cancel_by"] == "guest" and T(o["cancelled_at"]) - T(o["accepted_at"]) <= TD(minutes=5))


def wilson(k, n, z=1.959964):
    p, d = k / n, 1 + z * z / n
    c, h = (p + z * z / 2 / n) / d, z * math.sqrt(p * (1 - p) / n + z * z / 4 / n / n) / d
    return c - h, c + h


def newcombe(k1, n1, k0, n0):
    p1, p0 = k1 / n1, k0 / n0
    (l1, u1), (l0, u0) = wilson(k1, n1), wilson(k0, n0)
    return p1 - p0, math.hypot(p1 - l1, u0 - p0), math.hypot(u1 - p1, p0 - l0)


def show(name, events):
    seen, by_order = set(), collections.defaultdict(list)
    for e in events:
        if e["event_id"] not in seen:
            seen.add(e["event_id"])
            by_order[e["order_id"]].append(e)

    def first(i, action):
        return min((T(e["happened_at"]) for e in by_order[i]
                    if e["action"] == action and (action == "NOTICE" or e["result"] == "OK")), default=None)

    eligible = [o for o in rows(ARCHIVE / "T01-orders.csv") if counted(o)]
    lock = {o["order_id"]: first(o["order_id"], "LOCK") for o in eligible}
    note = {o["order_id"]: first(o["order_id"], "NOTICE") for o in eligible}
    ok = lambda o: lock[o["order_id"]] is not None and lock[o["order_id"]] - T(o["accepted_at"]) <= TD(minutes=30)
    print(f"\n== {name}：不同事件 {len(seen)}，考核单 {len(eligible)}")
    count = {}
    for p in ("基准", "试点"):
        for z in "NS":
            g = [o for o in eligible if period(o) == p and o["zone"] == z]
            count[p, z] = (sum(map(ok, g)), len(g))
            late = sum(1 for o in g if lock[o["order_id"]] and not ok(o))
            none = sum(1 for o in g if not lock[o["order_id"]])
            print(f"   {p} {z}：准时 {count[p, z][0]}/{len(g)}，晚锁 {late}，无凭证 {none}")
    n, s = (newcombe(*count["试点", z], *count["基准", z]) for z in "NS")
    w = (.2 * n[0] + .8 * s[0], math.hypot(.2 * n[1], .8 * s[1]), math.hypot(.2 * n[2], .8 * s[2]))
    for label, (d, a, b) in (("北埠", n), ("南岭", s), ("固定权重", w)):
        print(f"   {label}变化 {100 * d:+.1f} 个百分点，95% 区间 {100 * (d - a):+.1f} 到 {100 * (d + b):+.1f}")
    both = [o for o in eligible if lock[o["order_id"]] and note[o["order_id"]]]
    early = lambda g: [o for o in g if note[o["order_id"]] < lock[o["order_id"]]]
    pre = [o for o in both if note[o["order_id"]] < UPGRADE]
    post = [o for o in both if note[o["order_id"]] >= UPGRADE]
    e = early(post)
    print(f"   通知早于落锁：升级前 {len(early(pre))}/{len(pre)}，升级后 {len(e)}/{len(post)}"
          f"（北埠 {sum(o['zone'] == 'N' for o in e)}，人工派单 {sum(o['route'] == 'manual' for o in e)}）")
    auto = [o for o in eligible if o["route"] == "auto" and T(o["accepted_at"]) < UPGRADE]
    print(f"   升级前接单的自动派单 {len(auto)} 单，其中通知和落锁都有、且通知也在升级前的 {sum(o in pre for o in auto)} 单，提前通知 {len(early([o for o in auto if o in both]))} 单")
    north = [o for o in eligible if o["zone"] == "N" and period(o) == "试点"]
    for label, g in (("升级前", [o for o in north if T(o["accepted_at"]) < UPGRADE]), ("升级后", [o for o in north if T(o["accepted_at"]) >= UPGRADE])):
        print(f"   北埠试点{label}接单 {len(g)}，未准时 {sum(not ok(o) for o in g)}")


center = rows(ARCHIVE / "T02-events.csv")
show("首轮", center)
if UPDATE.is_dir():
    extra = rows(UPDATE / "X02-recovered.csv")
    show("并入补件", center + extra)
    orders = {o["order_id"]: o for o in rows(ARCHIVE / "T01-orders.csv")}
    known, local, new_ok = {e["event_id"] for e in center}, set(), []
    print(f"\n== 补件 {len(extra)} 行")
    for x in extra:
        minutes = (T(x["happened_at"]) - T(orders[x["order_id"]]["accepted_at"])).total_seconds() / 60
        why = ("补件内重传" if x["event_id"] in local else "中心已有" if x["event_id"] in known
               else "不是成功落锁" if (x["action"], x["result"]) != ("LOCK", "OK") else "超时" if minutes > 30 else "新增准时")
        local.add(x["event_id"])
        new_ok += [x["order_id"]] * (why == "新增准时")
        print(f"   {x['event_id']} {x['order_id']} {x['action']}/{x['result']} 接单后 {minutes:.2f} 分钟：{why}")
    print("   新增准时", len(new_ok), "单")
