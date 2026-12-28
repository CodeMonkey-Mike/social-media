"""Pins of _build-bearmarkets-rows.py's merge: the five rows go into library.json by id, each in its place, no other row
is touched, and nothing is written when anything is wrong (order D3-2). The library is a small made-up one in pytest's
temp folder.

Run: python -m pytest -q -p no:cacheprovider video-creation/assets/transitions/test_bearmarkets_merge.py
"""
import json
from pathlib import Path

import pytest

from fake_bearmarkets import B, Row, World, catalog_rows, stopped

NOTE = (" BEAR MARKETS 5 (added 2026-10-25, _build-bearmarkets-rows.py, the transitions Mike's 2022 video '044 Bear "
        "Markets' used): motion-shake-optics-2x-long / -3x-long (MotionShake + the full 60 s Corner Pin masters in "
        "lib/shake/), zoom-mirror-punch-in (MirrorZoomPunch, the Finzar Nice Camera Shake preset), scary-pumpkin-fire "
        "(AlphaPlate, the transparent jack-o-lantern fire plate lib/scary/scary-pumpkin-fire.webm), scary-6-normal75 "
        "(StingerPlate blend normal 0.6, the Bear Markets look of scary-6).")
FIVE = {"motion-shake-optics-2x-long": "MOTION", "motion-shake-optics-3x-long": "MOTION", "zoom-mirror-punch-in": "ZOOM",
        "scary-pumpkin-fire": "SCARY", "scary-6-normal75": "SCARY"}


@pytest.fixture
def world(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> World:
    return World.set_up(monkeypatch, tmp_path)


def built(label: str = "built") -> list[Row]:
    """The five rows, in the order the build hands them over."""
    return [{"id": i, "category": category, "label": f"{label} · {i}"} for i, category in FIVE.items()]


def plain(*rows: tuple[str, str]) -> list[Row]:
    return [{"id": i, "category": category} for i, category in rows]


def ids(world: World) -> list[str]:
    return [r["id"] for r in world.library_rows()]


def refused(world: World, capsys: pytest.CaptureFixture[str], rows: list[Row]) -> str:
    """The stop, after which library.json is as it was."""
    before = world.library.read_bytes()
    message = stopped(capsys, B.merge, rows)
    assert world.library.read_bytes() == before
    return message


def test_a_library_that_would_be_reformatted_is_refused(world: World, capsys: pytest.CaptureFixture[str]) -> None:
    """As Python writes it: its own 2e-05 where JavaScript wrote 0.00002."""
    document = {"$doc": "The catalog.", "transitions": [{"id": "zoom-in-1", "category": "ZOOM", "amount": 0.00002}]}
    world.library.write_text(json.dumps(document, indent=2), encoding="utf-8", newline="\n")
    assert refused(world, capsys, built()) == (
        "library.json does not round-trip byte-identically through the JS-compatible serializer; refusing to write "
        "(it would reformat other rows)")


def test_on_a_first_build_each_row_goes_after_its_family(world: World) -> None:
    world.write_library(catalog_rows())
    assert B.merge(built()) == (8, 13, True)
    assert ids(world) == [
        "zoom-in-1", "zoom-mirror-punch-in",
        "motion-shake-optics-2x", "motion-shake-optics-3x", "motion-shake-optics-6x", "motion-shake-optics-2x-long",
        "motion-shake-optics-3x-long", "motion-last",
        "scary-6", "scary-6-normal75", "scary-7", "scary-pumpkin-fire",
        "light-1"]


def test_with_no_row_to_follow_a_row_goes_last_in_its_category(world: World) -> None:
    world.write_library(plain(("scary-1", "SCARY"), ("motion-1", "MOTION"), ("scary-2", "SCARY"), ("light-1", "LIGHT")))
    B.merge([r for r in built() if r["id"] != "zoom-mirror-punch-in"])
    assert ids(world) == ["scary-1", "motion-1", "motion-shake-optics-2x-long", "motion-shake-optics-3x-long", "scary-2",
                          "scary-pumpkin-fire", "scary-6-normal75", "light-1"]


def test_with_no_row_of_its_category_a_row_goes_last_in_the_file(world: World) -> None:
    world.write_library(plain(("light-1", "LIGHT"), ("light-2", "LIGHT")))
    B.merge(built())
    assert ids(world) == ["light-1", "light-2", *FIVE]


def test_a_row_that_is_there_already_is_replaced_where_it_is(world: World) -> None:
    rows = plain(("scary-6-normal75", "SCARY"), ("scary-6", "SCARY"), ("motion-shake-optics-3x-long", "MOTION"),
                 ("scary-pumpkin-fire", "SCARY"), ("light-1", "LIGHT"), ("zoom-mirror-punch-in", "ZOOM"),
                 ("motion-shake-optics-2x-long", "MOTION"))
    world.write_library(rows)
    assert B.merge(built()) == (7, 7, True)
    new = {r["id"]: r for r in built()}
    assert world.library_rows() == [new.get(r["id"], r) for r in rows]


def test_the_file_is_written_as_javascript_would_and_the_doc_gets_its_note(world: World) -> None:
    world.write_library([{"id": "zoom-in-1", "category": "ZOOM", "amount": 0.00002}], doc="The catalog · all of it.")
    B.merge([{"id": "zoom-mirror-punch-in", "category": "ZOOM", "label": "Zoom · In", "durationSeconds": 6.0}])
    assert world.library.read_bytes().decode("utf-8") == """\
{
  "$doc": "The catalog · all of it.%s",
  "$schema_note": "made up",
  "transitions": [
    {
      "id": "zoom-in-1",
      "category": "ZOOM",
      "amount": 0.00002
    },
    {
      "id": "zoom-mirror-punch-in",
      "category": "ZOOM",
      "label": "Zoom · In",
      "durationSeconds": 6
    }
  ]
}""" % NOTE


def test_a_second_run_leaves_the_file_as_it_is(world: World) -> None:
    world.write_library(catalog_rows())
    B.merge(built())
    first = world.library.read_bytes()
    assert B.merge(built()) == (13, 13, False)
    assert world.library.read_bytes() == first
    assert json.loads(first.decode("utf-8"))["$doc"] == "The catalog." + NOTE


def test_a_note_that_is_there_without_its_leading_space_is_not_added_again(world: World) -> None:
    world.write_library(plain(("zoom-in-1", "ZOOM")), doc=NOTE.strip() + " And more.")
    B.merge(built())
    assert json.loads(world.library.read_text(encoding="utf-8"))["$doc"] == NOTE.strip() + " And more."


@pytest.mark.parametrize("foreign", ["light-1", "a-new-one"])
def test_a_row_the_build_does_not_own_is_never_changed_or_added(world: World, capsys: pytest.CaptureFixture[str],
                                                                foreign: str) -> None:
    world.write_library(catalog_rows())
    assert refused(world, capsys, [*built(), {"id": foreign, "category": "LIGHT"}]) == (
        "merge would change a row this build does not own")


@pytest.mark.parametrize("twice", ["light-1", "scary-pumpkin-fire"])
def test_an_id_that_is_there_twice_is_refused(world: World, capsys: pytest.CaptureFixture[str], twice: str) -> None:
    world.write_library([*catalog_rows(), *plain((twice, "LIGHT"), (twice, "LIGHT"))])
    assert refused(world, capsys, built()) == "duplicate ids after merge"
