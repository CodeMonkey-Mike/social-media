"""clip_evals_types.py: the fixed-shape results clip_evals.py and the modules cut from it build (order D1-7,
2026-12-20).

Types only: nothing here runs. They import it for real, never under TYPE_CHECKING. Every importer of
clip_evals (seed_verdicts.py, test_clip_evals.py, batch_graph.py, serve_dashboard.py, and the script run by hand) puts
this folder on sys.path first, so it resolves the same way clip_evals does. It imports nothing from clip_evals.

A record line, a plan, a clip and a replay are parsed JSON, so clip_evals.py keeps them as dict[str, Any], and a row
folded from them keeps their values. Here too, a field marked "from the record" holds a value copied unchanged from a
record line or a replay file, so it is Any; every other field is computed by clip_evals itself.
"""
from typing import Any, TypedDict


class PromptInfo(TypedDict):
    """prompt_info: which prompt produced a plan."""
    prompt_version: str                   # 12 hex characters, from the parts below
    prompt_parts: dict[str, str | None]   # part -> its hash (None when the file is missing)
    model: str | None                     # "model/effort" from the clip-strategist's frontmatter


class MissItem(TypedDict):
    """parse_missed: one miss as Mike wrote it, before it is written as a "missed" record line."""
    none: bool                            # True: the review found nothing missing
    start: float | None                   # the first stretch's start and end, seconds on the vertical master
    end: float | None
    spans: list[list[float | None]]       # every stretch as [start, end]; end is None for a single timestamp
    note: str | None


class ReasonResult(TypedDict):
    """record_reasons: how many kill reasons were written, and why none were."""
    recorded: int
    already: int
    problems: list[str]


class RecordRow(TypedDict):
    """score_record: the score of one prompt version and model, from the gate record."""
    group: str                            # "<prompt version> | <model>"
    prompt_version: Any                   # from the record
    model: Any                            # from the record
    batches: int
    judged: int
    kept_4b: int
    killed_4b: int
    selection_precision: float | None     # a percentage; None when nothing was judged
    killed_2nd: int
    final_precision: float | None
    recall_batches: int
    missed: int
    recall: float | None


class RecordScore(TypedDict):
    """score_record's whole result."""
    rows: list[RecordRow]
    unmatched: list[tuple[Any, Any]]      # (batch, clip_id), from the record: kills that can't be tied to a proposal
    left_out_batches: list[Any]           # batch names, from the record


class NoiseRow(TypedDict):
    """noise_table: how much the replays of one batch under one prompt and model differ from each other."""
    batch: Any                            # from the replay files
    prompt_version: Any                   # from the replay files
    model: Any                            # from the replay files
    runs: int
    picks: list[int]                      # picks per run
    agreement: float | None               # a percentage; None when no pair of runs could be compared
    precisions: list[float | None]        # per run
    precision_spread: float | None
