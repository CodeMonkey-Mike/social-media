"""presentation_script_types.py: the shapes the scripted-presentation tools in this folder build and pass around (order
D1-8, ticket T1, 2026-12-21).

Types only: importing this module runs nothing but definitions. script_common.py, cue_script.py and the
modules it is cut into, lint_script.py and face_scenes.py import it for real. They are run as scripts from this folder, and
every script that imports them (../card-overlays/cover_runs.py, ../clip-insert/clip_insert.py,
../desilence/desilence_preset.py) puts this folder on sys.path first, so this module is found the same way they are. Its name
is unique in the repo on purpose: longform-edited has a `script_types` module of its own, and a process can load both folders.
The records of ../clip-insert/clip_insert_types.py (ScriptLine, Insert, Word) are the same records, written the same way.
"""
from pathlib import Path
from typing import Any, NotRequired, Protocol, TypedDict


class Card(TypedDict):
    """One row of SCRIPT.md's `## CARDS` table (script_common.parse, "cards")."""
    kind: str
    shows: str
    states: list[str]
    numbers: str
    n: int


class ScriptLine(TypedDict):
    """One spoken line of SCRIPT.md (script_common.parse, "lines"); a `[COVER]` line's card / state come from its
    `[SHOW]` line."""
    n: int
    tag: str | None
    card: str | None
    state: str | None
    text: str
    raw: str
    section: str | None
    face_circle: NotRequired[bool]          # True on a `[FACE CIRCLE]` line, absent on every other (its tag is COVER)


class Show(TypedDict):
    """One `[SHOW]` line and the script lines of the `[COVER]` lines it covers (script_common.parse, "shows")."""
    n: int
    card: str | None
    state: str | None
    text: str
    lines: list[int]


class Insert(TypedDict):
    """One `[INSERT]` line of SCRIPT.md (script_common.parse, "inserts"); `id` is None on a line that lint flags."""
    n: int
    id: str | None
    text: str
    after: int | None
    after_tag: str | None


class Parsed(TypedDict):
    """script_common.parse(): the whole SCRIPT.md, read into a structure."""
    settings: dict[str, str]
    cards: dict[str, Card]
    lines: list[ScriptLine]
    shows: list[Show]
    tagged: list[tuple[int, str, bool]]
    problems: list[tuple[int, str]]
    inserts: list[Insert]


class Word(TypedDict):
    """One transcript word (transcript_words.load_words)."""
    start: float
    end: float
    raw: str


class AlignHit(TypedDict):
    """script_aligner.align()'s match for one script line: the first and last script token (si_) and transcript token
    (ti_) of its best cluster, the share of its tokens matched, and its tokens left before / after the cluster."""
    si_f: int
    ti_f: int
    si_l: int
    ti_l: int
    score: float
    k_head: int
    k_tail: int


# One line of cues.json (cue_lines.cue_rows): made with five keys of the script line, then row.update() adds seven more
# (status, score, tIn, tOut, said_in, said_out, heard), and a MISSING line's times are None where a said line's are
# floats. A dict reshaped in place like that has no TypedDict without changing the code, so its values are Any.
CueRow = dict[str, Any]


class Adlib(TypedDict):
    """A stretch of transcript no script line covers (cues.json "adlibs")."""
    after_line: int | None
    tIn: float
    tOut: float
    text: str
    scene: str


class Mismatch(TypedDict):
    """A line whose numbers differ between the script and what he said (cues.json "number_mismatches")."""
    n: int
    kind: str
    script_only: list[str]
    heard_only: list[str]
    text: str
    heard: str
    tIn: float


class CueSegment(TypedDict):
    """One card window inside a cover run: consecutive `[COVER]` lines on the same card and state."""
    card: str | None
    state: str | None
    kind: str
    tIn: float
    tOut: float
    lines: list[int]


class CueRun(TypedDict):
    """One cover run of cues.json: consecutive `[COVER]` lines, rendered by cover_runs.py as one clip."""
    id: str
    tIn: float
    tOut: float
    lines: list[int]
    segments: list[CueSegment]


class FaceCircle(TypedDict):
    """One stretch with his webcam face in a circle over the cover: `[FACE CIRCLE]` lines back to back (cues.json
    "face_circles")."""
    tIn: float
    tOut: float
    lines: list[int]


class FaceCheck(TypedDict):
    """Whether one `[FACE]` line was said on the full-camera scene (cues.json "face_check")."""
    n: int
    said_in: float
    said_out: float
    on_face_s: float
    ok: bool


class CueCard(TypedDict):
    """A card of the CARDS table as cues.json records it."""
    kind: str
    states: list[str]


class Cues(TypedDict):
    """cues.json: the machine record cue_script.build() writes and cover_runs.py reads."""
    script: str
    words: str
    spine: str | None
    duration: float
    lead_s: float
    allow_missing: bool
    pins: dict[str, float]
    project: str | None
    extras: dict[str, bool | int]
    cards: dict[str, CueCard]
    inserts: list[dict[str, Any]]           # inserts.json's entries, as clip_insert.py bake wrote them (parsed JSON)
    lines: list[CueRow]
    adlibs: list[Adlib]
    number_mismatches: list[Mismatch]
    runs: list[CueRun]
    face_circles: list[FaceCircle]
    flags: list[str]
    face_windows: list[list[float]]
    face_check: list[FaceCheck]
    allow_face_mismatch: bool
    problems: list[str]
    machine: str


class ReframeModule(Protocol):
    """What face_scenes.measure() reads from ../../../longform-edited/scripts/measure_face_reframe.py. That module is
    loaded from its path, so the checker can't know its type: these are its own signatures, copied from it."""
    W: int
    H: int
    EYE_IN_BOX: float
    HAIR_ABOVE_BOX: float

    def face_box(self, png: Path) -> tuple[int, ...] | None: ...

    def active_area(self, png: Path) -> tuple[int, int, int, int] | None: ...

    def solve(self, cx: float, eye_y: float, head_top: float, area: tuple[float, float, float, float], eye_line: float,
              max_headroom: float, smin: float, smax: float) -> tuple[float, float, float, bool, dict[str, float]]: ...


class FaceScan(TypedDict):
    """One face window as face_scenes.measure() scanned it."""
    window: list[float]
    detections: int
    face_cx: float | None


class Reframe(TypedDict):
    """face_scenes.measure(): the one crop that centres his face in every face window, and how it was found."""
    crop: dict[str, int]
    out: list[int]
    scale: float
    centered: bool
    face_cx: float
    eye_y: float
    active_area: list[int]
    face_cx_spread: list[float] | None
    windows: list[FaceScan]
    previews: list[str]
    scale_needed_by: dict[str, float]


class FaceResult(TypedDict):
    """face_scenes.py's result (--json): the face windows, and the reframe once --measure finds a face."""
    video: str
    windows: list[list[float]]
    reframe: NotRequired[Reframe]


class LintScreenplay(Protocol):
    """What lint_script.py reads from ../../../longform-edited/skills/doc-reference/lint_screenplay.py. That module is
    loaded from its path, so the checker can't know its type: these are its own signatures, copied from it."""
    EMOJI: dict[str, str]
    EAR_PREFIX: str

    def lint(self, text: str, face_max: int | None = None, voice_clone: bool = False, recorded: bool = False,
             ear_rule: str | None = None) -> tuple[list[str], list[str], int, int]: ...
