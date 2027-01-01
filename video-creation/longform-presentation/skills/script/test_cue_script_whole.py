"""Pins one rich script and one bare one whole while cue_script.py is cut into modules (Mike's order D3-1, roadmap D3): the
cues.json, the CUE-REPORT.md and the printed lines, letter for letter. The rich script fills every section: numbers said
differently, left out and added, lines he left out, reworded, pinned, ad-libs under every kind of scene, a clip spliced in,
three runs, flags and both kinds of FAIL. The bare script's sections all say none. It runs `cue_script.main()` on a made-up
project with ffprobe and the face detection replaced (fake_cue_script.py).

Run: python -m pytest -q -p no:cacheprovider video-creation/longform-presentation/skills/script/test_cue_script_whole.py
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest

from fake_cue_script import Demo, clip, share

SCRIPT = """\
# Demo: THE SCRIPT

| Setting | Value |
|---|---|
| project | demo |
| short | 45 s |
| yt post | on |

## CARDS

| id | kind | shows | states | numbers |
|---|---|---|---|---|
| price | card | THE PRICE | low, high | 170 thousand |
| flow | animated-chart | THE FLOW | | |
| `map` | chart-still | THE MAP | | |

## CH1 - THE PRICE

👤 `[FACE]` Welcome back, today we look at one coin and its price.
🗣️ `[COVER]` The coin fell to 170 thousand dollars in March (slowly).
🗣️ `[COVER]` Nobody wanted to buy it there.
🎬 `[SHOW]` price.low: the low lights
🗣️ `[COVER]` Then the café down the street started taking it — for coffee.
🎬 `[SHOW]` price.high: the high lights
🖥️ `[SCREENSHARE]` Look here.
🗣️ `[COVER]` The money goes in on the left side, and it comes out in 3 places.
🎬 `[SHOW]` flow: the flow draws on
🗣️ `[COVER]` Zoom in.
🎬 `[SHOW]` map: the map

## CH2 - THE CLIPS

