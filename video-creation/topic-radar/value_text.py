"""value_text.py: a number or a moment as the short text the dashboard shows ("1.3K", "3h ago", "Mon 14 Sept, 13:05")."""
import re
from datetime import datetime

from js_compat import date_ms, js_round, js_str, parsed_ms, to_fixed1

WEEKDAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sept", "Oct", "Nov", "Dec"]  # en-GB


def fmt_views(n: float) -> str:
    if n >= 1e6:
        return re.sub(r"\.0$", "", to_fixed1(n / 1e6)) + "M"
    if n >= 1e3:
        return re.sub(r"\.0$", "", to_fixed1(n / 1e3)) + "K"
    return js_str(n)


def fmt_age(iso: str, now: int) -> str:
    h = js_round((now - parsed_ms(iso)) / 36e5)
    if h < 1:
        return "just now"
    if h < 24:
        return str(h) + "h ago"
    return str(h // 24) + "d " + str(h % 24) + "h ago"


def fetched_age(stamp: str | None, now: int) -> str:
    """fmt_age of the X cache's fetched_at, a stamp a hand edit can break: "at an unknown time" when it doesn't parse."""
    return fmt_age(stamp, now) if stamp and date_ms(stamp) is not None else "at an unknown time"


def fmt_day_age(yyyymmdd: str, today_day: str) -> str:
    """upload_date is day-resolution (YYYYMMDD, approximate)."""
    def d(s: str) -> datetime:
        return datetime(int(s[0:4]), int(s[4:6]), int(s[6:8]))
    days = (d(today_day) - d(yyyymmdd)).days
    if days <= 0:
        return "today"
    if days == 1:
        return "yesterday"
    return "~" + str(days) + "d ago"


def fmt_vol(n: float) -> str:
    return "$" + to_fixed1(n / 1e6) + "M" if n >= 1e6 else "$" + str(js_round(n / 1e3)) + "K"


def fmt_generated(now: int) -> str:
    """new Date(now).toLocaleString("en-GB", {weekday, day, month: short, hour, minute}): "Mon 23 Nov, 13:05"."""
    d = datetime.fromtimestamp(now / 1000)
    return "%s %d %s, %02d:%02d" % (WEEKDAYS[d.weekday()], d.day, MONTHS[d.month - 1], d.hour, d.minute)


def day_str(ms: float) -> str:
    return datetime.fromtimestamp(ms / 1000).strftime("%Y%m%d")
