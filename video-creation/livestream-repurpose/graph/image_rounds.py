"""image_rounds.py: decides a short's next image round, or that none is left (cut from batch_graph.py, order D3-1).

It decides from values only: the image check's text, what is missing, where this run stands. clip_build.py reads the
disk for it, then carries out what it decides.
"""
from __future__ import annotations

import re
from pathlib import Path
from typing import Any, NamedTuple

from short_build_prompts import images_note

BROLL_QA_ROUNDS = 2


class Round(NamedTuple):
    """One more image round."""
    number: int
    remake: bool            # a fix round: the images that failed are made again, from rewritten prompts
    verdict: str | None     # the last image check's verdict in this run


class Settled(NamedTuple):
    """No image round is left to run: the short goes on to its build."""
    why: str                # for the log
    notes: str              # what the builder is told about the images, "" when there is nothing to tell


def qa_verdict(out: str) -> str | None:
    m = re.findall(r"^\W*VERDICT:\s*(PASS|FAIL)\b", out or "", flags=re.M | re.I)
    return m[-1].upper() if m else None


def first_round(items: list[dict[str, Any]], report: str | None, missing: list[str]) -> Round | Settled:
    """Where a short's first visit in this run goes on, from what the last run left on disk. `report`: the text of the
    image check's report, None when there is none."""
    if not items:
        return Settled("no images to make", "")
    if report is None or missing:
        return Round(1, remake=False, verdict=None)
    on_disk, done_rounds = qa_verdict(report), _round_of(report)
    if on_disk == "PASS":
        return Settled("passed on disk, skipped", "")
    if done_rounds >= BROLL_QA_ROUNDS:
        # A re-driven batch: this clip already used its image rounds (batch `ripping`, 2026-11-19:
        # clips 1, 6 and 7 ended FAIL after two rounds and their builders remapped). Do not
        # regenerate again; the builder gets the same note. Delete the report to force new rounds.
        return Settled(f"{done_rounds} rounds on disk, none left", images_note(on_disk, [], done_rounds))
    if on_disk == "FAIL" and done_rounds > 0:   # resume AT the fix round, no second look first
        return Round(done_rounds + 1, remake=True, verdict=None)
    return Round(1, remake=False, verdict=None)


def _round_of(report: str) -> int:
    """The round in the report's first line, 0 when it names none."""
    m = re.search(r"visual QA, round (\d+)", report.splitlines()[0] if report else "")
    return int(m.group(1)) if m else 0


def note_after_check(rnd: int, verdict: str | None, missing: list[str], remake: bool) -> str | None:
    """What the builder is told when a checked short goes on to its build, None when it goes back for another round.
    `remake`: the check failed, and its report says which images."""
    if verdict == "PASS" and not missing:
        return ""
    if (not remake and not missing) or rnd >= BROLL_QA_ROUNDS:
        # nothing to act on (never regenerate blind), or no rounds left: build, and the builder remaps
        return last_note(verdict, missing)
    return None


def last_note(verdict: str | None, missing: list[str]) -> str:
    """The builder's note when no other round follows. `missing`: the paths of the images that aren't there."""
    return images_note(verdict, [Path(f).name for f in missing], BROLL_QA_ROUNDS)