🖥️ `[SCREENSHARE]` Listen to what everybody said about it.
🎞️ `[INSERT]` CLIP-MONTAGE: two clips
🗣️ `[COVER]` They were all early, and the price kept on falling for 2 years.
🗣️ `[COVER]` Then it came back.
🎬 `[SHOW]` price.low: the low again
👤 `[FACE]` That is why I never buy the news.
🖥️ `[SCREENSHARE]` Here is the page with the numbers.
👤 `[FACE]` Tell me what you think about it below.
🖥️ `[SCREENSHARE]` See you in the next video.
"""
SAID = [(0.2, "Okay, are we rolling now?"),
        (4.0, "Welcome back, today we look at one coin and its price."),
        (9.0, "And yes, I own some of it."),
        (13.0, "The coin fell to 170 million dollars in March."),
        (17.6, "Then the café down the street began taking it — for coffee."),
        (23.0, "It was the best one in town, honestly."),
        (26.6, "Look here."),
        (27.8, "The money goes in on the left, and later out in 5 places."),
        (33.0, "I drew that one by hand."),
        (35.5, "Zoom in."),
        (36.25, "Listen to what 4 people said about it."),
        (46.0, "They were all early, and the price kept on falling for years."),
        (51.0, "Then it came back."),
        (53.0, "That is why I never buy the news."),
        (56.5, "This one is the table."),
        (59.0, "See you in the next video."),
        (61.6, "And do not forget to subscribe.")]
MACHINE = "SCRIPT-CUE FAIL lines=14 kept=10 changed=2 missing=2 adlibs=6 number_mismatches=2 runs=3 faces=3"
PRINTED = [
    "  NUMBER (different)  script line 20 at 0:13.00: script ['170 thousand'] | said ['170 million']",
    "  NUMBER (different)  script line 26 at 0:27.80: script ['3'] | said ['5']",
    "  NUMBER (added)  script line 33 at 0:36.25: script - | said ['4']",
    "  NUMBER (left out)  script line 35 at 0:46.00: script ['2'] | said -",
    "  MISSING script line 21 (COVER): Nobody wanted to buy it there.",
    "  MISSING script line 40 (FACE): Tell me what you think about it below.",
]
FLAGS = [
    "script line 25: a `[SCREENSHARE]` scene of 1.20 s between covers (the covers fade out and straight back in; consider making it a cover line)",
    "run-02: card map is up for only 0.90 s (script line 28)",
    "a full-camera window 0:39.00 to 0:39.50 (0.50 s) holds no `[FACE]` line (a cover hides it; under a screen-share line it plays, his face centred)",
    "a full-camera window 0:53.40 to 0:55.50 (2.10 s) holds no `[FACE]` line (a cover hides it; under a screen-share line it plays, his face centred)",
    "script line 40 is a `[FACE]` line he did not say",
]
PROBLEMS = [
    "1 `[COVER]` line(s) were not said and have no window (script lines 21): read them in CUE-REPORT.md; if Mike dropped them on purpose re-run with --allow-missing, otherwise fix the script line or the transcript match",
    "script line 38 is a `[FACE]` line, but only 2.10 s of its 3.10 s (0:53.00 to 0:56.10) is on the full-camera scene (OBS not switched, or switched late): re-record it, retag it, or re-run with --allow-face-mismatch",
]
ROW = ("n", "tag", "card", "state", "text", "status", "score", "tIn", "tOut", "said_in", "said_out", "heard")
ROWS: list[tuple[Any, ...]] = [
    (19, "FACE", None, None, "Welcome back, today we look at one coin and its price.", "KEPT", 1.0, 3.7, 12.7, 4.0, 8.3, "Welcome back, today we look at one coin and its price."),
    (20, "COVER", "price", "low", "The coin fell to 170 thousand dollars in March .", "KEPT", 0.889, 12.7, 17.3, 13.0, 16.5, "The coin fell to 170 million dollars in March."),
    (21, "COVER", "price", "low", "Nobody wanted to buy it there.", "MISSING", 0.0, None, None, None, None, ""),
    (23, "COVER", "price", "high", "Then the café down the street started taking it — for coffee.", "KEPT", 0.909, 17.3, 26.3, 17.6, 22.3, "Then the café down the street began taking it — for coffee."),
    (25, "SCREENSHARE", None, None, "Look here.", "KEPT", 1.0, 26.3, 27.5, 26.6, 27.3, "Look here."),
    (26, "COVER", "flow", None, "The money goes in on the left side, and it comes out in 3 places.", "CHANGED", 0.733, 27.5, 35.3, 27.8, 32.9, "The money goes in on the left, and later out in 5 places."),
    (28, "COVER", "map", None, "Zoom in.", "KEPT", 1.0, 35.3, 36.2, 35.5, 36.2, "Zoom in."),
    (33, "SCREENSHARE", None, None, "Listen to what everybody said about it.", "KEPT", 0.857, 36.2, 39.5, 36.25, 39.35, "Listen to what 4 people said about it."),
    (35, "COVER", "price", "low", "They were all early, and the price kept on falling for 2 years.", "KEPT", 0.923, 45.8, 50.7, 46.0, 50.7, "They were all early, and the price kept on falling for years."),
    (36, "COVER", "price", "low", "Then it came back.", "KEPT", 1.0, 50.7, 52.5, 51.0, 52.5, "Then it came back."),
    (38, "FACE", None, None, "That is why I never buy the news.", "KEPT (pinned)", 1.0, 52.5, 56.2, 53.0, 56.1, "That is why I never buy the news."),
    (39, "SCREENSHARE", None, None, "Here is the page with the numbers.", "PINNED", 0.0, 56.2, 58.7, 56.5, 58.4, "This one is the table."),
    (40, "FACE", None, None, "Tell me what you think about it below.", "MISSING", 0.0, None, None, None, None, ""),
    (41, "SCREENSHARE", None, None, "See you in the next video.", "KEPT", 1.0, 58.7, 64.25, 59.0, 61.3, "See you in the next video."),
]
ADLIBS: list[dict[str, Any]] = [
    {"after_line": None, "tIn": 0.2, "tOut": 2.1, "text": "Okay, are we rolling now?", "scene": "as filmed (before the first line)"},
    {"after_line": 19, "tIn": 9.0, "tOut": 11.7, "text": "And yes, I own some of it.", "scene": "face scene, centred"},
    {"after_line": 23, "tIn": 23.0, "tOut": 26.1, "text": "It was the best one in town, honestly.", "scene": "stays on price.high"},
    {"after_line": 26, "tIn": 33.0, "tOut": 35.3, "text": "I drew that one by hand.", "scene": "stays on flow"},
    {"after_line": 38, "tIn": 56.5, "tOut": 58.4, "text": "This one is the table.", "scene": "face scene, centred"},
    {"after_line": 41, "tIn": 61.6, "tOut": 63.9, "text": "And do not forget to subscribe.", "scene": "screen share, as filmed"},
]
MISMATCHES: list[dict[str, Any]] = [
    {"n": 20, "kind": "different", "script_only": ["170 thousand"], "heard_only": ["170 million"], "text": "The coin fell to 170 thousand dollars in March .", "heard": "The coin fell to 170 million dollars in March.", "tIn": 13.0},
    {"n": 26, "kind": "different", "script_only": ["3"], "heard_only": ["5"], "text": "The money goes in on the left side, and it comes out in 3 places.", "heard": "The money goes in on the left, and later out in 5 places.", "tIn": 27.8},
    {"n": 33, "kind": "added", "script_only": [], "heard_only": ["4"], "text": "Listen to what everybody said about it.", "heard": "Listen to what 4 people said about it.", "tIn": 36.25},
    {"n": 35, "kind": "left out", "script_only": ["2"], "heard_only": [], "text": "They were all early, and the price kept on falling for 2 years.", "heard": "They were all early, and the price kept on falling for years.", "tIn": 46.0},
]
RUNS: list[dict[str, Any]] = [
    {"id": "run-01", "tIn": 12.7, "tOut": 26.3, "lines": [20, 23], "segments": [{"card": "price", "state": "low", "kind": "card", "tIn": 12.7, "tOut": 17.3, "lines": [20]}, {"card": "price", "state": "high", "kind": "card", "tIn": 17.3, "tOut": 26.3, "lines": [23]}]},
    {"id": "run-02", "tIn": 27.5, "tOut": 36.2, "lines": [26, 28], "segments": [{"card": "flow", "state": None, "kind": "animated-chart", "tIn": 27.5, "tOut": 35.3, "lines": [26]}, {"card": "map", "state": None, "kind": "chart-still", "tIn": 35.3, "tOut": 36.2, "lines": [28]}]},
    {"id": "run-03", "tIn": 45.8, "tOut": 52.5, "lines": [35, 36], "segments": [{"card": "price", "state": "low", "kind": "card", "tIn": 45.8, "tOut": 52.5, "lines": [35, 36]}]},
]
REPORT = """\
# CUE-REPORT

