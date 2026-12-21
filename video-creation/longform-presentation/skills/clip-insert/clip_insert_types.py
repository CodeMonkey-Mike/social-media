"""clip_insert_types.py: the shapes clip_insert.py reads from ../script (order D1-8, ticket T2, 2026-12-21).

Types only: importing this module runs nothing but definitions. clip_insert.py imports it for real; it is run as a
script from this folder, so this folder is first on sys.path when it loads. The type checker can't follow
clip_insert.py's imports of ../script/script_common.py and ../script/cue_script.py (each skill folder is its own
environment), so the parts of their results clip_insert.py reads are written out here, from those two files.
"""
from typing import TypedDict


class ScriptLine(TypedDict):
    """One spoken line of SCRIPT.md (script_common.parse, "lines")."""
    n: int
    tag: str | None
    card: str | None
    state: str | None
    text: str
    raw: str
    section: str | None


class Insert(TypedDict):
    """One `[INSERT]` line of SCRIPT.md (script_common.parse, "inserts"); `id` is None on a line that lint flags."""
    n: int
    id: str | None
    text: str
    after: int | None
    after_tag: str | None


class ParsedScript(TypedDict):
    """The two keys of script_common.parse's result that clip_insert.py reads (it returns five more)."""
    lines: list[ScriptLine]
    inserts: list[Insert]


class Word(TypedDict):
    """One transcript word (cue_script.load_words)."""
    start: float
    end: float
    raw: str
