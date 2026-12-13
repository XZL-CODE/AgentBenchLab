"""下单结算用的促销计算。全部按分算，避免小数误差。"""
from . import coupons

# 参加第二件半价的商品
HALF2 = ("1003", "1007")

FULL_STEPS = ((10000, 1200), (5000, 500))
DELIVERY_FEE = 500
FREE_FROM = 5900


def half2_saving(lines):
    """返回每一行在第二件半价里省下的钱。"""
    units = []
    for i, line in enumerate(lines):
        if line["sku"] in HALF2:
            for _ in range(line["qty"]):
                units.append((line["price"], i))
    units.sort()
    saved = [0] * len(lines)
    for price, i in units[1::2]:
        # 半价四舍五入到分
        saved[i] += price - price // 2
    return saved


def full_reduction(amount):
    for need, cut in FULL_STEPS:
        if amount >= need:
            return cut
    return 0


def settle(state, cart, lines):
    """算出一单的全部金额，并把每行实付写回 lines。"""
    goods = sum(line["price"] * line["qty"] for line in lines)
    saved = half2_saving(lines)
    half2 = sum(saved)
    after = [line["price"] * line["qty"] - saved[i] for i, line in enumerate(lines)]
    amount = goods - half2

    manjian = full_reduction(amount)
    member = 0
    if cart.get("member"):
        member = amount - (amount * 95 + 50) // 100
    amount = amount - member - manjian

    quan = coupons.apply(state, cart.get("coupon"), amount, cart["now"])
    amount -= quan

    fee = 0
    if cart["delivery"] == "配送" and amount < FREE_FROM:
        fee = DELIVERY_FEE

    # 订单级优惠按行金额占比分摊，最后一行兜底
    discount = member + manjian + quan
    base = sum(after)
    given = 0
    for i, line in enumerate(lines):
        if i == len(lines) - 1:
            share = discount - given
        else:
            share = (2 * discount * after[i] + base) // (2 * base) if base else 0
            given += share
        line["paid"] = after[i] - share

    return {"goods": goods, "half2": half2, "member": member, "full_reduction": manjian,
            "coupon": quan, "goods_paid": amount, "delivery_fee": fee, "total": amount + fee}
