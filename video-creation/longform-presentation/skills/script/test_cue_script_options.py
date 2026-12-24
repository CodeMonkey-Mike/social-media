"""Pins cue_script.py's command line while the script is cut into modules (Mike's order D3-1, roadmap D3): its help, where it
writes, the two shapes of the words JSON it reads, what it asks ffprobe and the face detection and in which order, and the pins
it keeps in cue-pins.json. It runs `cue_script.main()` on a made-up project with both questions replaced (fake_cue_script.py).

Run: python -m pytest -q -p no:cacheprovider video-creation/longform-presentation/skills/script/test_cue_script_options.py
"""
from __future__ import annotations

import difflib
import json
from pathlib import Path
from typing import Any

import pytest

from fake_cue_script import Demo, cover, face, share, show, spoken, windows

HELP = """\
usage: cue_script.py [-h] --words WORDS [--spine SPINE] [--out-dir OUT_DIR] [--allow-missing] [--allow-face-mismatch] [--inserts INSERTS] [--pin LINE=SECONDS] script

Cue a SCRIPT.md against the final spine's word timings.

positional arguments:
  script

options:
  -h, --help            show this help message and exit
  --words WORDS         the FINAL spine's <name>.medium-words.json
  --spine SPINE         the FINAL spine (for its duration; recorded for cover_runs.py)
  --out-dir OUT_DIR     default: <script folder>/overlays
  --allow-missing       Mike dropped the missing [COVER] lines on purpose: do not fail on them
  --allow-face-mismatch
                        Mike accepts a [FACE] line that is not on the full-camera scene: a flag, not a failure
  --inserts INSERTS     `[INSERT]` clips: <out-dir>/inserts.json from clip_insert.py bake (default); then --words / --spine are the <spine>+clips files it wrote
  --pin LINE=SECONDS    pin a script line's window start by hand (repeatable; saved in <out-dir>/cue-pins.json, re-applied every run)
"""


