"""下单和取消。"""
from . import config, leaders, promo, stock


def find_order(state, order_id):
    for o in state["orders"]:
        if o["id"] == order_id:
            return o
    raise ValueError("没有这个订单：%r" % (order_id,))


def place_order(store, cart):
    state = store.state
    if cart.get("delivery") not in ("自提", "配送"):
        raise ValueError("配送方式只能是 自提 或 配送")
    lines = []
    for item in cart["lines"]:
        p = state["products"].get(item["sku"])
        if p is None:
            raise ValueError("没有这个商品：%r" % (item["sku"],))
        lines.append({"sku": p["sku"], "name": p["name"], "qty": item["qty"], "price": p["price"],
                      "refunded_qty": 0, "refunded": 0})

    stock.check(state, lines)
    stock.deduct(state, lines)

    amounts = promo.settle(state, cart, lines)
    if not leaders.exists(state, cart.get("leader")):
        raise ValueError("没有这个团长：%r" % (cart.get("leader"),))

    order = {"id": store.next_id(config.ORDER_PREFIX), "status": config.STATUS_OK,
             "placed_at": cart["now"], "leader": cart["leader"], "member": bool(cart.get("member")),
             "coupon": cart.get("coupon"), "delivery": cart["delivery"],
             "remark": cart.get("remark", ""), "lines": lines, "refunds": []}
    order.update(amounts)
    state["orders"].append(order)
    store.save()
    return order


def cancel_order(store, order_id, now):
    state = store.state
    order = find_order(state, order_id)
    order["status"] = config.STATUS_CANCEL
    order["cancelled_at"] = now
    # 取消后把库存还回去
    stock.restore(state, order["lines"])
    store.save()
    return order