_Written by `cue_script.py` from `SCRIPT.md` and `demo EDIT.medium-words.json`. Regenerated on every run: fix the script or pass a flag, never edit this file. Times are FINAL-spine seconds._

`SCRIPT-CUE FAIL lines=14 kept=10 changed=2 missing=2 adlibs=6 number_mismatches=2 runs=3 faces=3`

Extras named in the script header: vertical cut off, short ON (45 s), YT post ON.

## 1. Numbers he said differently from the script (read these first)

| script line | at | the script says | he said | the line as heard |
|---|---|---|---|---|
| 20 | 0:13.00 | 170 thousand | 170 million | The coin fell to 170 million dollars in March. |
| 26 | 0:27.80 | 3 | 5 | The money goes in on the left, and later out in 5 places. |

A mismatch is a FLAG, not a failure: a card prints the sourced figure, the voice says the other one. Mike rules (re-record the line, or leave it); Whisper can also mishear a number, so listen at the timecode before raising it.

Numbers only left out or only added (not counted in the machine line; usually harmless, a dropped year or an extra figure):

| script line | at | in the script only | said only | the line as heard |
|---|---|---|---|---|
| 33 | 0:36.25 |  | 4 | Listen to what 4 people said about it. |
| 35 | 0:46.00 | 2 |  | They were all early, and the price kept on falling for years. |

## 2. Script lines he did not say

| script line | scene | the line |
|---|---|---|
| 21 | COVER price.low | Nobody wanted to buy it there. |
| 40 | FACE | Tell me what you think about it below. |

