"""Pins what the longform graph says of a music plan, while longform_graph.py is split into one module per stage (Mike's order
D3-1, roadmap D3): each reason to refuse a MUSIC-PLAN.json, letter for letter, which reason comes first, which files are
looked at before it, and the plans that crash the check. The music_plan node halts a video on that one reason, and the plan is
fixed by it.

Every plan is judged by the node itself, on the disk of a made-up project in pytest's temp folder. Nothing real runs, and the
music files are made up: test_music_plan_node.py has the stand-ins, and music_plan_samples.py the plan.

Run: python -m pytest -q -p no:cacheprovider video-creation/longform-edited/graph/test_music_plan_check.py
"""
from __future__ import annotations

import sys
from collections.abc import Iterator, Sequence
from pathlib import Path

import pytest

GRAPH = Path(__file__).resolve().parent
sys.path.insert(0, str(GRAPH))
import common as C  # noqa: E402
import longform_graph as G  # noqa: E402
from cover_plan_samples import GONE, Changes, changed  # noqa: E402
from music_plan_samples import FULL_PATH, MUSIC, ONE, SPINE, TWO, Plan, clean, make_project  # noqa: E402
from test_music_plan_node import Outside, halted, on_disk, ran, run_state, stand_in  # noqa: E402

NAN = float("nan")   # Python's json writes and reads it
BEFORE = "music_plan: MUSIC-PLAN.json failed verification: "
AFTER = " (fix MUSIC-PLAN.json and re-drive; --redo music_plan re-runs the strategist instead)"
NO_REGION = ("CH2 bed loops but names no loop region: give loop_in_sec and loop_out_sec on the beat grid, inside one steady "
             "section (music.md section LOOP, Mike 2026-10-06); a whole-file restart is not a loop")
OUTSIDE = "CH2 bed loop region {}s is not inside two.mp3 (20.0s) or is under 1 s"
TOO_SHORT = ("{} has {}s from its in-point but the span is {}s and cover is '{}' (a bed shorter than its span MUST loop, "
             "music.md)")
LEVEL = "{} bed level_db_under_vo {} outside (-24.0, -12.0) (music.md: ~16-22 dB under the VO)"


@pytest.fixture
def project(tmp_path: Path) -> Path:
    return make_project(tmp_path / "music-video")


@pytest.fixture(autouse=True)
def outside(monkeypatch: pytest.MonkeyPatch, tmp_path: Path, project: Path) -> Iterator[Outside]:
    yield stand_in(monkeypatch, tmp_path, project)
    assert not (C.LANE_PROGRESS_DIR / f"{project.name}.json").exists(), "the node wrote the real dashboard heartbeat"


def refusal(project: Path, plan: Plan) -> str | None:
    """The reason the node gives for the plan, or None for a plan that passes."""
    on_disk(project, plan)
    update = G.music_plan(run_state(project))
    if "error" not in update:
        assert ran(update)
        return None
    said = halted(update)
    assert said.startswith(BEFORE) and said.endswith(AFTER)
    return said[len(BEFORE):-len(AFTER)]


def measured(outside: Outside) -> list[str]:
    """The music files ffprobe was asked about since the last time, in order."""
    names = [what.removeprefix("length of ") for what in outside.asked if what.startswith("length of ")]
    outside.asked.clear()
    assert names[0] == SPINE
    return names[1:]


def headers(*chapters: str) -> str:
    return "".join(f"### {chapter}\n" for chapter in chapters)


# ── clean plans ─────────────────────────────────────────────────────────────────────────────────────────────────────
def test_a_clean_plan_passes(project: Path, outside: Outside) -> None:
    assert refusal(project, clean()) is None
    assert measured(outside) == ["one.mp3", "two.mp3", "three.wav"]


