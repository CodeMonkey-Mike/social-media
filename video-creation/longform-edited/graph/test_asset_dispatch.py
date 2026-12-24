"""Pins who the longform graph's assets node sends to work, while longform_graph.py is split into one module per stage (Mike's
order D3-1, roadmap D3): which ids are built, by which builder and in which order, what the whiteboard lane is handed, how the two
work side by side, and what is printed on the way. The prompts are pinned in test_asset_prompts.py, and what comes after the
builders in test_assets_node.py.

Nothing real runs, and the made-up project is in pytest's temp folder: asset_factory_samples.py has the stand-ins. An agent they
are told nothing of does its work well.

Run: python -m pytest -q -p no:cacheprovider video-creation/longform-edited/graph/test_asset_dispatch.py
"""
from __future__ import annotations

import re
import sys
import threading
from pathlib import Path

import pytest

GRAPH = Path(__file__).resolve().parent
sys.path.insert(0, str(GRAPH))
import longform_graph as G  # noqa: E402
import whiteboard_lane  # noqa: E402
from asset_factory_samples import LaneCall, NAME, Outside, ran, run_assets, saved, stand_in, use_lane  # noqa: E402
from asset_samples import FILES, Plan, full_plan, verdict  # noqa: E402
from whiteboard_samples import row  # noqa: E402

BUILDERS = ["envato-sourcer", "image-gen", "receipt-capturer", "chart-builder", "slide-builder"]
ALREADY = "[longform] assets: every asset already on disk; skipping the builders"
ALL_PASS = "[longform] assets: every file already carries a visual-qa PASS"
REAL_LANE = whiteboard_lane.whiteboard_lane
WAIT = 10   # seconds one agent waits for the other, before a test fails


