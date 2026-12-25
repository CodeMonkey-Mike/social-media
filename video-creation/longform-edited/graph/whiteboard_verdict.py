"""whiteboard_verdict.py: gets visual-qa's verdict on the stills of a whiteboard beat: the kept one, or a new one.

A verdict is one VISUAL-QA.json in the beat's QA folder: {comp_sha, pass, defects, assets, at}. It speaks of the scene it was
given on, and `comp_sha` says which that was.
"""
import json
from collections.abc import Iterable, Sequence
from pathlib import Path
from typing import Any, Optional

import common as C
from longform_state import LongformState
from whiteboard_prompts import stills_prompt

Verdict = dict[str, Any]


def kept_verdict(qa_dir: Path, sha: str) -> Optional[Verdict]:
    """The verdict on the disk, when it was given on the scene as it is now. One that can't be read is none."""
    try:
        v = json.loads((qa_dir / "VISUAL-QA.json").read_text(encoding="utf-8"))
        return v if v.get("comp_sha") == sha else None
    except Exception:
        return None


def _defects(stills: Sequence[Path], got: Iterable[dict[str, Any]]) -> list[str]:
    """One line for each still that didn't pass. `got` has visual-qa's entries: {path, verdict, defects, fix}."""
    by = {Path(str(x.get("path", ""))).name: x for x in got}
    defects: list[str] = []
    for s in stills:
        v = by.get(s.name)
        if v is None:
            defects.append(f"{s.name}: never opened by visual-qa")
        elif str(v.get("verdict", "")).upper() != "PASS":
            defects.append(f"{s.name}: " + "; ".join(v.get("defects") or [])[:400] + f" -> FIX: {str(v.get('fix', ''))[:300]}")
    return defects


def judge_stills(state: LongformState, node: str, proj: Path, row: dict[str, Any], stills: Sequence[Path], qa_dir: Path,
                 sha: Optional[str]) -> Verdict:
    """visual-qa on the builder's stills BEFORE the render (cheap); the verdict is kept with the comp file's hash so an
    unchanged comp is never re-judged and a changed one always is."""
    new_dest = qa_dir / "VISUAL-QA.new.json"
    new_dest.unlink(missing_ok=True)
    rc, out = C.spawn_agent(state, node, "visual-qa", stills_prompt(proj, row, stills, new_dest),
                            f"agent-assets-wb-qa-{row['id']}-{proj.name}.log")
    if not C.persist_agent_json(out, new_dest, want_key="assets"):
        return {"comp_sha": sha, "pass": False, "defects": [f"visual-qa returned no usable verdict (rc {rc})"], "assets": []}
    got = json.loads(new_dest.read_text(encoding="utf-8")).get("assets", [])
    new_dest.unlink(missing_ok=True)
    defects = _defects(stills, got)
    verdict = {"comp_sha": sha, "pass": not defects, "defects": defects, "assets": got, "at": C.now_iso()}
    C.write_json_atomic(qa_dir / "VISUAL-QA.json", verdict)
    return verdict
