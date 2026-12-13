"""月度对账单导出，财务每月初拉一次。"""
import csv

from . import leaders
from .money import fmt

HEAD = ["date", "order_id", "leader", "goods_paid", "delivery_fee", "total", "refund", "commission"]


def export_ledger(store, month, csv_path):
    """month 形如 2026-12。每个订单一行，返回行数。"""
    state = store.state
    rows = []
    for o in sorted(state["orders"], key=lambda o: o["placed_at"]):
        if o["status"] == "已取消":
            continue
        # 下单月份
        if o["placed_at"][:7] != month:
            continue
        refunded = sum(r["amount"] for r in o["refunds"])
        rate = leaders.get_rate(state, o["leader"])
        # 佣金按扣掉退款后的实付算
        yongjin = leaders.commission(o["goods_paid"] - refunded, rate)
        rows.append([o["placed_at"][:10], o["id"], o["leader"], fmt(o["goods_paid"]),
                     fmt(o["delivery_fee"]), fmt(o["total"]), fmt(refunded), fmt(yongjin)])
    with open(csv_path, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(HEAD)
        w.writerows(rows)
    return len(rows)
