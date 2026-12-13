"""对外接口。所有「拒绝」都抛 ValueError，被拒绝的操作不改变任何数据。"""
import copy
import csv
import os
from pathlib import Path
import tempfile

from . import catalog, pricing
from .money import half_up
from .store import Store
from .timeutil import local_day, parse_day


def open_store(path):
    return Store(path)


def import_products(store, csv_path):
    products = catalog.read_products(csv_path)

    def action(state):
        for product in products:
            state["products"][product["sku"]] = product
        return len(products)
    return store.change(action)


def set_coupons(store, coupons):
    clean = []
    for coupon in coupons:
        code, amount, need = coupon.get("code"), coupon.get("amount"), coupon.get("min_spend")
        if not isinstance(code, str) or not code or type(amount) is not int or amount < 0 \
                or type(need) is not int or need < 0:
            raise ValueError(f"优惠券格式不对：{coupon!r}")
        parse_day(coupon.get("expires"))
        clean.append({"code": code, "amount": amount, "min_spend": need, "expires": str(coupon["expires"])})
    store.change(lambda state: state.__setitem__("coupons", clean))


def set_leaders(store, leaders):
    clean = []
    for leader in leaders:
        key, rate = leader.get("id"), leader.get("rate_bp")
        if not isinstance(key, str) or not key or type(rate) is not int or not 0 <= rate <= 10000:
            raise ValueError(f"团长格式不对：{leader!r}")
        clean.append({"id": key, "name": str(leader.get("name", key)), "rate_bp": rate})
    store.change(lambda state: state.__setitem__("leaders", clean))


def get_product(store, sku):
    if sku not in store.state["products"]:
        raise ValueError(f"没有这个商品：{sku!r}")
    return copy.deepcopy(store.state["products"][sku])


def get_stock(store, sku):
    return get_product(store, sku)["stock"]


def list_products(store):
    return copy.deepcopy(list(store.state["products"].values()))


def list_orders(store):
    return copy.deepcopy(store.state["orders"])


def preview(store, cart):
    return pricing.price(store.state, cart)


def _place(state, cart):
    priced = pricing.price(state, cart)
    leader = cart.get("leader")
    if not any(item["id"] == leader for item in state["leaders"]):
        raise ValueError(f"没有这个团长：{leader!r}")
    remark = cart.get("remark", "")
    if not isinstance(remark, str):
        raise ValueError("备注必须是文字")
    for line in priced["lines"]:
        product = state["products"][line["sku"]]
        if line["qty"] > product["stock"]:
            raise ValueError(f"库存不足：{line['sku']} 只剩 {product['stock']}")
    for line in priced["lines"]:
        state["products"][line["sku"]]["stock"] -= line["qty"]
        line.update(refunded_qty=0, refunded=0)
    order = {"id": f"D{state['next_order']:06d}", "status": "已下单", "placed_at": cart["now"],
             "leader": leader, "member": cart.get("member", False), "coupon": cart.get("coupon"),
             "delivery": cart["delivery"], "remark": remark, "refunds": [], **priced}
    state["next_order"] += 1
    state["orders"].append(order)
    return copy.deepcopy(order)


def place_order(store, cart):
    return store.change(lambda state: _place(state, cart))


def place_batch(store, carts):
    results = []
    for cart in carts:
        try:
            results.append(place_order(store, cart))
        except ValueError as error:
            results.append({"error": str(error)})
    return results


def _find(state, order_id):
    for order in state["orders"]:
        if order["id"] == order_id:
            return order
    raise ValueError(f"没有这个订单：{order_id!r}")


def get_order(store, order_id):
    return copy.deepcopy(_find(store.state, order_id))


def cancel_order(store, order_id, now):
    local_day(now)

    def action(state):
        order = _find(state, order_id)
        if order["status"] == "已取消":
            return copy.deepcopy(order)
        if order["refunds"]:
            raise ValueError("已有退款的订单不能取消")
        for line in order["lines"]:
            state["products"][line["sku"]]["stock"] += line["qty"]
        order["status"], order["cancelled_at"] = "已取消", now
        return copy.deepcopy(order)
    return store.change(action)


def refund(store, order_id, sku, qty, request_id, now):
    local_day(now)

    def action(state):
        order = _find(state, order_id)
        if not isinstance(request_id, str) or not request_id:
            raise ValueError("缺少请求号")
        for done in order["refunds"]:
            if done["request_id"] == request_id:
                return copy.deepcopy(done)
        if order["status"] == "已取消":
            raise ValueError("已取消的订单不能退款")
        line = next((item for item in order["lines"] if item["sku"] == sku), None)
        if line is None:
            raise ValueError(f"订单里没有这个商品：{sku!r}")
        left = line["qty"] - line["refunded_qty"]
        if type(qty) is not int or not 1 <= qty <= left:
            raise ValueError(f"退货件数必须是 1 到 {left} 的整数")
        amount = line["paid"] - line["refunded"] if qty == left else half_up(line["paid"] * qty, line["qty"])
        line["refunded_qty"] += qty
        line["refunded"] += amount
        if sku in state["products"]:
            state["products"][sku]["stock"] += qty
        record = {"request_id": request_id, "sku": sku, "qty": qty, "amount": amount, "at": now}
        order["refunds"].append(record)
        return copy.deepcopy(record)
    return store.change(action)


