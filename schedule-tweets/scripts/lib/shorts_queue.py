"""shorts_queue.py: recapture_rumble_url.py's write-back into data/shorts.json (order D1-8, ticket T11, 2026-12-21).

The step was moved here out of the script's main, so a test can run it on a temp file without importing a script that
opens Chrome (lib/test_shorts_queue.py). What it writes is what the script's block wrote, byte for byte; what's new is
the short that left shorts.json while the browser looked for its URL: that was an AssertionError, and now it is said
plainly, with the URL, and nothing is written. Like longform_queue.record_longform_post, it re-reads the file
immediately before writing, so a long browser session can't clobber another script's edits.
"""
import json
import sys
from pathlib import Path
from typing import Any

PLATFORM = "rumble"


def mark_rumble_url(short: dict[str, Any], short_url: str, live: bool) -> str:
    """Set the short's Rumble url, status and error (in this order: the JSON keeps it); returns the status set.
    `short` is a parsed shorts.json entry."""
    status = "posted" if live else "posted_unverified"
    short["platforms"][PLATFORM]["url"] = short_url
    short["platforms"][PLATFORM]["status"] = status
    if live:
        short["platforms"][PLATFORM].pop("error", None)
    else:
        short["platforms"][PLATFORM]["error"] = (
            "URL captured from /account/content but public page not confirmed live "
            "in window: re-check the URL manually.")
    return status


def record_rumble_url(shorts_json: Path, short_id: str, short_url: str, live: bool) -> str | None:
    """Re-read shorts.json, record the short's Rumble URL and write it back; returns the status written. A short no
    longer in the file gets nothing written: a line on stderr names it and the URL, and None is returned."""
    data = json.loads(shorts_json.read_text(encoding="utf-8"))
    shorts = data.get("shorts") or data
    short = next((s for s in shorts if s.get("id") == short_id), None)
    if short is None:
        print(f"Short {short_id} is no longer in shorts.json: its Rumble URL {short_url} was found but not written. "
              "Record it by hand if the short comes back.", file=sys.stderr)
        return None
    status = mark_rumble_url(short, short_url, live)
    shorts_json.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Updated shorts.json: {short_id} -> {short_url} ({status})")
    return status
