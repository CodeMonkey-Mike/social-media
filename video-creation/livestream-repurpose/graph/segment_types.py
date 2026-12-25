"""segment_types.py: the types of the last two segment graphs typed, repurpose_graph.py (Lane 3) and posting_graph.py
(the posting tail), beside their state classes, and the one run.py needs for its segment reports (order D1-7, T10,
2026-12-21).

As in intake_types.py and shorts_types.py: each `*_out` dict a work node parses from its script's output, and its verify
node reads back, has a class of its own, and a node returns only the part of the state it changes, typed with its
graph's update class (built on intake_types.SegmentUpdate).

The graphs import this module for real, never under TYPE_CHECKING: LangGraph reads each node's type hints when it
builds a graph, and a name it can't resolve there makes it skip the node's input schema. So this module imports nothing
from the graphs.
"""
from typing import Any, Mapping, Protocol, TypedDict

from intake_types import SegmentUpdate


# ── repurpose (Lane 3) ───────────────────────────────────────────────────────

class ExpectedImage(TypedDict):
    """One image of the Lane 3 plan (run.py main_repurpose, from <batch>-lane3-plan.json)."""
    id: str                            # the plan's image_id
    purpose: str                       # x-tweets | yt-posts | ig-single | ig-carousel
    slug: str
    file: str                          # absolute: where this run writes it


class ImageRow(TypedDict):
    """One `IMG OK|SKIP|FAIL purpose=.. id=.. slug=..` line of lane3_batch.py --stage generate."""
    action: str
    purpose: str
    id: str
    slug: str


class GenerateOut(TypedDict, total=False):
    """generate -> verify_images -> verify_finalize."""
    ok: int
    skipped: int
    failed: int
    images: list[ImageRow]
    output_tail: str
    verified: int                      # verify_images: the images lane3_batch.py --stage verify passed
    blocked: int
    held: dict[str, int] | None        # the HELD line's count per queue, when it printed one


class QueueEntryRow(TypedDict):
    """One `entry ADDED|SKIP (present) : <key>` line of lane3_batch.py --stage queues."""
    action: str
    key: str


class QueuesOut(TypedDict, total=False):
    """queues -> verify_queues -> verify_finalize."""
    entries: list[QueueEntryRow]
    added: int
    skipped: int
    output_tail: str
    verified: str | bool               # "(stub - skipped)", or True once every planned entry was found


class RepurposeLintOut(TypedDict, total=False):
    """lint: persona-lint.py over every queue file the run touched."""
    clean: bool
    files: list[str]
    file: str                          # on a failure: the queue file with violations
    output_tail: str


class RepurposeFinalizeOut(TypedDict, total=False):
    """finalize: what lane3_batch.py --stage finalize printed."""
    registered: str | None             # the batch it registered in batches.json
    output_tail: str


class RepurposeUpdate(SegmentUpdate, total=False):
    """What a node of the repurpose graph returns."""
    generate_out: GenerateOut
    queues_out: QueuesOut
    lint_out: RepurposeLintOut
    finalize_out: RepurposeFinalizeOut
    repurpose: dict[str, object]       # verify_finalize: the run summary


# ── post (the posting tail) ──────────────────────────────────────────────────

class PostOut(TypedDict, total=False):
    """post -> verify_post: the uploader's exit code (or the stub's mark)."""
    stub: bool
    rc: int


class PostResult(TypedDict, total=False):
    """verify_post: the entry's platform block as the uploader wrote it back to the queue file."""
    platform: str
    status: str                        # posted | posted_unverified
    url: str
    title: str | None
    posted_at: str | None


class PostUpdate(SegmentUpdate, total=False):
    """What a node of the posting graph returns."""
    post_out: PostOut
    post: PostResult


# ── run.py ───────────────────────────────────────────────────────────────────

class SegmentReport(Protocol):
    """A segment's report_<segment> function (run.py, cut_command.py, tighten_command.py): prints a finished run's final
    state and gives the exit code. The final state is what LangGraph's invoke returns, its own type dict[str, Any]: so Any."""
    def __call__(self, final: Mapping[str, Any]) -> int: ...