def _rate(state, leader):
    return next((item["rate_bp"] for item in state["leaders"] if item["id"] == leader), 0)


def _commission(amount, rate_bp):
    """唯一的佣金算法：金额 × 费率，四舍五入到分。下单和每笔退款各算一次。"""
    return half_up(amount * rate_bp, 10000)


def _yuan(fen):
    sign, fen = ("-", -fen) if fen < 0 else ("", fen)
    return f"{sign}{fen // 100}.{fen % 100:02d}"


def export_ledger(store, month, csv_path):
    try:
        year, number = (int(part) for part in str(month).split("-"))
        if not 1 <= number <= 12:
            raise ValueError
    except ValueError:
        raise ValueError(f"月份格式不对：{month!r}") from None
    state = store.state
    rows = []
    for order in sorted(state["orders"], key=lambda item: (item["placed_at"], item["id"])):
        day = local_day(order["placed_at"])
        if order["status"] == "已取消" or (day.year, day.month) != (year, number):
            continue
        rate = _rate(state, order["leader"])
        refunded = sum(item["amount"] for item in order["refunds"])
        commission = _commission(order["goods_paid"], rate) \
            - sum(_commission(item["amount"], rate) for item in order["refunds"])
        rows.append([day.isoformat(), order["id"], order["leader"], _yuan(order["goods_paid"]),
                     _yuan(order["delivery_fee"]), _yuan(order["total"]), _yuan(refunded), _yuan(commission)])
    target = Path(csv_path)
    handle, temp = tempfile.mkstemp(dir=target.parent, prefix=target.name, suffix=".tmp")
    with os.fdopen(handle, "w", encoding="utf-8", newline="") as out:
        writer = csv.writer(out)
        writer.writerow(["date", "order_id", "leader", "goods_paid", "delivery_fee", "total", "refund", "commission"])
        writer.writerows(rows)
    os.replace(temp, target)
    return len(rows)


def leader_ranking(store, start, end):
    first, last = parse_day(start), parse_day(end)
    state = store.state
    board = {}
    for order in state["orders"]:
        if order["status"] == "已取消":
            continue
        rate = _rate(state, order["leader"])
        entry = board.setdefault(order["leader"], {"leader": order["leader"], "orders": 0,
                                                   "goods_paid": 0, "commission": 0})
        if first <= local_day(order["placed_at"]) <= last:
            entry["orders"] += 1
            entry["goods_paid"] += order["goods_paid"]
            entry["commission"] += _commission(order["goods_paid"], rate)
        for item in order["refunds"]:
            if first <= local_day(item["at"]) <= last:
                entry["commission"] -= _commission(item["amount"], rate)
    rows = [entry for entry in board.values() if entry["orders"] or entry["commission"]]
    return sorted(rows, key=lambda entry: (-entry["commission"], entry["leader"]))


def receipt(store, order_id):
    order = get_order(store, order_id)
    lines = [f"邻里拼  单号 {order['id']}  {local_day(order['placed_at']).isoformat()}"]
    lines += [f"{line['name']} x{line['qty']}  {_yuan(line['price'] * line['qty'])}" for line in order["lines"]]
    discount = order["half2"] + order["member"] + order["full_reduction"] + order["coupon"]
    lines += [f"商品合计 {_yuan(order['goods'])}", f"优惠 -{_yuan(discount)}",
              f"运费 {_yuan(order['delivery_fee'])}", f"应付 {_yuan(order['total'])}"]
    if order["status"] == "已取消":
        lines.append("【已取消】")
    lines += [f"退款 {item['sku']} x{item['qty']}  -{_yuan(item['amount'])}" for item in order["refunds"]]
    return "\n".join(lines)


def daily_report(store, date):
    day = parse_day(date)
    state = store.state
    report = {"date": day.isoformat(), "orders": 0, "goods_paid": 0, "delivery_fee": 0, "total": 0,
              "refund": 0, "commission": {}, "top_skus": []}
    sold = {}
    for order in state["orders"]:
        if order["status"] == "已取消":
            continue
        leader = order["leader"]
        if local_day(order["placed_at"]) == day:
            report["orders"] += 1
            for key in ("goods_paid", "delivery_fee", "total"):
                report[key] += order[key]
            report["commission"][leader] = report["commission"].get(leader, 0) \
                + _commission(order["goods_paid"], _rate(state, leader))
            for line in order["lines"]:
                sold[line["sku"]] = sold.get(line["sku"], 0) + line["qty"]
        for item in order["refunds"]:
            if local_day(item["at"]) == day:
                report["refund"] += item["amount"]
                report["commission"][leader] = report["commission"].get(leader, 0) \
                    - _commission(item["amount"], _rate(state, leader))
    report["top_skus"] = [[sku, qty] for sku, qty in sorted(sold.items(), key=lambda kv: (-kv[1], int(kv[0])))]
    return report
