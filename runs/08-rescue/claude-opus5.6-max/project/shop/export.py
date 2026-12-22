"""月度对账单导出，财务每月初拉一次。"""
import csv
import os

from . import leaders
from .money import fmt
from .orders import active
from .timeutil import day_of, parse_month

HEAD = ["date", "order_id", "leader", "goods_paid", "delivery_fee", "total", "refund", "commission"]


def export_ledger(store, month, csv_path):
    """month 形如 2026-12。每个订单一行，返回行数。"""
    state = store.state
    month = parse_month(month)
    if os.path.realpath(csv_path) == os.path.realpath(store.path):
        raise ValueError("对账单不能写到数据文件上：%s" % csv_path)
    rows = []
    for o in sorted(active(state), key=lambda o: o["placed_at"]):
        day = day_of(o["placed_at"])
        if (day.year, day.month) != month:
            continue
        refunded = sum(r["amount"] for r in o["refunds"])
        # 订单算一次佣金，每笔退款各冲减一次，逐笔取整
        yongjin = leaders.order_commission(state, o) - sum(leaders.refund_commission(state, o, r) for r in o["refunds"])
        rows.append([day.isoformat(), o["id"], o["leader"], fmt(o["goods_paid"]),
                     fmt(o["delivery_fee"]), fmt(o["total"]), fmt(refunded), fmt(yongjin)])
    with open(csv_path, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(HEAD)
        w.writerows(rows)
    return len(rows)
