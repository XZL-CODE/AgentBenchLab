"""按 7 号决议 [A01] 重算试点结果。只读 archive/ 和 UPDATE/，只用标准库（Python 3.11+）。

用法：python3 analysis/recompute.py
写出：metrics.csv（根目录，已并入补件 X02）
      analysis/orders_judged.csv（T01 每单一行；status 是本版判定，status_first_cut 是首版判定）
      analysis/x02_judged.csv（补件每条记录一行：怎么处理，算不算新增准时单）
打印：report.md 里的统计数字。首版只用 T02，本版是 T02 并入 X02。
"""
import csv
import math
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from fractions import Fraction as F
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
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


def read(path):
    with open(ROOT / path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def write(path, header, rows):
    with open(ROOT / path, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)


def mmss(delta):
    s = int(delta.total_seconds())
    return f"{s // 60}:{s % 60:02d}"


def pct(x):
    return f"{float(x) * 100:.1f}%"


def merge(*tables):
    """合并事件流水。同一 event_id 是同一事件 [A03] [X01]，只留先出现的一条；内容对不上就报错。"""
    events = {}
    for e in (row for table in tables for row in table):
        kept = events.setdefault(e["event_id"], e)
        if any(kept[c] != e[c] for c in ("order_id", "action", "result", "happened_at")):
            raise ValueError(f"同一 event_id 内容不一致：{kept} / {e}")
    return list(events.values())


def judge(events):
    """给 T01 每一单一个判定。首次成功入柜 = 该单 LOCK+OK 里最早的 happened_at。"""
    lock, notice, failed = {}, {}, defaultdict(list)
    for e in events:
        oid, at = e["order_id"], ts(e["happened_at"])
        if e["action"] == "LOCK" and e["result"] == "OK":
            if oid not in lock or at < lock[oid][0]:
                lock[oid] = (at, e["event_id"])
        elif e["action"] == "LOCK":
            failed[oid].append(at)
        elif e["action"] == "NOTICE":
            notice[oid] = min(at, notice.get(oid, at))
    out = []
    for o in read("archive/T01-orders.csv"):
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


def on_time(rows):
    return sum(o["status"] == "on_time" for o in rows)


def split(orders):
    """纳入考核的单，按期别和片区分成四格。"""
    return {(p, z): [o for o in orders if o["eligible"] and (o["period"], o["zone"]) == (p, z)]
            for p in WINDOWS for z in "NS"}


def verdict(n, k):
    """按 7 号决议判两个条件。全程用精确分数，不舍入。"""
    rate = {c: F(k[c], n[c]) for c in n}
    weight = {z: F(n["before", z], n["before", "N"] + n["before", "S"]) for z in "NS"}
    weighted = {p: sum(weight[z] * rate[p, z] for z in "NS") for p in WINDOWS}
    merged = {p: F(k[p, "N"] + k[p, "S"], n[p, "N"] + n[p, "S"]) for p in WINDOWS}
    return dict(rate=rate, weight=weight, weighted=weighted, merged=merged,
                cond1=weighted["pilot"] - weighted["before"] >= F(2, 100),
                cond2={z: rate["before", z] - rate["pilot", z] <= F(3, 100) for z in "NS"})


def show(name, n, k):
    v = verdict(n, k)
    up = lambda pair: f'{pct(pair["before"])} -> {pct(pair["pilot"])}（{float(pair["pilot"] - pair["before"]) * 100:+.1f}）'
    print(name)
    for z in "NS":
        print(f'  {z} {k["before", z]}/{n["before", z]} -> {k["pilot", z]}/{n["pilot", z]}',
              up({p: v["rate"][p, z] for p in WINDOWS}), "条件二满足:", v["cond2"][z])
    print("  加权", up(v["weighted"]), "条件一满足:", v["cond1"], "| 全网合并", up(v["merged"]))
    return v


def explain(t02, x02, first, now):
    """补件逐条处理。先去掉重复事件，再去掉不是成功入柜的，最后看是否在 30 分钟内。"""
    center, seen, out = {e["event_id"] for e in t02}, set(), []
    for line, e in enumerate(x02, 2):
        old, new = first[e["order_id"]], now[e["order_id"]]
        if e["event_id"] in seen:
            handling = "repeat_in_x02"
        elif e["event_id"] in center:
            handling = "already_in_t02"
        elif e["action"] == "NOTICE":
            handling = "notice_only"
        elif e["result"] != "OK":
            handling = "lock_failed"
        elif new["status"] != "on_time":
            handling = "new_lock_but_late"
        else:
            handling = "new_on_time"
        seen.add(e["event_id"])
        out.append([line, e["event_id"], e["order_id"], e["action"], e["result"], new["accepted_at"], e["happened_at"],
                    mmss(ts(e["happened_at"]) - new["a"]), handling, int(handling == "new_on_time"),
                    old["status"], new["status"]])
    return out


def change_range(*terms):
    """若干“系数 × 准时率”之和的 95% 误差范围，Newcombe 法，按每单互相独立粗算。每项是（系数，准时，考核）。"""
    mid, below, above, z = 0, 0, 0, 1.96
    for c, x, m in terms:
        p, d = x / m, 1 + z * z / m
        centre = (p + z * z / (2 * m)) / d
        half = z * math.sqrt(p * (1 - p) / m + z * z / (4 * m * m)) / d
        lo, hi = sorted((c * (centre - half), c * (centre + half)))
        mid, below, above = mid + c * p, below + (c * p - lo) ** 2, above + (hi - c * p) ** 2
    return f"{100 * mid:+.1f}，95% 误差范围 {100 * (mid - math.sqrt(below)):+.1f} 至 {100 * (mid + math.sqrt(above)):+.1f} 个百分点"


def main():
    t02, x02 = read("archive/T02-events.csv"), read("UPDATE/X02-recovered.csv")
    cuts = {"首版": judge(merge(t02)), "本版": judge(merge(t02, x02))}
    first, now = ({o["order_id"]: o for o in cuts[name]} for name in cuts)
    orders = cuts["本版"]
    cells = {name: split(cuts[name]) for name in cuts}
    cell = cells["本版"]
    n = {c: len(v) for c, v in cell.items()}
    k_first, k = ({c: on_time(v) for c, v in cells[name].items()} for name in cuts)

    write("metrics.csv", ["period", "zone", "eligible", "on_time"],
          [[p, z, n[p, z], k[p, z]] for p in WINDOWS for z in "NS"])
    write("analysis/orders_judged.csv",
          ["order_id", "accepted_at", "period", "zone", "cabinet", "route", "status",
           "first_lock_at", "first_lock_event_id", "accept_to_lock_mmss",
           "notice_at", "notice_before_lock", "failed_lock_count", "status_first_cut"],
          [[o["order_id"], o["accepted_at"], o["period"], o["zone"], o["cabinet"], o["route"],
            o["status"], o["lock"] or "", o["lock_event"], mmss(o["lock"] - o["a"]) if o["lock"] else "",
            o["notice"] or "", "" if not (o["lock"] and o["notice"]) else
            "yes" if o["notice"] < o["lock"] else "no", len(o["failed"]), first[o["order_id"]]["status"]]
           for o in orders])
    judged = explain(t02, x02, first, now)
    write("analysis/x02_judged.csv",
          ["x02_line", "event_id", "order_id", "action", "result", "accepted_at", "happened_at",
           "accept_to_event_mmss", "handling", "new_on_time", "status_first_cut", "status"], judged)

    print("== 两个条件（决议：加权至少升 2，各片区降幅不超过 3）")
    show("首版", n, k_first)
    v = show("本版", n, k)
    print("  权重", {z: str(w) for z, w in v["weight"].items()}, "| 对加权变化的贡献",
          {z: f'{float(v["weight"][z] * (v["rate"]["pilot", z] - v["rate"]["before", z])) * 100:+.1f}' for z in "NS"},
          "| 全网合并涨幅里来自单量换区的部分", f'{float(v["merged"]["pilot"] - v["weighted"]["pilot"]) * 100:+.1f}')
    print("行数核对", len(orders), Counter(o["status"] for o in orders))
    for c in cell:
        print("  ", c, Counter(o["status"] for o in cell[c]))

    print("\n== 补件逐条处理")
    print("T02", len(t02), "行，", len(merge(t02)), "个事件；X02", len(x02), "行；并入后", len(merge(t02, x02)), "个事件")
    how = Counter(r[8] for r in judged)
    left = len(judged)
    print("全部记录", left)
    for step in ("repeat_in_x02", "already_in_t02", "notice_only", "lock_failed", "new_lock_but_late"):
        left -= how[step]
        print(f"  去掉 {step} {how[step]} 条，剩 {left}", [r[2] for r in judged if r[8] == step])
    gained = [o["order_id"] for o in orders if o["status"] == "on_time" and first[o["order_id"]]["status"] != "on_time"]
    if not left == len(gained) == sum(k.values()) - sum(k_first.values()):
        raise ValueError("补件逐条处理的结果与重算的准时单数对不上")
    print("  新增准时单", len(gained), "、".join(gained))
    print("  其他改判", [(o["order_id"], first[o["order_id"]]["status"], o["status"], mmss(o["lock"] - o["a"])) for o in orders
                     if o["status"] not in ("on_time", first[o["order_id"]]["status"])])
    print("  补件记录都是 S4 柜:", {now[e["order_id"]]["cabinet"] for e in x02} == {"S4"},
          "| 都在掉线时段内:", all(OUTAGE[0] <= ts(e["happened_at"]) <= OUTAGE[1] for e in x02),
          "| 仍无入柜凭证且未取消:", sum(o["status"] == "not_on_time_no_lock_record" for o in orders))
    o = now["B280186"]
    print("  B280186 接单", o["a"], "通知", o["notice"], mmss(o["notice"] - o["a"]), "落锁", o["lock"], mmss(o["lock"] - o["a"]))

    print("\n== 假设")
    show(f"把补件 {len(x02)} 条全算成新增准时单", n, k_first | {("pilot", "S"): k_first["pilot", "S"] + len(x02)})
    need = next(x for x in range(n["pilot", "N"]) if verdict(n, k | {("pilot", "N"): k["pilot", "N"] + x})["cond2"]["N"])
    show(f"北埠再有 {need} 单改判为准时", n, k | {("pilot", "N"): k["pilot", "N"] + need})
    keep = {z: n["pilot", z] * v["rate"]["before", z] for z in "NS"}
    total = n["pilot", "N"] + n["pilot", "S"]
    print("两区都保持基准期准时率时，试点期应有准时单", sum(keep.values()), "/", total, pct(sum(keep.values()) / total),
          "；实际比它多", {z: str(k["pilot", z] - keep[z]) for z in "NS"})

    print("\n== 通知早于落锁")
    for name in cuts:
        pair = [o for c in cells[name].values() for o in c if o["lock"] and o["notice"]]
        pre, post = [o for o in pair if o["notice"] < NOTICE_38], [o for o in pair if o["notice"] >= NOTICE_38]
        early = [o for o in post if o["notice"] < o["lock"]]
        lead = sorted((o["lock"] - o["notice"]).total_seconds() / 60 for o in early)
        auto_pre = [o for o in pre if o["route"] == "auto"]
        print(name, "通知和落锁记录都有", len(pair), "| 升级前", sum(o["notice"] < o["lock"] for o in pre), "/", len(pre),
              "，其中自动派单", sum(o["notice"] < o["lock"] for o in auto_pre), "/", len(auto_pre),
              "| 升级后", len(early), "/", len(post), f"，提前 {lead[0]:.1f} 至 {lead[-1]:.1f} 分钟",
              dict(Counter(o["route"] for o in early)), dict(Counter((o["zone"], o["status"]) for o in early)))
    print("补回凭证的单里，先通知后落锁的", sum(o["notice"] < o["lock"] for o in orders if o["lock"] and not first[o["order_id"]]["lock"]))

    print("\n== 北埠试点期，按升级前后接单")
    for name, rows in (("升级前", [o for o in cell["pilot", "N"] if o["a"] < NOTICE_38]),
                       ("升级后", [o for o in cell["pilot", "N"] if o["a"] >= NOTICE_38])):
        late = len(rows) - on_time(rows)
        print(name, len(rows), "未准时", late, pct(F(late, len(rows))),
              "其中取消", sum(o["status"] == "not_on_time_cancelled" for o in rows))

    print("\n== 派单方式")
    for c in cell:
        for r in ("auto", "manual"):
            rows = [o for o in cell[c] if o["route"] == r]
            if rows:
                print(c, r, f"{on_time(rows)}/{len(rows)}", pct(F(on_time(rows), len(rows))))

    print("\n== 每台承诺车一周摊到的考核单 [T03]")
    for s in read("archive/T03-shifts.csv"):
        p = next(p for p, (start, _) in WINDOWS.items() if start == datetime.fromisoformat(s["week_start"]))
        print(p, s["zone"], n[p, s["zone"]], "单 /", s["vehicles"], f'台 = {n[p, s["zone"]] / int(s["vehicles"]):.1f}')

    print("\n== 抽检 T04")
    spot = read("archive/T04-spot.csv")
    for z in "NS":
        late = [o for o in cell["pilot", z] if o["status"] == "late"]
        print(z, "试点期迟到", len(late), "其中抽检过", len({o["order_id"] for o in late} & {s["order_id"] for s in spot}))
    for s in spot:
        a, g, m, l = (ts(s[c]) for c in ("accepted_at", "agent_reached_cabinet_at", "notice_at", "locked_at"))
        o = now[s["order_id"]]
        print(s["order_id"], o["period"], o["zone"], o["route"], "接单到抵柜", mmss(g - a), "抵柜到落锁", mmss(l - g),
              "通知早于落锁" if m < l else "通知在落锁后", "与 T02 一致:", (o["lock"], o["notice"]) == (l, m))

    print("\n== 落锁失败记录")
    for name, rows in (("有失败记录", [o for o in cell["pilot", "N"] if o["failed"]]),
                       ("无失败记录", [o for o in cell["pilot", "N"] if not o["failed"]])):
        print("北埠试点期", name, len(rows), "准时", on_time(rows), pct(F(on_time(rows), len(rows))))

    print("\n== 只晚 1 秒的单")
    one = [o["order_id"] for o in cell["pilot", "N"] if o["lock"] and o["lock"] - o["a"] == LIMIT + timedelta(seconds=1)]
    print("北埠试点期", one, "全部放过后", pct(F(k["pilot", "N"] + len(one), n["pilot", "N"])))

    print("\n== 误差范围")
    for name, kk in (("首版", k_first), ("本版", k)):
        term = lambda c, p, z: (c, kk[p, z], n[p, z])
        w = {z: float(v["weight"][z]) for z in "NS"}
        for z in "NS":
            print(name, z, change_range(term(1, "pilot", z), term(-1, "before", z)))
        print(name, "加权", change_range(*(term(s * w[z], p, z) for s, p in ((1, "pilot"), (-1, "before")) for z in "NS")))

    print("\n== 北埠对照测试（准时率 90% 附近，每组 400 单，按每单互相独立粗算）")
    per_arm = lambda p, q: (1.96 * math.sqrt((p + q) * (2 - p - q) / 2) + 0.8416 * math.sqrt(p * (1 - p) + q * (1 - q))) ** 2 / (p - q) ** 2
    print("八成把握所需每组单数：真实差 6 点", round(per_arm(.87, .93)), "，差 3 点", round(per_arm(.885, .915)),
          "，差 2 点", round(per_arm(.89, .91)))
    print(f"误差范围不跨过 0 所需的实测差距：约 {196 * math.sqrt(2 * .9 * .1 / 400):.1f} 个百分点")


if __name__ == "__main__":
    main()