A missing `[COVER]` line has no window, so that card (or state) never shows for it. The run FAILS until it is re-run with --allow-missing (Mike dropped the lines) or the script is fixed.

## 3. Lines he reworded

| script line | at | match | as scripted | as heard |
|---|---|---|---|---|
| 26 | 0:27.80 | 0.73 | The money goes in on the left side, and it comes out in 3 places. | The money goes in on the left, and later out in 5 places. |
| 39 | 0:56.50 | 0.00 | Here is the page with the numbers. | This one is the table. |

## 4. Ad-libs (said, in no script line)

| after script line | from | to | on screen | what he said |
|---|---|---|---|---|
| (start) | 0:00.20 | 0:02.10 | as filmed (before the first line) | Okay, are we rolling now? |
| 19 | 0:09.00 | 0:11.70 | face scene, centred | And yes, I own some of it. |
| 23 | 0:23.00 | 0:26.10 | stays on price.high | It was the best one in town, honestly. |
| 26 | 0:33.00 | 0:35.30 | stays on flow | I drew that one by hand. |
| 38 | 0:56.50 | 0:58.40 | face scene, centred | This one is the table. |
| 41 | 1:01.60 | 1:03.90 | screen share, as filmed | And do not forget to subscribe. |

## 5. Flags

- script line 25: a `[SCREENSHARE]` scene of 1.20 s between covers (the covers fade out and straight back in; consider making it a cover line)
- run-02: card map is up for only 0.90 s (script line 28)
- a full-camera window 0:39.00 to 0:39.50 (0.50 s) holds no `[FACE]` line (a cover hides it; under a screen-share line it plays, his face centred)
- a full-camera window 0:53.40 to 0:55.50 (2.10 s) holds no `[FACE]` line (a cover hides it; under a screen-share line it plays, his face centred)
- script line 40 is a `[FACE]` line he did not say
- **FAIL:** 1 `[COVER]` line(s) were not said and have no window (script lines 21): read them in CUE-REPORT.md; if Mike dropped them on purpose re-run with --allow-missing, otherwise fix the script line or the transcript match
- **FAIL:** script line 38 is a `[FACE]` line, but only 2.10 s of its 3.10 s (0:53.00 to 0:56.10) is on the full-camera scene (OBS not switched, or switched late): re-record it, retag it, or re-run with --allow-face-mismatch

## 5b. Face scenes (the full-camera OBS scene, found in the picture)

- full-camera window 0:03.50 to 0:12.60 (9.10 s)
- full-camera window 0:39.00 to 0:39.50 (0.50 s)
- full-camera window 0:53.40 to 0:55.50 (2.10 s)
- script line 19 `[FACE]`, said 0:04.00 to 0:08.30: on the full-camera scene
- script line 38 `[FACE]`, said 0:53.00 to 0:56.10: **only 2.10 s on the full-camera scene**

## 5c. Clips spliced in (their own voice; `clip_insert.py`)

- CLIP-MONTAGE: 2 clip(s), 0:39.50 to 0:45.80 (6.30 s), after script line 33; no cover plays over them

## 6. Cover runs (one clip each, built by `cover_runs.py`)

| run | from | to | length | cards in order |
|---|---|---|---|---|
| run-01 | 0:12.70 | 0:26.30 | 13.6 s | price.low (4.6 s) > price.high (9.0 s) |
| run-02 | 0:27.50 | 0:36.20 | 8.7 s | flow (7.8 s) > map (0.9 s) |
| run-03 | 0:45.80 | 0:52.50 | 6.7 s | price.low (6.7 s) |

## 7. Every line

