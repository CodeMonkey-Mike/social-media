"""Pins mix_music.py as a whole while it is cut into modules (Mike's order D3-1, roadmap D3): one rich mix with everything in it
and one bare mix, each with every question and command in order, the filter text letter for letter, the side file whole and
every printed line. They run `mix_music.main()` on made-up projects with ffprobe and ffmpeg replaced (fake_mix_music.py).

Run: python -m pytest -q -p no:cacheprovider video-creation/longform-edited/scripts/test_mix_music_whole.py
"""
from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

import pytest

from fake_mix_music import (OPTIONS, REPO, Demo, bed, beat, card, clip, dip, length_command, loudness_command, mix_command,
                            window_command, without_command)

LOG = ["# EDIT-PLAN",
       "0:03.5  [BROLL] a desk · [RISER] rise (risers/rise.mp3, mood_class tense) file start 0:01.5 play 0.5-3.0 · 0.3 s fade-in, 0.6 s fade-out",
       "0:09.0  [ACCENT] Boom 2 (Boom 2.wav, mood_class neutral) MIX GAIN -12 dB [WHOOSH] kt:swoosh-4 (kinetic-text)",
       "0:20.0  [CARD] CH2 \"TWO\" · [TRANSITION] card slide",
       "        [IMPACT] `Impacts/hit.wav` (hit, epic)",
       "0:24.0  [RISER→IMPACT] `rise.mp3` CUT ON the hit, measured peak 1.8 s",
       "0:30.1  [BRAAM] braam-1 (braams/braam-1.wav) spine pause · [ACCENT] ding (ding/ding.mp3) in-pause +1.25 s at 30.0",
       "0:36.0  [DRONE] low (drones/low.wav, tense) play 2-9 1.5 s fade-in 2 s fade-out",
       "0:44.0  [DOWNSHIFTER] down (downshifters/down-slow-",
       "        3.wav, tense) starts at 43.25",
       "0:55.0  [TEXTURE] layer: none",
       "0:58.0  [DRONE] low (drones/low.wav, tense)",
       "1:05.0  [ACCENT] `nowhere.wav`"]


