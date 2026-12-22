"""日报：给财务和团长对账用。"""
from . import leaders
from .orders import active
from .timeutil import day_of, parse_date


def commission_by_leader(state, start, end):
    """start 到 end（北京时间的日期，含两端）每个团长的佣金。日报和排行都用它。

    订单的佣金记在下单那天，退款冲减的佣金记在退款那天，每一笔各自取整后再相加减。
    """
    out = {}
    for o in active(state):
        if start <= day_of(o["placed_at"]) <= end:
            out[o["leader"]] = out.get(o["leader"], 0) + leaders.order_commission(state, o)
        for r in o["refunds"]:
            if start <= day_of(r["at"]) <= end:
                out[o["leader"]] = out.get(o["leader"], 0) - leaders.refund_commission(state, o, r)
    return out


def by_sku(sku):
    """编码按数值比较，999 在 1000 前面。旧数据里万一有不是数字的编码，排在最后。"""
    return (0, int(sku), sku) if sku.isdecimal() else (1, 0, sku)


def daily_report(store, date):
    state = store.state
    day = parse_date(date)
    todays = [o for o in active(state) if day_of(o["placed_at"]) == day]
    goods_paid = sum(o["goods_paid"] for o in todays)
    delivery_fee = sum(o["delivery_fee"] for o in todays)
    # 退款按退款时刻归日，不看原订单是哪天下的
    refunded = sum(r["amount"] for o in active(state) for r in o["refunds"] if day_of(r["at"]) == day)

    # 销量榜
    sold = {}
    for o in todays:
        for l in o["lines"]:
            sold[l["sku"]] = sold.get(l["sku"], 0) + l["qty"]
    top = sorted(sold.items(), key=lambda kv: (-kv[1], by_sku(kv[0])))

    return {"date": day.isoformat(), "orders": len(todays), "goods_paid": goods_paid,
            "delivery_fee": delivery_fee, "total": goods_paid + delivery_fee, "refund": refunded,
            "commission": commission_by_leader(state, day, day), "top_skus": [[sku, qty] for sku, qty in top]}
