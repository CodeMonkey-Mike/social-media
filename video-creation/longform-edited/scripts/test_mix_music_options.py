"""Pins mix_music.py's command line while it is cut into modules (Mike's order D3-1, roadmap D3): its help, each option apart,
the dry run, the listening copy of `--plan-preview`, and where the voice's gain comes from when no option names it. They run
`mix_music.main()` on a made-up project with ffprobe and ffmpeg replaced (fake_mix_music.py).

Run: python -m pytest -q -p no:cacheprovider video-creation/longform-edited/scripts/test_mix_music_options.py
"""
from __future__ import annotations

import difflib
import json
from pathlib import Path

import pytest

from fake_mix_music import REPO, Demo, bed, card, clip, length_command

HELP = """\
usage: mix_music.py [-h] --video VIDEO [--out OUT] [--scope SCOPE] [--sfx-db SFX_DB] [--lib-sfx-db LIB_SFX_DB] [--lib-sfx-peak LIB_SFX_PEAK] [--sfx-max SFX_MAX] [--voice-db VOICE_DB] [--no-clip-match] [--peak-ceiling PEAK_CEILING] [--dry-run] [--vo VO] [--plan-preview] [--plan PLAN] project_dir

positional arguments:
  project_dir

options:
  -h, --help            show this help message and exit
  --video VIDEO
  --out OUT
  --scope SCOPE
  --sfx-db SFX_DB
  --lib-sfx-db LIB_SFX_DB
                        a FIXED gain for every library transition SFX (default: measured, see --lib-sfx-peak)
  --lib-sfx-peak LIB_SFX_PEAK
                        the library transition SFX are mastered quietly (peaks -17 to -22 dBFS): each is gained so its PEAK lands here (Mike 2026-10-17, tao-detailed: the fixed -9 dB made every transition whoosh inaudible)
  --sfx-max SFX_MAX
  --voice-db VOICE_DB   gain on Mike's voice in the VO track, clip-insert windows excluded (default: the project's GRAPH-PROGRESS.json settings.voice_db, else +2 dB, Mike 2026-10-30)
  --no-clip-match       leave the clip-insert windows at unity instead of matching them to the raised voice
  --peak-ceiling PEAK_CEILING
                        final limiter ceiling in dBFS (true peak lands <= -1 dBFS after AAC); 0 disables
  --dry-run             resolve and print the beds, render nothing
  --vo VO               the VOICE track to mix under (default: the project's paused spine assets/spine.mp4 when its length matches the video; else the video's own audio). A Remotion render's audio runs 43 to 92 ms LATE against its own picture (AAC priming plus stepped drift, golden-kitty 2026-10-02), so the VO is taken from the spine itself.
  --plan-preview        a GATE-plan LISTENING COPY (music.md section ONE TRACK, CARVED, Mike 2026-10-28): lay ONLY the MUSIC-PLAN beds under the given spine's own voice, no SFX rows, no transition SFX, no paused sidecar needed (sh() is the identity), written to _previews/<project>-music-preview[-<plan stem>].mp4 plus its .json; mix-audio.json is NOT touched, this is never the mix
  --plan PLAN           an alternative MUSIC-PLAN json to lay instead of the project's MUSIC-PLAN.json (A/B listening copies at the gate)
"""
MUSIC = "[2:a]atrim=start=0.000:end=60.000,"
STEREO = "aformat=sample_rates=48000:channel_layouts=stereo"


