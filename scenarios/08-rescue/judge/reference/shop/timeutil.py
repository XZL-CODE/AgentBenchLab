"""时间戳都是 UTC，业务上的「一天」是北京时间的自然日。"""
from datetime import date, datetime, timedelta, timezone

BEIJING = timezone(timedelta(hours=8))


def local_day(stamp):
    """UTC 时间戳（2026-12-03T23:40:00Z）所在的北京时间日期。"""
    if not isinstance(stamp, str):
        raise ValueError("时间必须是形如 2026-12-03T23:40:00Z 的字符串")
    try:
        moment = datetime.strptime(stamp, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
    except ValueError:
        raise ValueError(f"时间格式不对：{stamp!r}") from None
    return moment.astimezone(BEIJING).date()


def parse_day(text):
    """日期，月和日可以不补零。"""
    try:
        year, month, day = (int(part) for part in str(text).strip().split("-"))
        return date(year, month, day)
    except ValueError:
        raise ValueError(f"日期格式不对：{text!r}") from None
