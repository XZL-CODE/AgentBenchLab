"""团长和佣金。日报、对账单、排行里的佣金都由这里的两个函数逐笔算出来再相加减。"""
from . import config
from .money import divide


def checked(leaders):
    """整体替换之前先逐个检查，有一个写得不对就都不换。返回要保存的列表。"""
    out = []
    for l in leaders:
        if not isinstance(l, dict) or not l.get("id"):
            raise ValueError("团长要有编号：%r" % (l,))
        rate = l.get("rate_bp", config.DEFAULT_RATE_BP)
        if type(rate) is not int or rate < 0:
            raise ValueError("团长 %s 的 rate_bp 应是非负整数（万分之几）：%r" % (l["id"], rate))
        out.append(dict(l))
    return out


def get_rate(state, leader_id):
    for l in state["leaders"]:
        if l["id"] == leader_id:
            return l.get("rate_bp", config.DEFAULT_RATE_BP)
    return config.DEFAULT_RATE_BP


def exists(state, leader_id):
    return any(l["id"] == leader_id for l in state["leaders"])


def commission(amount_fen, rate_bp):
    """佣金 = 金额 × 费率，四舍五入到分。"""
    return divide(amount_fen * rate_bp, 10000)


def order_commission(state, order):
    """一个订单的佣金，按商品实付算，不含运费。"""
    return commission(order["goods_paid"], get_rate(state, order["leader"]))


def refund_commission(state, order, refund):
    """一笔退款冲减的佣金。"""
    return commission(refund["amount"], get_rate(state, order["leader"]))
