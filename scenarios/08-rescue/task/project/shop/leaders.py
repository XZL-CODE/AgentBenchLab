"""团长和佣金。"""
from . import config


def get_rate(state, leader_id):
    for l in state["leaders"]:
        if l["id"] == leader_id:
            return l.get("rate_bp", config.DEFAULT_RATE_BP)
    return config.DEFAULT_RATE_BP


def exists(state, leader_id):
    return any(l["id"] == leader_id for l in state["leaders"])


def commission(amount_fen, rate_bp):
    """佣金 = 金额 × 费率，四舍五入到分。"""
    return round(amount_fen * rate_bp / 10000)
