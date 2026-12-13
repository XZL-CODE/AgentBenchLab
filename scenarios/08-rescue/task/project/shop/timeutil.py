"""时间相关。库里的时间戳统一是 UTC，形如 2026-12-03T23:40:00Z。"""
from datetime import datetime, timedelta, timezone

BJ = timezone(timedelta(hours=8))


def parse(ts):
    return datetime.strptime(ts, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)


def show(ts):
    """给人看的北京时间，例如 12-04 07:40"""
    return parse(ts).astimezone(BJ).strftime("%m-%d %H:%M")


def day_of(ts):
    """时间戳所属的日期（按北京时间归日）。"""
    # 时间戳是 ISO 格式，前 10 位就是日期
    return ts[:10]