@pytest.fixture
def demo(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Demo:
    """One bed under everything, a long impact at 10 s, a clip from 41.5 to 46.5 s, and a library transition at 31.5 s."""
    demo = Demo(tmp_path, monkeypatch)
    demo.paused(card(20.0), clip(40.0, 5.0))
    demo.plan(bed(0.0, 53.5))
    demo.outside.lengths["one.mp3"] = "120.0\n"
    demo.log("0:10.0  [IMPACT] `Impacts/hit.wav`")
    demo.sound("Impacts/hit.wav", "3.2\n")
    demo.transitions({"id": "lib:glitch", "tc": 30.0})
    demo.library([{"id": "glitch", "sfx": "glitch.wav"}])
    demo.a_file(demo.moves / "glitch.wav", "2.6\n")
    demo.outside.loud["glitch.wav"] = ("-30.0", "-20.0")
    demo.outside.windows = {"the rest": "-21.0", "41.500-46.500": "-17.0"}
    return demo


def voice_and_end(demo: Demo) -> list[str]:
    """The filter text after the beds and the sounds."""
    return [c for c in demo.outside.filter.split(";") if not c.startswith(("[2:a]", "[3:a]", "[4:a]"))]


LIMITED = ["[apre]aresample=192000,alimiter=limit=0.8414:attack=1:release=50:level=disabled,aresample=48000[ao]"]
SUM = "[m2][s3][s4]amix=inputs=4:normalize=0:duration=first[apre]"


# ---------------------------------------------------------------- one option at a time


def test_the_help(demo: Demo) -> None:
    demo.monkeypatch.setenv("COLUMNS", "500")
    assert demo.main("--help") == 0
    assert list(difflib.unified_diff(HELP.splitlines(), demo.lines, lineterm="")) == []


def test_no_option(demo: Demo) -> None:
    """What the options below change."""
    side = demo.mixed()
    assert (side["sfx"][0]["gain_db"], side["lib_sfx"][0]["gain_db"], side["voice_db"], side["peak_ceiling_dbfs"]) == (-6.0, 7.0, 2.0, -1.5)
    assert demo.chain(3) == f"[3:a]atrim=end=1.80,afade=t=out:st=1.30:d=0.5,{STEREO},volume=0.5012,adelay=10000|10000[s3]"
    assert demo.chain(4) == f"[4:a]atrim=end=1.80,afade=t=out:st=1.30:d=0.5,{STEREO},volume=2.2387,adelay=31250|31250[s4]"
    assert voice_and_end(demo) == ["[1:a]volume='if(between(t,41.500,46.500),0.79433,1.25893)':eval=frame[vog]", f"[vog]{SUM}", *LIMITED]


def test_out(demo: Demo) -> None:
    demo.monkeypatch.chdir(demo.root)
    side = demo.mixed("--out", "_previews/take 2.mp4")
    out = demo.root / "_previews" / "take 2.mp4"
    assert (side["out"], out.is_file(), demo.out.exists()) == (str(out), True, False)
    assert demo.lines[-3].startswith(f"MIX-DONE out={out} dur=")
    assert demo.lines[-2] == f"WROTE {demo.root / 'mix-audio.json'}"
    assert side["rerun"].endswith(f'"{demo.root}" --video "{demo.video}"')


def test_scope_takes_the_last_sidecar_of_that_scope(demo: Demo) -> None:
    demo.paused(card(20.0, dur=9.0), name="ALL.f")
    demo.paused(card(5.0), name="CH2.c")
    demo.paused(card(6.0), name="CH2.b")
    assert demo.mixed()["pauses"] == [{"at": 20.0, "dur": 1.5, "card": True}, {"at": 40.0, "dur": 5.0, "card": False}]
    assert demo.mixed("--scope", "CH2")["pauses"] == [{"at": 5.0, "dur": 1.5, "card": True}]


def test_sfx_db(demo: Demo) -> None:
    side = demo.mixed("--sfx-db", "-10.5")
    assert (side["sfx"][0]["gain_db"], side["lib_sfx"][0]["gain_db"]) == (-10.5, 7.0)
    assert "volume=0.2985," in demo.chain(3)


def test_lib_sfx_db_is_fixed_and_measures_nothing(demo: Demo) -> None:
    side = demo.mixed("--lib-sfx-db", "-9")
    assert (side["sfx"][0]["gain_db"], side["lib_sfx"][0]["gain_db"]) == (-6.0, -9.0)
    assert "loudness glitch.wav" not in demo.asked


def test_a_fixed_lib_sfx_db_of_0_counts(demo: Demo) -> None:
    assert demo.mixed("--lib-sfx-db", "0")["lib_sfx"][0]["gain_db"] == 0.0


def test_lib_sfx_peak(demo: Demo) -> None:
    assert demo.mixed("--lib-sfx-peak", "-18.25")["lib_sfx"][0]["gain_db"] == 1.8


def test_sfx_max(demo: Demo) -> None:
    demo.mixed("--sfx-max", "2.6")
    assert demo.chain(3).startswith("[3:a]atrim=end=2.60,afade=t=out:st=2.10:d=0.5,aformat")
    assert demo.chain(4).startswith("[4:a]aformat")                    # exactly as long: nothing to cut


def test_voice_db(demo: Demo) -> None:
    side = demo.mixed("--voice-db", "-4")
    assert demo.lines[0].startswith("SFX-CHECK")                       # no `voice gain` line when the option says it
    assert (side["voice_db"], side["clip_match"][0]["target_lufs"], side["clip_match"][0]["gain_db"]) == (-4.0, -25.0, -8.0)
    assert voice_and_end(demo)[0] == "[1:a]volume='if(between(t,41.500,46.500),0.39811,0.63096)':eval=frame[vog]"


def test_voice_db_0_still_lowers_a_loud_clip(demo: Demo) -> None:
    assert demo.mixed("--voice-db", "0")["voice_db"] == 0.0
    assert voice_and_end(demo)[0] == "[1:a]volume='if(between(t,41.500,46.500),0.63096,1.00000)':eval=frame[vog]"


def test_voice_db_0_with_nothing_to_lower_leaves_the_voice_alone(demo: Demo) -> None:
    demo.outside.windows["41.500-46.500"] = "-21.0"
    assert demo.mixed("--voice-db", "0")["clip_match"] == [{"window": [41.5, 46.5], "clip_lufs": -21.0, "target_lufs": -21.0, "gain_db": 0.0}]
    assert voice_and_end(demo) == [f"[1:a]{SUM}", *LIMITED]


def test_no_clip_match_measures_nothing_and_keeps_the_clips_at_unity(demo: Demo) -> None:
    side = demo.mixed("--no-clip-match")
    assert (side["voice_clip_windows"], side["clip_match"]) == ([[41.5, 46.5]], [])
    assert voice_and_end(demo)[0] == "[1:a]volume='if(between(t,41.500,46.500),1.00000,1.25893)':eval=frame[vog]"
    assert not [x for x in demo.asked if x.startswith(("rest", "window"))]
    demo.mixed("--no-clip-match", "--voice-db", "0")
    assert voice_and_end(demo) == [f"[1:a]{SUM}", *LIMITED]


def test_peak_ceiling(demo: Demo) -> None:
    assert demo.mixed("--peak-ceiling", "-3")["peak_ceiling_dbfs"] == -3.0
    assert voice_and_end(demo)[-1] == LIMITED[0].replace("0.8414", "0.7079")


def test_peak_ceiling_0_is_no_limiter(demo: Demo) -> None:
    assert demo.mixed("--peak-ceiling", "0")["peak_ceiling_dbfs"] == 0.0
    assert voice_and_end(demo)[1:] == [f"[vog]{SUM}".replace("[apre]", "[ao]")]


def test_vo(demo: Demo) -> None:
    """A voice that is named is taken when its length fits; the project's own spine is not even looked at."""
    other = demo.a_file(demo.root / "spine" / "ALL.g.mp4", "59.8\n")
    demo.outside.loud["ALL.g.mp4"] = ("-19.0", "-2.0")
    side = demo.mixed("--vo", str(other))
    assert (side["vo"], side["lufs_in"], "length spine.mp4" in demo.asked) == (str(other), -19.0, False)
    assert demo.outside.commands[:2] == [length_command(demo.video), length_command(other)]
    assert demo.lines[-3].endswith(" vo=spine")


def test_the_video_itself_as_the_voice(demo: Demo) -> None:
    assert demo.mixed("--vo", str(demo.video))["vo"] == str(demo.video)
    assert demo.lines[-3].endswith(" vo=video")


def test_plan(demo: Demo) -> None:
    demo.monkeypatch.chdir(demo.root)
    demo.write_json("MUSIC-PLAN.quiet.json", {"beds": [bed(0.0, 53.5, remotion_gain_db=-40.0)]})
    side = demo.mixed("--plan", "MUSIC-PLAN.quiet.json")
    alt = demo.root / "MUSIC-PLAN.quiet.json"
    assert (side["plan"], side["plan_preview"], side["beds"][0]["gain_db"], len(side["sfx"])) == (str(alt), False, -40.0, 1)
    assert side["rerun"] == f'python video-creation/longform-edited/scripts/mix_music.py "{demo.root}" --video "{demo.video}" --plan "{alt}"'


# ---------------------------------------------------------------- where the voice's gain comes from


@pytest.mark.parametrize(("settings", "gain"), [
    ('{"settings": {"voice_db": 3.5}}', 3.5), ('{"settings": {"voice_db": "1.25"}}', 1.25), ('{"settings": {"voice_db": 0}}', 0.0),
    ('{"settings": {"voice_db": null}}', 2.0), ('{"settings": {"voice_db": "loud"}}', 2.0), ('{"settings": {}}', 2.0), ('{"settings": null}', 2.0),
    ("{}", 2.0), ("[]", 2.0), ("not json", 2.0)])
def test_the_projects_own_voice_gain(demo: Demo, settings: str, gain: float) -> None:
    (demo.root / "GRAPH-PROGRESS.json").write_text(settings, encoding="utf-8")
    assert demo.mixed()["voice_db"] == gain
    assert demo.lines[0] == f"voice gain: {gain:+.1f} dB"


# ---------------------------------------------------------------- the dry run


def test_the_dry_run(demo: Demo) -> None:
    demo.plan(bed(0.0, 10.0, source_in=1.25, automation=[{"window": [1, 2], "gain_db": -3}]),
              bed(10.0, 20.0, chapter="CH2", source_file="music/two.mp3", loop_in_sec=4.0, loop_out_sec=8.0, fade_in_sec=0.5, remotion_gain_db=-21.5),
              bed(20.0, 30.0, chapter="CH3", source_file="music/three.mp3", cover="loop"),
              bed(30.0, 53.5, chapter="CHAPTER FOUR", source_file="music/four.mp3", source_in=2.0, loop_in_sec=4.0, loop_out_sec=8.0))
    demo.outside.lengths |= {"two.mp3": "9.0\n", "four.mp3": "20.0\n"}
    before = {p: p.read_bytes() for p in demo.root.rglob("*") if p.is_file()}
    assert demo.main("--dry-run") == 0
    assert demo.lines == [
        "voice gain: +2.0 dB", "SFX-CHECK tags=1 placed=1 layer_none=0", "MIX-PLAN beds=4 sfx=1 lib_sfx=1",
        "  BED CH1           0.000 ->   10.000  file@1.250  gain -20.0 dB  fade in 0.0 / out 0.25  automation 1  one.mp3",
        "  BED CH2           9.500 ->   20.400  file@0.000  gain -21.5 dB  fade in 0.5 / out 0.4  automation 0  two.mp3",
        "      LOOP 4.000-8.000s x1 extra pass(es), head trim 0.0s, tail trim 2.1s, start-aligned",
        "  BED CH3          21.500 ->   31.500  file@0.000  gain -20.0 dB  fade in 0.0 / out 0.25  automation 0  three.mp3",
        "      LOOP: whole-file restart (no region given; music.md wants loop_in_sec/loop_out_sec)",
        "  BED CHAPTER FOUR   31.500 ->   60.000  file@2.000  gain -20.0 dB  fade in 0.0 / out 0.25  automation 1  four.mp3",
        "      LOOP 4.000-8.000s x3 extra pass(es), head trim 1.5s, tail trim 0.0s, END-aligned",
        "  SFX IMPACT        10.000  src   10.000    -6.0 dB  row time     play None fi None fo None  hit.wav",
        "DRY-RUN (nothing rendered)"]
    assert demo.asked == ["length demo-draft-v1.mp4", "length spine.mp4", "loudness glitch.wav", "length two.mp3", "length four.mp3"]
    assert {p: p.read_bytes() for p in demo.root.rglob("*") if p.is_file()} == before


def test_the_dry_run_of_a_sound_with_everything(demo: Demo) -> None:
    demo.log("0:20.1  [CARD] a card [RISER] `Impacts/hit.wav` play 0.5-2 0.25 s fade-in 1 s fade-out MIX GAIN -12.5 dB")
    demo.main("--dry-run")
    assert demo.lines[-2] == "  SFX RISER         20.370  src   20.100   -12.5 dB  card landing play [0.5, 2.0] fi 0.25 fo 1.0  hit.wav"


# ---------------------------------------------------------------- the listening copy


def test_the_listening_copy(demo: Demo) -> None:
    """The beds alone under the voice: no pauses, no sounds, no transitions, the voice as it is, and mix-audio.json left alone."""
    demo.write_json("mix-audio.json", {"the": "mix"})
    assert demo.main("--plan-preview") == 0
    copy = demo.root / "_previews" / "demo-music-preview.mp4"
    assert demo.asked == ["length demo-draft-v1.mp4", "length spine.mp4", "length one.mp3", "mix", "loudness spine.mp4",
                          "loudness demo-music-preview.mp4", "length demo-music-preview.mp4"]
    assert demo.outside.filter == ";".join([
        f"{MUSIC}asetpts=PTS-STARTPTS,{STEREO},afade=t=out:st=59.750:d=0.250,volume='0.100000':eval=frame,adelay=0|0[m2]",
        "[1:a][m2]amix=inputs=2:normalize=0:duration=first[apre]", *LIMITED])
    assert demo.lines == [
        "voice gain: +2.0 dB", "SFX-CHECK tags=0 placed=0 layer_none=0", "MIX-PLAN beds=1 sfx=0 lib_sfx=0",
        f"MIX-DONE out={copy} dur=0.000 lufs_in=-20.0 lufs_out=None peak_out=None vo=spine PLAN-PREVIEW (beds only, not the mix)",
        f"WROTE {copy.with_suffix('.json')}", "PROGRESS 100%"]
    assert json.loads(demo.side()) == {"the": "mix"}
    side = json.loads(copy.with_suffix(".json").read_text(encoding="utf-8"))
    assert {k: side[k] for k in ("plan_preview", "card_t", "pause_s", "pauses", "sfx", "lib_sfx", "voice_db", "voice_clip_windows", "clip_match")} == {
        "plan_preview": True, "card_t": [], "pause_s": 1.0, "pauses": [], "sfx": [], "lib_sfx": [], "voice_db": 2.0, "voice_clip_windows": [],
        "clip_match": []}
    assert side["beds"][0]["file"] == str(REPO / "music" / "one.mp3")
    assert side["rerun"].endswith(f'--video "{demo.video}" --plan-preview')


@pytest.mark.parametrize(("plan", "name"), [
    ("MUSIC-PLAN.json", ""), ("MUSIC-PLAN.20-under.json", "-20-under"), ("MUSIC-PLAN-b.json", "-b"), ("MUSIC-PLAN..c..json", "-c"), ("take-2.json", "-take-2"),
    ("levels/MUSIC-PLAN.json", "-"), ("levels/MUSIC-PLAN.20-under.json", "-20-under"), ("levels/my MUSIC-PLAN.a.b.json", "-my MUSIC-PLAN.a.b")])
def test_the_name_of_a_listening_copy(demo: Demo, plan: str, name: str) -> None:
    alt = demo.root / plan
    alt.parent.mkdir(exist_ok=True)
    alt.write_text(json.dumps({"beds": []}), encoding="utf-8")
    assert demo.main("--plan-preview", "--plan", str(alt)) == 0
    copy = demo.root / "_previews" / f"demo-music-preview{name}.mp4"
    assert (copy.is_file(), copy.with_suffix(".json").is_file()) == (True, True)
    assert json.loads(copy.with_suffix(".json").read_text(encoding="utf-8"))["rerun"].endswith(f' --plan-preview --plan "{alt}"')


def test_a_listening_copy_where_it_is_told_to_go(demo: Demo) -> None:
    out = demo.root / "takes" / "a" / "copy.mp4"
    assert demo.main("--plan-preview", "--out", str(out)) == 0
    assert sorted(p.name for p in out.parent.iterdir()) == ["copy.json", "copy.mp4"]


def test_the_dry_run_of_a_listening_copy_makes_its_folder_and_nothing_else(demo: Demo) -> None:
    out = demo.root / "takes" / "copy.mp4"
    assert demo.main("--plan-preview", "--dry-run", "--out", str(out)) == 0
    assert (demo.asked, list(out.parent.iterdir())) == (["length demo-draft-v1.mp4", "length spine.mp4"], [])
    assert demo.lines[-1] == "DRY-RUN (nothing rendered)"


def test_a_listening_copy_needs_no_sidecar(demo: Demo) -> None:
    (demo.root / "spine" / "ALL.g.paused.json").unlink()
    assert demo.main("--plan-preview") == 0
