"""cue_refusals.py: says why a script can't be cued yet (a part of cue_script.py; script.md, step 6).

One function per reason. Each raises `Refusal` with the words Mike reads, and cue_script.py stops there with nothing written.
"""
from pathlib import Path
from typing import Any

import script_common as SC
from presentation_script_types import Parsed, ScriptLine, Word


class Refusal(Exception):
    """The reason, and what to do first."""


def baked_file(inserts_path: str | Path | None) -> Path:
    """The inserts.json of a script with `[INSERT]` clips (../clip-insert/clip-insert.md): cue the AUGMENTED spine."""
    if not inserts_path or not Path(inserts_path).is_file():
        raise Refusal(f"the script has an `[INSERT]` line: run ../clip-insert/clip_insert.py bake first, then cue the "
                      f"<spine>+clips.mp4 and its words JSON it wrote (no {inserts_path})")
    return Path(inserts_path)


def check_same_files(ins_rec: dict[str, Any], words_path: str | Path, spine: str | Path | None) -> None:
    """The words and the spine must be the ones the clips are spliced into."""
    if Path(words_path).resolve() != Path(ins_rec["words"]).resolve():
        raise Refusal(f"the script has an `[INSERT]` line: cue the words JSON clip_insert.py wrote ({ins_rec['words']}), "
                      "not the original; the splice moved everything after it")
    if spine and Path(spine).resolve() != Path(ins_rec["spine"]).resolve():
        raise Refusal(f"the script has an `[INSERT]` line: cue the spine clip_insert.py wrote ({ins_rec['spine']})")


def check_lint_clean(parsed: Parsed) -> None:
    bad = [f"line {n}: {msg}" for n, msg in parsed["problems"]]
    bad += [f"line {e['n']}: not a `[SCREENSHARE]` line or a `[COVER]` line with words and a `[SHOW]` card" for e in parsed["lines"]
            if e["tag"] not in SC.SPOKEN_TAGS or not e["text"] or (e["tag"] == "COVER" and not e["card"])]
    if bad:
        raise Refusal("SCRIPT.md is not lint-clean (run lint_script.py first): " + "; ".join(bad[:5]))


def check_faces_have_a_spine(lines: list[ScriptLine], spine: str | Path | None) -> None:
    if any(e["tag"] == "FACE" for e in lines) and not spine:
        raise Refusal("the script has `[FACE]` lines: pass --spine, the face scenes are found in its picture")


def check_something_to_cue(words: list[Word], lines: list[ScriptLine]) -> None:
    if not words or not lines:
        raise Refusal("no words in the transcript" if not words else "no spoken lines in the script")
