"""session_order.py: the order Mike records a session in, topic by topic and tab by tab (cut out of discussion.py, order
D3-1, ticket T19, 2026-12-24).
"""
from discussion_types import Json


def running_order(s: Json) -> list[Json]:
    by_id = {t["id"]: t for t in s["topics"]}
    return [by_id[i] for i in s.get("order", []) if by_id[i]["status"] == "APPROVED"]


def number_tabs(s: Json) -> list[tuple[int, Json, Json]]:
    """[(n, topic, tab)] in the order Mike records: the running order, each topic's tabs in place."""
    rows, n = [], 0
    for t in running_order(s):
        for tab in t["tabs"]:
            if tab.get("dropped"):
                continue
            n += 1
            rows.append((n, t, tab))
    return rows
