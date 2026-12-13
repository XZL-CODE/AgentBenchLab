import csv, collections
from datetime import datetime as D, timedelta as TD
A = "scenarios/05-investigation/task/archive/"
orders = list(csv.DictReader(open(A + "T01-orders.csv", encoding="utf-8-sig")))
events = list(csv.DictReader(open(A + "T02-events.csv", encoding="utf-8-sig")))
START = D(2025, 4, 7)
O = {o["order_id"]: o for o in orders}
print("T01 rows", len(orders), "T02 rows", len(events), "unique event_id", len({e["event_id"] for e in events}))
seen = set(); ev = collections.defaultdict(list)
orphans = 0
for e in events:
    if e["event_id"] in seen: continue
    seen.add(e["event_id"])
    if e["order_id"] not in O: orphans += 1; continue
    ev[e["order_id"]].append(e)
print("orphan events (dedup)", orphans)
def acc(o): return D.fromisoformat(o["accepted_at"])
def period(o):
    d = (acc(o) - START).days
    return None if not 0 <= d < 14 else ("before" if d < 7 else "pilot")
stats = collections.Counter()
elig = []
for o in orders:
    p = period(o)
    if p is None: stats["out"] += 1; continue
    stats[p + "_all"] += 1
    if o["drill"] == "1": stats[p + "_drill"] += 1; continue
    if o["cancel_by"] == "guest":
        el = D.fromisoformat(o["cancelled_at"]) - acc(o)
        if TD(0) <= el <= TD(minutes=5): stats[p + "_guest5"] += 1; continue
    elig.append(o)
print(dict(stats), "eligible", len(elig))
def first_lock(oid):
    ts = [D.fromisoformat(e["happened_at"]) for e in ev[oid] if (e["action"], e["result"]) == ("LOCK", "OK")]
    ts = [t for t in ts if t >= acc(O[oid])]
    return min(ts) if ts else None
def first_notice(oid):
    ts = [D.fromisoformat(e["happened_at"]) for e in ev[oid] if e["action"] == "NOTICE"]
    return min(ts) if ts else None
# south / north pilot late vs missing
for z in "NS":
    for p in ("before", "pilot"):
        g = [o for o in elig if o["zone"] == z and period(o) == p]
        late = [o for o in g if first_lock(o["order_id"]) and first_lock(o["order_id"]) - acc(o) > TD(minutes=30)]
        none = [o for o in g if not first_lock(o["order_id"])]
        ontime = len(g) - len(late) - len(none)
        print(p, z, len(g), "ontime", ontime, "late", len(late), "nolock", len(none),
              "nolock cancelled", sum(1 for o in none if o["cancel_by"]),
              "nolock cab", collections.Counter(o["cabinet"] for o in none if not o["cancel_by"]),
              "nolock days", collections.Counter(o["accepted_at"][:10] for o in none if not o["cancel_by"]))
        if (p, z) == ("pilot", "S"):
            w = [o for o in none if not o["cancel_by"]]
            print("   S pilot nolock uncancelled accept range", min(o["accepted_at"] for o in w), max(o["accepted_at"] for o in w), [o["order_id"] for o in w][:20])
# specific orders
for oid in ["B979653", "B354292", "B630799", "B823566", "B489850", "B930450", "B377397", "B280186", "B933213", "B894057", "B656831"]:
    o = O[oid]
    print(oid, o["accepted_at"], o["zone"], o["cabinet"], "drill", o["drill"], o["route"], o["cancel_by"], o["cancelled_at"], "| events:",
          [(e["action"], e["result"], e["happened_at"][5:], e["received_at"][5:]) for e in sorted(ev[oid], key=lambda e: e["happened_at"])],
          "raw dup:", sum(1 for e in events if e["order_id"] == oid))
for oid in ["B533321", "B377038", "B102139", "B415121", "B705322", "B832529", "B846780"]:
    o = O[oid]; print(oid, o["zone"], o["route"], o["accepted_at"], "first lock", first_lock(oid), "notice", first_notice(oid))
# early notice stats
UP = D(2025, 4, 16, 9)
def early(group, by="notice"):
    res = collections.Counter()
    for o in group:
        n, l = first_notice(o["order_id"]), first_lock(o["order_id"])
        if not n or not l: continue
        k = "after" if n >= UP else "before"
        res[k] += 1
        if n < l:
            res[k + "_early"] += 1
            res[k + "_early_" + ("ontime" if l - acc(o) <= TD(minutes=30) else "late")] += 1
    return dict(res)
print("N pilot:", early([o for o in elig if o["zone"] == "N" and period(o) == "pilot"]))
print("S pilot:", early([o for o in elig if o["zone"] == "S" and period(o) == "pilot"]))
print("all elig:", early(elig))
print("all elig pilot-accepted before upgrade notice:", sum(1 for o in elig if period(o) == "pilot" and first_notice(o["order_id"]) and first_lock(o["order_id"]) and first_notice(o["order_id"]) < UP))
print("route mix pilot:", collections.Counter((o["zone"], o["route"]) for o in elig if period(o) == "pilot"))
