"""售后退款：按商品、按件数退。"""
from . import config, stock
from .money import divide
from .orders import find_order, replaced
from .timeutil import day_of


def refund(store, order_id, sku, qty, request_id, now):
    with store.lock:
        state = store.state
        order = find_order(state, order_id)
        if request_id is None or request_id == "":
            raise ValueError("退款要带请求号")
        for record in order["refunds"]:
            if record["request_id"] == request_id:
                return record  # 售后系统超时重试，返回第一次的结果，什么都不再变

        if order["status"] == config.STATUS_CANCEL:
            raise ValueError("订单已取消，不能退款：%s" % order_id)
        line = next((l for l in order["lines"] if l["sku"] == sku), None)
        if line is None:
            raise ValueError("订单里没有这个商品：%r" % (sku,))
        stock.check_qty(qty)
        left = line["qty"] - line["refunded_qty"]
        if qty > left:
            raise ValueError("退货件数超过还没退的件数：%s 还能退 %d 件" % (sku, max(left, 0)))
        day_of(now)  # 退款按时刻归日，写法不对就拒绝

        record = {"request_id": request_id, "sku": sku, "qty": qty, "amount": amount_of(line, qty), "at": now}
        line = {**line, "refunded_qty": line["refunded_qty"] + qty, "refunded": line["refunded"] + record["amount"]}
        order = {**order, "lines": [line if l["sku"] == sku else l for l in order["lines"]],
                 "refunds": order["refunds"] + [record]}
        store.commit(products=stock.restore(state["products"], [record]), orders=replaced(state["orders"], order))
        return record


def amount_of(line, qty):
    """这一行退 qty 件该退多少钱，按行实付算。"""
    if qty == line["qty"] - line["refunded_qty"]:
        return line["paid"] - line["refunded"]  # 这次把这一行退完，合计正好等于行实付
    return divide(line["paid"] * qty, line["qty"])
