"""优惠券：校验、查券、算抵扣。"""
from .timeutil import day_of, parse_date


def checked(coupons):
    """整体替换之前先逐张检查，有一张写得不对就都不换。返回要保存的列表。"""
    out = []
    for c in coupons:
        if not isinstance(c, dict) or not isinstance(c.get("code"), str) or not c["code"]:
            raise ValueError("优惠券要有券码：%r" % (c,))
        for field in ("amount", "min_spend"):
            if type(c.get(field)) is not int or c[field] < 0:
                raise ValueError("券 %s 的 %s 应是非负整数（分）：%r" % (c["code"], field, c.get(field)))
        try:
            parse_date(c.get("expires"))
        except ValueError as e:
            raise ValueError("券 %s 的到期日不对，%s" % (c["code"], e)) from None
        out.append(dict(c))
    return out


def find(state, code):
    for c in state["coupons"]:
        if c["code"] == code:
            return c
    raise ValueError("没有这张券：%r" % (code,))


def expired(coupon, now):
    """到期日当天还能用，过了当天才算过期。"""
    return day_of(now) > parse_date(coupon["expires"])


def apply(state, code, amount, now):
    """amount 是用券前的金额（分）。返回抵扣额（分），最多把 amount 减到 0。"""
    if not code:
        return 0
    c = find(state, code)
    if expired(c, now):
        raise ValueError("券已过期：%s" % code)
    if amount < c["min_spend"]:
        raise ValueError("未达到用券门槛：%s" % code)
    return min(c["amount"], amount)
