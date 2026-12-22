"""团长排行：运营每周看一次，按佣金从高到低。"""
from .orders import active
from .report import commission_by_leader
from .timeutil import day_of, parse_date


def leader_ranking(store, start, end):
    """start、end 是日期（含两端），形如 2026-12-01。

    这段时间里只有退款、没有新订单的团长也要列出来，不然佣金和每天的日报加起来对不上。
    """
    state = store.state
    start, end = parse_date(start), parse_date(end)
    rows = {leader: {"leader": leader, "orders": 0, "goods_paid": 0, "commission": fen}
            for leader, fen in commission_by_leader(state, start, end).items()}
    for o in active(state):
        if start <= day_of(o["placed_at"]) <= end:
            rows[o["leader"]]["orders"] += 1
            rows[o["leader"]]["goods_paid"] += o["goods_paid"]
    return sorted(rows.values(), key=lambda a: (-a["commission"], a["leader"]))
