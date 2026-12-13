"""日报：给财务和团长对账用。"""
from . import leaders
from .timeutil import day_of


def daily_report(store, date):
    state = store.state
    todays = [o for o in state["orders"] if day_of(o["placed_at"]) == date]

    # 金额合计（元）
    goods = 0.0
    fee = 0.0
    for o in todays:
        goods += o["goods_paid"] / 100
        fee += o["delivery_fee"] / 100
    total = goods + fee

    # 佣金按团长汇总
    yongjin = {}
    for o in todays:
        rate = leaders.get_rate(state, o["leader"])
        yongjin[o["leader"]] = yongjin.get(o["leader"], 0) + leaders.commission(o["goods_paid"], rate)

    # 当天的退款
    tuikuan = 0
    for o in state["orders"]:
        for r in o["refunds"]:
            if day_of(r["at"]) == date:
                tuikuan += r["amount"]
                rate = leaders.get_rate(state, o["leader"])
                yongjin[o["leader"]] = yongjin.get(o["leader"], 0) - leaders.commission(r["amount"], rate)

    # 销量榜
    sold = {}
    for o in todays:
        for l in o["lines"]:
            sold[l["sku"]] = sold.get(l["sku"], 0) + l["qty"]
    top = sorted(sold.items(), key=lambda kv: (-kv[1], kv[0]))

    return {"date": date, "orders": len(todays), "goods_paid": int(goods * 100),
            "delivery_fee": int(fee * 100), "total": int(total * 100), "refund": tuikuan,
            "commission": yongjin, "top_skus": [[sku, qty] for sku, qty in top]}
