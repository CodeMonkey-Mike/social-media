"""asset_verdicts.py: keeps visual-qa's verdicts on a video's assets, from round to round.

They are in assets/VISUAL-QA.json: {assets, summary, must_fix}. A file with a PASS there isn't judged again. qa_verdicts.py says
which asset a verdict is about.
"""
import json
from collections.abc import Iterable, Sequence, Set
from pathlib import Path
from typing import Any

Verdict = dict[str, Any]   # {path, verdict, defects, fix}, as visual-qa wrote it


def passed(verdict: Verdict) -> bool:
    return str(verdict.get("verdict", "")).upper() == "PASS"


def by_name(entries: Iterable[Verdict]) -> dict[str, Verdict]:
    """{the name of the file it was given on: the verdict}. Of two on one name the last counts."""
    return {Path(a.get("path", "")).name: a for a in entries}


def last_verdicts(qa_file: Path) -> dict[str, Verdict]:
    """The verdicts of the last round, by name. A file that can't be read has none."""
    if not qa_file.is_file():
        return {}
    try:
        return by_name(json.loads(qa_file.read_text(encoding="utf-8")).get("assets", []))
    except Exception:
        return {}


def round_record(carried: Sequence[Verdict], fresh: Sequence[Verdict]) -> dict[str, object]:
    """What is kept of a round: the PASSes `carried` over from the last one, and visual-qa's `fresh` verdicts."""
    # one entry per file; a fresh verdict (the newest look, even on a file QA re-checked unasked) wins over a carried one
    merged = list({**by_name(carried), **by_name(fresh)}.values())
    failed = [a for a in merged if not passed(a)]
    return {"assets": merged,
            "summary": {"checked": len(merged), "passed": len(merged) - len(failed), "failed": len(failed),
                        "carried_over": len(carried), "fresh": len(fresh)},
            "must_fix": [a.get("path") for a in failed]}


def fails_among(entries: Iterable[Verdict], names: Set[str]) -> list[Verdict]:
    """Every verdict but a PASS that was given on a file with one of these names."""
    return [a for a in entries if not passed(a) and Path(str(a.get("path", ""))).name in names]
