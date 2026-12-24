"""batch_publish.py: stages a batch's built shorts in the posting queue (cut from batch_graph.py, order D3-1).

The publish segment (`run.py publish`) does the staging, from the hooks, captions and tags in the batch's
publish-meta.json. What that file lacks, the publish-meta-author agent writes first.

Everything the node reads, starts or waits for comes in as `tools`. batch_graph.py makes it new for each call of the
node, from the names on that module at that moment: the checks set fakes there, and a copy in here would go past them
(test_batch_graph_faked_names.py).
"""
from __future__ import annotations

from collections.abc import Callable, Collection, Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from batch_state import BatchState
from clip_build import Beat, SpawnAgent
from intake_graph import read_json
from livestream_types import BatchUpdate
from short_row import is_built
from step_record import record_step

# batch_graph.run_segment: (state, node, the arguments of run.py) -> its exit code and its text
RunSegment = Callable[[Mapping[str, object], str, list[str]], tuple[int, str]]


@dataclass(frozen=True)
class PublishTools:
    """What the node uses from outside, for one call of it."""
    progress: Callable[[str], dict[str, Any]]       # batch -> its progress.json, read now
    progress_path: Callable[[str], Path]            # batch -> where that file is
    meta_path: Callable[[str], Path]                # batch -> where its publish-meta.json is
    queued_slugs: Callable[[str], set[str]]         # batch -> its shorts in the posting queue, read now
    queued_date: Callable[[str], str | None]        # batch -> the date it was first staged under
    today: Callable[[], str]                        # asked when the date is needed: the agent may run past midnight
    beat: Beat
    spawn_agent: SpawnAgent
    run_segment: RunSegment


def stage_shorts(state: BatchState, tools: PublishTools) -> BatchUpdate:
    """INCREMENTAL: stage every 7-built PASS clip that is not in shorts.json yet (the
    publish segment is idempotent per clip and names the stragglers). Never skips just
    because something is already queued (Mike, 2026-09-10: clip 4 went to review while
    seven builders were still running)."""
    node = "lane2_publish"
    batch = state["batch"]
    if state.get("stub"):
        rc, out = tools.run_segment(state, node, ["publish", "--batch", batch])
        return ({"steps": record_step(state, node, "stub")} if rc == 0 else
                {"status": "failed", "error": out, "steps": record_step(state, node, "failed", out)})
    built = [c["slug"] for c in tools.progress(batch).get("clips", []) if is_built(c)]
    queued = tools.queued_slugs(batch)
    todo = _not_in(queued, built)
    if not todo:
        return {"steps": record_step(state, node, "skipped", f"{len(queued)} queued, nothing new to stage")}
    meta = tools.meta_path(batch)
    if _not_in(_covered(meta), todo):
        tools.beat(state, node, "publish-meta-author drafting hooks/captions/tags")
        rc, out = tools.spawn_agent(state, node, "publish-meta-author",
                                    _meta_prompt(batch, meta, tools.progress_path(batch)),
                                    f"agent-publish-meta-{batch}.log")
        lacking = _not_in(_covered(meta), todo)
        if lacking:
            err = (f"publish-meta-author exit {rc}; publish-meta.json still lacks {lacking}. "
                   f"tail: {out[-800:]}")
            return {"status": "failed", "error": err, "steps": record_step(state, node, "failed", err)}
    pub_date = _staging_date(tools.queued_date(batch), state.get("publish_date"), tools.today())
    rc, out = tools.run_segment(state, node, ["publish", "--batch", batch, "--date", pub_date])
    now = tools.queued_slugs(batch)
    missing = _not_in(now, todo)
    if rc != 0 or missing:
        err = f"publish graph exit {rc}; not staged: {missing}; tail: {out[-1200:]}"
        return {"status": "failed", "error": err, "steps": record_step(state, node, "failed", err)}
    return {"steps": record_step(state, node, "ran",
                                 f"staged {len(todo)} clip(s) under date {pub_date}; "
                                 f"{len(now)} queued total")}


def _not_in(there: Collection[object], slugs: list[str]) -> list[str]:
    return [s for s in slugs if s not in there]


def _covered(meta: Path) -> set[object]:
    """The slugs publish-meta.json has an entry for."""
    m = read_json(meta, {}) if meta.is_file() else {}
    return {c.get("slug") for c in ((m or {}).get("clips") or []) if isinstance(c, dict)}


def _meta_prompt(batch: str, meta: Path, progress: Path) -> str:
    """The publish-meta-author's instructions."""
    return (f"Author or EXTEND `{meta}` for batch `{batch}` per "
            f"`video-creation/PUBLISH-SHORTS.md`: an entry (slug, title, hook, "
            f"caption, tags) for EVERY clip that is 7-built with a PASS gate in "
            f"`{progress}`. Keep existing entries exactly as they are. "
            f"No em dashes.")


def _staging_date(staged: str | None, given: str | None, today: str) -> str:
    """The date the batch was first staged under, else the given one, else today."""
    return staged or given or today
