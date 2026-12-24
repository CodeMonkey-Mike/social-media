"""cover_plan_samples.py: makes the made-up cover plans the tests of the cover plan's checks work on.

A clean plan for each face mode, every kind of row in it, and `changed()`, which breaks one in named places. Only tests
import this module: no graph does, and nothing here reads or writes a file.
"""
from collections.abc import Mapping, Sequence
from typing import Any, Final

Plan = dict[str, Any]
Changes = Mapping[str, object]   # {path: value}, as changed() reads them

GONE: Final = object()   # as a value of changed(): the key or the row is taken out

DURATION = 120.0
CARD_PAUSE = 1.5
# the visible windows: at the start, in the middle of the whiteboard beat WB1, and at the end
FACES = [(0.0, 10.0), (58.0, 62.0), (100.0, 120.0)]
KINDS = ("face", "screenshare", "screenshare")   # theirs in a mixed video
RUNTIME = DURATION + 8.5 + CARD_PAUSE            # the spine, the clip and one title card: 130 s
ON_SCREEN = 46.0                                 # seconds of whiteboard in the cover rows of a clean plan

_BEATS = (
    (10.0, 10.0, "title", "title-card-ch1"), (10.0, 16.0, "receipt", "R1"), (16.0, 20.0, "envato-video", "BR-4"),
    (20.0, 24.0, "chatgpt-image", "IMG-2"), (24.0, 24.0, "clip-insert", "CLIP-1"), (24.0, 30.0, "container", "C1"),
    (30.0, 34.0, "diagram", "D1"), (34.0, 38.0, "timeline", "T1"), (38.0, 42.0, "animated-chart", "A1"),
    (42.0, 46.0, "real-chart", "C2"), (46.0, 50.0, "card", "C3"), (50.0, 58.0, "whiteboard", "WB1"),
    (62.0, 70.0, "whiteboard", "WB1"), (70.0, 100.0, "whiteboard", "WB2"))
WB1_FIRST, WB1_LAST, WB2_ROW = 11, 12, 13   # the places of the whiteboard rows in cover_beats


def _whiteboard(wid: str, t_in: float, t_out: float) -> Plan:
    return {"id": wid, "tIn": t_in, "tOut": t_out, "words": "so it moves", "scene": "a box, then an arrow",
            "pen": "paper-pastel", "canvas": "1920x1080", "comp": f"Sample{wid}", "out": f"assets/whiteboard/{wid}.mp4"}


def _deck_rows() -> list[Plan]:
    """`face_body` rows for every window: two in the first, WB1 itself in the second, one in the last."""
    return [{"id": "FB1", "tIn": 0.0, "tOut": 6.0, "cover_type": "container", "asset": "C1", "canvas": "1464x1080"},
            {"id": "FB2", "tIn": 6.0, "tOut": 10.0, "cover_type": "receipt", "asset": "R1"},
            {"id": "FB3", "tIn": 58.0, "tOut": 62.0, "cover_type": "whiteboard", "asset": "WB1", "from": 8.0},
            {"id": "FB4", "tIn": 100.0, "tOut": 120.0, "cover_type": "card", "asset": "C3"}]


def gated() -> Plan:
    """A clean plan for FACE MODE = gated, with a clip insert, two whiteboard beats and a chapter theme."""
    return {
        "cover_beats": [{"tIn": a, "tOut": z, "cover_type": kind, "asset": asset} for a, z, kind, asset in _BEATS],
        "receipts": [{"id": "R1"}], "containers": [{"id": i} for i in ("C1", "C2", "C3", "D1", "T1", "A1")],
        "envato_list": [{"n": 1, "query": "a clock"}, {"n": 4, "query": "reuse assets/vid/BR-4-clock.mp4"}],
        "chatgpt_list": [{"n": 1, "reference": "schedule-tweets/images/reference/btc.png"},
                         {"n": 2, "reference": "none exists (generic approved)", "reuses": "assets/img/IMG-2-door.png"}],
        "budget": {"envato_used": 2, "envato_video_max": 3, "chatgpt_used": 2, "chatgpt_image_max": 3},
        "budget_check": "2 of 3, 2 of 3",
        "clip_inserts": [{"id": "CLIP-1", "source": "https://example.com/talk", "caption": "A talk, 2024",
                          "splice_at": 24.0, "seconds": 8.5}],
        "whiteboards": [_whiteboard("WB1", 50.0, 70.0), _whiteboard("WB2", 70.0, 100.0)],
        "chapter_themes": {"CH1": {"accent": "#ffd700", "image_style": "house"}}}


def screenshare() -> Plan:
    """A clean plan for FACE MODE = screenshare: every window has its deck area filled."""
    return {**gated(), "face_body": _deck_rows()}


def mixed() -> Plan:
    """A clean plan for FACE MODE = mixed: the first window is a gated face, the other two are screen shares."""
    windows = [{"n": n, "tIn": a, "tOut": z, "kind": kind} for n, ((a, z), kind) in enumerate(zip(FACES, KINDS), 1)]
    return {**gated(), "face_body": _deck_rows()[2:], "visible_windows": windows}


CLEAN = {"gated": gated, "screenshare": screenshare, "mixed": mixed}   # by face mode


def bare() -> Plan:
    """The smallest clean plan: one container over the whole spine, for a video without a visible window."""
    return {"cover_beats": [{"tIn": 0.0, "tOut": DURATION, "cover_type": "container", "asset": "C1"}],
            "receipts": [], "containers": [{"id": "C1"}], "envato_list": [], "chatgpt_list": [], "budget": {},
            "budget_check": "", "clip_inserts": [], "clip_inserts_note": "nobody says it on film"}


def _key(at: Any, step: str) -> Any:
    """One step of a path as the place it is at takes it: a row's number in a list, a key in an object."""
    return int(step) if isinstance(at, list) else step


def _change(plan: Plan, way: Sequence[str], value: object) -> None:
    at: Any = plan
    *inside, last = way
    for step in inside:
        at = at[_key(at, step)]
    if last == "+":
        at.append(value)
    elif value is GONE:
        del at[_key(at, last)]
    else:
        at[_key(at, last)] = value


def changed(plan: Plan, changes: Changes) -> Plan:
    """The plan with each value put at its path, in order: "cover_beats/2/tIn" is that key of the third row, and
    "receipts/+" adds a row at the end."""
    for path, value in changes.items():
        _change(plan, path.split("/"), value)
    return plan
