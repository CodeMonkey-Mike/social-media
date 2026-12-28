"""Pins of _build-bearmarkets-rows.py --ingest-shake: what a Corner Pin export is refused for, in which order and in
which words, and the master written from a good one, byte for byte (order D3-2). Every export here is made up.

Run: python -m pytest -q -p no:cacheprovider video-creation/assets/transitions/test_bearmarkets_shake_ingest.py
"""
import json
from pathlib import Path

import pytest

from fake_bearmarkets import (B, CORNERS, EXPORT_NAME, KEYS, Row, World, corner_xy, shake_export, shake_row_2s,
                              stopped)

NAME = "motion-shake-optics-2x-60s-cornerpin.json"
AXES = {"t": 0, "x": 1, "y": 2}


@pytest.fixture
def world(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> World:
    world = World.set_up(monkeypatch, tmp_path)
    (tmp_path / "study").mkdir()
    return world


def rows() -> dict[str, Row]:
    return {f"motion-shake-optics-{n}": shake_row_2s(n) for n in ("2x", "3x")}


def refused(world: World, capsys: pytest.CaptureFixture[str], by_id: dict[str, Row]) -> str:
    message = stopped(capsys, B.ingest_shake, world.root / "study", by_id)
    assert not list(world.shake_dir.iterdir())
    return message


def test_the_stops_come_in_this_order(world: World, capsys: pytest.CaptureFixture[str]) -> None:
    """An export with every fault at once: each stop is the first fault that's left, and then that one is mended."""
    by_id: dict[str, Row] = {}
    assert refused(world, capsys, by_id) == f"shake export missing: {world.root / 'study' / NAME}"
    export: Row = shake_export("2x") | {"preset": "Another shake", "lens_curvature": 2.5}
    good_first, good_grid = export["upper_left"], export["upper_right"]
    export["upper_left"] = good_first[:-1]
    export["upper_right"] = [[t + 0.01, x, y] for t, x, y in good_grid]
    world.write_export("2x", export)
    assert refused(world, capsys, by_id) == f"{NAME}: preset 'Another shake', expected 'Motion Shake Optics - 2x'"
    export["preset"] = "Motion Shake Optics - 2x"
    world.write_export("2x", export)
    assert refused(world, capsys, by_id) == f"{NAME}: expected 1500 keys every 0.04 s from 0, got 1499"
    export["upper_left"] = good_first
    world.write_export("2x", export)
    assert refused(world, capsys, by_id) == f"{NAME}: corner ur keys are not on the shared time grid"
    export["upper_right"] = good_grid
    world.write_export("2x", export)
    assert refused(world, capsys, by_id) == (
        "library row motion-shake-optics-2x missing (the 2 s row the long one extends)")
    by_id = rows()
    by_id["motion-shake-optics-2x"]["params"]["ul"][0]["x"] += 0.5
    assert refused(world, capsys, by_id) == f"{NAME}: lens curvature 2.5 != row lensK 2"
    export["lens_curvature"] = 2
    world.write_export("2x", export)
    assert refused(world, capsys, by_id) == (
        f"{NAME}: its first 53 keys differ from the inline 2 s row by 0.500000 (> 1.5e-4)")


def test_an_export_with_no_preset_is_refused(world: World, capsys: pytest.CaptureFixture[str]) -> None:
    export = shake_export("2x")
    del export["preset"]
    world.write_export("2x", export)
    assert refused(world, capsys, rows()) == f"{NAME}: preset None, expected 'Motion Shake Optics - 2x'"


def test_a_key_off_the_grid_is_refused(world: World, capsys: pytest.CaptureFixture[str]) -> None:
    export = shake_export("2x")
    for name in EXPORT_NAME.values():
        export[name][700][0] += 2e-6
    world.write_export("2x", export)
    assert refused(world, capsys, rows()) == f"{NAME}: expected 1500 keys every 0.04 s from 0, got 1500"


def test_a_key_less_than_a_millionth_of_a_second_off_is_on_the_grid(world: World) -> None:
    for n in ("2x", "3x"):
        export = shake_export(n)
        for name in EXPORT_NAME.values():
            export[name][700][0] += 5e-7
        world.write_export(n, export)
    B.ingest_shake(world.root / "study", rows())
    assert [world.master_path(n).is_file() for n in ("2x", "3x")] == [True, True]


@pytest.mark.parametrize("corner", ["ur", "ll", "lr"])
def test_a_corner_off_the_shared_grid_is_named(world: World, capsys: pytest.CaptureFixture[str], corner: str) -> None:
    export = shake_export("2x")
    export[EXPORT_NAME[corner]][1499][0] += 1e-9
    world.write_export("2x", export)
    assert refused(world, capsys, rows()) == f"{NAME}: corner {corner} keys are not on the shared time grid"


@pytest.mark.parametrize("axis", AXES)
@pytest.mark.parametrize("corner", CORNERS)
def test_every_corner_and_axis_is_held_against_the_inline_row(world: World, capsys: pytest.CaptureFixture[str],
                                                              corner: str, axis: str) -> None:
    by_id = rows()
    x, y = corner_xy("2x", corner, 52)
    exported = {"t": 52 * 0.04, "x": x + 3e-7, "y": y - 3e-7}
    by_id["motion-shake-optics-2x"]["params"][corner][52][axis] = exported[axis] - 1.51e-4
    world.write_export("2x", shake_export("2x"))
    assert refused(world, capsys, by_id) == (
        f"{NAME}: its first 53 keys differ from the inline 2 s row by 0.000151 (> 1.5e-4)")


def test_a_difference_of_0_000149_is_let_through_and_written_down(world: World,
                                                                  capsys: pytest.CaptureFixture[str]) -> None:
    by_id = rows()
    by_id["motion-shake-optics-2x"]["params"]["ll"][3]["x"] -= 1.487e-4
    for n in ("2x", "3x"):
        world.write_export(n, shake_export(n))
    B.ingest_shake(world.root / "study", by_id)
    doc = json.loads(world.master_path("2x").read_text(encoding="utf-8"))["$doc"]
    assert "(max diff 0.000149)" in doc
    assert "inline-row match 0.000149)" in capsys.readouterr().out.splitlines()[0]


def doc_of(n: str) -> str:
    return (f"Full 60 s Corner Pin master of the Swiftly Studio 850 preset 'Motion Shake Optics - {n}' (AE Corner Pin, "
            "all four corners keyed every 0.04 s = a baked real handheld wiggle; continuous-Bezier keys, sampled "
            "linearly key to key by MotionShake like the inline rows). Read from the '044 Bear Markets' Premiere "
            "project (the preset instance as applied, which starts the track at t = 0); its first 2.08 s are the inline "
            f"keys of library row motion-shake-optics-{n} (max diff 0.000100). Used by library row "
            f"motion-shake-optics-{n}-long via params.track. Written by assets/transitions/_build-bearmarkets-rows.py "
            "--ingest-shake; do not hand-edit.")


def master_text(n: str, lens: str, md5: str) -> str:
    """The master as it is on disk: one line, no spaces, x and y at six decimals."""
    corners = ",".join(f'"{c}":[' + ",".join(f"[{x},{y}]" for x, y in (corner_xy(n, c, i) for i in range(KEYS))) + "]"
                       for c in ("ul", "ur", "ll", "lr"))
    return (f'{{"$doc":"{doc_of(n)}","preset":"Motion Shake Optics - {n}","keyStep":0.04,"keys":1500,'
            '"durationSeconds":59.96,"coords":"frame fractions (x * width, y * height = px); key i at t = i * keyStep",'
            f'"lensCurvature":{lens},"sourceDataMd5":{md5},{corners}}}\n')


def test_both_masters_are_written_and_reported(world: World, capsys: pytest.CaptureFixture[str]) -> None:
    export_3x = shake_export("3x")
    del export_3x["corner_data_md5"]
    world.write_export("2x", shake_export("2x"))
    world.write_export("3x", export_3x)
    B.ingest_shake(world.root / "study", rows())
    assert world.master_path("2x").read_bytes().decode("utf-8") == master_text("2x", "2.0", '"md5 · 2x"')
    assert world.master_path("3x").read_bytes().decode("utf-8") == master_text("3x", "3.5", "null")
    shown = [world.master_path(n).relative_to(world.root) for n in ("2x", "3x")]
    kb = [f"{len(world.master_path(n).read_bytes()) / 1000:.0f}" for n in ("2x", "3x")]
    assert capsys.readouterr().out == (f"  ingested {shown[0]} ({kb[0]} KB, inline-row match 0.000100)\n"
                                       f"  ingested {shown[1]} ({kb[1]} KB, inline-row match 0.000100)\n")


def test_the_2x_master_is_there_already_when_the_3x_export_is_missing(world: World,
                                                                      capsys: pytest.CaptureFixture[str]) -> None:
    world.write_export("2x", shake_export("2x"))
    with pytest.raises(SystemExit):
        B.ingest_shake(world.root / "study", rows())
    said = capsys.readouterr()
    assert said.out.startswith("  ingested ") and said.out.count("\n") == 1
    missing = world.root / "study" / "motion-shake-optics-3x-60s-cornerpin.json"
    assert said.err == f"BEAR MARKETS BUILD FAIL: shake export missing: {missing}\n"
    assert [world.master_path(n).is_file() for n in ("2x", "3x")] == [True, False]
