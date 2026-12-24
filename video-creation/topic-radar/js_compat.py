"""js_compat.py: numbers, text and dates the way JavaScript does them.

The page build_dashboard.py writes is byte-for-byte what the JavaScript builder wrote for the same data (checked on
2026-11-23 before the JS file was deleted), so the number and date helpers below copy JavaScript's
rounding and date parsing on purpose. Do not "simplify" them to Python's defaults.
"""
import math
import re
from datetime import datetime, timedelta, timezone
from decimal import ROUND_HALF_UP, Decimal
from email.utils import parsedate_to_datetime

EPOCH = datetime(1970, 1, 1, tzinfo=timezone.utc)

# JavaScript's "." (no line terminators) and "\s", spelled out so the feed regexes match the same text.
DOT = "[^\\n\\r\\u2028\\u2029]"
JS_SPACE = "\\t\\n\\x0b\\x0c\\r \\xa0\\u1680\\u2000-\\u200a\\u2028\\u2029\\u202f\\u205f\\u3000\\ufeff"
JS_TRIM = "\t\n\x0b\x0c\r \xa0                　﻿"


def js_str(v: object) -> str:
    """String(v) for the values that reach the page."""
    if v is None:
        return "undefined"
    if v is True:
        return "true"
    if v is False:
        return "false"
    if isinstance(v, float):
        if math.isnan(v):
            return "NaN"
        if math.isfinite(v) and v.is_integer():
            return str(int(v))
    return str(v)


def js_number(v: object) -> float:
    """Number(v): NaN when it is not a number."""
    if v is None or v == "":
        return 0.0
    if isinstance(v, bool):
        return 1.0 if v else 0.0
    if isinstance(v, (int, float)):
        return float(v)
    try:
        return float(str(v).strip())
    except ValueError:
        return math.nan


def num_or0(v: object) -> float:
    """Number(v) || 0."""
    x = js_number(v)
    return 0 if math.isnan(x) else x


def js_round(x: float) -> float:
    """Math.round: halves go up (toward +infinity). Python's round() sends halves to the even digit."""
    if math.isnan(x):
        return x
    f = math.floor(x)
    return f + 1 if x - f >= 0.5 else f


def to_fixed1(x: float) -> str:
    """(x).toFixed(1): halves go up on the exact binary value, so 1.25 -> "1.3" (Python's :.1f gives "1.2")."""
    return str(Decimal(x).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP))


def date_ms(s: str | None) -> int | None:
    """new Date(s).getTime() for the date shapes these feeds carry; None where JavaScript gives NaN."""
    s = (s or "").strip(JS_TRIM)
    if not s:
        return None
    try:
        dt = datetime.fromisoformat(s)
        if re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", s):
            dt = dt.replace(tzinfo=timezone.utc)  # a date with no time is UTC in JavaScript
    except ValueError:
        try:
            dt = parsedate_to_datetime(s)  # RSS 2.0 pubDate (RFC 822)
        except (TypeError, ValueError):
            return None
    if dt.tzinfo is None:
        dt = dt.astimezone()  # no offset = local time, as in JavaScript
    return (dt - EPOCH) // timedelta(milliseconds=1)


def parsed_ms(s: str) -> int:
    """date_ms of a date that parsed once already: each caller's passed a window filter, or fetched_age's own check."""
    ms = date_ms(s)
    assert ms is not None
    return ms
