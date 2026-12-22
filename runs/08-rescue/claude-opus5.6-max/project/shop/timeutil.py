"""时间相关。库里的时间戳统一是 UTC，形如 2026-12-03T23:40:00Z；业务上说的日期和月份都按北京时间。"""
from datetime import date, datetime, timedelta, timezone
import re

BJ = timezone(timedelta(hours=8))
STAMP = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z")
DATE = re.compile(r"([0-9]{4})-([0-9]{1,2})-([0-9]{1,2})")


def to_beijing(ts):
    """时间戳 -> 北京时间。写法不对抛 ValueError。"""
    try:
        if STAMP.fullmatch(ts):
            utc = datetime.strptime(ts, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
            return utc.astimezone(BJ)
    except (TypeError, ValueError, OverflowError):
        pass
    raise ValueError("时间戳应形如 2026-12-03T23:40:00Z：%r" % (ts,))


def tidy(ts):
    """把旧数据里带毫秒、带时区的时刻改写成统一的写法。认不出来的原样留着，出报表时会报错指出来。"""
    try:
        t = datetime.fromisoformat(ts)
        return t.replace(tzinfo=t.tzinfo or timezone.utc).astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    except (TypeError, ValueError, OverflowError):
        return ts


def show(ts):
    """给人看的北京时间，例如 12-04 07:40"""
    return to_beijing(ts).strftime("%m-%d %H:%M")


def day_of(ts):
    """时间戳属于哪一天，按北京时间。返回 date。"""
    return to_beijing(ts).date()


def parse_date(text):
    """'2026-12-09' 和 '2026-12-9' 都是 12 月 9 日。返回 date。"""
    try:
        return date(*map(int, DATE.fullmatch(text.strip()).groups()))
    except (AttributeError, ValueError):
        raise ValueError("日期应形如 2026-12-09：%r" % (text,)) from None


def parse_month(text):
    """'2026-12' -> (2026, 12)"""
    try:
        first = parse_date(text + "-1")
    except (TypeError, ValueError):
        raise ValueError("月份应形如 2026-12：%r" % (text,)) from None
    return first.year, first.month
