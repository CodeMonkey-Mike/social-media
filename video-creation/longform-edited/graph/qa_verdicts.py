"""qa_verdicts.py: reads what visual-qa's verdicts say of an asset: which file each verdict is about, which id that file belongs
to, and what is wrong with it.

A verdict is one entry of a VISUAL-QA.json: {path, verdict, defects, fix}. Nothing here opens or moves a file. What happens to a
rejected one is rejected_assets.py's.
"""
from collections.abc import Sequence
from pathlib import Path
from typing import Any


def qa_stem(path: object) -> str:
    """The asset file stem a visual-qa verdict path names: a video is judged by its `<stem>.mid.png` frame, an image by
    itself (`<stem>.png`). Matching the raw name dropped image verdicts (only-18 short 2026-10-27: a Dell-logo FAIL was ignored)."""
    name = Path(str(path)).name
    return name[: -len(".mid.png")] if name.endswith(".mid.png") else Path(name).stem


def qa_names_id(stem: str, ident: str) -> bool:
    return stem == ident or stem.startswith(ident + "-") or stem.startswith(ident + "_")


def verdict_by_name(qa: dict[str, Any]) -> dict[str, str]:
    """{the name a verdict's path ends in: its verdict in capitals}, of a whole VISUAL-QA.json. A video is there by its stem, an
    image by its whole name. This is not qa_stem: `.mid.png` is taken out wherever it is in the name, and nothing else is."""
    return {Path(a.get("path", "")).name.replace(".mid.png", ""): str(a.get("verdict", "")).upper() for a in qa.get("assets", [])}


def qa_feedback(prev: dict[str, Any], todo: Sequence[dict[str, Any]]) -> str:
    """The prior visual-qa FAIL entries for the ids being rebuilt, as a fix list for the builder."""
    lines = []
    for e in todo:
        for name, a in prev.items():
            stem = qa_stem(name)
            if qa_names_id(stem, e["id"]) and str(a.get("verdict", "")).upper() != "PASS":
                lines.append(f"- {stem}: " + "; ".join(a.get("defects") or [])[:500] + f" -> FIX: {str(a.get('fix', ''))[:400]}")
    if not lines:
        return ""
    return ("\nYour EARLIER build of these ids FAILED visual-qa. The failing files were moved aside; rebuild them with these defects "
            "fixed (this is the whole point of the rebuild):\n" + "\n".join(lines))
