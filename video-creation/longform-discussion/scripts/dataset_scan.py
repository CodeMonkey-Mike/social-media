"""dataset_scan.py: which entries of the dataset are live now, and the reading that says why (cut out of discussion.py,
order D3-1, ticket T19, 2026-12-24).

discussion.py's `scan` calls scan_entries() and hands it `load`, which answers a series id with its daily rows:
market_data.load in a real run, made-up rows in a test. Each check type is one function and its row in CHECKS, or in
SERIES_CHECKS when it reads the one series the check names. A new type is a new function and row here, and its name in
discussion_lint.py's CHECK_TYPES.
"""
from collections.abc import Callable
from datetime import date, datetime, timedelta

from discussion_types import Json, ScanRow
from market_data import Rows

Load = Callable[[str], Rows]     # a series id -> its daily rows
Reading = tuple[str, str]        # (state, reading): state is LIVE, QUIET or MANUAL


def midterm_day(year: int) -> str:
    d = date(year, 11, 1)
    while d.weekday() != 0:
        d += timedelta(days=1)
    return (d + timedelta(days=1)).isoformat()


def weekly_closes(rows: Rows) -> list[float]:
    """The last close of each completed week (Sunday), the way a weekly chart bar closes. BTC trades every day."""
    weeks: dict[tuple[int, ...], tuple[datetime, float]] = {}
    for d, v in rows:
        dt = datetime.strptime(d, "%Y-%m-%d")
        weeks[tuple(dt.isocalendar())[:2]] = (dt, v)
    return [v for dt, v in sorted(weeks.values()) if dt.weekday() == 6]


# ── the checks that name no series ────────────────────────────────────────────────────────────────────────────────────
def always(check: Json, _today: str, _load: Load) -> Reading:
    return "LIVE", check.get("note", "standing item")


def manual(check: Json, _today: str, _load: Load) -> Reading:
    return "MANUAL", check["question"]


def midterm_window(check: Json, today: str, _load: Load) -> Reading:
    y = int(today[:4])
    if y % 4 != 2:
        return "QUIET", f"{y} is not a midterm year"
    e = midterm_day(y)
    gap = (date.fromisoformat(today) - date.fromisoformat(e)).days
    return ("LIVE" if 0 <= gap <= check["days"] else "QUIET"), f"midterm {e}, {gap} days ago (window {check['days']})"


def fed_hike_within(check: Json, today: str, load: Load) -> Reading:
    rows = load("FEDUP")
    moves = [(rows[i][0], rows[i - 1][1], rows[i][1]) for i in range(1, len(rows)) if rows[i][1] != rows[i - 1][1]]
    d, a, b = moves[-1]
    gap = (date.fromisoformat(today) - date.fromisoformat(d)).days
    live = b > a and gap <= check["days"]
    return ("LIVE" if live else "QUIET"), f"last Fed move {d}: {a:.2f} to {b:.2f}, {gap} days ago"


# ── the checks on the series they name ────────────────────────────────────────────────────────────────────────────────
def drawdown(check: Json, rows: Rows) -> Reading:
    name, (last_d, last) = check["series"], rows[-1]
    hi_d, hi = max(rows, key=lambda r: r[1])
    off = (1 - last / hi) * 100
    return ("LIVE" if off >= check["min_pct"] else "QUIET"), f"{name} {last:,.2f} ({last_d}), {off:.1f}% below its {hi_d} high of {hi:,.2f}"


def day_move(check: Json, rows: Rows, is_live: Callable[[float], bool]) -> Reading:
    """The last session's move in percent, live when `is_live` says so of it."""
    name, (last_d, last) = check["series"], rows[-1]
    chg = (last / rows[-2][1] - 1) * 100
    return ("LIVE" if is_live(chg) else "QUIET"), f"{name} {chg:+.2f}% on {last_d}"


def day_drop(check: Json, rows: Rows) -> Reading:
    return day_move(check, rows, lambda chg: chg <= -check["min_pct"])


def day_jump(check: Json, rows: Rows) -> Reading:
    return day_move(check, rows, lambda chg: chg >= check["min_pct"])


def level(check: Json, rows: Rows, is_live: Callable[[float], bool]) -> Reading:
    """The last close beside the check's level, live when `is_live` says so of that close."""
    name, (last_d, last) = check["series"], rows[-1]
    return ("LIVE" if is_live(last) else "QUIET"), f"{name} {last:,.2f} ({last_d}), trigger {check['value']:,}"


def level_above(check: Json, rows: Rows) -> Reading:
    return level(check, rows, lambda last: last >= check["value"])


def level_below(check: Json, rows: Rows) -> Reading:
    return level(check, rows, lambda last: last <= check["value"])


def near_sma(check: Json, rows: Rows) -> Reading:
    name, last = check["series"], rows[-1][1]
    closes = weekly_closes(rows)
    sma = sum(closes[-check["weeks"]:]) / check["weeks"]
    gap = (last / sma - 1) * 100
    return ("LIVE" if abs(gap) <= check["within_pct"] else "QUIET"), f"{name} {last:,.0f} is {gap:+.1f}% from its {check['weeks']}-week SMA of {sma:,.0f}"


def near_low(check: Json, rows: Rows) -> Reading:
    name, last = check["series"], rows[-1][1]
    win = [(d, v) for d, v in rows if check["start"] <= d <= check["end"]]
    lo_d, lo = min(win, key=lambda r: r[1])
    gap = (last / lo - 1) * 100
    return ("LIVE" if gap <= check["within_pct"] else "QUIET"), f"{name} {last:,.2f} is {gap:+.1f}% from its {lo_d} low of {lo:,.2f}"


CHECKS: dict[str, Callable[[Json, str, Load], Reading]] = {
    "always": always, "manual": manual, "midterm_window": midterm_window, "fed_hike_within": fed_hike_within}
SERIES_CHECKS: dict[str, Callable[[Json, Rows], Reading]] = {
    "drawdown": drawdown, "day_drop": day_drop, "day_jump": day_jump, "level_above": level_above, "level_below": level_below,
    "near_sma": near_sma, "near_low": near_low}


# ── an entry ──────────────────────────────────────────────────────────────────────────────────────────────────────────
def evaluate(check: Json, today: str, load: Load) -> Reading:
    """-> (state, reading): state is LIVE, QUIET or MANUAL."""
    t = check["type"]
    if t in CHECKS:
        return CHECKS[t](check, today, load)
    rows = load(check["series"])
    if t in SERIES_CHECKS:
        return SERIES_CHECKS[t](check, rows)
    raise ValueError(f"unknown check type {t}")


def entry_state(states: list[str], need_all: bool) -> str:
    """One state for an entry from its checks' states. need_all: the entry says `"match": "all"`."""
    if "QUIET" in states and need_all:
        return "QUIET"
    if any(s == "LIVE" for s in states) and (not need_all or all(s != "QUIET" for s in states)):
        return "LIVE"
    if "MANUAL" in states:
        return "MANUAL"
    return "QUIET"


def scan_entries(entries: list[Json], today: str, load: Load) -> list[ScanRow]:
    out: list[ScanRow] = []
    for e in entries:
        results = [evaluate(c, today, load) for c in e["when"]["checks"]]
        state = entry_state([r[0] for r in results], e["when"].get("match", "any") == "all")
        out.append({"id": e["id"], "title": e["title"], "state": state, "readings": [r[1] for r in results], "mike_flagged": bool(e.get("mike_note"))})
    return out