@pytest.mark.parametrize("changes", [
    {"track": GONE, "tracks": []}, {"note": "a dash - and an en dash –"},
    {"hard_hits": None, "energy_profile": None, "track": None},
    {"beds/0/chapter": "CH 1"}, {"beds/+": {"chapter": "CH9", "span": [0, 1], "source_file": FULL_PATH, "cover": "LOOP",
                                             "level_db_under_vo": -20}},
    {"beds/0/span": ["0", "39.5", "more"]}, {"beds/0/source_in": "5"}, {"beds/0/source_in": None}, {"beds/0/source_in": ""},
    {"beds/0/source_in": NAN}, {"beds/1/loop_in_sec": "2", "beds/1/loop_out_sec": "18.0"},
    {"beds/1/loop_in_sec": GONE, "beds/1/loop_point_sec": 2}])
def test_what_else_a_plan_may_hold(project: Path, changes: Changes) -> None:
    assert refusal(project, changed(clean(), changes)) is None


def test_the_beds_are_judged_by_their_seconds_not_by_their_place(project: Path, outside: Outside) -> None:
    plan = clean()
    plan["beds"].reverse()
    assert refusal(project, plan) is None
    assert measured(outside) == ["one.mp3", "two.mp3", "three.wav"]


# ── the plan as a whole ─────────────────────────────────────────────────────────────────────────────────────────────
WHOLE_PLAN: list[tuple[Changes, str]] = [
    ({"beds": GONE}, "missing key beds"), ({"hard_hits": GONE}, "missing key hard_hits"),
    ({"energy_profile": GONE}, "missing key energy_profile"), ({"track": GONE}, "missing key track/tracks"),
    ({"beds": []}, "beds is empty"), ({"beds": None}, "beds is empty"), ({"beds": {"CH1": {}}}, "beds is empty"),
    ({"beds": "CH1"}, "beds is empty"),
    ({"beds/2/why": "soft — then loud"}, "em dash in the plan text (persona rule)"),
    ({"—": 1}, "em dash in the plan text (persona rule)"),
    ({"beds/1/chapter": GONE}, "bed rows malformed: 'chapter'"), ({"beds/1/span": GONE}, "bed rows malformed: 'span'"),
    ({"beds/1/span": [40.0]}, "bed rows malformed: list index out of range"),
    ({"beds/1/span": ["soon", 70]}, "bed rows malformed: could not convert string to float: 'soon'"),
    ({"beds/1/span": None}, "bed rows malformed: 'NoneType' object is not subscriptable"),
    ({"beds/1/span/1": 10 ** 400}, "bed rows malformed: int too large to convert to float"),
    ({"beds/1": 7}, "bed rows malformed: 'int' object is not subscriptable"),
    ({"beds/1": GONE}, "CH2 (THE DUMP) has no bed (house rule #10: music covers EVERY chapter)"),
    ({"beds/1/chapter": "ch2"}, "CH2 (THE DUMP) has no bed (house rule #10: music covers EVERY chapter)"),
    ({"beds/2/span/1": 98.5}, "the last 1.50s of the spine have no bed"),
    ({"beds/2/span/1": NAN}, "the last 30.00s of the spine have no bed")]


@pytest.mark.parametrize(("changes", "why"), WHOLE_PLAN)
def test_a_fault_of_the_whole_plan(project: Path, changes: Changes, why: str) -> None:
    assert refusal(project, changed(clean(), changes)) == why


def test_the_first_chapter_without_a_bed_is_named(project: Path) -> None:
    (project / "AS-RECORDED.md").write_text(headers("CH3 - C (0-1)", "CH 5: E (1-2)", "CH4 - D (2-100)"), encoding="utf-8")
    assert refusal(project, clean()) == "CH5 (E) has no bed (house rule #10: music covers EVERY chapter)"


