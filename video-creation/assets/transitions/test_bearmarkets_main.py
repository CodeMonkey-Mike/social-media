"""Pins of _build-bearmarkets-rows.py's main(): its options, everything it prints, the order it works in, and the files
it leaves (order D3-2). It runs in this process, on a made-up transitions folder: never the script itself, which would
rewrite the real library.json.

Run: python -m pytest -q -p no:cacheprovider video-creation/assets/transitions/test_bearmarkets_main.py
"""
import json
from pathlib import Path

import pytest

from fake_bearmarkets import (B, PLATE_BYTES, World, alpha_frames, catalog_rows, run_main, shake_export,
                              shake_master, stopped)

FIVE = ["motion-shake-optics-2x-long", "motion-shake-optics-3x-long", "zoom-mirror-punch-in", "scary-pumpkin-fire",
        "scary-6-normal75"]
MEASURED = """\

shake   keys  dur s  lensK  tx px  ty px  roll overscan  edge margin    KB
2x      1500  59.96      2     17     11  0.47   10.00%    24.8 px@0.84s   112
3x      1500  59.96    3.5     34     21  0.93   12.00%    11.1 px@2.04s   111

pumpkin plate: 306 frames, 1.3 MB, md5 76d6bc2a38, alpha 9-251; window 305 f, swap frame 275 (cut 0.903), swap +4.07 s from the TransitionClip cut frame
  opaque share (alpha > 0.95) at 113 % / y +15: +0.0s 0% · +0.7s 2% · +1.0s 4% · +1.5s 6% · +1.9s 9% · +2.1s 10% · +3.0s 18% · +5.0s 43% · +8.0s 87% · +9.0s 96% · +9.2s 98% · +10.1s 92%
  first frame >= 90 %: 250 (+8.33 s), max 99.6 %
"""


