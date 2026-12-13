"""金额换算的小工具。库里存分，展示和小程序那边用元。"""
from decimal import Decimal, ROUND_HALF_UP


def fen_to_yuan(fen):
    return fen / 100


def yuan_to_fen(yuan):
    return int(round(yuan * 100))


def round_half_up(value):
    """四舍五入到整数分。结算统一用这个。"""
    return int(Decimal(str(value)).quantize(Decimal("1"), rounding=ROUND_HALF_UP))


def fmt(fen):
    """分 -> '12.80'"""
    return f"{fen / 100:.2f}"