@pytest.fixture
def demo(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Demo:
    """Three lines, all said as written: 4 and 5 over the screen share, 6 under a card."""
    demo = Demo(tmp_path, monkeypatch)
    demo.script(share("Here is the first line."), share("And here comes another one."), cover("The card says it all."), show("map"))
    demo.said((1.0, "Here is the first line."), (4.0, "And here comes another one."), (8.0, "The card says it all."))
    return demo


# ---------------------------------------------------------------- the options


def test_the_help(demo: Demo) -> None:
    demo.monkeypatch.setenv("COLUMNS", "250")
    assert demo.main("--help") == 0
    assert "\n".join(demo.printed) + "\n" == HELP


def test_it_writes_to_overlays_beside_the_script(demo: Demo) -> None:
    demo.monkeypatch.chdir(demo.root.parent)
    assert demo.main(script="demo/SCRIPT.md") == 0
    assert sorted(p.name for p in demo.overlays.iterdir()) == ["CUE-REPORT.md", "cues.json"]
    assert demo.printed[0] == f"WROTE {demo.overlays.resolve() / 'cues.json'}"
    assert json.loads(demo.text("cues.json"))["script"] == str(demo.script_path.resolve())


def test_the_out_dir_is_made_and_named_as_given(demo: Demo) -> None:
    demo.monkeypatch.chdir(demo.root)
    assert demo.main("--out-dir", "take 2/cues", "--pin", "4=0.5") == 0
    assert sorted(p.name for p in (demo.root / "take 2" / "cues").iterdir()) == ["CUE-REPORT.md", "cue-pins.json", "cues.json"]
    assert demo.printed[:2] == [f"WROTE {Path('take 2/cues/cues.json')}", f"WROTE {Path('take 2/cues/CUE-REPORT.md')}"]
    assert not demo.overlays.exists()


# ---------------------------------------------------------------- the words


def test_both_shapes_of_the_words_json_read_the_same(demo: Demo) -> None:
    """{"segments": [...]} or the bare list; a word's text under "word" or "text"; an empty one left out; times as text."""
    first = demo.cues()
    words = spoken((1.0, "Here is the first line."), (4.0, "And here comes another one."), (8.0, "The card says it all."))
    other: list[dict[str, Any]] = [{"text": w["word"], "start": str(w["start"]), "end": w["end"]} for w in words]
    other.insert(3, {"word": "  ", "start": 1.9, "end": 1.95})
    demo.words_path.write_text(json.dumps([{"words": other[:4]}, {"id": 1}, {"words": other[4:]}]), encoding="utf-8")
    assert demo.cues() == first


def test_words_with_neither_shape_stop_it(demo: Demo) -> None:
    demo.words_path.write_text(json.dumps({"words": []}), encoding="utf-8")
    with pytest.raises(AttributeError):
        demo.main()
    demo.words_path.write_text(json.dumps([{"words": [{"word": "Here"}]}]), encoding="utf-8")
    with pytest.raises(KeyError):
        demo.main()


# ---------------------------------------------------------------- what is asked outside


def test_the_spines_length_is_asked_of_ffprobe_once(demo: Demo) -> None:
    demo.outside.length = "12.3456789\n"
    cues = demo.cues("--spine", str(demo.spine))
    assert demo.outside.commands == [["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(demo.spine)]]
    assert demo.outside.options == [{"capture_output": True, "text": True}]
    assert demo.outside.asked == ["length"]
    assert (cues["duration"], cues["spine"]) == (12.346, str(demo.spine.resolve()))
    assert windows(cues)[6] == (7.7, 12.346)


@pytest.mark.parametrize("length", ["", "N/A\n", "0.000000\n"])
def test_a_spine_with_no_length_ends_after_the_last_word(demo: Demo, length: str) -> None:
    demo.outside.length = length
    cues = demo.cues("--spine", str(demo.spine))
    assert (cues["duration"], windows(cues)[6]) == (10.25, (7.7, 10.25))


def test_nothing_is_asked_without_a_spine(demo: Demo) -> None:
    cues = demo.cues()
    assert (cues["duration"], cues["spine"], demo.outside.asked) == (10.25, None, [])


def test_the_order_of_the_questions(demo: Demo) -> None:
    """The words are aligned, then the length is asked, then, for a script with `[FACE]` lines, the face windows."""
    demo.script(face("Here is the first line."), share("And here comes another one."))
    demo.outside.faces = [(0.0, 3.5)]
    aligner = difflib.SequenceMatcher

    def aligned(*args: Any, **options: Any) -> object:
        demo.outside.asked.append("aligned")
        return aligner(*args, **options)
    demo.monkeypatch.setattr(difflib, "SequenceMatcher", aligned)
    assert demo.main("--spine", str(demo.spine)) == 0
    assert (demo.outside.asked, demo.outside.videos) == (["aligned", "length", "faces"], [str(demo.spine)])


# ---------------------------------------------------------------- the pins


def test_the_pins_are_kept_read_again_and_added_to(demo: Demo) -> None:
    assert windows(demo.cues("--pin", "5=3.5", "--pin", "6=7.25")) == {4: (0.7, 3.5), 5: (3.5, 7.25), 6: (7.25, 10.25)}
    assert demo.text("cue-pins.json") == '{\n "5": 3.5,\n "6": 7.25\n}\n'
    again = demo.cues()
    assert (windows(again)[5], again["pins"]) == ((3.5, 7.25), {"5": 3.5, "6": 7.25})
    assert [r["status"] for r in again["lines"]] == ["KEPT", "KEPT (pinned)", "KEPT (pinned)"]
    demo.main("--pin", "4=0.12345", "--pin", "05=3")
    assert demo.text("cue-pins.json") == '{\n "5": 3.0,\n "6": 7.25,\n "4": 0.12345\n}\n'
    assert windows(json.loads(demo.text("cues.json"))) == {4: (0.123, 3.0), 5: (3.0, 7.25), 6: (7.25, 10.25)}


def test_a_pin_written_by_hand(demo: Demo) -> None:
    """A key or a time Python reads as a number counts, a line the script doesn't have is left alone. The pins go to
    cue-pins.json with their letters escaped, to cues.json as they are; "(pinned)" goes by the line's own number."""
    pins = {"４": "0.5", " 5": 3.5, "99": 1}
    demo.write_json("cue-pins.json", pins)
    cues = demo.cues("--pin", "6=7.5")
    assert demo.text("cue-pins.json") == '{\n "\\uff14": "0.5",\n " 5": 3.5,\n "99": 1,\n "6": 7.5\n}\n'
    assert '\n  "４": "0.5",\n' in demo.text("cues.json")
    assert windows(cues) == {4: (0.5, 3.5), 5: (3.5, 7.5), 6: (7.5, 10.25)}
    assert [r["status"] for r in cues["lines"]] == ["KEPT", "KEPT", "KEPT (pinned)"]


def test_the_pin_file_is_left_as_it_is_when_no_pin_is_given(demo: Demo) -> None:
    demo.write_json("cue-pins.json", {"5": 3.5})
    assert windows(demo.cues())[5] == (3.5, 7.7)
    assert demo.text("cue-pins.json") == '{"5": 3.5}'


@pytest.mark.parametrize("pin", ["5", "5=", "x=1", "=1", "5=soon", "5.0=1"])
def test_a_pin_that_is_no_number_stops_it_before_anything_is_written(demo: Demo, pin: str) -> None:
    with pytest.raises(ValueError):
        demo.main("--pin", "4=0.5", "--pin", pin)
    assert (demo.overlays.exists(), demo.outside.asked) == (False, [])


def test_a_pin_file_with_a_bad_line_stops_it(demo: Demo) -> None:
    demo.write_json("cue-pins.json", {"five": 1})
    with pytest.raises(ValueError):
        demo.main()
    assert not (demo.overlays / "cues.json").exists()


# ---------------------------------------------------------------- the exit code


def test_it_passes_with_flags_and_fails_with_a_problem(demo: Demo) -> None:
    """A wrong number, a reworded line and an ad-lib never fail it; a card whose line was not said does."""
    demo.said((1.0, "Here is the 1st line."), (4.0, "And here comes a different one, right now folks, all of you."), (8.0, "The card says it all."))
    assert demo.main() == 0
    demo.said((1.0, "Here is the first line."), (4.0, "And here comes another one."))
    assert demo.main() == 1
    assert demo.printed[-1].startswith("SCRIPT-CUE FAIL lines=3 kept=2 changed=0 missing=1 ")