@pytest.fixture
def world(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> World:
    return World.set_up(monkeypatch, tmp_path)


def test_a_report_prints_the_measurements_and_writes_nothing(world: World, monkeypatch: pytest.MonkeyPatch,
                                                             capsys: pytest.CaptureFixture[str]) -> None:
    library = world.ready_to_build()
    before = {p: p.stat().st_mtime_ns for p in world.root.rglob("*")}
    run_main(monkeypatch, "--report")
    assert capsys.readouterr().out == MEASURED
    assert {p: p.stat().st_mtime_ns for p in world.root.rglob("*")} == before
    assert world.library.read_bytes() == library


def test_the_build_prints_them_too_and_merges_the_five_rows(world: World, monkeypatch: pytest.MonkeyPatch,
                                                            capsys: pytest.CaptureFixture[str]) -> None:
    world.ready_to_build()
    run_main(monkeypatch)
    assert capsys.readouterr().out == (
        MEASURED + "\nBEAR MARKETS BUILD OK: 5 rows merged into library.json (8 -> 13 rows)\n")
    rows = {r["id"]: r for r in world.library_rows()}
    before = {r["id"]: r for r in catalog_rows()}
    assert {i: rows[i] for i in before} == before
    masters = {n: B.measure_shake(n, before) for n in ("2x", "3x")}
    made = [B.shake_row(masters["2x"], "2x"), B.shake_row(masters["3x"], "3x"), B.punch_row(),
            B.pumpkin_row(B.measure_pumpkin()), B.normal75_row(before["scary-6"])]
    assert list(rows) == [
        "zoom-in-1", "zoom-mirror-punch-in",
        "motion-shake-optics-2x", "motion-shake-optics-3x", "motion-shake-optics-6x", "motion-shake-optics-2x-long",
        "motion-shake-optics-3x-long", "motion-last",
        "scary-6", "scary-6-normal75", "scary-7", "scary-pumpkin-fire", "light-1"]
    assert {i: B.js_dump(rows[i]) for i in FIVE} == {i: B.js_dump(r) for i, r in zip(FIVE, made, strict=True)}


def test_a_second_build_says_the_file_is_unchanged(world: World, monkeypatch: pytest.MonkeyPatch,
                                                   capsys: pytest.CaptureFixture[str]) -> None:
    world.ready_to_build()
    run_main(monkeypatch)
    built = world.library.read_bytes()
    capsys.readouterr()
    run_main(monkeypatch)
    assert capsys.readouterr().out == (
        MEASURED + "\nBEAR MARKETS BUILD OK: 5 rows merged into library.json (13 -> 13 rows, file unchanged)\n")
    assert world.library.read_bytes() == built


def test_a_plate_that_never_gets_nine_tenths_opaque_is_printed_so(world: World, monkeypatch: pytest.MonkeyPatch,
                                                                  capsys: pytest.CaptureFixture[str]) -> None:
    world.ready_to_build()
    world.write_plate(alpha_frames(305, block=lambda f: (400, 200)).tobytes())
    run_main(monkeypatch, "--report")
    assert capsys.readouterr().out.endswith("  first frame >= 90 %: None (+0.00 s), max 68.9 %\n")


def test_the_opaque_share_is_printed_for_these_frames(world: World, monkeypatch: pytest.MonkeyPatch,
                                                      capsys: pytest.CaptureFixture[str]) -> None:
    """Only the twelve printed frames are opaque here, so a share read off a neighbour would be 0 %."""
    printed = [0, 21, 30, 45, 57, 63, 90, 150, 240, 270, 275, 304]
    world.ready_to_build()
    world.write_plate(alpha_frames(block=lambda f: (480, 270) if f in printed else (0, 0)).tobytes())
    run_main(monkeypatch, "--report")
    assert capsys.readouterr().out.splitlines()[6] == (
        "  opaque share (alpha > 0.95) at 113 % / y +15: +0.0s 100% · +0.7s 100% · +1.0s 100% · +1.5s 100% · +1.9s 100% · "
        "+2.1s 100% · +3.0s 100% · +5.0s 100% · +8.0s 100% · +9.0s 100% · +9.2s 100% · +10.1s 100%")


def test_both_ingests_come_before_the_measuring(world: World, monkeypatch: pytest.MonkeyPatch,
                                                capsys: pytest.CaptureFixture[str]) -> None:
    """With no master and no plate yet: the build can only measure what the ingests have just made."""
    world.write_library(catalog_rows())
    world.outside.alpha = alpha_frames().tobytes()
    for n in ("2x", "3x"):
        world.write_export(n, shake_export(n))
    source = world.root / "evil-pumpkin.mov"
    source.write_bytes(b"made-up source")
    run_main(monkeypatch, "--ingest-shake", str(world.root / "study"), "--ingest-pumpkin", str(source))
    said = capsys.readouterr().out.splitlines()
    assert [line.split(" (")[0] for line in said[:3]] == [
        f"  ingested {p.relative_to(world.root)}"
        for p in (world.master_path("2x"), world.master_path("3x"), world.plate)]
    assert said[-1] == "BEAR MARKETS BUILD OK: 5 rows merged into library.json (8 -> 13 rows)"
    assert [(cmd[0], binary) for cmd, binary in world.outside.commands] == [
        ("ffmpeg", False), ("ffprobe", False), ("ffmpeg", True)]
    assert world.plate.read_bytes() == PLATE_BYTES


def test_a_bad_shake_export_stops_it_before_the_pumpkin_is_transcoded(world: World, monkeypatch: pytest.MonkeyPatch,
                                                                      capsys: pytest.CaptureFixture[str]) -> None:
    world.write_library(catalog_rows())
    source = world.root / "evil-pumpkin.mov"
    source.write_bytes(b"made-up source")
    message = stopped(capsys, run_main, monkeypatch, "--ingest-shake", str(world.root / "study"),
                      "--ingest-pumpkin", str(source))
    assert message.startswith("shake export missing: ")
    assert world.outside.commands == []


def test_the_shakes_are_measured_before_the_plate(world: World, monkeypatch: pytest.MonkeyPatch,
                                                  capsys: pytest.CaptureFixture[str]) -> None:
    world.write_library(catalog_rows())
    assert stopped(capsys, run_main, monkeypatch).startswith(f"shake master missing: {world.master_path('2x')} ")
    world.write_master("2x", shake_master("2x"))
    assert stopped(capsys, run_main, monkeypatch).startswith(f"shake master missing: {world.master_path('3x')} ")
    world.write_master("3x", shake_master("3x"))
    assert stopped(capsys, run_main, monkeypatch).startswith(f"pumpkin plate missing: {world.plate} ")


@pytest.mark.parametrize("engine", [None, "Motion"])
def test_a_library_without_its_scary_6_stops_the_build(world: World, monkeypatch: pytest.MonkeyPatch,
                                                       capsys: pytest.CaptureFixture[str], engine: str | None) -> None:
    """No scary-6 at all, or one on another engine. Nothing is printed or written, not even for --report."""
    world.ready_to_build()
    rows = [r for r in catalog_rows() if r["id"] != "scary-6"]
    if engine:
        rows.append({"id": "scary-6", "category": "SCARY", "engine": engine, "params": {}})
    library = world.write_library(rows)
    for options in ([], ["--report"]):
        assert stopped(capsys, run_main, monkeypatch, *options) == (
            "library row scary-6 (StingerPlate) missing: run _build-scary-rows.py first")
    assert world.library.read_bytes() == library


def test_a_stop_is_one_line_on_stderr_and_exit_code_1(capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit) as stop:
        B.die("no such plate · 1")
    assert stop.value.code == 1
    assert tuple(capsys.readouterr()) == ("", "BEAR MARKETS BUILD FAIL: no such plate · 1\n")


def test_the_help_names_the_three_options(world: World, monkeypatch: pytest.MonkeyPatch,
                                          capsys: pytest.CaptureFixture[str]) -> None:
    monkeypatch.setenv("COLUMNS", "100")
    with pytest.raises(SystemExit) as stop:
        run_main(monkeypatch, "--help")
    assert stop.value.code == 0
    assert capsys.readouterr().out == """\
usage: _build-bearmarkets-rows.py [-h] [--ingest-shake INGEST_SHAKE]
                                  [--ingest-pumpkin INGEST_PUMPKIN] [--report]

_build-bearmarkets-rows.py -- the transitions Mike's 2022 video "044 Bear Markets" used in its
first 1:50 that the

options:
  -h, --help            show this help message and exit
  --ingest-shake INGEST_SHAKE
                        folder holding motion-shake-optics-{2x,3x}-60s-cornerpin.json (the study
                        exports)
  --ingest-pumpkin INGEST_PUMPKIN
                        the 4K ProRes 4444 alpha source evil-pumpkin-with-fire-...-utc.mov
  --report              print the measurements, write nothing
"""


def test_the_masters_and_the_library_are_what_the_build_reads(world: World, monkeypatch: pytest.MonkeyPatch,
                                                              capsys: pytest.CaptureFixture[str]) -> None:
    """The lens is the 2 s row's, so a library whose row says another one stops the build."""
    world.ready_to_build()
    document = json.loads(world.library.read_text(encoding="utf-8"))
    document["transitions"][2]["params"]["lensK"] = 4
    world.library.write_text(json.dumps(document), encoding="utf-8")
    assert stopped(capsys, run_main, monkeypatch) == (
        "motion-shake-optics-3x-60s.json: lens curvature 3.5 != the 2 s row's 4.0")
