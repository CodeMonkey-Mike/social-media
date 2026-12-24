"""lanes_report.py: the lanes status report, where each of a batch's three lanes stands in words (cut from batch_graph.py,
order D3-1). Every segment report and `run.py status` print it as a footer.

Everything here gets what was read passed in, and reads no file. batch_graph.py keeps `lanes_status` and
`print_lanes_footer`, which read the registry entry, progress.json, the queues and the two plan files: the checks set
fakes on batch_graph, and a copy of a path in here would go past them (test_batch_graph_faked_names.py).

A lane whose words hold PENDING is still pending.
"""
from __future__ import annotations

from collections.abc import Callable, Collection, Mapping
from typing import Any

from livestream_types import LanesStatus

ClipRow = dict[str, Any]   # one short's row in progress.json (parsed JSON)


def lanes_status(entry: Mapping[str, Any], progress: Mapping[str, Any], *, queued: Collection[str],
                 is_built: Callable[[ClipRow], bool], clip_plan_on_disk: bool, lane3_plan_on_disk: bool,
                 longform_queued: bool) -> LanesStatus:
    """`entry` is the batch's registry entry ({} when it isn't registered), `queued` the slugs of its shorts in the
    posting queue, `is_built` says whether a short's row is 7-built with a PASS gate."""
    pipelines = entry.get("pipelines") or {}
    l1 = lane1_words(longform_queued, pipelines.get("longform"))
    l2 = lane2_words(progress, queued, is_built, clip_plan_on_disk=clip_plan_on_disk, marker=pipelines.get("shorts"),
                     registered=bool(entry))
    l3 = lane3_words(pipelines.get("repurpose", "PENDING"), lane3_plan_on_disk)
    return {"lane1_longform": l1, "lane2_shorts": l2, "lane3_repurpose": l3,
            "pending": [k for k, v in (("lane1", l1), ("lane2", l2), ("lane3", l3))
                        if "PENDING" in v]}


def lane1_words(queued: bool, marker: object) -> str:
    return "queued" if queued else ("skipped" if marker == "skip" else "PENDING")


def lane2_words(progress: Mapping[str, Any], queued: Collection[str], is_built: Callable[[ClipRow], bool], *,
                clip_plan_on_disk: bool, marker: object, registered: bool) -> str:
    """The furthest step the lane has reached, looked for from the last step back to the first. `marker` is the registry
    entry's own word for the lane, as in the other two lanes' functions."""
    clips = [c for c in progress.get("clips", []) if not str(c.get("gate", "")).startswith("deleted")]
    return (_staged_or_built(clips, queued, is_built)
            or _cut_to_finished(progress.get("phase"), progress.get("gates") or {}, bool(clips))
            or _before_the_cut(clip_plan_on_disk, marker, registered))


def _staged_or_built(clips: list[ClipRow], queued: Collection[str], is_built: Callable[[ClipRow], bool]) -> str | None:
    """The words once a short is in the posting queue or every short is built, else None."""
    n_q = sum(1 for c in clips if c["slug"] in queued)
    n_b = sum(1 for c in clips if is_built(c))
    if clips and n_q == len(clips):
        return "published (queue staged)"
    if n_q:
        return f"{n_q}/{len(clips)} staged, {n_b - n_q} built awaiting publish, {len(clips) - n_b} building; PENDING"
    if clips and n_b == len(clips):
        return "built, publish PENDING"
    return None


def _cut_to_finished(phase: object, gates: Mapping[str, Any], any_clip: bool) -> str | None:
    """The words of the last step from the cut to the finish that is done, else None."""
    if phase == "6-transcribed":
        return "finished, builds PENDING"
    if phase == "5B-desilenced":
        return "tightened, 2nd review " + ("approved" if "2nd" in gates else "PENDING (HITL)")
    if any_clip:
        return "cut, 4b review " + ("approved" if "4b" in gates else "PENDING (HITL)")
    return None


def _before_the_cut(clip_plan_on_disk: bool, marker: object, registered: bool) -> str:
    if clip_plan_on_disk:
        return "clip-plan on disk, cut PENDING"
    if marker == "skip":
        return "skipped"
    return "PENDING (no clip-plan)" if registered else "PENDING (batch not registered)"


def lane3_words(marker: object, plan_on_disk: bool) -> str:
    if marker == "done":
        return "done"
    if marker == "partial":
        return "PARTIAL: queued, some entries held back (re-run lane3) PENDING"
    return "plan on disk, repurpose graph PENDING" if plan_on_disk else "PENDING (no plan)"


def print_footer(batch: str, s: LanesStatus) -> None:
    print("  --------------------------------------------------------------------")
    print(f"  BATCH LANES · {batch}")
    print(f"    lane 1 longform : {s['lane1_longform']}")
    print(f"    lane 2 shorts   : {s['lane2_shorts']}")
    print(f"    lane 3 repurpose: {s['lane3_repurpose']}")
    if s["pending"]:
        print(f"  ** STILL PENDING: {', '.join(s['pending'])} — the batch is NOT done. "
              f"`run.py batch --batch {batch} --resume` drives every lane to the end.")
    else:
        print("  all three lanes complete.")
    print("  --------------------------------------------------------------------")
