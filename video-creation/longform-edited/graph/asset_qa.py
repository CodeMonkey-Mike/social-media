"""asset_qa.py: has visual-qa judge every asset file of a video that has no PASS yet.

files_shown() says what there is to judge, and judge_files() sends the agent and keeps its verdicts.

What comes from `common` is read off the module when it is needed (`C.spawn_agent(...)`), never copied into a name here: the
checks and the tests put their stand-ins on `common`, and a copy would miss them (test_common_faked_names.py).
"""
import json
from collections.abc import Iterable, Mapping, Sequence
from pathlib import Path
from typing import NamedTuple, Optional

import common as C
from asset_expectations import Expectation
from asset_files import VIDEO_EXT, asset_files
from asset_qa_prompt import asset_qa_prompt, file_line
from asset_verdicts import Verdict, passed, round_record
from container_look import container_theme_prompt
from longform_state import LongformState
from middle_frame import mid_frame


class Shown(NamedTuple):
    """One asset file, with what visual-qa is shown of it: a clip's middle frame, or the file itself."""
    expected: Expectation
    file: Path
    shown: Path


def _what_is_shown(f: Path, frames: Path) -> Path:
    if f.suffix.lower() not in VIDEO_EXT:
        return f
    return mid_frame(f, frames / f"{f.stem}.mid.png") or f


def files_shown(proj: Path, exp: Iterable[Expectation]) -> list[Shown]:
    """Every file of these assets. The frame of each clip is taken anew."""
    frames = proj / "_previews" / "qa" / "assets"
    return [Shown(e, f, _what_is_shown(f, frames)) for e in exp for f in asset_files(proj, e)]


def _passed_before(shown: Path, last: Mapping[str, Verdict]) -> bool:
    return shown.name in last and passed(last[shown.name])


# ── visual-qa: every file without a prior PASS (video slots contribute a mid frame); PASSes carry over ──
def judge_files(state: LongformState, node: str, proj: Path, files: Sequence[Shown], last: Mapping[str, Verdict],
                qa_file: Path) -> Optional[C.NodeUpdate]:
    """Leaves a verdict on every file in `qa_file`. None, or the node's halt when visual-qa gave no usable answer."""
    carried = [last[s.shown.name] for s in files if _passed_before(s.shown, last)]
    lines = [file_line(s.shown, s.expected) for s in files if not _passed_before(s.shown, last)]
    if not lines:
        print(f"[longform] {node}: every file already carries a visual-qa PASS", flush=True)
        return None
    print(f"[longform] {node}: visual-qa on {len(lines)} file(s) ({len(carried)} prior PASS carried over)", flush=True)
    new_dest = proj / "assets" / "VISUAL-QA.new.json"
    new_dest.unlink(missing_ok=True)
    prompt = asset_qa_prompt(proj, container_theme_prompt(proj), lines, new_dest)
    rc, out = C.spawn_agent(state, node, "visual-qa", prompt, f"agent-assets-visual-qa-{proj.name}.log")
    if not C.persist_agent_json(out, new_dest, want_key="assets"):
        return C.fail_node(state, node, f"visual-qa returned no usable verdict JSON (rc {rc})", out)
    fresh = json.loads(new_dest.read_text(encoding="utf-8")).get("assets", [])
    C.write_json_atomic(qa_file, round_record(carried, fresh))
    new_dest.unlink(missing_ok=True)
    return None
