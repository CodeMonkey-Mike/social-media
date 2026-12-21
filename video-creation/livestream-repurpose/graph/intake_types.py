"""intake_types.py: the types intake_graph.py uses beside its state class, and the ones its helpers share with the
other segment graphs (order D1-7, 2026-12-20).

A node returns only the part of the state it changes, and LangGraph merges that part in. IntakeState marks the keys
every run carries as Required, so a node's partial return is typed with an update class instead: IntakeUpdate here,
and the shorts graphs' classes in shorts_types.py, all built on SegmentUpdate. Each `*_out` dict a work node parses
from its script's output, and its verify node reads back, has a class of its own.

intake_graph.py imports this module for real, never under TYPE_CHECKING: LangGraph reads each node's type hints when it
builds a graph, and a name it can't resolve there makes it skip the node's input schema. So this module imports nothing
from the graphs.
"""
from typing import NewType, TypedDict, TypeVar

# intake_graph.read_json: the value it gives back when the file is missing or is not JSON.
JsonFallback = TypeVar("JsonFallback")

# intake_graph.fail_node: {out_key: the node's parsed output, "status": "failed", "error": ...}. The caller names
# out_key (encode_out, cut_out, generate_out, ...), so no TypedDict can say which key it holds. A node that may return
# it declares `<its update class> | FailUpdate`, and its own dicts are still checked against its update class.
FailUpdate = NewType("FailUpdate", dict[str, object])


class SegmentUpdate(TypedDict, total=False):
    """The keys every node of a segment graph (intake, cut, tighten, finish, publish) may return."""
    status: str                        # running | done | failed
    error: str


class Heartbeat(TypedDict):
    """intake_graph.run_streaming: the live heartbeat in lane_progress.json, for the :8766 dashboard."""
    lane: int
    lane_name: str | None
    node: str | None
    batch: str | None                  # set_current_batch: the batch or slug this invocation serves
    status: str                        # running | node_done | node_failed
    stub: bool
    started_at: str
    updated_at: str
    pid: int | None
    index: int | None                  # percent done, from PROGRESS lines or whisper timestamps
    total: int | None
    last_event: str
    ok: int
    errors: int


class EncodeOut(TypedDict, total=False):
    """encode -> verify_encode: what encode_low_bps.py reported, then what the disk showed."""
    reported_duration_s: float | None
    output_tail: str
    verified: str                      # "(stub - skipped)"
    duration_s: float
    mbps: float


class LongformOut(TypedDict, total=False):
    """longform -> verify_longform: what longform_stage.py reported, then what the disk showed."""
    reported_duration_s: float | None
    removed_s: float | None
    thumb: str | None
    output_tail: str
    verified: str
    duration_s: float
    mbps: float
    thumb_staged: bool


class QueueOut(TypedDict, total=False):
    """queue -> verify_queue: the longs.json id longs_append.py appended, or found already there."""
    queued_id: str | None
    already_present: bool
    output_tail: str
    verified: str
    entry_total: int


class VerticalOut(TypedDict, total=False):
    """vertical -> verify_vertical: what verticalize.py reported, then the geometry probed from disk."""
    reported_duration_s: float | None
    probe: str | None
    output_tail: str
    verified: str
    duration_s: float
    geometry: str                      # "1080x1920 SAR 1:1"


class TranscribeOut(TypedDict, total=False):
    """transcribe -> verify_transcribe: whisper's output tail, then the transcript's counts."""
    output_tail: str
    verified: str
    words: int
    segments: int
    covered_s: float


class DeriveOut(TypedDict, total=False):
    """derive -> verify_derive: the glossary fixes and the flags left for the Phase 3 gate."""
    glossary: str | None
    flags: list[str]
    output_tail: str
    step: str                          # on a failure: the step that failed (glossary, parse or chunk)


class IntakeUpdate(SegmentUpdate, total=False):
    """What a node of the intake graph returns."""
    master_duration_s: float
    longs_before: int
    encode_out: EncodeOut
    longform_out: LongformOut
    queue_out: QueueOut
    vertical_out: VerticalOut
    transcribe_out: TranscribeOut
    derive_out: DeriveOut
    intake: dict[str, object]          # verify_derive: the run summary the report and the dashboard show