| script line | scene | window in | window out | status | as heard |
|---|---|---|---|---|---|
| 19 | FACE | 3.700 | 12.700 | KEPT | Welcome back, today we look at one coin and its price. |
| 20 | COVER price.low | 12.700 | 17.300 | KEPT | The coin fell to 170 million dollars in March. |
| 21 | COVER price.low | | | MISSING | (Nobody wanted to buy it there.) |
| 23 | COVER price.high | 17.300 | 26.300 | KEPT | Then the café down the street began taking it ,  for coffee. |
| 25 | SCREENSHARE | 26.300 | 27.500 | KEPT | Look here. |
| 26 | COVER flow | 27.500 | 35.300 | CHANGED | The money goes in on the left, and later out in 5 places. |
| 28 | COVER map | 35.300 | 36.200 | KEPT | Zoom in. |
| 33 | SCREENSHARE | 36.200 | 39.500 | KEPT | Listen to what 4 people said about it. |
| 35 | COVER price.low | 45.800 | 50.700 | KEPT | They were all early, and the price kept on falling for years. |
| 36 | COVER price.low | 50.700 | 52.500 | KEPT | Then it came back. |
| 38 | FACE | 52.500 | 56.200 | KEPT (pinned) | That is why I never buy the news. |
| 39 | SCREENSHARE | 56.200 | 58.700 | PINNED | This one is the table. |
| 40 | FACE | | | MISSING | (Tell me what you think about it below.) |
| 41 | SCREENSHARE | 58.700 | 64.250 | KEPT | See you in the next video. |
"""


@pytest.fixture
def demo(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Demo:
    return Demo(tmp_path, monkeypatch)


@pytest.fixture
def rich(demo: Demo) -> Demo:
    demo.script_path.write_text(SCRIPT, encoding="utf-8")
    demo.said(*SAID)
    demo.inserts(clip(39.5, 6.3, after=33, line=34))
    demo.outside.length = "64.250000\n"
    demo.outside.faces = [(3.5, 12.6), (39.0, 41.0), (53.4, 55.5)]
    return demo


def run_rich(demo: Demo, *options: str) -> object:
    return demo.main("--spine", str(demo.spine), "--pin", "38=52.5", "--pin", "39=56.2", *options)


def rich_cues(demo: Demo) -> dict[str, Any]:
    """The rich script's cues.json, its keys in order."""
    return {"script": str(demo.script_path.resolve()), "words": str(demo.words_path.resolve()), "spine": str(demo.spine.resolve()),
            "duration": 64.25, "lead_s": 0.3, "allow_missing": False, "pins": {"38": 52.5, "39": 56.2}, "project": "demo",
            "extras": {"vertical": False, "short": 45, "yt_post": True},
            "cards": {"price": {"kind": "card", "states": ["low", "high"]}, "flow": {"kind": "animated-chart", "states": []},
                      "map": {"kind": "chart-still", "states": []}},
            "inserts": [{"id": "CLIP-MONTAGE", "after_line": 33, "line": 34, "at": 39.5, "dur": 6.3,
                         "clips": [{"file": "one"}, {"file": "two"}]}],
            "lines": [dict(zip(ROW, r, strict=True)) for r in ROWS], "adlibs": ADLIBS, "number_mismatches": MISMATCHES,
            "runs": RUNS, "face_circles": [], "flags": FLAGS, "face_windows": [[3.5, 12.6], [39.0, 39.5], [53.4, 55.5]],
            "face_check": [{"n": 19, "said_in": 4.0, "said_out": 8.3, "on_face_s": 4.3, "ok": True},
                           {"n": 38, "said_in": 53.0, "said_out": 56.1, "on_face_s": 2.1, "ok": False}],
            "allow_face_mismatch": False, "problems": PROBLEMS, "machine": MACHINE}


def last_lines(demo: Demo, extras: str, machine: str) -> list[str]:
    return [f"WROTE {demo.overlays / 'cues.json'}", f"WROTE {demo.overlays / 'CUE-REPORT.md'}", extras, machine]


# ---------------------------------------------------------------- the rich script


def test_the_rich_scripts_cues(rich: Demo) -> None:
    assert run_rich(rich) == 1
    assert rich.text("cues.json") == json.dumps(rich_cues(rich), indent=1, ensure_ascii=False) + "\n"


def test_the_rich_scripts_report(rich: Demo) -> None:
    run_rich(rich)
    assert rich.text("CUE-REPORT.md") == REPORT


def test_the_rich_scripts_printed_lines(rich: Demo) -> None:
    run_rich(rich)
    extras = "Extras named in the script header: vertical cut off, short ON (45 s), YT post ON."
    assert rich.printed == [*PRINTED, *[f"  FLAG  {f}" for f in FLAGS], *[f"  FAIL  {p}" for p in PROBLEMS],
                            *last_lines(rich, extras, MACHINE)]


