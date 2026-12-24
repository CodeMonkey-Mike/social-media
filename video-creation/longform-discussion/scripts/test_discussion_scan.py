"""`discussion.py scan` pinned: which dataset entry is live, the sentence that says why, and what is printed and saved
(order D3-1, ticket T19, 2026-12-24).

Every case runs cmd_scan on a made-up dataset in a temp folder and reads the last-scan.json it saved. Nothing outside is
reached: `load`, the market data, answers from made-up rows and fails on a series the case didn't give it, and `date`
says it is the day the case names. The real circumstances/ folder is never read or written.

Run: python -m pytest -q -p no:cacheprovider video-creation/longform-discussion/scripts/test_discussion_scan.py
"""
import argparse
import json
from datetime import date
from pathlib import Path
from typing import Self

import pytest

import discussion
from discussion_types import Json, ScanRow

Rows = list[tuple[str, float]]
FRIDAY = "2026-11-20"


def clock_at(day: str) -> type[date]:
    class Clock(date):
        @classmethod
        def today(cls) -> Self:
            return cls.fromisoformat(day)
    return Clock


class Desk:
    """The scan's surroundings, all made up: the dataset, the saved scan, the day and the market rows."""
    def __init__(self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
        self.patch, self.dataset, self.saved = monkeypatch, tmp_path / "circumstances.json", tmp_path / "last-scan.json"
        self.asked: list[str] = []      # the series `load` was asked for, in order
        monkeypatch.setattr(discussion, "DATASET", self.dataset)
        monkeypatch.setattr(discussion, "LAST_SCAN", self.saved)

    def scan(self, entries: list[Json], today: str, series: dict[str, Rows]) -> list[ScanRow]:
        def load(sid: str) -> Rows:
            self.asked.append(sid)
            return series[sid]
        self.dataset.write_text(json.dumps({"entries": entries}), encoding="utf-8")
        self.patch.setattr(discussion, "date", clock_at(today))
        self.patch.setattr(discussion, "load", load)
        assert discussion.cmd_scan(argparse.Namespace()) == 0
        saved = json.loads(self.saved.read_text(encoding="utf-8"))
        assert list(saved) == ["scanned", "results"] and saved["scanned"] == today
        return saved["results"]

    def read(self, check: Json, today: str = FRIDAY, rows: Rows | None = None) -> tuple[str, str]:
        """One check's (state, reading). `rows` answers for the check's series, which is "FEDUP" when it names none. An
        entry can't tell a quiet check from one with an unheard-of state, so a second entry asks for this check AND a live
        one: only a check that said QUIET makes that one quiet."""
        entries = [entry("one", check), entry("both", check, {"type": "always"}, match="all")]
        one, both = self.scan(entries, today, {check.get("series", "FEDUP"): rows or []})
        assert len(one["readings"]) == 1 and both["readings"] == [*one["readings"], "standing item"]
        assert both["state"] == ("QUIET" if one["state"] == "QUIET" else "LIVE")
        return one["state"], one["readings"][0]


@pytest.fixture
def desk(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> Desk:
    return Desk(monkeypatch, tmp_path)


def entry(eid: str, *checks: Json, **more: object) -> Json:
    """`match` goes into the entry's `when`, anything else beside it."""
    when: Json = {"summary": "made up", "checks": list(checks)}
    if "match" in more:
        when["match"] = more.pop("match")
    return {"id": eid, "title": f"The {eid} entry", "when": when, **more}


# ── the checks that read no series of their own ───────────────────────────────────────────────────────────────────────
def test_always_and_manual(desk: Desk) -> None:
    assert desk.read({"type": "always", "note": "worth a look every week"}) == ("LIVE", "worth a look every week")
    assert desk.read({"type": "always"}) == ("LIVE", "standing item")
    assert desk.read({"type": "manual", "question": "Is the map red?"}) == ("MANUAL", "Is the map red?")
    assert desk.asked == []


@pytest.mark.parametrize(("today", "state", "reading"), [
    ("2026-11-03", "LIVE", "midterm 2026-11-03, 0 days ago (window 30)"),
    ("2026-12-03", "LIVE", "midterm 2026-11-03, 30 days ago (window 30)"),
    ("2026-12-04", "QUIET", "midterm 2026-11-03, 31 days ago (window 30)"),
    ("2026-11-02", "QUIET", "midterm 2026-11-03, -1 days ago (window 30)"),
    ("2027-11-03", "QUIET", "2027 is not a midterm year"),
    ("2028-11-08", "QUIET", "2028 is not a midterm year"),
    # The Tuesday after the first Monday: Nov 8 is the latest it gets, and Nov 2 the earliest (Nov 1 is a Monday).
    ("2022-11-10", "LIVE", "midterm 2022-11-08, 2 days ago (window 30)"),
    ("2010-11-10", "LIVE", "midterm 2010-11-02, 8 days ago (window 30)"),
])
def test_midterm_window(desk: Desk, today: str, state: str, reading: str) -> None:
    assert desk.read({"type": "midterm_window", "days": 30}, today) == (state, reading)
    assert desk.asked == []


HIKED: Rows = [("2026-09-01", 4.0), ("2026-09-17", 3.75), ("2026-09-18", 3.75), ("2026-10-29", 4.0), ("2026-11-19", 4.0)]
CUT: Rows = [("2026-09-01", 4.0), ("2026-09-17", 4.25), ("2026-10-29", 4.0), ("2026-11-19", 4.0)]


@pytest.mark.parametrize(("rows", "days", "state", "reading"), [
    (HIKED, 22, "LIVE", "last Fed move 2026-10-29: 3.75 to 4.00, 22 days ago"),
    (HIKED, 21, "QUIET", "last Fed move 2026-10-29: 3.75 to 4.00, 22 days ago"),
    (CUT, 90, "QUIET", "last Fed move 2026-10-29: 4.25 to 4.00, 22 days ago"),
    ([("2026-11-18", 3.75), ("2026-11-19", 4.0)], 1, "LIVE", "last Fed move 2026-11-19: 3.75 to 4.00, 1 days ago"),
])
def test_fed_hike_within(desk: Desk, rows: Rows, days: int, state: str, reading: str) -> None:
    assert desk.read({"type": "fed_hike_within", "days": days}, rows=rows) == (state, reading)
    assert set(desk.asked) == {"FEDUP"}


# ── the checks on one series ──────────────────────────────────────────────────────────────────────────────────────────
FALLEN: Rows = [("2026-01-05", 90.0), ("2026-02-02", 100000.0), ("2026-03-03", 100000.0), ("2026-11-19", 75000.0)]
DOWN: Rows = [("2026-11-17", 1.0), ("2026-11-18", 100.0), ("2026-11-19", 75.0)]
UP: Rows = [("2026-11-17", 1.0), ("2026-11-18", 100.0), ("2026-11-19", 125.0)]
AT: Rows = [("2026-11-18", 1.0), ("2026-11-19", 100000.0)]
FELL_LINE = "BTC 75,000.00 (2026-11-19), 25.0% below its 2026-02-02 high of 100,000.00"


@pytest.mark.parametrize(("check", "rows", "state", "reading"), [
    ({"type": "drawdown", "min_pct": 25}, FALLEN, "LIVE", FELL_LINE),
    ({"type": "drawdown", "min_pct": 25.1}, FALLEN, "QUIET", FELL_LINE),
    ({"type": "day_drop", "min_pct": 25}, DOWN, "LIVE", "BTC -25.00% on 2026-11-19"),
    ({"type": "day_drop", "min_pct": 25.1}, DOWN, "QUIET", "BTC -25.00% on 2026-11-19"),
    ({"type": "day_drop", "min_pct": 25}, UP, "QUIET", "BTC +25.00% on 2026-11-19"),
    ({"type": "day_jump", "min_pct": 25}, UP, "LIVE", "BTC +25.00% on 2026-11-19"),
    ({"type": "day_jump", "min_pct": 25.1}, UP, "QUIET", "BTC +25.00% on 2026-11-19"),
    ({"type": "day_jump", "min_pct": 25}, DOWN, "QUIET", "BTC -25.00% on 2026-11-19"),
    ({"type": "level_above", "value": 100000}, AT, "LIVE", "BTC 100,000.00 (2026-11-19), trigger 100,000"),
    ({"type": "level_above", "value": 100000.5}, AT, "QUIET", "BTC 100,000.00 (2026-11-19), trigger 100,000.5"),
    ({"type": "level_below", "value": 100000}, AT, "LIVE", "BTC 100,000.00 (2026-11-19), trigger 100,000"),
    ({"type": "level_below", "value": 99999}, AT, "QUIET", "BTC 100,000.00 (2026-11-19), trigger 99,999"),
])
def test_the_checks_on_a_series_last_days(desk: Desk, check: Json, rows: Rows, state: str, reading: str) -> None:
    assert desk.read({**check, "series": "BTC"}, rows=rows) == (state, reading)
    assert set(desk.asked) == {"BTC"}


def weekly(last: float) -> Rows:
    """Sundays close at 9,000 / 2,000 / 3,000. The week of Nov 1 has no Sunday (its last close is the Saturday), and the
    week of the last row isn't over, so neither is a weekly close."""
    return [("2026-10-25", 9000.0), ("2026-11-06", 1.0), ("2026-11-07", 1.0), ("2026-11-08", 2000.0),
            ("2026-11-14", 1.0), ("2026-11-15", 3000.0), ("2026-11-16", 1.0), ("2026-11-19", last)]


@pytest.mark.parametrize(("last", "within", "state", "reading"), [
    (3125.0, 25, "LIVE", "BTC 3,125 is +25.0% from its 2-week SMA of 2,500"),
    (3125.0, 24.9, "QUIET", "BTC 3,125 is +25.0% from its 2-week SMA of 2,500"),
    (1875.0, 25, "LIVE", "BTC 1,875 is -25.0% from its 2-week SMA of 2,500"),
    (1875.0, 24.9, "QUIET", "BTC 1,875 is -25.0% from its 2-week SMA of 2,500"),
])
def test_near_sma_counts_only_weeks_that_closed(desk: Desk, last: float, within: float, state: str, reading: str) -> None:
    check: Json = {"type": "near_sma", "series": "BTC", "weeks": 2, "within_pct": within}
    assert desk.read(check, rows=weekly(last)) == (state, reading)
    assert set(desk.asked) == {"BTC"}


def test_near_sma_keeps_the_weeks_of_two_years_apart(desk: Desk) -> None:
    """2025-11-16 and 2026-11-15 are both the Sunday of week 46. 2027-01-03 closes a week that began in 2026."""
    check: Json = {"type": "near_sma", "series": "BTC", "weeks": 2, "within_pct": 1}
    year_apart: Rows = [("2025-11-16", 1000.0), ("2026-11-15", 3000.0)]
    assert desk.read(check, rows=year_apart) == ("QUIET", "BTC 3,000 is +50.0% from its 2-week SMA of 2,000")
    new_year: Rows = [("2026-12-27", 5000.0), ("2027-01-01", 1.0), ("2027-01-03", 1000.0), ("2027-01-10", 3000.0)]
    assert desk.read(check, "2027-01-11", new_year) == ("QUIET", "BTC 3,000 is +50.0% from its 2-week SMA of 2,000")


LOWS: Rows = [("2026-01-31", 1.0), ("2026-02-01", 2000.0), ("2026-02-15", 1000.0), ("2026-02-20", 1000.0), ("2026-02-28", 1500.0),
              ("2026-03-01", 2.0), ("2026-11-19", 1250.0)]


@pytest.mark.parametrize(("start", "end", "within", "state", "reading"), [
    ("2026-02-01", "2026-02-28", 25, "LIVE", "KAS 1,250.00 is +25.0% from its 2026-02-15 low of 1,000.00"),
    ("2026-02-01", "2026-02-28", 24.9, "QUIET", "KAS 1,250.00 is +25.0% from its 2026-02-15 low of 1,000.00"),
    ("2026-02-28", "2026-02-28", 5, "LIVE", "KAS 1,250.00 is -16.7% from its 2026-02-28 low of 1,500.00"),
])
def test_near_low_reads_its_own_dates_only(desk: Desk, start: str, end: str, within: float, state: str, reading: str) -> None:
    check: Json = {"type": "near_low", "series": "KAS", "start": start, "end": end, "within_pct": within}
    assert desk.read(check, rows=LOWS) == (state, reading)


def test_an_unknown_check_type_stops_the_scan(desk: Desk) -> None:
    with pytest.raises(ValueError, match="^unknown check type moon_phase$"):
        desk.read({"type": "moon_phase", "series": "BTC"}, rows=AT)
    assert desk.asked == ["BTC"]            # the series is read before the type is looked at
    with pytest.raises(KeyError, match="series"):
        desk.read({"type": "moon_phase"})
    assert not desk.saved.exists()


def test_every_type_the_lint_accepts_can_be_scanned(desk: Desk) -> None:
    """All 11 on one entry: the lint calls none of them unknown, and the scan gives a reading for each."""
    series: Json = {"series": "BTC", "min_pct": 1, "value": 1, "weeks": 1, "within_pct": 1, "start": "2026-01-01", "end": FRIDAY}
    types = ["always", "manual", "midterm_window", "fed_hike_within", "drawdown", "day_drop", "day_jump", "level_above",
             "level_below", "near_sma", "near_low"]
    checks = [{"type": t, "question": "?", "days": 1, **series} for t in types]
    assert not [e for e in discussion.lint_dataset({"entries": [entry("all", *checks)]}) if "check type" in e]
    row = desk.scan([entry("all", *checks)], FRIDAY, {"BTC": weekly(2000.0), "FEDUP": HIKED})[0]
    assert len(row["readings"]) == len(types)


# ── one entry's state from its checks ─────────────────────────────────────────────────────────────────────────────────
LIVE: Json = {"type": "always", "note": "live"}
MANUAL: Json = {"type": "manual", "question": "by hand"}
QUIET: Json = {"type": "midterm_window", "days": 1}
NOT_NOW = "midterm 2026-11-03, 17 days ago (window 1)"


@pytest.mark.parametrize(("match", "checks", "state"), [
    ("any", [LIVE, QUIET, MANUAL], "LIVE"),
    ("any", [QUIET, MANUAL], "MANUAL"),
    ("any", [QUIET, QUIET], "QUIET"),
    ("any", [], "QUIET"),
    ("all", [LIVE, LIVE], "LIVE"),
    ("all", [LIVE, MANUAL], "LIVE"),
    ("all", [LIVE, QUIET], "QUIET"),
    ("all", [MANUAL, QUIET], "QUIET"),
    ("all", [MANUAL, MANUAL], "MANUAL"),
    ("all", [], "QUIET"),
])
def test_an_entry_s_state(desk: Desk, match: str, checks: list[Json], state: str) -> None:
    said = {"always": "live", "manual": "by hand", "midterm_window": NOT_NOW}
    assert desk.scan([entry("e", *checks, match=match)], FRIDAY, {}) == [
        {"id": "e", "title": "The e entry", "state": state, "readings": [said[c["type"]] for c in checks],
         "mike_flagged": False}]


def test_what_a_scan_prints_and_saves(desk: Desk, capsys: pytest.CaptureFixture[str]) -> None:
    """Mike's flagged entries first, the others in the dataset's order. A quiet entry prints no readings."""
    rows = desk.scan([entry("quiet", QUIET), entry("live", LIVE, QUIET), entry("hand", MANUAL, mike_note=""),
                      entry("flagged", LIVE, mike_note="I like this one"), entry("none")], FRIDAY, {})
    assert rows == [
        {"id": "flagged", "title": "The flagged entry", "state": "LIVE", "readings": ["live"], "mike_flagged": True},
        {"id": "quiet", "title": "The quiet entry", "state": "QUIET", "readings": [NOT_NOW], "mike_flagged": False},
        {"id": "live", "title": "The live entry", "state": "LIVE", "readings": ["live", NOT_NOW], "mike_flagged": False},
        {"id": "hand", "title": "The hand entry", "state": "MANUAL", "readings": ["by hand"], "mike_flagged": False},
        {"id": "none", "title": "The none entry", "state": "QUIET", "readings": [], "mike_flagged": False}]
    assert capsys.readouterr().out == f"""
LIVE NOW: worth bringing up (2)
  * flagged: The flagged entry
      live
  live: The live entry
      live
      {NOT_NOW}

CHECK BY HAND: a person or a logged-in browser has to look (1)
  hand: The hand entry
      by hand

QUIET: not relevant today (2)
  quiet: The quiet entry
  none: The none entry

SCAN live=2 manual=1 quiet=2  (* = Mike flagged it)
"""
