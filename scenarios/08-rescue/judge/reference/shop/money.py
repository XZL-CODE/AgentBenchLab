"""金额一律是整数分。这里是唯一做取整和元分换算的地方。"""
from decimal import Decimal, InvalidOperation


def half_up(numerator, denominator):
    """非负整数相除，四舍五入到整数（恰好一半时进一）。"""
    if numerator < 0 or denominator <= 0:
        raise ValueError("half_up 只处理非负数")
    return (2 * numerator + denominator) // (2 * denominator)


def yuan_to_fen(text):
    """把 CSV 里的元（最多两位小数）精确换成分。"""
    try:
        value = Decimal(str(text).strip())
    except InvalidOperation:
        raise ValueError(f"不是合法的价格：{text!r}") from None
    fen = value * 100
    if not value.is_finite() or value < 0 or fen != fen.to_integral_value():
        raise ValueError(f"不是合法的价格：{text!r}")
    return int(fen)
