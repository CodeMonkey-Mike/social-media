"""fake_publish.py: a made-up batch the publish graph of Lane 2 has no complaint about: what publish-shorts.py and
persona-lint.py say, the renders, the staged copies and the queue file they leave, and the states the nodes get. For
test_publish_graph.py and test_publish_checks.py only (order D3-1): nothing else imports it.

The queue is a made-up file in the batch's own made-up folder. Mike's queues are never read or written.
"""
from __future__ import annotations

from collections.abc import Generator, Mapping
from contextlib import contextmanager
from pathlib import Path
from typing import Any

from fake_shorts import FakeShorts, fake_shorts, node
from shorts_graph import build_publish_graph

RENDER, ETF_RENDER = "renders/kaspa/1-halving-2028.mp4", "renders/kaspa/12-etf.mp4"
STAGED, ETF_STAGED = "staged/kaspa-2026-12-24/1-halving-2028.mp4", "staged/kaspa-2026-12-24/12-etf.mp4"
PROGRESS, META, QUEUE = "progress.json", "publish-meta.json", "queue/shorts.json"
HALVING_ID, ETF_ID = "k-20261224-halving-2028", "k-20261224-etf"

# ── what the scripts print ──────────────────────────────────────────────────────────────────────────────────────────
PUBLISH_SAID = f"""\
Batch 'kaspa'  date 2026-12-24  prefix 'k'
  titles : progress JSON
  meta   : publish-meta.json
  found  : 2 mp4(s)

  copied            : 1-halving-2028.mp4 -> shorts/kaspa-2026-12-24/1-halving-2028.mp4
  entry ADDED       : {HALVING_ID}  (title='Kaspa: the halving', dur=40.81)

  copy SKIP (exists): 12-etf.mp4
  entry SKIP (present): {ETF_ID}

Done. added 1, skipped 1 existing, copied 1 file(s). shorts.json has 3 entries.
"""
ENTRIES = [{"action": "ADDED", "id": HALVING_ID}, {"action": "SKIP (present)", "id": ETF_ID}]
LINT_SAID = "=== shorts.json ===\n  clean\n\nDone. 0 violation(s).\n"
FRONTIER_LINES = ("FRONTIER n=1 slug=halving-2028 phase=7-built gate=PASS render=ok\n"
                  "FRONTIER n=12 slug=etf phase=7-built gate=PASS render=ok\n")
FRONTIER = {"clips": [{"n": 1, "slug": "halving-2028", "phase": "7-built"}, {"n": 12, "slug": "etf", "phase": "7-built"}],
            "frontier": True}

# ── what is on disk ─────────────────────────────────────────────────────────────────────────────────────────────────
HALVING_CLIP = {"n": 1, "slug": "halving-2028", "phase": "7-built", "gate": "self-QA PASS"}
ETF_CLIP = {"n": 12, "slug": "12-etf", "phase": "7-built", "gate": "PASS (second render)"}
BUILT: dict[str, object] = {
    PROGRESS: {"batch": "kaspa", "phase": "6-transcribed", "clips": [
        HALVING_CLIP, {"n": 5, "slug": "held back", "phase": "7-built", "gate": "BLOCKED: b-roll"}, ETF_CLIP]},
    META: {"batch": "kaspa", "clips": []}, RENDER: "the render as it is", ETF_RENDER: "the ETF render"}
PLATFORMS = ("yt_shorts", "ig_reels", "x", "tiktok", "facebook", "rumble", "bitchute")
PENDING: dict[str, object] = {name: {"status": "pending", "posted_at": None, "url": None} for name in PLATFORMS}
POSTED: dict[str, object] = {
    **PENDING, "x": {"status": "posted", "url": "https://x.com/i/1"},
    "rumble": {"status": "posted_unverified", "error": "the video page was not up yet — check it again"}}
HALVING_ENTRY: dict[str, object] = {
    "id": HALVING_ID, "batch": "kaspa", "slug": "halving-2028", "video_path": "shorts/kaspa-2026-12-24/1-halving-2028.mp4",
    "duration_seconds": 40.81, "title": "Kaspa: the halving", "hook": "It comes sooner", "caption": "Mark the date",
    "tags": ["kaspa", "crypto"], "platforms": PENDING}
ETF_ENTRY: dict[str, object] = {        # an earlier run added it, and Mike has posted from it already
    "id": ETF_ID, "batch": "kaspa", "slug": "etf", "video_path": "shorts/kaspa-2026-12-24/12-etf.mp4",
    "duration_seconds": 21, "title": "The ETF", "hook": "It is filed", "caption": "What now?", "tags": ["etf"],
    "platforms": POSTED}
OLDER_ENTRY = {"id": "to-20261101-dag", "title": "Another batch — with a dash", "platforms": {}}


def queue(*entries: Mapping[str, object]) -> dict[str, object]:
    return {QUEUE: {"$note": "a made-up queue", "shorts": [OLDER_ENTRY, *entries]}}


STAGED_FILES = {STAGED: BUILT[RENDER], ETF_STAGED: BUILT[ETF_RENDER], **queue(HALVING_ENTRY, ETF_ENTRY)}


@contextmanager
def batch_that_is_built(root: Path) -> Generator[FakeShorts]:
    """Two built clips with their renders. The script stages both, and finds the second one's entry in the queue."""
    with fake_shorts(root) as world:
        world.put(BUILT)
        world.says = {"publish": (0, PUBLISH_SAID), "lint": (0, LINT_SAID)}
        world.leaves = {"publish": STAGED_FILES}
        world.lengths = {STAGED: 40.8, ETF_STAGED: 21.1}
        yield world


# ── the states ──────────────────────────────────────────────────────────────────────────────────────────────────────
def publish_state(world: FakeShorts, **changes: object) -> dict[str, Any]:
    folder = world.folder
    return {"batch": "kaspa", "run_date": "2026-12-24", "meta_path": str(folder / META),
            "out_root": str(folder / "renders"), "dest_root": str(folder / "staged"), "shorts_json": str(folder / QUEUE),
            "progress_path": str(folder / PROGRESS), "id_prefix": "", "test_sandbox": "", "stub": "",
            "expected": [{"n": 1, "slug": "halving-2028", "id": HALVING_ID, "render": str(folder / RENDER),
                          "staged_name": "1-halving-2028.mp4"},
                         {"n": 12, "slug": "etf", "id": ETF_ID, "render": str(folder / ETF_RENDER),
                          "staged_name": "12-etf.mp4"}],
            "status": "running", "only_slugs": "halving-2028,etf", **changes}


def after_the_scripts(world: FakeShorts, **changes: object) -> dict[str, Any]:
    """The state a verify node gets: what each node before it said."""
    return publish_state(world, **{
        "frontier_out": FRONTIER, "publish_out": {"entries": ENTRIES, "added": 1, "skipped": 1, "output_tail": "tail"},
        "lint_out": {"output_tail": "tail", "clean": True}, **changes})


def call(name: str, state: dict[str, Any]) -> dict[str, Any]:
    return node(build_publish_graph(), name)(state)


def summary(world: FakeShorts, **changes: object) -> dict[str, object]:
    """What verify_lint says of the run."""
    return {"batch": "kaspa", "sandbox": False, "date": "2026-12-24", "clips": 2, "added": 1, "skipped": 1,
            "dest_dir": str(world.folder / "staged" / "kaspa-2026-12-24"), "queue_total": 3, "lint": "clean", **changes}
