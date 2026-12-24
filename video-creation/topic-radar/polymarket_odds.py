"""polymarket_odds.py: picks the events and the odds the page shows out of a Polymarket search answer."""
import json
from typing import Any

from js_compat import js_number, js_round, num_or0
from radar_types import Json, Market, PmEvent


def live_events(events: list[Json]) -> list[Json]:
    """The events still open for trading, most 24h volume first."""
    live: list[Json] = [e for e in events
            if e.get("active") and not e.get("closed") and not e.get("archived")]
    live.sort(key=lambda e: -num_or0(e.get("volume24hr")))
    return live


def json_list(text: Any) -> Any:
    """A list Polymarket sends as text ('["Yes", "No"]'), empty when it can't be read."""
    try:
        return json.loads(text or "[]")
    except (TypeError, ValueError):
        return []


def open_markets(every_market: list[Json]) -> list[Market]:
    """An event's open markets with their first outcome's price, most volume first."""
    markets: list[Market] = []
    for m in every_market:
        if not (m.get("active") and not m.get("closed")):
            continue
        outcomes = json_list(m.get("outcomes"))
        prices = json_list(m.get("outcomePrices"))
        markets.append({
            "label": m.get("groupItemTitle") or m.get("question"),
            "yesPct": js_round(js_number(prices[0]) * 100) if prices else None,
            "outcome": (outcomes[0] if outcomes else None) or "Yes",
            "volume": num_or0(m.get("volumeNum") or m.get("volume")),
        })
    markets.sort(key=lambda m: -m["volume"])
    return markets


def polymarket_events(q: str, data: Json, per_query: int, seen: set[object]) -> list[PmEvent]:
    """The events one search answer adds (most 24h volume first, each event once across queries)."""
    events: list[PmEvent] = []
    for e in live_events(data.get("events") or [])[:per_query]:
        if e.get("id") in seen:
            continue
        seen.add(e.get("id"))
        markets = open_markets(e.get("markets") or [])
        events.append({
            "query": q,
            "title": e.get("title"),
            "slug": e.get("slug"),
            "volume": num_or0(e.get("volume")),
            "endDate": e.get("endDate"),
            "markets": markets[:4],
        })
    return events
