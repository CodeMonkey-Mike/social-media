"""Pins, byte for byte, the brief the longform graph's whiteboard lane writes for the builder of a whiteboard beat, while
longform_graph.py is split into one module per stage (Mike's order D3-1, roadmap D3): what it takes from the row, which face
windows and which spoken words fall in the beat, and what a row that can't be read does. The lane around it is pinned in
test_whiteboard_lane.py, and its prompts in test_whiteboard_prompts.py.

The texts below are what longform_graph.py wrote before the split. A path inside the project is written «DATA.md», the folder of
the scenes in the Remotion repo «BEATS».

Nothing real runs, and the made-up project is in pytest's temp folder: whiteboard_samples.py has the stand-ins.

Run: python -m pytest -q -p no:cacheprovider video-creation/longform-edited/graph/test_whiteboard_brief.py
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import pytest

GRAPH = Path(__file__).resolve().parent
sys.path.insert(0, str(GRAPH))
from whiteboard_samples import Outside, Rendered, Row, row, run_lane, stand_in, without  # noqa: E402

FULL = """\
# WB1 whiteboard beat brief (drawn-video)

_Written by the longform graph's `assets` node from COVER-PLAN.json `whiteboards[]` (whiteboard-beat.md procedure step 2). Regenerated on every run: change COVER-PLAN.json, never this file._

- **Window on the FINAL spine:** in 50.000 s, out 70.000 s = 20.000 s = 600 frames at 30 fps. LOCAL time 0 = 50.000 s on the spine; every cue is local seconds.
- **Comp id:** `SampleWB1` -> `«BEATS»/SampleWB1.tsx` (FPS 30, DUR 600), registered in `Root.tsx` at 1920x1080, no audio.
- **Pen:** `neon-ink` · **Canvas:** 1920x1080 (longform-edited: the full frame).
- **Chapter:** CH2 · accent #ffd700 (warm gold) for the ONE highlight mark of the beat; the pen is otherwise unchanged
- **Fact source:** `«DATA.md»`. Numbers allowed on screen: 21, 19%.
- **Do not draw:** a logo ,  or a price
- **FACE interruptions inside the window:** 48.50-51.25 s (local -1.50-1.25): the clip keeps running under Mike's face, so draw nothing new there; the cover returns on the next word; 58.00-62.00 s (local 8.00-12.00): the clip keeps running under Mike's face, so draw nothing new there; the cover returns on the next word; 69.90-75.00 s (local 19.90-25.00): the clip keeps running under Mike's face, so draw nothing new there; the cover returns on the next word.
- **Screenplay line:** WHITEBOARD WB1: the vault

## The scene (what is drawn, in what order, the payoff)

A vault,  then the key.
The door opens.

## Draw-on cues the plan proposes (re-derive every time from the word timings below)

- {"at": "key", "draws": "a key ,  in gold", "local": 1.5}
- the door on "opens"
- 7

## The words in the window (verbatim)

> So the key opens the vault.

| local s | spine s | word |
|---|---|---|
| -0.05 | 49.95 | So |
| 0.40 | 50.40 | the |
| 1.50 | 51.50 | key |
| 9.00 | 59.00 | , opens |
| 12.00 | 62.00 |  |
| 20.05 | 70.05 | vault. |
"""

BARE = """\
# WB1 whiteboard beat brief (drawn-video)

_Written by the longform graph's `assets` node from COVER-PLAN.json `whiteboards[]` (whiteboard-beat.md procedure step 2). Regenerated on every run: change COVER-PLAN.json, never this file._

- **Window on the FINAL spine:** in 12.346 s, out 28.000 s = 15.654 s = 470 frames at 30 fps. LOCAL time 0 = 12.346 s on the spine; every cue is local seconds.
- **Comp id:** `SampleWB1` -> `«BEATS»/SampleWB1.tsx` (FPS 30, DUR 470), registered in `Root.tsx` at 1920x1080, no audio.
- **Pen:** `paper-pastel` · **Canvas:** 1920x1080 (longform-edited: the full frame).
- **Chapter:** ?
- **Fact source:** `«DATA.md»`. Numbers allowed on screen: NONE (labels are words only).
- **Do not draw:** (nothing named; still obey DATA.md do-not-air)
- **FACE interruptions inside the window:** none.
- **Screenplay line:** (see SCREENPLAY.md WHITEBOARD lines)

## The scene (what is drawn, in what order, the payoff)



## The words in the window (verbatim)

> 

