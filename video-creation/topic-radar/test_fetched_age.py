"""radar_page.render shows an X cache whose fetched_at doesn't parse as fetched "at an unknown time", and still builds
the page (order D1-8, ticket T14, 2026-12-21).

x-policy.json is a cache a hand can edit. Its fetched_at went through fmt_age and parsed_ms, whose assert fired on a date
that doesn't parse, so a bad stamp stopped the whole dashboard build (articles.json written, dashboard.html not).

Only render is called, on made-up results with no feed, no outlet, no article and no market: nothing is fetched and
nothing is written. The real x-policy.json is never read.

Run: python -m pytest -q -p no:cacheprovider video-creation/topic-radar/test_fetched_age.py
"""
from datetime import datetime, timezone

from radar_page import render
from radar_types import PageConfig

NOW = int(datetime(2026, 12, 21, 12, 0, tzinfo=timezone.utc).timestamp() * 1000)
REFRESH = " (refresh: python fetch-x-policy.py, then rebuild)</div>"


def page(fetched_at: str | None) -> str:
    """The dashboard page for an X cache with this fetched_at and no posts, everything else empty."""
    cfg: PageConfig = {"ideas": [], "x_accounts": [], "x_policy": {"fetched_at": fetched_at, "accounts": []}}
    return render(NOW, 5, cfg, [], [], [], {"events": [], "errors": []})[0]


def test_a_fetched_at_that_doesnt_parse_shows_an_unknown_time() -> None:
    for stamp in ("", "yesterday", "2026-13-45", None):
        assert "X posts fetched at an unknown time" + REFRESH in page(stamp), stamp


def test_a_fetched_at_that_parses_shows_its_age() -> None:
    ages = {"2026-12-21T09:00:00+00:00": "3h ago", "2026-12-21T11:40:00.123456+00:00": "just now",
            "2026-12-19": "2d 12h ago", "Mon, 21 Dec 2026 06:00:00 GMT": "6h ago"}
    for stamp, age in ages.items():
        assert "X posts fetched " + age + REFRESH in page(stamp), stamp