# ── one bed ─────────────────────────────────────────────────────────────────────────────────────────────────────────
ONE_BED: list[tuple[Changes, str]] = [
    ({"beds/0/span": [0, 0]}, "CH1 bed span 0.0-0.0 has no length"),
    ({"beds/1/span": [69, 41.5]}, "CH2 bed span 69.0-41.5 has no length"),
    ({"beds/0/span/0": 1.25}, "1.25s of silence before the CH1 bed at 1.25s (max breath 1.0s)"),
    ({"beds/1/span/0": 40.75}, "1.25s of silence before the CH2 bed at 40.75s (max breath 1.0s)"),
    ({"beds/0/source_file": "Made Up/gone.mp3"}, "CH1 bed source_file not found: Made Up/gone.mp3"),
    ({"beds/0/source_file": ""}, "CH1 bed source_file not found: "),
    ({"beds/0/source_file": 5}, "CH1 bed source_file not found: 5"),
    ({"beds/0/source_file": GONE}, "CH1 bed source_file not found: None"),
    ({"beds/2/source_file": f"{FULL_PATH}.gone"}, f"CH3 bed source_file not found: {FULL_PATH}.gone"),
    ({"beds/0/cover": "Fade"}, "CH1 bed cover must be loop|oneshot|section, got 'Fade'"),
    ({"beds/0/cover": " loop"}, "CH1 bed cover must be loop|oneshot|section, got ' loop'"),
    ({"beds/0/cover": GONE}, "CH1 bed cover must be loop|oneshot|section, got None"),
    ({"beds/0/source_in": 20}, TOO_SHORT.format("CH1 bed: one.mp3", "30.0", "39.5", "oneshot")),
    ({"beds/2/source_in": "12.5"}, TOO_SHORT.format("CH3 bed: three.wav", "27.5", "29.5", "section")),
    ({"beds/1/loop_in_sec": GONE}, NO_REGION), ({"beds/1/loop_out_sec": GONE}, NO_REGION),
    ({"beds/1/loop_out_sec": "bar 8"}, NO_REGION),
    ({"beds/1/loop_in_sec": None, "beds/1/loop_point_sec": 2.0}, NO_REGION), ({"beds/1/loop_in_sec": [2.0]}, NO_REGION),
    ({"beds/1/loop_in_sec": -0.01}, OUTSIDE.format("-0.010-18.000")),
    ({"beds/1/loop_out_sec": 20.06}, OUTSIDE.format("2.000-20.060")),
    ({"beds/1/loop_in_sec": 17.01}, OUTSIDE.format("17.010-18.000")), ({"beds/1/loop_out_sec": 2}, OUTSIDE.format("2.000-2.000")),
    ({"beds/1/loop_out_sec": 1}, OUTSIDE.format("2.000-1.000")),
    ({"beds/0/level_db_under_vo": GONE}, "CH1 bed level_db_under_vo missing"),
    ({"beds/0/level_db_under_vo": "low"}, "CH1 bed level_db_under_vo missing"),
    ({"beds/0/level_db_under_vo": 10 ** 400}, "CH1 bed level_db_under_vo missing"),
    ({"beds/0/level_db_under_vo": NAN}, LEVEL.format("CH1", "nan")),
    ({"beds/0/level_db_under_vo": -24.1}, LEVEL.format("CH1", "-24.1")),
    ({"beds/2/level_db_under_vo": "-11.9"}, LEVEL.format("CH3", "-11.9")),
    ({"beds/1/level_db_under_vo": 18}, LEVEL.format("CH2", "18.0"))]


@pytest.mark.parametrize(("changes", "why"), ONE_BED)
def test_a_fault_of_one_bed(project: Path, changes: Changes, why: str) -> None:
    assert refusal(project, changed(clean(), changes)) == why


def test_a_file_ffprobe_cant_measure_has_no_length(project: Path, outside: Outside) -> None:
    outside.lengths[ONE], outside.lengths[TWO] = None, None
    assert refusal(project, clean()) == TOO_SHORT.format("CH1 bed: one.mp3", "-5.0", "39.5", "oneshot")
    plan = changed(clean(), {"beds/0/source_file": FULL_PATH, "beds/0/source_in": 0})
    assert refusal(project, plan) == "CH2 bed loop region 2.000-18.000s is not inside two.mp3 (0.0s) or is under 1 s"