@pytest.fixture
def demo(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Demo:
    return Demo(tmp_path, monkeypatch)


def rich(demo: Demo) -> None:
    """84.0 s of voice with 18.0 s of pauses in it, a video 2.5 s longer, and music that is placed past the video's end."""
    demo.a_file(demo.video, "104.500000\n")
    demo.a_file(demo.spine, "102.000000\n")
    demo.outside.windows = {"the rest": "-21.0", "43.500-48.500": "-16.2", "48.500-52.500": "-24.0"}
    demo.write_json("GRAPH-PROGRESS.json", {"settings": {"voice_db": 3}})
    demo.paused(card(20.0), beat(30.0, 2.0), clip(40.0, 5.0), clip(40.0, 4.0), {"at": 50.0, "dur": 3.0}, card(60.0, dur=2.5))
    demo.plan(
        bed(0.0, 20.1, source_in=2.0, fade_in_sec=0.5, automation=[
            dip(5.0, 8.0, -4.2), dip(10.0, 12.0, -34.1, ramp_sec=0.5), dip(12.5, 13.0, -20.0, relative=True)]),
        bed(20.1, 35.0, chapter="CH2", source_file="music/two.mp3", source_in=10.0, fade_in_sec=0.6, remotion_gain_db=-18.0,
            loop_in_sec=12.0, loop_out_sec=20.0, align_end=True),
        bed(35.0, 45.0, chapter="CH2b", source_file="music/two.mp3", source_in=25.0, remotion_gain_db=-19.0, automation=[dip(42.0, 43.0, -6.0)]),
        bed(45.0, 52.0, chapter="CH3", source_file=str(demo.root / "three.wav"), cover="LOOP", fade_out_sec=1.2, fade_in_sec=0.25),
        bed(52.0, 60.2, chapter="CH4", source_file="music/four.mp3", source_in=30.0, loop_point_sec=32.0, loop_out_sec=36.0, remotion_gain_db=-22.5),
        bed(60.2, 84.0, chapter="CH5é", source_file="music/five.mp3", source_in=0.2, fade_in_sec=0.5, fade_out_sec=0.3),
        end_card_hold={"hold_until_sec": 88.0, "trim": True})
    demo.outside.lengths |= {"one.mp3": "120.0\n", "two.mp3": "22.0\n", "three.wav": "4.0\n", "four.mp3": "38.5\n", "five.mp3": "90.0\n"}
    demo.transitions({"id": "rmn:slide", "role": "card", "duration_s": 0.4, "tc": 20.0},
                     {"id": "lib:glitch", "tc": 15.0, "duration_s": 0.96},
                     {"id": "lib:spin", "tc": 41.0, "duration_s": 0.4, "ends_on_cut": True, "sfx_rel_db": -2.5},
                     {"id": "lib:glitch", "tc": 70.0})
    demo.library({"rows": [{"id": "glitch", "sfx": "glitch.wav"}, {"id": "spin", "params": {"sfx": "tiles/spin.mp3"}}]})
    demo.a_file(demo.moves / "glitch.wav", "0.9\n")
    demo.a_file(demo.moves / "tiles/spin.mp3", "2.5\n")
    for rel, length in (("Impacts/hit.wav", "3.2\n"), ("risers/rise.mp3", "4.0\n"), ("braams/braam-1.wav", "2.6\n"), ("drones/low.wav", "12.0\n"),
                        ("Boom 2.wav", "1.5\n"), ("downshifters/down-slow-3.wav", "3.0\n"), ("kinetic-text/swoosh-4.wav", "0.4\n"),
                        ("ding/ding.mp3", "0.7\n")):
        demo.sound(rel, length)
    demo.outside.loud |= {"low.wav": ("-14.0", "-1.0"), "glitch.wav": ("-30.0", "-20.4"), "spin.mp3": ("-28.0", "-17.0")}
    demo.log(*LOG)


# ---------------------------------------------------------------- the rich mix


STEREO = "aformat=sample_rates=48000:channel_layouts=stereo"
FROM_ZERO = "asetpts=PTS-STARTPTS"
RICH_FILTER = [
    f"[2:a]atrim=start=2.000:end=22.400,{FROM_ZERO},{STEREO},afade=t=out:st=20.000:d=0.400,volume='0.100000"
    "*(1+(0.616595-1)*clip((t-5.000)/0.200,0,1)*clip((8.000-t)/0.200,0,1))*(1+(0.197242-1)*clip((t-10.000)/0.500,0,1)*clip((12.000-t)/0.500,0,1))"
    "*(1+(0.100000-1)*clip((t-12.500)/0.200,0,1)*clip((13.000-t)/0.200,0,1))':eval=frame,adelay=0|0[m2]",
    f"[3:a]atrim=start=9.400,{FROM_ZERO},{STEREO},aloop=loop=3:size=384000:start=124800,atrim=start=0.100:end=36.600,{FROM_ZERO},"
    "afade=t=in:st=0:d=0.600,afade=t=out:st=36.250:d=0.250,volume='0.125893"
    "*(1+(0.891251-1)*clip((t-17.500)/0.500,0,1)*clip((37.500-t)/0.500,0,1))*(1+(0.501187-1)*clip((t-33.500)/0.200,0,1)*clip((34.500-t)/0.200,0,1))"
    "*(1+(0.199526-1)*clip((t-22.500)/0.300,0,1)*clip((31.500-t)/0.300,0,1))':eval=frame,adelay=21000|21000[m3]",
    f"[4:a]atrim=start=0.000:end=10.250,{FROM_ZERO},{STEREO},afade=t=in:st=0:d=0.250,afade=t=out:st=9.050:d=1.200,volume='0.100000"
    "*(1+(0.199526-1)*clip((t-5.250)/0.300,0,1)*clip((8.250-t)/0.300,0,1))':eval=frame,adelay=57250|57250[m4]",
    f"[5:a]atrim=start=30.000,{FROM_ZERO},{STEREO},aloop=loop=1:size=192000:start=96000,atrim=start=0.000:end=9.400,{FROM_ZERO},"
    "afade=t=out:st=9.000:d=0.400,volume='0.074989':eval=frame,adelay=67500|67500[m5]",
    f"[6:a]atrim=start=0.000:end=28.300,{FROM_ZERO},{STEREO},afade=t=in:st=0:d=0.500,afade=t=out:st=28.000:d=0.300,volume='0.100000':eval=frame,"
    "adelay=77700|77700[m6]",
    f"[7:a]atrim=start=0.500:end=3.000,{FROM_ZERO},afade=t=out:st=1.900:d=0.600,afade=t=in:st=0:d=0.300,{STEREO},volume=0.5012,adelay=1500|1500[s7]",
    f"[8:a]{STEREO},volume=0.2512,adelay=9000|9000[s8]",
    f"[9:a]{STEREO},volume=0.5012,adelay=9000|9000[s9]",
    f"[10:a]atrim=end=1.80,afade=t=out:st=1.30:d=0.5,{STEREO},volume=0.5012,adelay=20400|20400[s10]",
    f"[11:a]atrim=start=0.000:end=1.850,{FROM_ZERO},afade=t=out:st=1.800:d=0.050,{STEREO},volume=0.5012,adelay=25500|25500[s11]",
    f"[12:a]{STEREO},volume=0.5012,adelay=31500|31500[s12]",
    f"[13:a]{STEREO},volume=0.5012,adelay=32750|32750[s13]",
    f"[14:a]atrim=start=2.000:end=9.000,{FROM_ZERO},afade=t=out:st=5.000:d=2.000,afade=t=in:st=0:d=1.500,{STEREO},volume=0.0141,adelay=39500|39500[s14]",
    f"[15:a]{STEREO},volume=0.5012,adelay=55750|55750[s15]",
    f"[16:a]{STEREO},volume=0.0141,adelay=73500|73500[s16]",
    f"[17:a]{STEREO},volume=2.3442,adelay=14520|14520[s17]",
    f"[18:a]atrim=end=1.80,afade=t=out:st=1.30:d=0.5,{STEREO},volume=1.1885,adelay=53100|53100[s18]",
    f"[19:a]{STEREO},volume=2.3442,adelay=87750|87750[s19]",
    "[1:a]apad=whole_dur=104.500[vop]",
    "[vop]volume='if(between(t,48.500,52.500),1.00000,if(between(t,43.500,48.500),0.81283,1.41254))':eval=frame[vog]",
    "[vog][m2][m3][m4][m5][m6][s7][s8][s9][s10][s11][s12][s13][s14][s15][s16][s17][s18][s19]amix=inputs=19:normalize=0:duration=first[am]",
    "[am]afade=t=out:st=104.300:d=0.2[apre]",
    "[apre]aresample=192000,alimiter=limit=0.8414:attack=1:release=50:level=disabled,aresample=48000[ao]"]


def rich_music(demo: Demo) -> list[str]:
    return [str(REPO / "music" / "one.mp3"), str(REPO / "music" / "two.mp3"), str(demo.root / "three.wav"), str(REPO / "music" / "four.mp3"),
            str(REPO / "music" / "five.mp3")]


def rich_sounds(demo: Demo) -> list[str]:
    """Every sound in the order it is heard, then the transitions' in the order of their plan."""
    s = demo.sounds
    glitch, spin = demo.moves / "glitch.wav", demo.moves / "tiles" / "spin.mp3"
    return [str(p) for p in (s / "risers/rise.mp3", s / "Boom 2.wav", s / "kinetic-text/swoosh-4.wav", s / "Impacts/hit.wav", s / "risers/rise.mp3",
                             s / "braams/braam-1.wav", s / "ding/ding.mp3", s / "drones/low.wav", s / "downshifters/down-slow-3.wav",
                             s / "drones/low.wav", glitch, spin, glitch)]


def test_what_a_rich_mix_asks_and_runs(demo: Demo) -> None:
    rich(demo)
    assert demo.main() == 0
    low, glitch, spin = demo.sounds / "drones/low.wav", demo.moves / "glitch.wav", demo.moves / "tiles" / "spin.mp3"
    one, two, three, four, five = rich_music(demo)
    inputs = ["-i", str(demo.video), "-i", str(demo.spine), "-i", one, "-i", two, "-stream_loop", "-1", "-i", three, "-i", four, "-i", five]
    assert demo.outside.commands == [
        length_command(demo.video), length_command(demo.spine), length_command(demo.spine),
        loudness_command(demo.spine), loudness_command(low), loudness_command(low), loudness_command(glitch), loudness_command(spin),
        *[length_command(p) for p in (one, two, three, four, five)], *[length_command(p) for p in rich_sounds(demo)],
        without_command(demo.spine, "between(t,43.500,48.500)+between(t,48.500,52.500)"),
        window_command(demo.spine, "43.500", "48.500"), window_command(demo.spine, "48.500", "52.500"),
        mix_command([*inputs, *[x for p in rich_sounds(demo) for x in ("-i", p)]], demo.out),
        loudness_command(demo.spine), loudness_command(demo.out), length_command(demo.out)]
    assert demo.outside.options == [OPTIONS] * len(demo.outside.commands)


def test_the_filter_text_of_a_rich_mix(demo: Demo) -> None:
    rich(demo)
    assert demo.main() == 0
    assert demo.outside.filter == ";".join(RICH_FILTER)


def test_what_a_rich_mix_prints(demo: Demo) -> None:
    rich(demo)
    demo.outside.lengths[demo.out.name] = "104.533333\n"
    assert demo.main() == 0
    assert demo.lines == [
        "voice gain: +3.0 dB",
        "  warn  SFX file not found in assets/sfx: nowhere.wav",
        "SFX-CHECK tags=12 placed=10 layer_none=1  WARN 1 SFX row(s) NOT mixed (see the warn lines above)",
        "MIX-PLAN beds=5 sfx=10 lib_sfx=3",
        "WARN bed CH3: cover=loop with no loop_in_sec/loop_out_sec, falling back to a whole-file restart (music.md: loops are bar-aligned "
        "section repeats; give the region)",
        "clip match 43.50-48.50: clip -16.2 LUFS, raised voice -18.0 LUFS -> -1.80 dB",
        "clip match 48.50-52.50: clip -24.0 LUFS, raised voice -18.0 LUFS -> +0.00 dB",
        f"MIX-DONE out={demo.out} dur=104.533 lufs_in=-20.0 lufs_out=-16.5 peak_out=-1.6 vo=spine",
        f"WROTE {demo.root / 'mix-audio.json'}",
        "PROGRESS 100%"]
    assert demo.complained == ""


def placed(kind: str, path: str, t: float, source_t: float, gain_db: float, how: str, **more: Any) -> dict[str, Any]:
    return {"kind": kind, "file": path, "t": t, "source_t": source_t, "gain_db": gain_db, "placed": how, **more}


def window(start: float, end: float, rel_db: float, ramp: float, **more: Any) -> dict[str, Any]:
    return {"start": start, "end": end, "rel_db": rel_db, "ramp": ramp, **more}


def rich_beds(demo: Demo) -> list[dict[str, Any]]:
    one, two, three, four, five = rich_music(demo)
    return [
        {"chapter": "CH1", "file": one, "t_start": 0.0, "t_end": 20.4, "source_in": 2.0, "fade_in": 0.0, "fade_out": 0.4, "gain_db": -20.0,
         "loop": False, "loop_in": None, "loop_out": None, "align_end": False,
         "automation": [window(5.0, 8.0, -4.2, 0.2), window(10.0, 12.0, -14.100000000000001, 0.5), window(12.5, 13.0, -20.0, 0.2)]},
        {"chapter": "CH2+CH2b", "file": two, "t_start": 21.0, "t_end": 57.5, "source_in": 9.4, "fade_in": 0.6, "fade_out": 0.25, "gain_db": -18.0,
         "loop": False, "loop_in": 12.0, "loop_out": 20.0, "align_end": True,
         "automation": [window(17.5, 37.5, -1.0, 0.5), window(33.5, 34.5, -6.0, 0.2),
                        window(22.5, 31.5, -14.0, 0.3, why="clip insert at source 40.0 (9.0s, 2 clips back to back)")],
         "loop_resolved": {"loop_in": 12.0, "loop_out": 20.0, "extra_passes": 3, "head_trim": 0.1, "tail_trim": 0.0}},
        {"chapter": "CH3", "file": three, "t_start": 57.25, "t_end": 67.5, "source_in": 0.0, "fade_in": 0.25, "fade_out": 1.2, "gain_db": -20.0,
         "loop": True, "loop_in": None, "loop_out": None, "align_end": False,
         "automation": [window(5.25, 8.25, -14.0, 0.3, why="clip insert at source 50.0 (3.0s)")]},
        {"chapter": "CH4", "file": four, "t_start": 67.5, "t_end": 76.9, "source_in": 30.0, "fade_in": 0.0, "fade_out": 0.4, "gain_db": -22.5,
         "loop": False, "loop_in": 32.0, "loop_out": 36.0, "align_end": False, "automation": [],
         "loop_resolved": {"loop_in": 32.0, "loop_out": 36.0, "extra_passes": 1, "head_trim": 0.0, "tail_trim": 3.1}},
        {"chapter": "CH5é", "file": five, "t_start": 77.7, "t_end": 106.0, "source_in": 0.0, "fade_in": 0.5, "fade_out": 0.3, "gain_db": -20.0,
         "loop": False, "loop_in": None, "loop_out": None, "align_end": True, "automation": []}]


def rich_rows(demo: Demo) -> dict[str, list[dict[str, Any]]]:
    rise, boom, swoosh, hit, _, braam, ding, low, down, _, glitch, spin, _ = rich_sounds(demo)
    return {"sfx": [placed("RISER", rise, 1.5, 1.5, -6.0, "file start", play=[0.5, 3.0], fade_in=0.3, fade_out=0.6),
                    placed("ACCENT", boom, 9.0, 9.0, -12.0, "row time"),
                    placed("WHOOSH", swoosh, 9.0, 9.0, -6.0, "row time"),
                    placed("IMPACT", hit, 20.4, 20.0, -6.0, "card landing"),
                    placed("RISER", rise, 25.5, 24.0, -6.0, "row time", play=[0.0, 1.85]),
                    placed("BRAAM", braam, 31.5, 30.1, -6.0, "beat pause start"),
                    placed("ACCENT", ding, 32.75, 30.1, -6.0, "beat pause +1.25s"),
                    placed("DRONE", low, 39.5, 36.0, -37.0, "row time", play=[2.0, 9.0], fade_in=1.5, fade_out=2.0),
                    placed("DOWNSHIFTER", down, 55.75, 43.25, -6.0, "file start"),
                    placed("DRONE", low, 73.5, 58.0, -37.0, "row time")],
            "lib_sfx": [{"id": "lib:glitch", "file": glitch, "t": 14.52, "gain_db": 7.4}, {"id": "lib:spin", "file": spin, "t": 53.1, "gain_db": 1.5},
                        {"id": "lib:glitch", "file": glitch, "t": 87.75, "gain_db": 7.4}]}


def test_the_side_file_of_a_rich_mix(demo: Demo) -> None:
    rich(demo)
    assert demo.main() == 0
    assert demo.side() == json.dumps({
        "video": str(demo.video), "vo": str(demo.spine), "out": str(demo.out), "plan": str(demo.root / "MUSIC-PLAN.json"), "plan_preview": False,
        "card_t": [20.0, 60.0], "pause_s": 1.5,
        "pauses": [{"at": at, "dur": dur, "card": is_card} for at, dur, is_card in (
            (20.0, 1.5, True), (30.0, 2.0, False), (40.0, 5.0, False), (40.0, 4.0, False), (50.0, 3.0, False), (60.0, 2.5, True))],
        "beds": rich_beds(demo), **rich_rows(demo),
        "voice_db": 3.0, "voice_clip_windows": [[43.5, 48.5], [48.5, 52.5]],
        "clip_match": [{"window": [43.5, 48.5], "clip_lufs": -16.2, "target_lufs": -18.0, "gain_db": -1.8},
                       {"window": [48.5, 52.5], "clip_lufs": -24.0, "target_lufs": -18.0, "gain_db": 0.0}],
        "peak_ceiling_dbfs": -1.5, "lufs_in": -20.0, "lufs_out": -16.5, "peak_out_dbfs": -1.6,
        "rerun": f'python video-creation/longform-edited/scripts/mix_music.py "{demo.root}" --video "{demo.video}"'}, indent=2).replace("\n", os.linesep)
    assert "CH5\\u00e9" in demo.side()
    assert not demo.out.with_suffix(".filtergraph.txt").exists()


# ---------------------------------------------------------------- the bare mix


def test_a_bare_mix(demo: Demo) -> None:
    """One bed from the first frame to the last, no pause, no event log, no transition plan, no settings."""
    demo.plan(bed(0.0, 58.0))
    demo.outside.lengths["one.mp3"] = "120.0\n"
    assert demo.main() == 0
    one = str(REPO / "music" / "one.mp3")
    assert demo.outside.commands == [
        length_command(demo.video), length_command(demo.spine), length_command(one),
        mix_command(["-i", str(demo.video), "-i", str(demo.spine), "-i", one], demo.out),
        loudness_command(demo.spine), loudness_command(demo.out), length_command(demo.out)]
    assert demo.outside.filter == ";".join([
        f"[2:a]atrim=start=0.000:end=60.000,{FROM_ZERO},{STEREO},afade=t=out:st=59.750:d=0.250,volume='0.100000':eval=frame,adelay=0|0[m2]",
        "[1:a]volume='1.25893':eval=frame[vog]",
        "[vog][m2]amix=inputs=2:normalize=0:duration=first[apre]",
        "[apre]aresample=192000,alimiter=limit=0.8414:attack=1:release=50:level=disabled,aresample=48000[ao]"])
    assert demo.lines == [
        "voice gain: +2.0 dB", "SFX-CHECK tags=0 placed=0 layer_none=0", "MIX-PLAN beds=1 sfx=0 lib_sfx=0",
        f"MIX-DONE out={demo.out} dur=0.000 lufs_in=-20.0 lufs_out=-16.5 peak_out=-1.6 vo=spine", f"WROTE {demo.root / 'mix-audio.json'}", "PROGRESS 100%"]
    side = json.loads(demo.side())
    assert {k: side[k] for k in ("card_t", "pauses", "sfx", "lib_sfx", "voice_clip_windows", "clip_match")} == dict.fromkeys(
        ("card_t", "pauses", "sfx", "lib_sfx", "voice_clip_windows", "clip_match"), [])


def test_a_mix_with_no_bed_at_all(demo: Demo) -> None:
    demo.plan()
    assert demo.main("--voice-db", "0", "--peak-ceiling", "0") == 0
    assert demo.outside.filter == "[1:a]amix=inputs=1:normalize=0:duration=first[ao]"
    assert demo.lines[:2] == ["SFX-CHECK tags=0 placed=0 layer_none=0", "MIX-PLAN beds=0 sfx=0 lib_sfx=0"]
