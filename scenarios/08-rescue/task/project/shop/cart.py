"""购物车预览。给小程序下单页用，只算钱不落库。

小程序那边金额都用元（带两位小数），所以这里统一按元算，最后再转成分返回。
"""
from . import config
from .coupons import expired, find
from .money import fen_to_yuan, yuan_to_fen


def _items(state, cart):
    out = []
    for line in cart["lines"]:
        p = state["products"].get(line["sku"])
        if p is None:
            raise ValueError("没有这个商品：%r" % (line["sku"],))
        out.append((p, line["qty"]))
    return out


def calcHalf2(items):
    """第二件半价：参加活动的按件摊开，贵的排前面，第 2、4、6 件半价。"""
    units = []
    for p, qty in items:
        if p["half2"]:
            units += [fen_to_yuan(p["price"])] * qty
    units.sort(reverse=True)
    youhui = 0.0
    for u in units[1::2]:
        youhui += u - round(u / 2, 2)
    return youhui


def calcPreview(state, cart):
    if cart.get("delivery") not in ("自提", "配送"):
        raise ValueError("配送方式只能是 自提 或 配送")
    items = _items(state, cart)
    goods = 0.0
    for p, qty in items:
        goods += fen_to_yuan(p["price"]) * qty
    half2 = calcHalf2(items)
    amount = goods - half2

    member = 0.0
    if cart.get("member"):
        zhehou = round(amount * config.MEMBER_RATE, 2)
        member = amount - zhehou
        amount = zhehou

    manjian = 0
    for need, cut in config.MANJIAN:
        if amount >= need:
            manjian = cut
            break

    quan = 0.0
    code = cart.get("coupon")
    if code:
        c = find(state, code)
        if expired(c, cart["now"]):
            raise ValueError("券已过期：%s" % code)
        if amount < fen_to_yuan(c["min_spend"]):
            raise ValueError("未达到用券门槛：%s" % code)
        quan = fen_to_yuan(c["amount"])

    yunfei = 0
    if cart["delivery"] == "配送" and amount - manjian < config.YUNFEI_FREE:
        yunfei = config.YUNFEI

    paid = amount - manjian - quan
    return {
        "goods": yuan_to_fen(goods),
        "half2": yuan_to_fen(half2),
        "member": yuan_to_fen(member),
        "full_reduction": yuan_to_fen(manjian),
        "coupon": yuan_to_fen(quan),
        "goods_paid": yuan_to_fen(paid),
        "delivery_fee": yuan_to_fen(yunfei),
        "total": yuan_to_fen(paid + yunfei),
        "lines": [{"sku": p["sku"], "name": p["name"], "qty": qty, "price": p["price"]} for p, qty in items],
    }
