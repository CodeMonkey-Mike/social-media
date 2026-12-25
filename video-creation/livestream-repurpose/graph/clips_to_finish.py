"""clips_to_finish.py: says which clips of a batch a finish run takes (cut from run.py, order D3-1)."""
from __future__ import annotations

from typing import Any

from refusal import refuse

# How far progress.json says a clip is, from Mike's 2nd review to its build.
AFTER_THE_2ND_REVIEW = ("5B-desilenced", "5C-final", "6-transcribed")


def clips_to_finish(clips: list[dict[str, Any]], *, force: bool) -> list[dict[str, Any]]:
    """`clips`: progress.json's. `force`: also the ones that aren't there yet, or are built already."""
    # clips Mike deleted at the 4b/2nd gate carry gate="deleted-<gate>" and stay in
    # progress.json (numbers frozen); they are not part of the frontier (silver, 2026-09-11)
    kept = [c for c in clips if c.get("slug")
            and not str(c.get("gate", "")).startswith("deleted")]
    if not kept:
        refuse("progress.json has no surviving clips.")
    not_ready = [c["slug"] for c in kept if c.get("phase") not in AFTER_THE_2ND_REVIEW]
    if not_ready and not force:
        refuse(f"clips not at the post-2nd-review frontier (phase 5B-desilenced): "
               f"{not_ready}\nRun the tighten segment first (or --force if you mean to "
               "re-finish).")
    return kept
