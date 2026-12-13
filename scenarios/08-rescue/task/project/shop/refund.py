"""售后退款：按商品、按件数退。"""
from .orders import find_order


def refund(store, order_id, sku, qty, request_id, now):
    state = store.state
    order = find_order(state, order_id)
    line = None
    for l in order["lines"]:
        if l["sku"] == sku:
            line = l
            break
    if line is None:
        raise ValueError("订单里没有这个商品：%r" % (sku,))
    if qty > line["qty"]:
        raise ValueError("退货件数超过购买件数")
    # 退多少件就退多少件的钱
    amount = line["price"] * qty
    record = {"request_id": request_id, "sku": sku, "qty": qty, "amount": amount, "at": now}
    order["refunds"].append(record)
    store.save()
    return record