| local s | spine s | word |
|---|---|---|
"""

FULL_ROW: Row = {
    "id": "WB1", "chapter": "CH2", "tIn": 50.0, "tOut": 70.0, "words": " So the key opens the vault.\n", "canvas": "1920x1080",
    "scene": "\nA vault\u2014 then the key.\nThe door opens.\n", "pen": "neon-ink", "comp": "SampleWB1", "numbers": [21, "19%"],
    "cues": [{"at": "key", "draws": "a key \u2014 in gold", "local": 1.5}, 'the door on "opens"', 7],
    "do_not_draw": "a logo \u2014 or a price", "screenplay": "WHITEBOARD WB1: the vault", "out": "assets/whiteboard/WB1.mp4"}
HIGHLIGHT = "for the ONE highlight mark of the beat; the pen is otherwise unchanged"
THEMES: Row = {"chapter_themes": {"CH1": {"accent": "#ff0000"}, "CH2": {"accent": "#ffd700", "accent_name": "warm gold"}}}
# the second, the third and the last but one are in the beat; the first ends where it begins, the last begins where it ends
WINDOWS = ("40.00 - 50.00", "48.50 - 51.25", "58 - 62", "69.9 - 75.00", "70.00 - 80.00")
SEGMENTS: list[Row] = [
    {"words": [{"start": 49.94, "word": " Not"}, {"start": 49.95, "word": " So"}, {"start": "50.4", "word": " the"}]},
    {"text": "a segment without words"}, {"words": None},
    {"words": [{"start": 51.5, "text": "key ", "end": 52}, {"word": "no start"}, {"start": 59, "word": "\u2014opens"},
               {"start": 62}, {"start": 70.05, "word": "vault.", "text": "never this"}, {"start": 70.06, "word": "Next"}]}]


@pytest.fixture(autouse=True)
def outside(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> Outside:
    return stand_in(monkeypatch, tmp_path)


def write_windows(project: Path, *windows: str) -> None:
    """AS-RECORDED.md with these in its FACE-windows table."""
    rows = "".join(f"| {n} | {window} | CH2 [FACE] |\n" for n, window in enumerate(windows, 1))
    text = f"## FACE windows\n| # | window | beat |\n|---|---|---|\n{rows}\nThe price \u2014 51.00 - 52.00\n"
    (project / "AS-RECORDED.md").write_text(text, encoding="utf-8")


def write_words(project: Path, words: object) -> Path:
    """The final spine's words, as Whisper leaves them."""
    path = project / "words.json"
    path.write_text(json.dumps(words), encoding="utf-8")
    return path


def brief_file(outside: Outside, wid: str = "WB1") -> Path:
    return outside.project / "assets" / "whiteboard" / f"{wid}.brief.md"


def expected(outside: Outside, text: str) -> bytes:
    """A text of this file as it is on the disk."""
    text = text.replace("«BEATS»", outside.beats.as_posix())
    return re.sub("«(.+?)»", lambda path: str(outside.project / path[1]), text).encode()


def line(outside: Outside, start: str) -> str:
    """What the brief on the disk says after `start`, on its one line that begins with it."""
    (found,) = [ln for ln in brief_file(outside).read_text(encoding="utf-8").splitlines() if ln.startswith(start)]
    return found.removeprefix(start)


# ── the whole brief ─────────────────────────────────────────────────────────────────────────────────────────────────
def test_a_beat_with_everything_in_its_row(outside: Outside) -> None:
    write_windows(outside.project, *WINDOWS)
    words = write_words(outside.project, {"segments": SEGMENTS})
    assert run_lane(outside, FULL_ROW, words=words, plan=THEMES) == []
    assert brief_file(outside).read_bytes() == expected(outside, FULL)


def test_a_beat_with_no_more_than_it_needs(outside: Outside) -> None:
    """There is no AS-RECORDED.md and no words file either, and DATA.md is named all the same."""
    outside.renders = [Rendered("470\n")]
    assert run_lane(outside, without(row(t_in="12.3456", t_out=28), "words", "scene")) == []
    assert brief_file(outside).read_bytes() == expected(outside, BARE)


def test_it_is_written_again_on_every_run(outside: Outside) -> None:
    """For a beat that needs neither its builder nor visual-qa too."""
    assert run_lane(outside, row()) == []
    first = brief_file(outside).read_bytes()
    brief_file(outside).write_text("changed by hand", encoding="utf-8")
    outside.asked.clear()
    assert run_lane(outside, row()) == []
    assert outside.asked == ["render WB1.mp4", "frames of WB1.mp4"]
    assert brief_file(outside).read_bytes() == first


# ── its parts ───────────────────────────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize(("chapter", "themes", "said"), [
    ("CH2", None, "CH2"), ("CH3", {"CH2": {"accent": "red"}}, "CH3"), ("CH1", {"CH1": None}, "CH1"), (None, {"None": {"accent": "red"}}, "?"),
    (2, {"2": {"accent": "", "accent_name": "gold"}}, "2"), ("CH1", {"CH1": {"accent": "red"}}, f"CH1 · accent red () {HIGHLIGHT}"),
    ("", {"": {"accent": "red", "accent_name": None}}, f"? · accent red (None) {HIGHLIGHT}")])
def test_the_accent_of_its_chapter(outside: Outside, chapter: object, themes: Row | None, said: str) -> None:
    run_lane(outside, row(chapter=chapter), plan={"chapter_themes": themes})
    assert line(outside, "- **Chapter:** ") == said


