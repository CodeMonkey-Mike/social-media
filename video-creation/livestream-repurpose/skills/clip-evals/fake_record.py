"""fake_record.py: a made-up record of clips, with every kind of line in it, and made-up replays, for the tests of the
scores, the tables and the Evals page (order D3-1). Nothing else imports it.

Batch by batch, what each is there for:
- demo: both gates, a clip without a number, a miss with two stretches, one with a single time, reasons.
- late: the 2nd gate stands before gate 4b, a verdict that is neither, a review that found nothing missing.
- old: a kill that is tied to no clip, so the whole batch is left out of every score.
- second: only the 2nd gate judged it, and it has the longest names.
- unseen: a miss, and no verdict at all.
"""
from __future__ import annotations

import json
from typing import Any

from fake_evals import FakeEvals, Row, clip

SECOND = "second-gate-only-with-a-name-longer-than-its-column"
MADE_BY = {"prompt_version": "aaaaaaaaaaaa", "model": "fable/max"}
PROPOSAL = {"notes": "strong", "segments": [{"start": 0, "end": 60, "why": "the hook"}, "no object", {"start": 1}]}


def verdict(batch: str, cid: object, gate: str, said: str, at: str | None, **more: Any) -> Row:
    return {"v": 1, "type": "verdict", "batch": batch, "clip_id": cid, "gate": gate, "verdict": said, "at": at, **more}


def missed(batch: str, **more: Any) -> Row:
    return {"v": 1, "type": "missed", "batch": batch, "gate": "4b", "at": "2026-01-02T10:00:00", **more}


def reason(batch: str, cid: object, why: str) -> Row:
    return {"v": 1, "type": "reason", "batch": batch, "clip_id": cid, "gate": "4b", "reason": why}


RECORD: list[Row] = [
    verdict("demo", 2, "4b", "killed", "2026-01-02T10:00:05", slug="two", title="Two", segments=[[100.0, 160.0]],
            seconds=60.0, brief="", source="gate", **MADE_BY),
    verdict("demo", 1, "4b", "kept", "2026-01-02T10:00:00", slug="one", title="One “ü”", variant="full", seconds=60.0,
            segments=[[0.0, 60.0]], brief="3 clips", source="gate", proposal=PROPOSAL, **MADE_BY),
    verdict("demo", 3, "4b", "kept", "2026-01-02T10:00:00", slug="three", segments=[[200.0, 260.0]], **MADE_BY),
    verdict("demo", None, "4b", "kept", "2026-01-02T10:00:00", slug="no-number", segments=[[300.0, 330.0]], **MADE_BY),
    missed("demo", none=False, start=750.0, end=810.0, spans=[[750.0, 810.0]], note="the rant"),
    missed("demo", start=2000.0, end=None),
    verdict("demo", 1, "2nd", "kept", "2026-01-02T11:00:00", slug="another name", **MADE_BY),
    verdict("demo", 3, "2nd", "killed", "2026-01-02T11:00:00", title="Three", **MADE_BY),
    missed("demo", none=False, start=900.0, end=960.0, spans=[[750.0, 810.0], [900.0, 960.0]], note="the rant"),
    reason("demo", 2, "a weak hook"), reason("demo", 3, "off topic"), reason("demo", 2, "too long"),
    reason("demo", 1, "said of a kept clip"),
    {"type": "a kind of its own", "batch": "demo"},
    verdict("late", 1, "2nd", "kept", "2026-01-03T11:00:00", slug=""),
    verdict("late", 1, "4b", "kept", "2026-01-03T10:00:00", slug="late", segments=[[0.0, 30.0]],
            prompt_version="aaaaaaaaaaaa", source="repair"),
    verdict("late", 2, "4b", "maybe", None),
    missed("late", none=True),
    verdict("old", 6, "4b", "killed", "2025-12-01T09:00:00", slug="six", matched=False, source="seed"),
    verdict("old", 7, "4b", "kept", "2025-12-01T09:00:00", slug="seven", segments=[[0.0, 30.0]], **MADE_BY),
    missed("old", none=False, note="left out with its batch"),
    verdict(SECOND, 1, "2nd", "killed", None, slug="only", prompt_version="bbbbbbbbbbbb",
            model="a-model-with-a-name-longer-than-its-column"),
    missed("unseen", none=False, note="nobody judged it"),
]


def replay(batch: str, version: str | None, *clips: Row, **more: Any) -> Row:
    return {"v": 1, "batch": batch, "prompt_version": version, "model": "fable/max", "plan": {"clips": list(clips)}, **more}


REPLAYS: dict[str, object] = {
    "demo--bbbbbbbbbbbb--r1.json": replay(
        "demo", "bbbbbbbbbbbb", clip(1, "one-again", (2, 58)), clip(2, "two-again", (105, 158)),
        clip(3, "the-rant", (905, 955)), clip(4, "new", (1500, 1560.126)), clip(5, "no-segment"),
        clip(6, "near-the-time", (2030, 2050)), brief="3 clips", replayed_at="2026-02-01T10:00:00"),
    "demo--bbbbbbbbbbbb--r2.json": replay(
        "demo", "bbbbbbbbbbbb", clip(1, "one-and-some-of-two-with-a-name-longer-than-its-column", (0, 50), (100, 115)),
        clip(3, "the-rant", (900, 950)), brief=None, replayed_at="2026-02-02T10:00:00"),
    "demo--unknown--r1.json": {"batch": "demo", "plan": {"clips": [clip(1, "three-again", (200, 260)),
                                                                   clip(2, "too-far-from-the-time", (2030.5, 2050))]}},
    "late--bbbbbbbbbbbb--r1.json": replay("late", "bbbbbbbbbbbb", clip(1, "late-again", (0, 29))),
    "nowhere--bbbbbbbbbbbb--r1.json": replay("nowhere", "bbbbbbbbbbbb", clip(1, "of-no-batch-on-record", (0, 30))),
    # these four are no replay to score
    "demo--bbbbbbbbbbbb--r3.invalid.json": {"clips": [clip(1, "refused", (0, 60))]},
    "a-list.json": [1], "no-plan.json": {"batch": "demo", "plan": {}},
    "notes.txt": "x",
}
SCORES: list[Row] = [{"n": n} for n in range(32)]


def put_record(evals: FakeEvals, rows: list[Row]) -> None:
    evals.put("evals/clip-verdicts.jsonl", "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows))


def put_replays(evals: FakeEvals, replays: dict[str, object]) -> None:
    for name, found in replays.items():
        evals.put(f"evals/replays/{name}", json.dumps(found, ensure_ascii=False))


def put_all(evals: FakeEvals) -> None:
    """The record, the replays with a broken one among them, the saved scores, and demo's transcript."""
    put_record(evals, RECORD)
    put_replays(evals, REPLAYS)
    evals.put("evals/replays/broken.json", "not json")
    evals.put("evals/scores.jsonl", "not json\n" + "".join(json.dumps(row) + "\n" for row in SCORES))
    evals.put("evals/transcripts/demo/chunks_90s.txt", "[00:01.00] hi\n")