def test_both_allow_options_turn_the_fails_into_a_pass(rich: Demo) -> None:
    """--allow-missing drops the FAIL about the lines not said; --allow-face-mismatch makes the face line a flag, before the
    windows that hold no face line."""
    assert run_rich(rich, "--allow-missing", "--allow-face-mismatch") == 0
    machine = MACHINE.replace("FAIL", "PASS")
    flags = [*FLAGS[:2], PROBLEMS[1], *FLAGS[2:]]
    expected = {**rich_cues(rich), "allow_missing": True, "flags": flags, "allow_face_mismatch": True, "problems": [], "machine": machine}
    assert rich.text("cues.json") == json.dumps(expected, indent=1, ensure_ascii=False) + "\n"
    said = "The run FAILS until it is re-run with --allow-missing (Mike dropped the lines) or the script is fixed."
    old = "\n".join([*[f"- {f}" for f in FLAGS], *[f"- **FAIL:** {p}" for p in PROBLEMS]])
    assert rich.text("CUE-REPORT.md") == (REPORT.replace(MACHINE, machine).replace(said, "Accepted with --allow-missing.")
                                          .replace(old, "\n".join(f"- {f}" for f in flags)))
    assert rich.printed[6:11] == [f"  FLAG  {f}" for f in flags][:5]
    assert not [x for x in rich.printed if x.startswith("  FAIL")]


# ---------------------------------------------------------------- the bare script


BARE_REPORT = """\
# CUE-REPORT

_Written by `cue_script.py` from `SCRIPT.md` and `demo EDIT.medium-words.json`. Regenerated on every run: fix the script or pass a flag, never edit this file. Times are FINAL-spine seconds._

`SCRIPT-CUE PASS lines=1 kept=1 changed=0 missing=0 adlibs=0 number_mismatches=0 runs=0 faces=0`

Extras named in the script header: vertical cut off, short off, YT post off.

## 1. Numbers he said differently from the script (read these first)

None: no number was said differently from the script.

## 2. Script lines he did not say

None.

## 3. Lines he reworded

None.

## 4. Ad-libs (said, in no script line)

None.

## 5. Flags

None.

## 6. Cover runs (one clip each, built by `cover_runs.py`)

No cover run: the whole video plays as filmed.

## 7. Every line

| script line | scene | window in | window out | status | as heard |
|---|---|---|---|---|---|
| 4 | SCREENSHARE | 0.700 | 4.050 | KEPT | We go through it piece by piece. |
"""


def test_the_bare_script(demo: Demo) -> None:
    """One line, said as written, over the screen share: nothing to report anywhere."""
    demo.script(share("We go through it piece by piece."), cards="")
    demo.said((1.0, "We go through it piece by piece."))
    assert demo.main() == 0
    machine = "SCRIPT-CUE PASS lines=1 kept=1 changed=0 missing=0 adlibs=0 number_mismatches=0 runs=0 faces=0"
    row = (4, "SCREENSHARE", None, None, "We go through it piece by piece.", "KEPT", 1.0, 0.7, 4.05, 1.0, 3.7, "We go through it piece by piece.")
    expected = {"script": str(demo.script_path.resolve()), "words": str(demo.words_path.resolve()), "spine": None, "duration": 4.05,
                "lead_s": 0.3, "allow_missing": False, "pins": {}, "project": "demo",
                "extras": {"vertical": False, "short": 0, "yt_post": False}, "cards": {}, "inserts": [],
                "lines": [dict(zip(ROW, row, strict=True))], "adlibs": [], "number_mismatches": [], "runs": [], "face_circles": [], "flags": [],
                "face_windows": [], "face_check": [], "allow_face_mismatch": False, "problems": [], "machine": machine}
    assert demo.text("cues.json") == json.dumps(expected, indent=1, ensure_ascii=False) + "\n"
    assert demo.text("CUE-REPORT.md") == BARE_REPORT
    assert demo.printed == last_lines(demo, "Extras named in the script header: vertical cut off, short off, YT post off.", machine)