# ── just on the edge ────────────────────────────────────────────────────────────────────────────────────────────────
EDGES: list[tuple[Changes, str | None]] = [
    # a breath of 1 s: before the first bed, between two, after the last
    ({"beds/0/span/0": 1.0}, None), ({"beds/0/span/0": 1.01}, "silence before the CH1 bed"),
    ({"beds/0/span/1": 39.0}, None), ({"beds/0/span/1": 38.99}, "silence before the CH2 bed"),
    ({"beds/2/span/1": 99.0}, None), ({"beds/2/span/1": 98.99}, "have no bed"),
    # the level
    ({"beds/0/level_db_under_vo": -24}, None), ({"beds/0/level_db_under_vo": -24.001}, "-24.001 outside"),
    ({"beds/0/level_db_under_vo": -12}, None), ({"beds/0/level_db_under_vo": -11.999}, "-11.999 outside"),
    # a file may be 0.25 s shorter than its span: one.mp3 is 50 s, and the span 39.5 s
    ({"beds/0/source_in": 10.75}, None), ({"beds/0/source_in": 10.76}, "from its in-point"),
    # a loop needs its region only when the file is shorter than that: two.mp3 is 20 s
    ({"beds/1/span/1": 60.25, "beds/2/span/0": 60, "beds/2/source_in": 0, "beds/1/loop_in_sec": GONE}, None),
    ({"beds/1/span/1": 60.26, "beds/2/span/0": 60, "beds/2/source_in": 0, "beds/1/loop_in_sec": GONE}, "names no loop region"),
    # the region may end 0.05 s after the file, starts at 0 or later, and is 1 s or longer
    ({"beds/1/loop_out_sec": 20.05}, None), ({"beds/1/loop_out_sec": 20.051}, "is not inside"),
    ({"beds/1/loop_in_sec": 0}, None), ({"beds/1/loop_in_sec": 17}, None), ({"beds/1/loop_in_sec": 17.001}, "is under 1 s")]


@pytest.mark.parametrize(("changes", "said"), EDGES)
def test_the_edges(project: Path, changes: Changes, said: str | None) -> None:
    why = refusal(project, changed(clean(), changes))
    assert why is None if said is None else said in str(why)


@pytest.mark.parametrize(("span", "why"), [
    ([0.0, 69.5], None),                                          # the long bed goes on under CH2's and past it
    ([0.0, 45.0], "25.00s of silence before the CH3 bed at 70.00s (max breath 1.0s)")])
def test_a_bed_inside_a_longer_one(project: Path, outside: Outside, span: Sequence[float], why: str | None) -> None:
    outside.lengths[ONE] = 200.0
    assert refusal(project, changed(clean(), {"beds/0/span": span, "beds/1/span": [40.0, 44.0]})) == why


# ── which reason comes first ────────────────────────────────────────────────────────────────────────────────────────
# Each fault with the music files that are measured before it is found
IN_ORDER: list[tuple[Changes, str, list[str]]] = [
    ({"beds": GONE}, "missing key beds", []), ({"hard_hits": GONE}, "missing key hard_hits", []),
    ({"energy_profile": GONE}, "missing key energy_profile", []), ({"track": GONE}, "missing key track/tracks", []),
    ({"beds": []}, "beds is empty", []), ({"note": "—"}, "em dash in the plan text (persona rule)", []),
    ({"beds/2/chapter": GONE}, "bed rows malformed: 'chapter'", []),
    ({"beds/2/chapter": "CH2"}, "CH3 (THE END) has no bed (house rule #10: music covers EVERY chapter)", []),
    ({"beds/0/span": [39.5, 39.5]}, "CH1 bed span 39.5-39.5 has no length", []),
    ({"beds/0/span": [1.5, 39.5]}, "1.50s of silence before the CH1 bed at 1.50s (max breath 1.0s)", []),
    ({"beds/0/source_file": "gone.mp3"}, "CH1 bed source_file not found: gone.mp3", []),
    ({"beds/0/cover": "fade"}, "CH1 bed cover must be loop|oneshot|section, got 'fade'", []),
    ({"beds/0/source_in": 20.0}, TOO_SHORT.format("CH1 bed: one.mp3", "30.0", "39.5", "oneshot"), ["one.mp3"]),
    ({"beds/0/level_db_under_vo": -30}, LEVEL.format("CH1", "-30.0"), ["one.mp3"]),
    ({"beds/1/source_file": "also-gone.mp3"}, "CH2 bed source_file not found: also-gone.mp3", ["one.mp3"]),
    ({"beds/1/loop_out_sec": GONE}, NO_REGION, ["one.mp3", "two.mp3"]),
    ({"beds/1/loop_out_sec": 30}, OUTSIDE.format("2.000-30.000"), ["one.mp3", "two.mp3"]),
    ({"beds/1/level_db_under_vo": GONE}, "CH2 bed level_db_under_vo missing", ["one.mp3", "two.mp3"]),
    ({"beds/2/cover": None}, "CH3 bed cover must be loop|oneshot|section, got None", ["one.mp3", "two.mp3"]),
    ({"beds/2/span": [70.0, 98.0]}, "the last 2.00s of the spine have no bed", ["one.mp3", "two.mp3", "three.wav"])]


