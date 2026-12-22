"""门店参数：满减、会员折扣和运费。每家店一份，存在自己的数据文件里，口径见规则第 12 节。"""
from . import config


def current(state):
    """这家店现在的参数，算价都从这里取。没有设置过的按老店的口径。"""
    return state.get("rules") or config.DEFAULT_RULES


def copy(rules):
    """拷贝一份，连每一档也是新的。进出都给拷贝，调用方改自己手里的那份，动不到账本、默认值和别的店。"""
    return {**rules, "full_reduction": [list(step) for step in rules["full_reduction"]]}


def checked(rules):
    """设置之前先整份检查，有一处写得不对就都不换。返回要保存的参数。"""
    keys = tuple(config.DEFAULT_RULES)
    if not isinstance(rules, dict):
        raise ValueError("门店参数应是带 %s 四项的对象：%r" % ("、".join(keys), rules))
    for key in keys:
        if key not in rules:
            raise ValueError("门店参数缺少 %s" % key)
    for key in rules:
        if key not in keys:  # 不能悄悄忽略，否则设置的人会以为它生效了
            raise ValueError("门店参数里没有 %r 这一项" % (key,))

    steps = rules["full_reduction"]
    if not isinstance(steps, (list, tuple)):
        raise ValueError("full_reduction 应是若干档 [门槛, 减额] 的列表：%r" % (steps,))
    for step in steps:
        if not isinstance(step, (list, tuple)) or len(step) != 2 or not all(is_fen(x) for x in step):
            raise ValueError("full_reduction 的每一档应是 [门槛, 减额]，都是非负整数（分）：%r" % (step,))
    for key in ("delivery_fee", "free_delivery_from"):
        if not is_fen(rules[key]):
            raise ValueError("%s 应是非负整数（分）：%r" % (key, rules[key]))
    percent = rules["member_percent"]
    if type(percent) is not int or not 0 <= percent <= 100:
        raise ValueError("member_percent 应是 0 到 100 的整数：%r" % (percent,))
    return copy(rules)


def is_fen(value):
    """是不是一个金额：非负的整数分。小数、字符串、True 都不是。"""
    return type(value) is int and value >= 0
