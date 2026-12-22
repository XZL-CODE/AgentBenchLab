"""金额换算的小工具。库里存整数分，只有商品表和对账单用元。全程整数运算，不经过浮点数。"""
import re

YUAN = re.compile(r"[0-9]+(\.[0-9]{0,2})?|\.[0-9]{1,2}")


def divide(total, parts):
    """total ÷ parts，四舍五入到整数，恰好一半时进一。凡是要取整的地方都用这个。"""
    return (2 * total + parts) // (2 * parts)


def yuan_to_fen(text):
    """'12.8' -> 1280。只收最多两位小数的非负数。"""
    if not YUAN.fullmatch(text):
        raise ValueError("金额应是最多两位小数的非负数：%r" % (text,))
    yuan, _, fen = text.partition(".")
    return int(yuan or "0") * 100 + int(fen.ljust(2, "0"))


def fmt(fen):
    """分 -> '12.80'"""
    yuan, rest = divmod(abs(fen), 100)
    return "%s%d.%02d" % ("-" if fen < 0 else "", yuan, rest)
