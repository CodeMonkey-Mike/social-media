"""Pins of _build-bearmarkets-rows.py's pumpkin fire plate: the ffmpeg command that makes it, what a plate is refused
for, and every number measured off its alpha (order D3-2). ffprobe and ffmpeg never run: fake_bearmarkets.Outside
answers for them, with frames made here.

Run: python -m pytest -q -p no:cacheprovider video-creation/assets/transitions/test_bearmarkets_pumpkin.py
"""
import builtins
from pathlib import Path

import pytest

from fake_bearmarkets import (B, FRAMES, PLATE_BYTES, World, alpha_frames, covered_share, opaque_block, plate_stream,
                              stopped)

ROUND = builtins.round


@pytest.fixture
def world(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> World:
    return World.set_up(monkeypatch, tmp_path)


# ---------------------------------------------------------------- the ingest


def test_a_missing_source_is_named(world: World, capsys: pytest.CaptureFixture[str]) -> None:
    source = world.root / "evil-pumpkin.mov"
    assert stopped(capsys, B.ingest_pumpkin, source) == f"pumpkin source missing: {source}"
    assert world.outside.commands == []


def test_the_source_is_transcoded_beside_the_plate_and_then_put_in_its_place(
        world: World, capsys: pytest.CaptureFixture[str]) -> None:
    source = world.root / "evil-pumpkin.mov"
    source.write_bytes(b"made-up source")
    B.ingest_pumpkin(source)
    written = world.plate.with_name("scary-pumpkin-fire.tmp.webm")
    assert world.outside.commands == [([
        "ffmpeg", "-v", "error", "-y", "-i", str(source), "-map", "0:v:0", "-frames:v", "306", "-an",
        "-vf", "scale=1920:1080:flags=lanczos,scale=in_color_matrix=bt709:in_range=tv:out_range=pc,format=gbrap16le,"
               "unpremultiply=inplace=1,scale=out_color_matrix=bt709:out_range=tv,format=yuva420p",
        "-c:v", "libvpx-vp9", "-pix_fmt", "yuva420p", "-b:v", "0", "-crf", "24",
        "-row-mt", "1", "-threads", "16", "-deadline", "good", "-cpu-used", "2", "-auto-alt-ref", "0",
        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
        str(written)], False)]
    assert (world.plate.read_bytes() == PLATE_BYTES, written.exists()) == (True, False)
    assert capsys.readouterr().out == (
        f"  ingested {world.plate.relative_to(world.root)} (1.3 MB, VP9 alpha, 306 frames)\n")


def test_a_plate_that_is_there_already_is_replaced(world: World) -> None:
    world.write_plate(alpha=b"")
    world.plate.write_bytes(b"the plate of an older ingest")
    source = world.root / "evil-pumpkin.mov"
    source.write_bytes(b"made-up source")
    B.ingest_pumpkin(source)
    assert world.plate.read_bytes() == PLATE_BYTES


# ---------------------------------------------------------------- the stops


def test_the_stops_come_in_this_order(world: World, capsys: pytest.CaptureFixture[str]) -> None:
    """A plate with every fault at once: each stop is the first fault that's left, and then that one is mended."""
    outside = world.outside
    assert stopped(capsys, B.measure_pumpkin) == (
        f"pumpkin plate missing: {world.plate} (run with --ingest-pumpkin <source .mov>)")
    assert outside.commands == []
    world.write_plate(alpha=b"")
    outside.streams = [plate_stream(codec_name="h264", tags={}), {"codec_type": "audio"}]
    assert stopped(capsys, B.measure_pumpkin) == (
        "pumpkin plate must hold exactly one video stream and no audio, has ['video', 'audio']")
    del outside.streams[1]
    assert stopped(capsys, B.measure_pumpkin) == "pumpkin plate is h264 1920x1080 @ 30/1, expected vp9 1920x1080 @ 30"
    outside.streams = [plate_stream(tags={})]
    assert stopped(capsys, B.measure_pumpkin) == (
        "pumpkin plate carries no alpha_mode=1 tag (the VP9 alpha plane is missing)")
    assert [cmd[0] for cmd, _ in outside.commands] == ["ffprobe"] * 3
    outside.streams = [plate_stream()]
    assert stopped(capsys, B.measure_pumpkin) == "pumpkin plate has 0 frames, the window needs 305"
    outside.alpha = bytes(480 * 270 * 305)
    assert stopped(capsys, B.measure_pumpkin) == (
        "pumpkin plate alpha is flat (no transparency survived the transcode)")


def test_a_plate_of_sound_only_is_refused(world: World, capsys: pytest.CaptureFixture[str]) -> None:
    world.write_plate(alpha=b"")
    world.outside.streams = [{"codec_type": "audio"}]
    assert stopped(capsys, B.measure_pumpkin) == (
        "pumpkin plate must hold exactly one video stream and no audio, has ['audio']")


@pytest.mark.parametrize(("changes", "seen"), [
    ({"codec_name": "vp8"}, "vp8 1920x1080 @ 30/1"),
    ({"width": 3840}, "vp9 3840x1080 @ 30/1"),
    ({"height": 1088}, "vp9 1920x1088 @ 30/1"),
    ({"r_frame_rate": "30000/1001"}, "vp9 1920x1080 @ 30000/1001"),
])
def test_another_codec_size_or_rate_is_refused(world: World, capsys: pytest.CaptureFixture[str],
                                               changes: dict[str, object], seen: str) -> None:
    world.write_plate(alpha=b"")
    world.outside.streams = [plate_stream(**changes)]
    assert stopped(capsys, B.measure_pumpkin) == f"pumpkin plate is {seen}, expected vp9 1920x1080 @ 30"


@pytest.mark.parametrize("tags", [None, {"ENCODER": "x"}, {"alpha_mode": "0"}, {"ALPHA_MODE": "0"},
                                  {"alpha_mode": "0", "ALPHA_MODE": "1"}])
def test_a_plate_with_no_alpha_tag_is_refused(world: World, capsys: pytest.CaptureFixture[str],
                                              tags: dict[str, str] | None) -> None:
    world.write_plate(alpha=b"")
    stream = plate_stream(tags=tags)
    if tags is None:
        del stream["tags"]
    world.outside.streams = [stream]
    assert stopped(capsys, B.measure_pumpkin) == (
        "pumpkin plate carries no alpha_mode=1 tag (the VP9 alpha plane is missing)")


@pytest.mark.parametrize("tags", [{"alpha_mode": 1}, {"ALPHA_MODE": "1"}])
def test_either_spelling_of_the_alpha_tag_is_taken(world: World, capsys: pytest.CaptureFixture[str],
                                                   tags: dict[str, object]) -> None:
    world.write_plate(alpha=b"")
    world.outside.streams = [plate_stream(tags=tags)]
    assert stopped(capsys, B.measure_pumpkin) == "pumpkin plate has 0 frames, the window needs 305"


def test_a_frame_short_of_the_window_is_refused(world: World, capsys: pytest.CaptureFixture[str]) -> None:
    world.write_plate(alpha=alpha_frames(305).tobytes()[:-1])
    assert stopped(capsys, B.measure_pumpkin) == "pumpkin plate has 304 frames, the window needs 305"


def test_a_plate_that_is_opaque_throughout_is_flat(world: World, capsys: pytest.CaptureFixture[str]) -> None:
    world.write_plate(alpha=b"\xff" * (480 * 270 * 305))
    assert stopped(capsys, B.measure_pumpkin) == (
        "pumpkin plate alpha is flat (no transparency survived the transcode)")


def test_a_cut_that_would_swap_on_another_frame_is_refused(world: World, monkeypatch: pytest.MonkeyPatch,
                                                           capsys: pytest.CaptureFixture[str]) -> None:
    """Four decimals always land the cut on its frame; rounded to one, it falls a frame early, and the check says so."""
    def to_one_decimal(number: float, digits: int) -> float:
        assert digits == 4
        return ROUND(number, 1)
    world.write_plate(alpha=alpha_frames().tobytes())
    with monkeypatch.context() as coarse:
        coarse.setattr(builtins, "round", to_one_decimal)
        message = stopped(capsys, B.measure_pumpkin)
    assert message == "pumpkin cut 0.9 swaps on frame 274, expected 275"


# ---------------------------------------------------------------- the numbers


def test_every_number_measured_off_the_plate(world: World) -> None:
    world.write_plate(alpha=alpha_frames().tobytes() + b"the start of one more frame")
    covered = [covered_share(*opaque_block(f)) for f in range(FRAMES)]
    assert B.measure_pumpkin() == {
        "frames": 306, "mb": 1.3, "win": 305, "swap": 275, "cut": 0.9030,
        "cov": covered, "cov_swap": covered[275], "cov_19": covered[57], "cov_0": covered[0],
        "first90": 250, "cov_max": covered[280], "alpha_min": 9, "alpha_max": 251,
        "flash_vs_cut_s": 4.07, "start_vs_cut_s": -5.1, "md5": "76d6bc2a38"}
    assert world.outside.commands == [
        (["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(world.plate)], False),
        (["ffmpeg", "-v", "error", "-c:v", "libvpx-vp9", "-i", str(world.plate), "-vf",
          "alphaextract,scale=480:270:flags=area", "-f", "rawvideo", "-pix_fmt", "gray", "-"], True)]


def test_the_first_frame_nine_tenths_opaque_is_looked_for_past_the_window(world: World) -> None:
    """And nine tenths itself is enough: 480 columns and 227 rows of the plate cover 0.9 of the picture."""
    world.write_plate(alpha=alpha_frames(block=lambda f: (480, 227) if f == 305 else (400, 200)).tobytes())
    measured = B.measure_pumpkin()
    assert (measured["first90"], measured["cov_max"]) == (305, covered_share(400, 200))


def test_a_plate_that_never_gets_there_has_no_such_frame(world: World) -> None:
    world.write_plate(alpha=alpha_frames(305, block=lambda f: (400, 200)).tobytes())
    measured = B.measure_pumpkin()
    assert (measured["frames"], measured["first90"]) == (305, None)
