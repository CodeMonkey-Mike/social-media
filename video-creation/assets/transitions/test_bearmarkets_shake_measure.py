"""Pins of _build-bearmarkets-rows.py's measure_shake: what a 60 s Corner Pin master is refused for, and every number
read off a good one (order D3-2). The masters are made up; none is read from the real lib/shake.

Run: python -m pytest -q -p no:cacheprovider video-creation/assets/transitions/test_bearmarkets_shake_measure.py
"""
import re
from pathlib import Path

import pytest

from fake_bearmarkets import B, CORNERS, Row, World, at_rest, shake_master, shake_row_2s, stopped

NAME = "motion-shake-optics-2x-60s.json"
# Angles, lens and lengths go through the processor's own arctan, hypot and sqrt, whose last digit isn't the same on
# every machine. Everything else is compared exactly.
LAST_DIGITS = 1e-12


@pytest.fixture
def world(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> World:
    return World.set_up(monkeypatch, tmp_path)


def by_id(lens: float = 2) -> dict[str, Row]:
    row = shake_row_2s("2x")
    row["params"]["lensK"] = lens
    return {"motion-shake-optics-2x": row, "motion-shake-optics-3x": shake_row_2s("3x")}


def still_master(lens: float) -> Row:
    """Every key the same: a frame laid 5 % outside the picture on every side."""
    still = {c: [list(at_rest(c, 0.05)) for _ in range(1500)] for c in CORNERS}
    return shake_master("2x") | {"lensCurvature": lens} | still


def test_a_missing_master_is_named_with_the_way_to_make_it(world: World, capsys: pytest.CaptureFixture[str]) -> None:
    assert stopped(capsys, B.measure_shake, "2x", {}) == (
        f"shake master missing: {world.shake_dir / NAME} (run with --ingest-shake <study data dir>)")


@pytest.mark.parametrize("corner", CORNERS)
def test_a_master_with_a_short_corner_is_malformed(world: World, capsys: pytest.CaptureFixture[str],
                                                   corner: str) -> None:
    master = shake_master("2x")
    del master[corner][-1]
    world.write_master("2x", master)
    assert stopped(capsys, B.measure_shake, "2x", {}) == f"{NAME}: malformed master"


def test_a_master_of_1499_keys_is_malformed(world: World, capsys: pytest.CaptureFixture[str]) -> None:
    master = shake_master("2x")
    world.write_master("2x", master | {"keys": 1499} | {c: master[c][:-1] for c in CORNERS})
    assert stopped(capsys, B.measure_shake, "2x", {}) == f"{NAME}: malformed master"


def test_a_master_at_another_key_step_is_malformed(world: World, capsys: pytest.CaptureFixture[str]) -> None:
    world.write_master("2x", shake_master("2x") | {"keyStep": 0.05})
    assert stopped(capsys, B.measure_shake, "2x", {}) == f"{NAME}: malformed master"


def test_a_master_through_another_lens_than_its_row_is_refused(world: World,
                                                               capsys: pytest.CaptureFixture[str]) -> None:
    world.write_master("2x", shake_master("2x"))
    assert stopped(capsys, B.measure_shake, "2x", by_id(lens=3)) == f"{NAME}: lens curvature 2.0 != the 2 s row's 3.0"


# The lens curves the picture inwards (a negative curvature), so the middle of each side comes in furthest: only the
# samples along that side can see the edge. Both keys show it as far, and the first is the one named.
@pytest.mark.parametrize(("pinned", "depth"), [
    ({"ul": [-0.05, 0.012], "ur": [1.05, 0.012]}, "-2.3"),
    ({"ll": [-0.05, 0.989], "lr": [1.05, 0.989]}, "-1.2"),
    ({"ul": [0.019, -0.05], "ll": [0.019, 1.05]}, "-3.2"),
    ({"ur": [0.982, -0.05], "lr": [0.982, 1.05]}, "-1.3"),
], ids=["top", "bottom", "left", "right"])
def test_an_edge_that_would_show_is_named_with_its_time(world: World, capsys: pytest.CaptureFixture[str],
                                                        pinned: Row, depth: str) -> None:
    master = still_master(-2.0)
    for key in (10, 900):
        for corner, xy in pinned.items():
            master[corner][key] = xy
    world.write_master("2x", master)
    assert stopped(capsys, B.measure_shake, "2x", by_id(lens=-2)) == (
        f"{NAME}: an edge would be exposed at t = 0.40 s ({depth} px)")


def test_an_edge_exactly_on_the_border_counts_as_exposed(world: World, capsys: pytest.CaptureFixture[str]) -> None:
    world.write_master("2x", still_master(0.0) | {c: [xy] * 1500 for c, xy in CORNERS.items()})
    message = stopped(capsys, B.measure_shake, "2x", by_id(lens=0))
    assert re.fullmatch(re.escape(NAME) + r": an edge would be exposed at t = 0\.00 s \(-?0\.0 px\)", message)


def test_an_edge_a_fifth_of_a_pixel_out_of_sight_is_covered(world: World) -> None:
    still = {c: [list(at_rest(c, 0.0002))] * 1500 for c in CORNERS}
    world.write_master("2x", still_master(0.0) | still)
    assert B.measure_shake("2x", by_id(lens=0))["edge_margin"] == pytest.approx(0.216)


def test_every_number_of_the_2x_master(world: World) -> None:
    path = world.write_master("2x", shake_master("2x"))
    assert B.measure_shake("2x", by_id()) == {
        "n": "2x", "keys": 1500, "dur": 59.96, "lensK": 2.0, "kb": path.stat().st_size / 1000,
        "tx": pytest.approx(17.088000000000193, rel=LAST_DIGITS),
        "ty": pytest.approx(10.58400000000006, rel=LAST_DIGITS),
        "rot": pytest.approx(0.47100760763369764, rel=LAST_DIGITS),
        "scale": pytest.approx(1.1000041166666668, rel=LAST_DIGITS),
        "edge_margin": pytest.approx(24.799362547425744, rel=LAST_DIGITS), "edge_t": 0.84}


def test_every_number_of_the_3x_master(world: World) -> None:
    path = world.write_master("3x", shake_master("3x") | {"durationSeconds": 59.5})
    assert B.measure_shake("3x", by_id()) == {
        "n": "3x", "keys": 1500, "dur": 59.5, "lensK": 3.5, "kb": path.stat().st_size / 1000,
        "tx": pytest.approx(34.17600000000016, rel=LAST_DIGITS),
        "ty": pytest.approx(21.16800000000012, rel=LAST_DIGITS),
        "rot": pytest.approx(0.9294354268229701, rel=LAST_DIGITS),
        "scale": pytest.approx(1.1199977333333333, rel=LAST_DIGITS),
        "edge_margin": pytest.approx(11.12927475557376, rel=LAST_DIGITS), "edge_t": 2.04}


@pytest.mark.parametrize(("tilted", "margin"), [
    ({"ul": [-0.05, 0.002], "ur": [1.05, 0.013]}, 2.108602399654545),
    ({"ul": [0.012, -0.05], "ll": [0.017, 1.05]}, 4.525726381534385),
], ids=["top", "left"])
def test_the_margin_is_read_every_8_px_along_a_side(world: World, tilted: Row, margin: float) -> None:
    """A tilted edge under an inward lens: the nearest sample is out along the side, not at a corner."""
    master = still_master(-2.0)
    for corner, xy in tilted.items():
        master[corner][20] = xy
    world.write_master("2x", master)
    measured = B.measure_shake("2x", by_id(lens=-2))
    assert measured["edge_margin"] == pytest.approx(margin, rel=LAST_DIGITS)
    assert measured["edge_t"] == 0.8
