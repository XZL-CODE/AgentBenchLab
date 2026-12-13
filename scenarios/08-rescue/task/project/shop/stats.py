"""团长排行：运营每周看一次，按佣金从高到低。"""
from . import leaders
from .timeutil import day_of


def leader_ranking(store, start, end):
    """start、end 是日期（含两端），形如 2026-12-01。"""
    state = store.state
    acc = {}
    for o in state["orders"]:
        if o["status"] == "已取消":
            continue
        d = day_of(o["placed_at"])
        if d < start or d > end:
            continue
        a = acc.setdefault(o["leader"], {"leader": o["leader"], "orders": 0, "goods_paid": 0})
        a["orders"] += 1
        a["goods_paid"] += o["goods_paid"]
    out = []
    for a in acc.values():
        rate = leaders.get_rate(state, a["leader"])
        # 佣金 = 区间内实付合计 × 费率
        a["commission"] = int(a["goods_paid"] * rate / 10000)
        out.append(a)
    out.sort(key=lambda a: (-a["commission"], a["leader"]))
    return out
