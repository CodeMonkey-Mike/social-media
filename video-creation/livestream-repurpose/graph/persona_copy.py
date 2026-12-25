"""persona_copy.py: says what is wrong with the copy of a queue entry, the words that go out under Mike's name: its title,
hook, caption and tags (cut from shorts_graph.py, order D3-1).
"""
from __future__ import annotations

import json
from collections.abc import Mapping
from typing import Any


def persona_copy_fault(id_: str, entry: Mapping[str, Any]) -> str | None:
    """`entry`: the whole one, as the queue file holds it: a field may be missing."""
    # Em/en dash check over the PERSONA COPY only, never the whole entry blob. The
    # posting scripts write prose diagnostics into platforms.<name>.error/.note (retry
    # windows, pre-check notes); those are logs, not copy Mike wrote, and a re-run of a
    # partially-posted batch would fail forever on them. Hit live 2026-08-08: clip 1 was
    # posted, rumble+bitchute both hit their URL races, and their (then em-dashed)
    # diagnostics landed in the entry and failed this gate on an otherwise clean batch.
    # Same scoping as scripts/persona-lint.py.
    copy_blob = json.dumps({k: entry.get(k) for k in ("title", "hook", "caption", "tags")},
                           ensure_ascii=False)
    if "—" in copy_blob or "–" in copy_blob:
        return f"{id_}: em/en dash in the queue entry copy"
    for field in ("title", "hook", "caption"):
        if not entry.get(field):
            return f"{id_}: empty {field}"
    if "#" in entry.get("caption", ""):
        return f"{id_}: hashtag in caption (captions are stored hashtag-free)"
    if not entry.get("tags"):
        return f"{id_}: empty tags[]"
    return None
