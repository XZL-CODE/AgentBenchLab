"""算价。规则第 3.3 节的八步和 3.5 的分摊都在这里，全部按整数分算。"""
from . import catalog, coupons, rules as rules_mod
from .money import divide


def half2_saving(state, lines):
    """返回每一行在第二件半价里省下的钱。

    参加活动的商品按件排成一队，贵的在前，同价的按行的先后，排在第 2、4、6…位的半价。
    同一行的几件总是挨着的，所以不用真的按件摊开，数一数这一段里有几个偶数位就行。
    """
    saved = [0] * len(lines)
    ahead = 0  # 这一行前面已经排了几件
    queue = [i for i, line in enumerate(lines) if catalog.find(state, line["sku"])["half2"]]
    for i in sorted(queue, key=lambda i: (-lines[i]["price"], i)):
        unit, qty = lines[i]["price"], lines[i]["qty"]
        saved[i] = (unit - divide(unit, 2)) * ((ahead + qty) // 2 - ahead // 2)
        ahead += qty
    return saved


def full_reduction(steps, amount):
    """steps 是若干档 [门槛, 减额]，书写顺序不限。只取满足的门槛最高的一档（门槛相同取减额大的），最多减到 0。"""
    reached = [step for step in steps if amount >= step[0]]
    return min(max(reached)[1], amount) if reached else 0


def settle(state, cart, lines):
    """算出一单的全部金额，并把每行实付写回 lines。"""
    rules = rules_mod.current(state)
    gross = [line["price"] * line["qty"] for line in lines]
    after = [g - saved for g, saved in zip(gross, half2_saving(state, lines))]
    amount = base = sum(after)

    member = 0
    if cart.get("member"):
        member = amount - divide(amount * rules["member_percent"], 100)
    amount -= member

    manjian = full_reduction(rules["full_reduction"], amount)
    amount -= manjian

    quan = coupons.apply(state, cart.get("coupon"), amount, cart.get("now"))
    amount -= quan

    fee = 0
    if cart["delivery"] == "配送" and amount < rules["free_delivery_from"]:
        fee = rules["delivery_fee"]

    # 订单级优惠按行金额占比分摊，最后一行拿剩下的
    discount = left = member + manjian + quan
    for i, line in enumerate(lines):
        if i == len(lines) - 1:
            share = left
        else:
            share = divide(discount * after[i], base) if base else 0
        left -= share
        line["paid"] = after[i] - share

    return {"goods": sum(gross), "half2": sum(gross) - base, "member": member, "full_reduction": manjian,
            "coupon": quan, "goods_paid": amount, "delivery_fee": fee, "total": amount + fee}