def test_the_first_reason_is_the_one_given(project: Path, outside: Outside) -> None:
    """A plan with every fault at once, then one without the first fault, and so on to the last."""
    shown: list[tuple[str | None, list[str]]] = []
    for first in range(len(IN_ORDER)):
        plan = clean()
        for changes, _, _ in reversed(IN_ORDER[first:]):
            changed(plan, changes)
        shown.append((refusal(project, plan), measured(outside)))
    assert shown == [(why, files) for _, why, files in IN_ORDER]


# ── the plans that crash the node, as they do today ─────────────────────────────────────────────────────────────────
CRASHES: list[tuple[Changes, type[Exception], str]] = [
    ({"beds/0/source_in": "soon"}, ValueError, "^could not convert string to float: 'soon'$"),
    ({"beds/0/source_in": [5.0]}, TypeError, "^float.. argument must be a string or a real number, not 'list'$"),
    ({"beds/0/source_in": 10 ** 400}, OverflowError, "^int too large to convert to float$"),
    ({"beds/1/loop_in_sec": 10 ** 400}, OverflowError, "^int too large to convert to float$")]


@pytest.mark.parametrize(("changes", "error", "said"), CRASHES)
def test_a_plan_that_crashes_the_node(project: Path, changes: Changes, error: type[Exception], said: str) -> None:
    """Every later fault is there too: the crash comes in its turn."""
    later: Changes = {"beds/0/level_db_under_vo": GONE} if "beds/0/source_in" in changes else {"beds/1/level_db_under_vo": GONE}
    with pytest.raises(error, match=said):
        refusal(project, changed(clean(), {**changes, **later}))


def test_the_file_is_measured_before_its_in_point_crashes(project: Path, outside: Outside) -> None:
    with pytest.raises(ValueError):
        refusal(project, changed(clean(), {"beds/0/source_in": "soon"}))
    assert measured(outside) == ["one.mp3"]


def test_a_refused_bed_crashes_nothing(project: Path) -> None:
    faults: Changes = {"beds/0/source_in": "soon", "beds/0/cover": "fade", "beds/1/loop_in_sec": 10 ** 400}
    assert refusal(project, changed(clean(), faults)) == "CH1 bed cover must be loop|oneshot|section, got 'fade'"


# ── where a music file is looked for ────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize(("source_file", "there", "taken"), [
    ("Made Up/four.mp3", [MUSIC / "Made Up" / "four.mp3"], MUSIC / "Made Up" / "four.mp3"),
    ("Made Up/four.mp3", [C.REPO_ROOT / "Made Up" / "four.mp3", MUSIC / "Made Up" / "four.mp3"], C.REPO_ROOT / "Made Up" / "four.mp3"),
    (str(MUSIC / "four.mp3"), [MUSIC / "four.mp3"], MUSIC / "four.mp3")])
def test_the_repo_root_comes_before_the_music_folder(project: Path, outside: Outside, source_file: str, there: list[Path],
                                                     taken: Path) -> None:
    outside.there.update(dict.fromkeys(there, True))
    outside.lengths.update(dict.fromkeys(there, 50.0))
    assert refusal(project, changed(clean(), {"beds/0/source_file": source_file})) is None
    assert outside.probed[1] == taken


def test_a_full_path_is_looked_for_nowhere_else(project: Path, outside: Outside) -> None:
    outside.there[MUSIC / "made-up" / "gone.wav"] = True
    gone = str(Path(FULL_PATH).with_name("gone.wav"))
    assert refusal(project, changed(clean(), {"beds/0/source_file": gone})) == f"CH1 bed source_file not found: {gone}"
