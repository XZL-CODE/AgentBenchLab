"""购物车：校验、合并、算价。预览和下单都走 price，两边才会是同一笔账。"""
from . import catalog, promo
from .stock import check_qty
from .timeutil import day_of


def merged_lines(state, cart):
    """校验商品行。同一商品合并成一行，数量相加，位置取第一次出现的位置。"""
    items = cart.get("lines")
    if not isinstance(items, (list, tuple)) or not items:
        raise ValueError("购物车里没有商品")
    lines = {}
    for item in items:
        if not isinstance(item, dict):
            raise ValueError("商品行应有编码和数量：%r" % (item,))
        p = catalog.find(state, item.get("sku"))
        check_qty(item.get("qty"))
        line = lines.setdefault(p["sku"], {"sku": p["sku"], "name": p["name"], "qty": 0, "price": p["price"]})
        line["qty"] += item["qty"]
    return list(lines.values())


def price(state, cart):
    """给一份购物车算价，返回 (合并后的商品行, 各项金额)。不查库存和团长，不改任何数据。"""
    if not isinstance(cart, dict):
        raise ValueError("购物车格式不对：%r" % (cart,))
    if cart.get("delivery") not in ("自提", "配送"):
        raise ValueError("配送方式只能是 自提 或 配送")
    if cart.get("member") not in (True, False, None):  # 字符串 "false" 也算真，不拦住就会当成会员打折
        raise ValueError("是否会员只能是 true 或 false：%r" % (cart.get("member"),))
    day_of(cart.get("now"))  # 时刻写得不对的单子归不了日，在这里就拒绝
    lines = merged_lines(state, cart)
    return lines, promo.settle(state, cart, lines)


def preview(state, cart):
    lines, amounts = price(state, cart)
    return {**amounts, "lines": [{k: line[k] for k in ("sku", "name", "qty", "price")} for line in lines]}
