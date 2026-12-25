"""shorts_types.py: the types the four Lane 2 segment graphs use beside their state classes (order D1-7, 2026-12-20).
Each of the four has a module of its own: cut_graph.py, tighten_graph.py, finish_graph.py and publish_graph.py.

Each graph (cut, tighten, finish, publish) has, here:
  - `<Segment>Expected`: one clip of the `expected` list run.py derives from the plan before the run;
  - the `*_out` dicts a work node parses from its script's output and its verify node reads back, with the rows
    parsed from the script's lines (`CutRow`, ...);
  - `<Segment>Update`: what a node of that graph returns. The state classes mark the keys every run carries as
    Required, so a node's partial return is typed with its update class (built on intake_types.SegmentUpdate).

They all import this module for real, never under TYPE_CHECKING: LangGraph reads each node's type hints when it
builds a graph, and a name it can't resolve there makes it skip the node's input schema. So this module imports nothing
from the graphs.
"""
from typing import TypedDict

from intake_types import SegmentUpdate


class FinalizeOut(TypedDict, total=False):
    """The finalize node of the cut, tighten and finish graphs: what the script's --stage finalize printed."""
    dashboard: str | None
    registered: str | None             # cut only: the batch it registered in batches.json
    progress_file: str | None
    output_tail: str


# ── cut ──────────────────────────────────────────────────────────────────────

class CutExpected(TypedDict):
    """One planned clip of the cut segment (cut_command.py, from clip-plan.json)."""
    n: int
    slug: str
    sum_s: float                       # the clip's plan segments, summed


class CutRow(TypedDict):
    """One `CUT n=.. slug=.. segs=.. dur=..` line of cut_topics.py --stage cut."""
    n: int
    slug: str
    segs: int
    dur: float


class CutOut(TypedDict, total=False):
    """cut -> verify_cut."""
    clips_cut: int
    cuts: list[CutRow]
    output_tail: str
    verified: str                      # "(stub - skipped)"
    total_s: float


class CutUpdate(SegmentUpdate, total=False):
    """What a node of the cut graph returns."""
    cut_out: CutOut
    finalize_out: FinalizeOut
    cut: dict[str, object]             # verify_finalize: the run summary


# ── tighten ──────────────────────────────────────────────────────────────────

class TightenExpected(TypedDict):
    """One planned clip of the tighten segment (tighten_command.py, measured from tighten-plan.json)."""
    n: int
    slug: str
    tight_s: float                     # the keep spans, summed
    kept_voiced_s: float


class TightRow(TypedDict):
    """One `TIGHT n=.. slug=.. cuts=.. tight=.. desil=..` line of tighten_clips.py --stage tighten."""
    n: int
    slug: str
    cuts: int
    tight_s: float
    desil_s: float


class TightenOut(TypedDict, total=False):
    """tighten -> verify_tighten."""
    clips_tightened: int
    tights: list[TightRow]
    log: str | None
    output_tail: str
    verified: str
    total_s: float


class TightenUpdate(SegmentUpdate, total=False):
    """What a node of the tighten graph returns."""
    tighten_out: TightenOut
    finalize_out: FinalizeOut
    tighten: dict[str, object]         # verify_finalize: the run summary


# ── finish ───────────────────────────────────────────────────────────────────

class FinishExpected(TypedDict):
    """One surviving clip of the finish segment (finish_command.py, measured by finish_batch's validator)."""
    n: int | None                      # progress.json's clip number, read with .get
    slug: str
    base_s: float
    removed_s: float
    n_spans: int


class FillerRow(TypedDict):
    """One `FILLER n=.. slug=.. mode=.. removed=.. out=..` line of finish_batch.py --stage fillers."""
    n: int
    slug: str
    mode: str                          # cut | passthrough
    removed_s: float
    out_s: float


class FillersOut(TypedDict, total=False):
    """fillers -> verify_fillers."""
    clips_finished: int
    fillers: list[FillerRow]
    log: str | None
    output_tail: str
    verified: str
    total_s: float


class FinishTranscribeOut(TypedDict, total=False):
    """transcribe -> verify_transcribe (the finish graph's nodes)."""
    output_tail: str
    verified: str
    words: dict[str, int]              # slug -> words in its whisper-words.json


class SpineRow(TypedDict):
    """One `SPINE slug=.. src=.. dur=..` line of finish_batch.py --stage assets."""
    slug: str
    src: str
    dur: float


class AssetsOut(TypedDict, total=False):
    """assets -> verify_assets."""
    spines: list[SpineRow]
    output_tail: str
    verified: str | bool               # "(stub - skipped)", or True once every staged spine passed


class FinishUpdate(SegmentUpdate, total=False):
    """What a node of the finish graph returns."""
    fillers_out: FillersOut
    transcribe_out: FinishTranscribeOut
    assets_out: AssetsOut
    finalize_out: FinalizeOut
    finish: dict[str, object]          # verify_finalize: the run summary


# ── publish ──────────────────────────────────────────────────────────────────

class PublishExpected(TypedDict):
    """One ready clip of the publish segment (shorts_to_stage.py: 7-built with a PASS gate, render on disk)."""
    n: int | None                      # progress.json's clip number, read with .get
    slug: str
    id: str                            # the shorts.json id: <prefix>-<date>-<slug>
    render: str
    staged_name: str


class FrontierRow(TypedDict):
    """One clip the frontier node found 7-built with a PASS gate."""
    n: int | None
    slug: str
    phase: str


class FrontierOut(TypedDict, total=False):
    """frontier -> verify_frontier."""
    stub: bool
    clips: list[FrontierRow]
    frontier: bool
    verified: str | bool


class EntryRow(TypedDict):
    """One `entry ADDED|SKIP (present) : <id>` line of publish-shorts.py."""
    action: str
    id: str


class PublishOut(TypedDict, total=False):
    """publish -> verify_publish."""
    entries: list[EntryRow]
    added: int
    skipped: int
    output_tail: str
    verified: str | bool


class LintOut(TypedDict, total=False):
    """lint -> verify_lint."""
    output_tail: str
    clean: bool


class PublishUpdate(SegmentUpdate, total=False):
    """What a node of the publish graph returns."""
    frontier_out: FrontierOut
    publish_out: PublishOut
    lint_out: LintOut
    publish: dict[str, object]         # verify_lint: the run summary
