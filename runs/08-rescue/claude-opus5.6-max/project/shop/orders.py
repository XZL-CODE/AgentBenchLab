"""下单和取消。"""
from . import config, leaders, stock
from .cart import price
from .timeutil import day_of


def find_order(state, order_id):
    for o in state["orders"]:
        if o["id"] == order_id:
            return o
    raise ValueError("没有这个订单：%r" % (order_id,))


def replaced(orders, new):
    """把订单列表里同单号的那一单换成 new，返回新列表。"""
    return [new if o["id"] == new["id"] else o for o in orders]


def active(state):
    """计入对账的订单。已取消的不进日报、对账单和排行，也没有佣金。"""
    return [o for o in state["orders"] if o["status"] != config.STATUS_CANCEL]


def place_order(store, cart):
    with store.lock:
        state = store.state
        lines, amounts = price(state, cart)
        if not leaders.exists(state, cart.get("leader")):
            raise ValueError("没有这个团长：%r" % (cart.get("leader"),))
        products = stock.deduct(state["products"], lines)

        number = state["next_order"]
        # amounts 里的 member 和 coupon 是优惠金额，不是购物车里的会员标记和券码
        order = {"id": "%s%06d" % (config.ORDER_PREFIX, number), "status": config.STATUS_OK,
                 "placed_at": cart["now"], "leader": cart["leader"], "delivery": cart["delivery"],
                 "remark": cart.get("remark", ""), **amounts,
                 "lines": [{**line, "refunded_qty": 0, "refunded": 0} for line in lines], "refunds": []}
        store.commit(products=products, orders=state["orders"] + [order], next_order=number + 1)
        return order


def cancel_order(store, order_id, now):
    with store.lock:
        state = store.state
        order = find_order(state, order_id)
        if order["status"] == config.STATUS_CANCEL:
            return order  # 已经取消过，什么都不再变
        if order["refunds"]:
            raise ValueError("已经有退款的订单不能取消：%s" % order_id)
        day_of(now)  # 校验时刻的写法
        order = {**order, "status": config.STATUS_CANCEL, "cancelled_at": now}
        # 取消后把库存还回去
        store.commit(products=stock.restore(state["products"], order["lines"]),
                     orders=replaced(state["orders"], order))
        return order