@pytest.mark.parametrize(("numbers", "said"), [([], "NONE (labels are words only)."), (None, "NONE (labels are words only)."),
                                               ([0], "0."), (["$2.53B", 3.0], "$2.53B, 3.0."), ("42", "4, 2.")])
def test_the_numbers_it_allows(outside: Outside, numbers: object, said: str) -> None:
    run_lane(outside, row(numbers=numbers))
    assert line(outside, "- **Fact source:** ") == f"`{outside.project / 'DATA.md'}`. Numbers allowed on screen: {said}"


@pytest.mark.parametrize("cues", [[], None, "", {}])
def test_a_beat_without_cues_has_no_section_for_them(outside: Outside, cues: object) -> None:
    run_lane(outside, row(cues=cues))
    text = brief_file(outside).read_text(encoding="utf-8")
    assert "a box, then an arrow\n\n## The words in the window (verbatim)\n\n> so it moves\n\n|" in text


@pytest.mark.parametrize("windows", [("0.00 - 49.99", "70.01 - 90.00"), ("58.00 to 62.00",), ("fifty - 62",)])
def test_a_beat_mike_isnt_visible_in(outside: Outside, windows: tuple[str, ...]) -> None:
    write_windows(outside.project, *windows)
    run_lane(outside, row())
    assert line(outside, "- **FACE interruptions inside the window:** ") == "none."


def test_the_windows_are_the_tables_in_a_mixed_video_too(outside: Outside) -> None:
    """As it is today: the kinds aren't asked for, so a mixed video whose kinds can't be read has its brief all the same."""
    write_windows(outside.project, "58.00 - 62.00")
    (outside.project / "GRAPH-PROGRESS.json").write_text('{"settings": {"face_mode": "mixed"}}', encoding="utf-8")
    assert run_lane(outside, row()) == []
    assert line(outside, "- **FACE interruptions inside the window:** ").startswith("58.00-62.00 s (local 8.00-12.00): the clip")


@pytest.mark.parametrize("words", [b"", b"\xff", b"[]", b'{"segments": []}', b"{}"])
def test_a_words_file_without_a_word(outside: Outside, words: bytes) -> None:
    path = outside.project / "words.json"
    path.write_bytes(words)
    assert run_lane(outside, row(), words=path) == []
    assert run_lane(outside, row(), words=outside.project / "not-there.json") == []
    assert brief_file(outside).read_text(encoding="utf-8").endswith("\n| local s | spine s | word |\n|---|---|---|\n")


# ── what can't be read ──────────────────────────────────────────────────────────────────────────────────────────────
def test_a_row_without_a_comp_stops_before_its_folder_is_made(outside: Outside) -> None:
    with pytest.raises(KeyError, match="comp"):
        run_lane(outside, without(row(), "comp"))
    assert not list(outside.project.iterdir())


@pytest.mark.parametrize(("the_row", "error"), [
    (without(row(), "id"), KeyError), (without(row(), "tIn"), KeyError), (row(t_out=None), TypeError), (row(t_in="at 50"), ValueError)])
def test_a_row_without_a_window_stops_before_the_briefs_folder(outside: Outside, the_row: Row, error: type[Exception]) -> None:
    with pytest.raises(error):
        run_lane(outside, the_row)
    assert outside.qa_dir(str(the_row.get("id"))).is_dir() and not (outside.project / "assets").exists()


@pytest.mark.parametrize(("the_row", "plan", "segments", "error"), [
    (without(row(), "pen"), {}, [], KeyError), (row(comp=7), {}, [], TypeError), (row(numbers=5), {}, [], TypeError),
    (row(cues=5), {}, [], TypeError), (row(), {"chapter_themes": [1]}, [], AttributeError),
    (row(), {}, None, TypeError), (row(), {}, ["words"], AttributeError), (row(), {}, [{"words": [{"start": None}]}], TypeError),
    (row(), {}, [{"words": [{"start": "soon"}]}], ValueError),
    (without(row(), "pen"), {}, None, KeyError)])   # the row's fault first, then the words'
def test_a_row_or_words_that_stop_the_lane_before_the_brief(outside: Outside, the_row: Row, plan: Row, segments: object,
                                                            error: type[Exception]) -> None:
    words = write_words(outside.project, {"segments": segments})
    with pytest.raises(error):
        run_lane(outside, the_row, words=words, plan=plan)
    assert not list((outside.project / "assets" / "whiteboard").iterdir()) and outside.asked == []


def test_an_as_recorded_that_cant_be_read_stops_it_too(outside: Outside) -> None:
    (outside.project / "AS-RECORDED.md").write_bytes(b"| 1 | 50.00 - 52.00 | caf\xe9 |")
    with pytest.raises(UnicodeDecodeError):
        run_lane(outside, without(row(), "pen"))   # it is read before the row's pen is
    assert not list((outside.project / "assets" / "whiteboard").iterdir()) and outside.asked == []
