"""batch_segments.py: runs the four segments of `run.py` that take a batch from its recording to finished shorts, one
node each (cut from batch_graph.py, order D3-1).

A segment (intake, cut, tighten, finish) runs in a process of its own and leaves its work on disk. Its node goes by what
is there: with the work done it runs nothing, and after a run it looks again, whatever the exit code says.

Everything a node reads or starts comes in as `tools`. batch_graph.py makes it new for each call of a node, from the
names on that module at that moment: the checks set fakes there, and a copy in here would go past them
(test_batch_graph_faked_names.py).
"""
from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from batch_publish import RunSegment
from batch_state import BatchState
from clip_build import Beat
from livestream_types import BatchUpdate, MediaPaths
from step_record import record_step


@dataclass(frozen=True)
class SegmentTools:
    """What the nodes use from outside, for one call of a node."""
    media_paths: Callable[[BatchState], MediaPaths]     # where the batch's intake artifacts are, worked out now
    longs_has: Callable[[str], bool]                    # batch -> is its longform video in the posting queue?
    progress: Callable[[str], dict[str, Any]]           # batch -> its progress.json, read now
    beat: Beat
    run_segment: RunSegment


# ── the recording ───────────────────────────────────────────────────────────────────────────────────────────────────
def run_intake(state: BatchState, tools: SegmentTools) -> BatchUpdate:
    node = "intake"
    tools.beat(state, node, "checking intake artifacts")
    if state.get("stub"):
        rc, out = tools.run_segment(state, node, ["--source", "stub.mkv"])
        return ({"steps": record_step(state, node, "stub")} if rc == 0 else
                {"status": "failed", "error": out, "steps": record_step(state, node, "failed", out)})
    def done() -> bool:
        return _is_made(tools.media_paths(state)) and (
            bool(state.get("skip_longform")) or tools.longs_has(state["batch"]))
    if done():
        return {"steps": record_step(state, node, "skipped", "artifacts on disk")}
    if not (source := state.get("source")):
        err = ("intake artifacts are missing and no --source was given; pass the recording "
               "path to run the intake graph")
        return {"status": "failed", "error": err, "steps": record_step(state, node, "failed", err)}
    args = ["--source", source, "--min-sil", str(state.get("min_sil", 0.5))]
    if state.get("skip_longform"):
        args.append("--skip-longform")
    rc, out = tools.run_segment(state, node, args)
    if rc != 0 or not done():
        err = f"intake graph exit {rc} or artifacts still missing; tail:\n{out[-1200:]}"
        return {"status": "failed", "error": err, "steps": record_step(state, node, "failed", err)}
    return {"steps": record_step(state, node, "ran")}


def _is_made(mp: MediaPaths) -> bool:
    """The vertical master and its transcript are on disk."""
    return mp["plain"].is_file() and mp["words_json"].is_file() and mp["vertical"].is_file()


# ── its shorts ──────────────────────────────────────────────────────────────────────────────────────────────────────
def run_cut(state: BatchState, tools: SegmentTools) -> BatchUpdate:
    node = "lane2_cut"
    batch = state["batch"]
    if state.get("stub"):
        rc, out = tools.run_segment(state, node, ["cut", "--batch", batch])
        return ({"steps": record_step(state, node, "stub")} if rc == 0 else
                {"status": "failed", "error": out, "steps": record_step(state, node, "failed", out)})
    if tools.progress(batch).get("clips"):
        return {"steps": record_step(state, node, "skipped", "progress.json past cut")}
    rc, out = tools.run_segment(state, node, ["cut", "--batch", batch])
    if rc != 0 or not tools.progress(batch).get("clips"):
        err = f"cut graph exit {rc}; tail:\n{out[-1200:]}"
        return {"status": "failed", "error": err, "steps": record_step(state, node, "failed", err)}
    return {"steps": record_step(state, node, "ran", f"{len(tools.progress(batch)['clips'])} clips cut")}


def run_tighten(state: BatchState, tools: SegmentTools) -> BatchUpdate:
    node = "lane2_tighten"
    batch = state["batch"]
    if state.get("stub"):
        rc, out = tools.run_segment(state, node, ["tighten", "--batch", batch])
        return ({"steps": record_step(state, node, "stub")} if rc == 0 else
                {"status": "failed", "error": out, "steps": record_step(state, node, "failed", out)})
    if tools.progress(batch).get("phase") in ("5B-desilenced", "6-transcribed") or \
            any(str(c.get("phase", "")).startswith("7-") for c in tools.progress(batch).get("clips", [])):
        return {"steps": record_step(state, node, "skipped", f"phase {tools.progress(batch).get('phase')}")}
    rc, out = tools.run_segment(state, node, ["tighten", "--batch", batch, "--min-sil",
                                              str(state.get("shorts_min_sil", 0.25))])
    if rc != 0 or tools.progress(batch).get("phase") != "5B-desilenced":
        err = f"tighten graph exit {rc}; phase {tools.progress(batch).get('phase')!r}; tail:\n{out[-1200:]}"
        return {"status": "failed", "error": err, "steps": record_step(state, node, "failed", err)}
    return {"steps": record_step(state, node, "ran", "5B-desilenced")}


def run_finish(state: BatchState, tools: SegmentTools) -> BatchUpdate:
    node = "lane2_finish"
    batch = state["batch"]
    if state.get("stub"):
        rc, out = tools.run_segment(state, node, ["finish", "--batch", batch])
        return ({"steps": record_step(state, node, "stub")} if rc == 0 else
                {"status": "failed", "error": out, "steps": record_step(state, node, "failed", out)})
    if tools.progress(batch).get("phase") == "6-transcribed" or \
            any(str(c.get("phase", "")).startswith("7-") for c in tools.progress(batch).get("clips", [])):
        return {"steps": record_step(state, node, "skipped", f"phase {tools.progress(batch).get('phase')}")}
    rc, out = tools.run_segment(state, node, ["finish", "--batch", batch])
    if rc != 0 or tools.progress(batch).get("phase") != "6-transcribed":
        err = f"finish graph exit {rc}; phase {tools.progress(batch).get('phase')!r}; tail:\n{out[-1200:]}"
        return {"status": "failed", "error": err, "steps": record_step(state, node, "failed", err)}
    return {"steps": record_step(state, node, "ran", "6-transcribed, render-assets staged")}