@pytest.fixture(autouse=True)
def outside(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> Outside:
    return stand_in(monkeypatch, tmp_path)


def passes(*names: str) -> list[dict[str, object]]:
    return [verdict(name) for name in names]


def failed(name: str) -> dict[str, object]:
    return verdict(name, "FAIL")


def ids_asked(outside: Outside) -> dict[str, str]:
    """{builder: the ids it is sent for}, in the order of the builders. The lane last, where it was sent."""
    asked = {spec.builder: re.sub(r" -> assets/[\w-]+/", "", re.findall(r"leave it alone\): (.*)\.\n", spec.prompt)[0])
             for spec in outside.specs}
    return {**asked, **{"the lane": ", ".join(call.ids) for call in outside.lanes}}


def except_for(*starts: str) -> list[str]:
    """The files of a whole project, but for those."""
    return [name for name in FILES if not name.startswith(starts)]


# ── who is sent ─────────────────────────────────────────────────────────────────────────────────────────────────────
def test_everything_is_new(outside: Outside, capsys: pytest.CaptureFixture[str]) -> None:
    outside.make(full_plan())
    outside.exits = {"chart-builder": 3}
    assert ran(run_assets(outside)) == "12 asset id(s) built (6 builder(s) dispatched), visual-qa PASS on 12 file(s)"
    assert ids_asked(outside) == {
        "envato-sourcer": "BR-1, BR-10", "image-gen": "IMG-1", "receipt-capturer": "R1, R2, CLIP-1", "chart-builder": "A1, D1",
        "slide-builder": "title-ch2, C1, title-card-ch3", "the lane": "WB1"}
    assert [spec.log_name for spec in outside.specs] == [f"agent-assets-{builder}-{NAME}.log" for builder in BUILDERS]
    assert capsys.readouterr().out.splitlines() == [
        "[longform] assets: dispatching 5 builder(s) in parallel: envato-sourcer (2 id(s)), image-gen (1 id(s)), receipt-capturer "
        "(3 id(s)), chart-builder (2 id(s)), slide-builder (3 id(s)) + the whiteboard lane (1 beat(s), one at a time)",
        *(f"[longform] assets: {builder} exit {3 if builder == 'chart-builder' else 0}" for builder in BUILDERS),
        "[longform] assets: visual-qa on 12 file(s) (0 prior PASS carried over)",
        "[longform] assets: ran — 12 asset id(s) built (6 builder(s) dispatched), visual-qa PASS on 12 file(s)"]


def test_nothing_is_new(outside: Outside, capsys: pytest.CaptureFixture[str]) -> None:
    """No agent at all, and the verdicts stay as they are. An entry on a file that is gone is counted too."""
    outside.make(full_plan(), FILES, passes(*FILES, "vid/BR-77.mp4"))
    before = outside.verdicts.read_bytes()
    assert ran(run_assets(outside)) == "12 asset id(s) built (0 builder(s) dispatched), visual-qa PASS on 16 file(s)"
    assert ids_asked(outside) == {} and outside.judged == [] and outside.verdicts.read_bytes() == before
    assert capsys.readouterr().out.splitlines()[:2] == [ALREADY, ALL_PASS]


def test_only_the_ids_without_a_file(outside: Outside, capsys: pytest.CaptureFixture[str]) -> None:
    """A file of the wrong type, or of an id that only starts alike, is none of theirs."""
    outside.make(full_plan(), [*except_for("vid/BR-1.", "diagrams/", "whiteboard/"), "vid/BR-1.png", "diagrams/D11.png"],
                 passes(*FILES))
    ran(run_assets(outside))
    assert ids_asked(outside) == {"envato-sourcer": "BR-1", "chart-builder": "D1", "the lane": "WB1"}
    assert capsys.readouterr().out.startswith(
        "[longform] assets: dispatching 2 builder(s) in parallel: envato-sourcer (1 id(s)), chart-builder (1 id(s)) + the "
        "whiteboard lane (1 beat(s), one at a time)\n")


def test_only_a_whiteboard_beat(outside: Outside, capsys: pytest.CaptureFixture[str]) -> None:
    outside.make(full_plan(), except_for("whiteboard/"), passes(*FILES))
    outside.lane_problems = ["WB1: one", "WB1: two"]
    assert ran(run_assets(outside)) == "12 asset id(s) built (1 builder(s) dispatched), visual-qa PASS on 15 file(s)"
    assert ids_asked(outside) == {"the lane": "WB1"}
    assert capsys.readouterr().out.splitlines()[:4] == [
        "[longform] assets: dispatching 0 builder(s) in parallel: the whiteboard lane (1 beat(s), one at a time)",
        "[longform] assets: whiteboard lane: WB1: one", "[longform] assets: whiteboard lane: WB1: two", ALL_PASS]


def test_no_whiteboard_beat(outside: Outside, capsys: pytest.CaptureFixture[str]) -> None:
    outside.make(full_plan(), except_for("img/"), passes(*FILES))
    ran(run_assets(outside))
    assert ids_asked(outside) == {"image-gen": "IMG-1"}
    assert capsys.readouterr().out.startswith("[longform] assets: dispatching 1 builder(s) in parallel: image-gen (1 id(s))\n")


def test_a_redo_builds_everything_again(outside: Outside) -> None:
    """The verdicts of the last round are not read: nobody is told of its FAILs, and everything is judged again."""
    outside.make(full_plan(), FILES, [*passes(*FILES[1:]), failed("vid/BR-1.mp4")])
    ran(run_assets(outside, "edit_plan", "assets"))
    assert list(ids_asked(outside).values()) == ["BR-1, BR-10", "IMG-1", "R1, R2, CLIP-1", "A1, D1", "title-ch2, C1, title-card-ch3",
                                                 "WB1"]
    assert all("EARLIER" not in spec.prompt and "Already present" not in spec.prompt for spec in outside.specs)
    assert outside.lanes[0].prev == {} and len(outside.shown()) == saved(outside.verdicts)["summary"]["checked"] == 22


def test_a_redo_of_another_node(outside: Outside) -> None:
    outside.make(full_plan(), FILES, passes(*FILES))
    ran(run_assets(outside, "edit_plan"))
    assert ids_asked(outside) == {}


def test_the_builders_come_as_the_plan_first_names_them(outside: Outside) -> None:
    """The slide-builder is before the chart-builder for a title that is there already."""
    plan: Plan = {"containers": [{"id": "title-a", "kind": "title"}, {"id": "A1", "kind": "chart"}, {"id": "C1", "kind": "card"}],
                  "envato_list": [{"n": 1}]}
    outside.make(plan, ["title-slides/title-a.png"], passes("title-slides/title-a.png"))
    ran(run_assets(outside))
    assert list(ids_asked(outside).items()) == [("envato-sourcer", "BR-1"), ("slide-builder", "C1"), ("chart-builder", "A1")]


# ── what the verdicts of the last round say ─────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize("says", ["FAIL", "fail", None, "PASS "])
def test_an_id_with_a_rejected_file_is_built_again(outside: Outside, says: object) -> None:
    """A1-start.png failed and was moved aside, and A1-mid.png is still there."""
    outside.make(full_plan(), except_for("charts/A1-start"), [*passes(*FILES), {**verdict("charts/A1-start.png"), "verdict": says}])
    outside.leaves = {"A1": ["A1-start.png"]}
    ran(run_assets(outside))
    assert ids_asked(outside) == {"chart-builder": "A1"}
    assert outside.names_shown() == ["A1-start.png"]


@pytest.mark.parametrize("name", ["charts/A1-mid.png", "charts/A1x-start.png", "charts/A10-start.png", "vid/A1-mid.mp4"])
def test_a_fail_that_builds_nothing(outside: Outside, name: str) -> None:
    """On a file that is there, by its stem, or on another id's."""
    outside.make(full_plan(), FILES, [*passes(*FILES), failed(name)])
    ran(run_assets(outside))
    assert ids_asked(outside) == {}


@pytest.mark.parametrize(("entries", "asked"), [
    ([failed("charts/A1-end.png"), verdict("charts/A1-end.png")], {}),
    ([verdict("charts/A1-end.png"), failed("receipts/A1-end.png")], {"chart-builder": "A1"})])
def test_the_last_entry_of_a_name_counts(outside: Outside, entries: list[dict[str, object]], asked: dict[str, str]) -> None:
    outside.make(full_plan(), FILES, [*passes(*FILES), *entries])
    ran(run_assets(outside))
    assert ids_asked(outside) == asked


@pytest.mark.parametrize("text", ["", "[]", '{"assets": null}', '{"assets": ["R1.png"]}', '{"assets": [{"path": null}]}', "{}"])
def test_verdicts_that_cant_be_read_are_none(outside: Outside, text: str) -> None:
    """Not even the good entries before a bad one count."""
    outside.make(full_plan(), FILES)
    outside.verdicts.write_text(text, encoding="utf-8")
    assert ran(run_assets(outside)).endswith("(0 builder(s) dispatched), visual-qa PASS on 15 file(s)")
    assert len(outside.shown()) == 15


# ── the whiteboard lane ─────────────────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize(("words", "scope"), [(True, "ALL"), (False, "ALL"), (True, "CH1-CH3")])
def test_what_the_lane_is_handed(outside: Outside, words: bool, scope: str) -> None:
    plan: Plan = {"whiteboards": [row(), row("WB2", 70, 90), row("WB3", 90, 110)]}
    outside.make(plan, ["whiteboard/WB2.mp4"], [verdict("whiteboard/WB2.mp4"), failed("whiteboard/WB3.mp4")])
    spine = outside.spine(words, scope)
    ran(run_assets(outside, scope=scope))
    path = spine.with_name(f"{scope}.c.desilenced.medium-words.json") if words else None
    assert outside.lanes == [LaneCall("assets", outside.project, ["WB1", "WB3"], {
        "WB2.mid.png": verdict("whiteboard/WB2.mp4"), "WB3.mid.png": failed("whiteboard/WB3.mp4")}, path, plan)]


def test_the_real_lane(outside: Outside, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    """whiteboard_samples.py's agents and its render are under it. The beat's clip goes to the common visual-qa like any other."""
    use_lane(monkeypatch, REAL_LANE)
    outside.make({"whiteboards": [row()]})
    assert ran(run_assets(outside)) == "1 asset id(s) built (1 builder(s) dispatched), visual-qa PASS on 1 file(s)"
    assert outside.board.asked == ["whiteboard-builder WB1, 0 still(s) there", "visual-qa WB1, 3 still(s) there",
                                   "render WB1.mp4", "frames of WB1.mp4"]
    assert outside.names_shown() == ["WB1.mid.png"]
    clip = outside.project / "assets" / "whiteboard" / "WB1.mp4"
    assert clip.is_file() and capsys.readouterr().out.splitlines()[:5] == [
        "[longform] assets: dispatching 0 builder(s) in parallel: the whiteboard lane (1 beat(s), one at a time)",
        "[longform] assets: whiteboard-builder WB1 exit 0", "[longform] assets: visual-qa on WB1's 3 still(s)",
        f"[longform] assets: rendering WB1 (SampleWB1, 600 frames) -> {clip}", "chunk 1 of 1"]


def test_the_real_lane_builds_a_rejected_clip_again(outside: Outside, monkeypatch: pytest.MonkeyPatch) -> None:
    """visual-qa failed the clip, so the next run hands the lane its verdict, and the lane tells the builder."""
    use_lane(monkeypatch, REAL_LANE)
    outside.make({"whiteboards": [row()]})
    outside.verdict = outside.verdict._replace(fails={"WB1.mid.png": {"verdict": "FAIL", "defects": ["empty"], "fix": "draw"}})
    assert run_assets(outside).get("status") == "failed"
    outside.verdict = outside.verdict._replace(fails={})
    assert ran(run_assets(outside)) == "1 asset id(s) built (1 builder(s) dispatched), visual-qa PASS on 1 file(s)"
    told = [call.prompt.rpartition("the whole point of the rebuild):\n")[2] for call in outside.board.calls
            if call.agent == "whiteboard-builder"]
    assert told[1:] == ["- WB1: empty -> FIX: draw"]


# ── side by side ────────────────────────────────────────────────────────────────────────────────────────────────────
def test_the_builders_and_the_lane_work_at_the_same_time(outside: Outside) -> None:
    """Each waits until the other is at work."""
    both = threading.Barrier(2, timeout=WAIT)
    outside.while_building, outside.in_the_lane = both.wait, both.wait
    outside.make(full_plan())
    ran(run_assets(outside))


def test_when_the_builders_crash_the_lane_still_ends(outside: Outside) -> None:
    crashed = threading.Event()

    def crash() -> None:
        crashed.set()
        raise OSError("no claude")

    outside.while_building, outside.in_the_lane = crash, lambda: crashed.wait(WAIT)
    outside.make(full_plan())
    with pytest.raises(OSError, match="no claude"):
        run_assets(outside)
    assert (outside.project / "assets" / "whiteboard" / "WB1.mp4").is_file()


def test_when_the_lane_crashes_the_builders_still_end(outside: Outside) -> None:
    crashed = threading.Event()

    def crash() -> None:
        crashed.set()
        raise ValueError("no pen")

    outside.while_building, outside.in_the_lane = lambda: crashed.wait(WAIT), crash
    outside.make(full_plan())
    with pytest.raises(ValueError, match="no pen"):
        run_assets(outside)
    assert (outside.project / "assets" / "title-slides" / "title-card-ch3.png").is_file()


def test_when_both_crash_the_builders_word_counts(outside: Outside) -> None:
    def crash(error: Exception) -> None:
        raise error

    outside.while_building = lambda: crash(OSError("no claude"))
    outside.in_the_lane = lambda: crash(ValueError("no pen"))
    outside.make(full_plan())
    with pytest.raises(OSError, match="no claude"):
        run_assets(outside)


# ── what the other graphs take ──────────────────────────────────────────────────────────────────────────────────────
def test_the_builder_of_each_kind() -> None:
    """vertical_graph.py reads it off this module."""
    assert G.BUILDER_OF == {
        "envato": "envato-sourcer", "chatgpt": "image-gen", "receipt": "receipt-capturer", "clip-insert": "receipt-capturer",
        "chart": "chart-builder", "diagram": "chart-builder", "title": "slide-builder", "card": "slide-builder",
        "whiteboard": "whiteboard-builder"}
