"""小票文本。只用于展示。"""
from .money import fmt
from .orders import find_order
from .timeutil import show

WIDTH = 28


def _row(left, right):
    pad = WIDTH - len(left.encode("gbk", "replace")) - len(right)
    return left + " " * max(pad, 1) + right


def receipt(store, order_id):
    o = find_order(store.state, order_id)
    out = ["邻里拼".center(WIDTH - 3), "-" * WIDTH]
    out.append("单号 %s" % o["id"])
    out.append("时间 %s" % show(o["placed_at"]))
    out.append("-" * WIDTH)
    for l in o["lines"]:
        out.append(_row("%s x%d" % (l["name"], l["qty"]), fmt(l["price"] * l["qty"])))
    out.append("-" * WIDTH)
    out.append(_row("商品合计", fmt(o["goods"])))
    youhui = o["half2"] + o["member"] + o["full_reduction"] + o["coupon"]
    if youhui:
        out.append(_row("优惠", "-" + fmt(youhui)))
    if o["delivery_fee"]:
        out.append(_row("运费", fmt(o["delivery_fee"])))
    out.append(_row("应付", fmt(o["total"])))
    if o["status"] != "已下单":
        out.append("【%s】" % o["status"])
    for r in o["refunds"]:
        out.append(_row("退款 %s x%d" % (r["sku"], r["qty"]), "-" + fmt(r["amount"])))
    return "\n".join(out)
