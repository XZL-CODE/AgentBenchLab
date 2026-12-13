"""计价。预览和下单走的是同一个函数，步骤与 docs/业务规则.md 第 3 节逐条对应。"""
from .money import half_up
from .timeutil import local_day, parse_day

FULL_REDUCTION = [(10000, 1200), (5000, 500)]   # (门槛, 减额)，从高到低
MEMBER_PERCENT = 95
FREE_DELIVERY_FROM = 5900
DELIVERY_FEE = 500
DELIVERY_MODES = ("自提", "配送")


def merge_lines(state, lines):
    if not isinstance(lines, list) or not lines:
        raise ValueError("订单至少要有一行商品")
    merged = {}
    for line in lines:
        if not isinstance(line, dict):
            raise ValueError("订单行格式不对")
        sku, qty = line.get("sku"), line.get("qty")
        if type(qty) is not int or qty < 1:
            raise ValueError(f"数量必须是正整数：{qty!r}")
        if not isinstance(sku, str) or sku not in state["products"]:
            raise ValueError(f"没有这个商品：{sku!r}")
        merged[sku] = merged.get(sku, 0) + qty
    return [{"sku": sku, "name": state["products"][sku]["name"], "qty": qty,
             "price": state["products"][sku]["price"]} for sku, qty in merged.items()]


def coupon_value(state, code, amount, stamp):
    if code is None:
        return 0
    coupon = next((c for c in state["coupons"] if c["code"] == code), None)
    if coupon is None:
        raise ValueError(f"没有这张券：{code!r}")
    if local_day(stamp) > parse_day(coupon["expires"]):
        raise ValueError(f"券已过期：{code}")
    if amount < coupon["min_spend"]:
        raise ValueError(f"未达到用券门槛：{code}")
    return min(coupon["amount"], amount)


def price(state, cart):
    """返回金额明细和合并后的行。只读，不检查库存和团长。"""
    if not isinstance(cart, dict):
        raise ValueError("订单格式不对")
    local_day(cart.get("now"))
    if cart.get("delivery") not in DELIVERY_MODES:
        raise ValueError("配送方式只能是 自提 或 配送")
    if type(cart.get("member", False)) is not bool:
        raise ValueError("member 只能是 true 或 false")
    lines = merge_lines(state, cart.get("lines"))
    goods = sum(line["price"] * line["qty"] for line in lines)

    # 第二件半价：参加活动的商品按件展开，单价从高到低，第 2、4、6…件半价
    units = [(line["price"], index) for index, line in enumerate(lines)
             if state["products"][line["sku"]]["half2"] for _ in range(line["qty"])]
    units.sort(key=lambda unit: (-unit[0], unit[1]))
    saved = [0] * len(lines)
    for unit_price, index in units[1::2]:
        saved[index] += unit_price - half_up(unit_price, 2)
    half2 = sum(saved)
    after_half2 = [line["price"] * line["qty"] - saved[i] for i, line in enumerate(lines)]
    amount = goods - half2

    member = amount - half_up(amount * MEMBER_PERCENT, 100) if cart.get("member", False) else 0
    amount -= member
    full_reduction = next((cut for need, cut in FULL_REDUCTION if amount >= need), 0)
    amount -= full_reduction
    coupon = coupon_value(state, cart.get("coupon"), amount, cart["now"])
    amount -= coupon
    fee = DELIVERY_FEE if cart["delivery"] == "配送" and amount < FREE_DELIVERY_FROM else 0

    # 订单级优惠按各行半价后的金额分摊，最后一行取余数
    discount, base, given = member + full_reduction + coupon, sum(after_half2), 0
    for index, line in enumerate(lines):
        if index == len(lines) - 1:
            share = discount - given
        else:
            share = half_up(discount * after_half2[index], base) if base else 0
            given += share
        line["paid"] = after_half2[index] - share
    return {"goods": goods, "half2": half2, "member": member, "full_reduction": full_reduction,
            "coupon": coupon, "goods_paid": amount, "delivery_fee": fee, "total": amount + fee,
            "lines": lines}
