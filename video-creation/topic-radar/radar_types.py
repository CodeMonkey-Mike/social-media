"""radar_types.py: the shapes build_dashboard.py and fetch-x-policy.py build (order D1-8, ticket T3, 2026-12-21).

Types only: importing this module runs nothing but definitions. Both scripts import it for real; each is run as a
script, so its own folder (this one) is first on sys.path when it loads.

The config files (creators.json, outlets.json, sites.json, polymarket.json, x-accounts.json, video-ideas.json), the X
cache (x-policy.json) and a Polymarket search answer are parsed JSON, so they stay Json. A fetch result (fetch_creator,
fetch_outlet, fetch_site) is its config entry spread out with the fetched list and the error added, so its keys are the
config file's own and it is Json too. A field marked "from the answer" holds a value copied unchanged from a Polymarket
answer, so it is Any; every other field is computed by the scripts.
"""
from collections.abc import Callable
from typing import Any, TypedDict

Json = dict[str, Any]                  # a parsed JSON object
Runner = Callable[[list[str]], str]    # yt-dlp: its arguments -> what it printed


class Video(TypedDict):
    """One upload in a creator's YouTube feed (parse_feed)."""
    videoId: str
    title: str
    published: str          # ISO date, as the feed has it
    thumb: str
    views: int


class Clip(TypedDict):
    """One crypto-keyword upload of a news outlet, while outlet_clips looks it over."""
    videoId: str
    date: str | None        # YYYYMMDD; "NA" or None until it is looked up
    title: str
    outlet: str             # the outlet's name in outlets.json


class DatedClip(TypedDict):
    """A clip outlet_clips kept: its date is a YYYYMMDD inside the window (what sorted_news hands render)."""
    videoId: str
    date: str
    title: str
    outlet: str


class RssItem(TypedDict):
    """One item of an RSS or Atom feed (parse_rss_items)."""
    title: str
    link: str
    pubDate: str
    thumb: str


class Article(RssItem):
    """An item inside the window, with the site it came from (site_articles)."""
    site: str               # the site's name in sites.json


class Market(TypedDict):
    """One open market of a Polymarket event (polymarket_events)."""
    label: Any              # from the answer: its groupItemTitle, else its question
    yesPct: float | None    # None when the answer has no prices
    outcome: Any            # from the answer: its first outcome, else "Yes"
    volume: float


class PmEvent(TypedDict):
    """One live Polymarket event a search matched (polymarket_events)."""
    query: str              # the search in polymarket.json that found it
    title: Any              # from the answer
    slug: Any               # from the answer
    volume: float
    endDate: Any            # from the answer
    markets: list[Market]   # its 4 biggest open markets


class Polymarket(TypedDict):
    """Every search's events and the searches that failed (fetch_polymarket)."""
    events: list[PmEvent]
    errors: list[str]


class Config(TypedDict):
    """The folder's config and caches, as load_config reads them."""
    creators: list[Json]
    outlets: list[Json]
    sites: list[Json]
    ideas: list[Json]
    pm_config: Json
    x_accounts: list[Json]
    x_policy: Json | None   # None before fetch-x-policy.py first runs


class PageConfig(TypedDict):
    """What render reads of the Config: a whole Config fits here too."""
    ideas: list[Json]
    x_accounts: list[Json]
    x_policy: Json | None


class XPost(TypedDict):
    """One post of a policy reporter's, as fetch-x-policy.py writes it to x-policy.json."""
    text: str
    timestamp: str          # ISO time from the post's <time datetime>
    likes: int
    url: str
