"""优惠券：查券、校验、算抵扣。"""
from .timeutil import day_of


def find(state, code):
    for c in state["coupons"]:
        if c["code"] == code:
            return c
    raise ValueError("没有这张券：%r" % (code,))


def expired(coupon, now):
    """到期日当天还能用，过了当天才算过期。"""
    today = day_of(now)
    return today > coupon["expires"]


def apply(state, code, amount, now):
    """amount 是用券前的金额（分）。返回抵扣额（分）。"""
    if not code:
        return 0
    c = find(state, code)
    if expired(c, now):
        raise ValueError("券已过期：%s" % code)
    if amount < c["min_spend"]:
        raise ValueError("未达到用券门槛：%s" % code)
    return c["amount"]
