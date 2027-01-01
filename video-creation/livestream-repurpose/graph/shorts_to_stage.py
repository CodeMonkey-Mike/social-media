"""shorts_to_stage.py: says what a publish run must have staged when it is done (cut from run.py, order D3-1)."""
from __future__ import annotations

import os
from collections.abc import Container
from re import Pattern
from typing import Any

from refusal import refuse, require_file
from shorts_types import PublishExpected


def without_its_number(slug: str, n: object, number: Pattern[str]) -> str:
    """"04-etf" of clip 4 is "etf". A number that isn't the clip's own is part of the name, a year for one:
    "2026-bear-market" keeps it (batch 2027-pumps). A clip with no number of its own loses whatever is in front."""
    found = number.match(slug)
    if found is None or (n is not None and int(found[1]) != n):
        return slug
    return slug[found.end():]


def shorts_to_stage(ready: list[dict[str, Any]], *, renders: str, id_start: str, described: Container[str],
                    number: Pattern[str]) -> list[PublishExpected]:
    """Or a refusal for the first clip that can't be staged. `ready`: their rows in progress.json. `renders`: the batch's
    folder with them. `id_start`: <prefix>-<date>. `described`: the slugs publish-meta.json has the judgment fields of.
    `number`: what a slug may have in front, the number in its group 1."""
    expected: list[PublishExpected] = []
    for c in ready:          # ready clips only: a held-back clip is not staged or verified
        slug = without_its_number(c["slug"], c.get("n"), number)
        render = os.path.join(renders, f"{c.get('n')}-{slug}.mp4")
        require_file(render, f"render missing for clip {c.get('n')} ({slug}): {render}")
        if slug not in described:
            refuse(f"publish-meta.json has no entry for {slug!r} — every surviving "
                   "clip needs its judgment fields before the segment runs.")
        expected.append({"n": c.get("n"), "slug": slug,
                         "id": f"{id_start}-{slug}",
                         "render": render,
                         "staged_name": os.path.basename(render)})
    return expected
