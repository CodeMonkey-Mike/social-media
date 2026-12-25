"""caption_check.py: judges a video's captions: each check gives the reason to refuse them, or None."""
import re
from collections.abc import Iterable, Mapping, Sequence
from typing import Any, Optional

Group = tuple[str, str]      # the second it starts at and its words, both as the module has them
Span = tuple[float, float]   # the seconds a window starts and ends at

GROUP_RE = re.compile(r"\{\s*t:\s*([\d.]+)\s*,\s*h:\s*'((?:[^'\\]|\\.)*)'")


# ── reading ─────────────────────────────────────────────────────────────────────────────────────────────────────────
def caption_groups(module: str) -> list[Group]:
    """The groups in the text of a captions module."""
    return [(t, h) for t, h in GROUP_RE.findall(module)]


def spans(rows: Iterable[Any]) -> list[Span]:
    return [(float(a), float(b)) for a, b in rows]


# ── the count ───────────────────────────────────────────────────────────────────────────────────────────────────────
def count_fault(groups: Sequence[Group], sidecar: Mapping[str, Any]) -> Optional[str]:
    if not groups or int(sidecar.get("groups", 0)) != len(groups):
        return f"captions file carries {len(groups)} groups, sidecar says {sidecar.get('groups')}"
    return None


# ── group by group ──────────────────────────────────────────────────────────────────────────────────────────────────
def _outside_the_windows(t: str, windows: Sequence[Span]) -> Optional[str]:
    if not any(a - 0.05 <= float(t) <= b for a, b in windows):
        return f"caption group at {t}s lies outside every caption window"
    return None


def _on_a_screen_share(t: str, shares: Sequence[Span]) -> Optional[str]:
    if any(a + 0.05 < float(t) < b - 0.05 for a, b in shares):
        return (f"caption group at {t}s lands in a SCREENSHARE window (FACE MODE = mixed: captions on the gated "
                "FACE windows only)")
    return None


def _wrong_words(words: str) -> Optional[str]:
    if re.search(r"\bcasper\b|\u2014", words, re.I):
        return f"caption text still carries a brand mishear / em dash: {words!r}"
    return None


def group_fault(groups: Iterable[Group], windows: Sequence[Span], shares: Sequence[Span]) -> Optional[str]:
    """The first one. `shares` are the windows in which Mike shares his screen: never a caption there."""
    for t, words in groups:
        why = _outside_the_windows(t, windows) or _on_a_screen_share(t, shares) or _wrong_words(words)
        if why:
            return why
    return None
