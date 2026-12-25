#!/usr/bin/env python
"""
mix_music.py — the MUSIC + SFX POST-MIX onto a rendered draft/final (longform graph `mix_audio` node,
2026-09-28; Python, ONE sync-safe filter_complex, video stream copied). comp-build.md §9 / music.md: the comp
renders picture + VO only; beds, ducks, breaths, impacts, risers and the library transitions' SFX are mixed
on afterwards so an audio change never re-renders, and the mix lives as a re-runnable PROJECT artifact
(this script + the resolved `mix-audio.json` it writes), never as shell history (the ethereum-rwa lesson).

Sources (all SOURCE-spine seconds, routed through sh() with pauses/card_t/pause from spine/<scope>.<x>.paused.json):
  MUSIC-PLAN.json      beds (source_file, source_in, span, cover, remotion_gain_db, fade_in_sec, automation windows)
  EDIT-PLAN.md         every SFX row ([IMPACT] [RISER] [BRAAM] [DRONE] [ACCENT] [DOWNSHIFTER] [WHOOSH] [TEXTURE]):
                       `<file>` + `file start <t>` (else the row's own time), `play A-B`, `X s fade-in/out`
  TRANSITION-PLAN.json lib:<id> rows -> the library row's sfx, placed at the engine-window start (mix_timing.py)
Bed timing rules (music.md): a bed whose span starts at a title card fades IN so it is full on the chapter's
first word (i.e. starts fade_in_sec before the pause ends); a bed ending at a card fades OUT over 0.4 s from
the card start; the last bed fades over 0.25 s to the last frame. Gains = the plan's remotion_gain_db
(measured LUFS-relative), automation = the plan's windows as dB-relative dips with their ramps.

Usage: python mix_music.py <media/<project>> --video <draft.mp4> [--out <mp4>] [--scope ALL]
         [--sfx-db -6] [--lib-sfx-peak -13 | --lib-sfx-db <fixed>] [--sfx-max 1.8]
Machine lines: SFX-CHECK tags=N placed=N layer_none=N [WARN k SFX row(s) NOT mixed] · MIX-PLAN beds=N sfx=N lib_sfx=N ·
MIX-DONE out=<file> dur=X lufs_in=A lufs_out=B peak_out=P · PROGRESS 100%
A GATE-plan listening copy of the beds alone: --plan-preview [--plan <alternative MUSIC-PLAN.json>] (music.md ONE TRACK, CARVED).

The parts, one job each, beside this file: mix_files.py (reads the project's files) · mix_meter.py (what is asked of ffprobe and
ffmpeg) · paused_clock.py (source seconds -> paused seconds) · voice_track.py (which audio is the voice) · bed_timing.py and
insert_ducks.py (the beds) · event_log.py, sound_kinds.py, sound_rows.py, sound_files.py, sound_times.py, drone_seat.py and
event_sounds.py (the event log's sounds) · transition_sounds.py (with mix_timing.py) · bed_filter.py, sound_filter.py,
mix_layers.py, voice_gain.py and mix_filter.py (the filter text) · mix_render.py · mix_record.py (mix-audio.json) ·
mix_dry_run.py · mix_types.py (the rows). This file holds the order of the steps and the command line.
"""
import argparse
import io
import re
import sys
from collections.abc import Callable
from pathlib import Path
from typing import Any, NoReturn

import mix_files
from bed_timing import music_end, resolve_beds
from drone_seat import DroneSeat
from event_log import blocks_of, check_line
from event_sounds import event_sounds
from insert_ducks import duck_beds
from mix_dry_run import print_mix
from mix_filter import filter_text
from mix_layers import layers_of
from mix_meter import duration, lufs_and_peak
from mix_record import MixLevels, MixPaths, MixRows, rerun_command, write_record
from mix_render import render
from mix_types import EventSound, TransitionSound
from paused_clock import PausedClock, clock_of
from sound_times import card_turn
from transition_sounds import gain_of_each, transition_sounds
from voice_gain import match_clips, volume_expr
from voice_track import Voice, choose

if isinstance(sys.stdout, io.TextIOWrapper):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def options() -> argparse.Namespace:
    ap = argparse.ArgumentParser()
    ap.add_argument("project_dir")
    ap.add_argument("--video", required=True)
    ap.add_argument("--out", default=None)
    ap.add_argument("--scope", default="ALL")
    ap.add_argument("--sfx-db", type=float, default=-6.0)
    ap.add_argument("--lib-sfx-db", type=float, default=None,
                    help="a FIXED gain for every library transition SFX (default: measured, see --lib-sfx-peak)")
    ap.add_argument("--lib-sfx-peak", type=float, default=-13.0,
                    help="the library transition SFX are mastered quietly (peaks -17 to -22 dBFS): each is gained so its PEAK "
                         "lands here (Mike 2026-10-17, tao-detailed: the fixed -9 dB made every transition whoosh inaudible)")
    ap.add_argument("--sfx-max", type=float, default=1.8)
    # VOICE GAIN (Mike 2026-10-30, reset draft): the Enhance-Speech voice sat BELOW the spliced clip voices, so Mike's voice is
    # raised by default; the clip-insert windows of the VO track (their own voices) keep unity gain. 0 = the old behaviour.
    ap.add_argument("--voice-db", type=float, default=None,
                    help="gain on Mike's voice in the VO track, clip-insert windows excluded (default: the project's "
                         "GRAPH-PROGRESS.json settings.voice_db, else +2 dB, Mike 2026-10-30)")
    # CLIP MATCH (Mike 2026-11-10, canton: "I've often noticed that my voice is so much lower than the clips that we use"):
    # measured on canton's paused spine, Mike's voice sat at -23.4 LUFS and the two clip inserts at -18.1 / -16.6, so even
    # after +3 dB on the voice the clips stayed 2 to 4 dB louder. Each clip-insert window is measured and LOWERED to the
    # raised voice's loudness (never raised). Default ON; --no-clip-match restores unity gain in the clip windows.
    ap.add_argument("--no-clip-match", action="store_true", help="leave the clip-insert windows at unity instead of matching them to the raised voice")
    # PEAK SAFETY (same note): a brick-wall limiter on the final sum so the mix never peaks above --peak-ceiling dBFS
    ap.add_argument("--peak-ceiling", type=float, default=-1.5, help="final limiter ceiling in dBFS (true peak lands <= -1 dBFS after AAC); 0 disables")
    ap.add_argument("--dry-run", action="store_true", help="resolve and print the beds, render nothing")
    ap.add_argument("--vo", default=None,
                    help="the VOICE track to mix under (default: the project's paused spine assets/spine.mp4 when its length matches "
                         "the video; else the video's own audio). A Remotion render's audio runs 43 to 92 ms LATE against its own "
                         "picture (AAC priming plus stepped drift, golden-kitty 2026-10-02), so the VO is taken from the spine itself.")
    ap.add_argument("--plan-preview", action="store_true",
                    help="a GATE-plan LISTENING COPY (music.md section ONE TRACK, CARVED, Mike 2026-10-28): lay ONLY the MUSIC-PLAN beds "
                         "under the given spine's own voice, no SFX rows, no transition SFX, no paused sidecar needed (sh() is the "
                         "identity), written to _previews/<project>-music-preview[-<plan stem>].mp4 plus its .json; mix-audio.json is "
                         "NOT touched, this is never the mix")
    ap.add_argument("--plan", default=None, help="an alternative MUSIC-PLAN json to lay instead of the project's MUSIC-PLAN.json (A/B listening copies at the gate)")
    return ap.parse_args()


def refuse(code: int, why: str) -> NoReturn:
    print(f"FATAL: {why}", file=sys.stderr)
    sys.exit(code)


def project_voice_db(proj: Path) -> float:
    voice_db = mix_files.voice_db(proj)
    print(f"voice gain: {voice_db:+.1f} dB")
    return voice_db


def out_path(given: str | None, plan_preview: bool, proj: Path, plan: Path, video: Path) -> Path:
    """Where the mix goes: where it is told to, else beside the video, else (a listening copy) into _previews/, named by its plan."""
    if given:
        return Path(given).resolve()
    if not plan_preview:
        return video.with_name(video.stem + "-mix.mp4")
    tag = "" if plan == proj / "MUSIC-PLAN.json" else "-" + re.sub(r"^MUSIC-PLAN\.?", "", plan.stem).strip("-.")
    return proj / "_previews" / f"{proj.name}-music-preview{tag}.mp4"


def project_clock(proj: Path, scope: str) -> PausedClock:
    path = mix_files.last_sidecar(proj, scope)
    if path is None:
        refuse(2, "no paused sidecar in spine/")
    return clock_of(mix_files.sidecar(path))


def the_voice(vo: str | None, proj: Path, video: Path, held_until: Callable[[], object], total: float) -> Voice:
    named = Path(vo).resolve() if vo else None
    voice = choose(named, proj / "assets" / "spine.mp4", video, held_until, total)
    if voice is None:
        refuse(2, f"--vo {named} missing or not the video's length")
    return voice


def resolve_sounds(log: str, transitions: list[Any] | None, proj: Path, clock: PausedClock, vo: Path, sfx_db: float,
                   lib_sfx_db: float | None, lib_sfx_peak: float) -> tuple[list[EventSound], list[TransitionSound]]:
    """The event log's sounds by their second, and the library transitions' in the order of their plan (None = no plan)."""
    turn = card_turn(transitions or [])
    blocks = blocks_of(log)
    sfx = event_sounds(blocks, clock, turn, sfx_db, DroneSeat(vo))
    print(check_line(blocks, len(sfx)))
    sfx.sort(key=lambda s: s["t"])
    if transitions is None:
        return sfx, []
    return sfx, transition_sounds(transitions, mix_files.transition_library(), proj, clock, gain_of_each(lib_sfx_db, lib_sfx_peak))


def side_path(plan_preview: bool, proj: Path, out: Path) -> Path:
    # a --plan-preview is a listening copy: its resolution goes next to it in _previews/, never into mix-audio.json (the mix)
    return out.with_suffix(".json") if plan_preview else proj / "mix-audio.json"


def done_line(out: Path, dur: float, lufs_in: float | None, lufs_out: float | None, peak_out: float | None, voice_from: str, plan_preview: bool) -> str:
    return (f"MIX-DONE out={out} dur={dur:.3f} lufs_in={lufs_in} lufs_out={lufs_out} peak_out={peak_out} vo={voice_from}"
            + (" PLAN-PREVIEW (beds only, not the mix)" if plan_preview else ""))


def main() -> None:
    a = options()
    proj = Path(a.project_dir).resolve()
    voice_db: float = project_voice_db(proj) if a.voice_db is None else a.voice_db
    video = Path(a.video).resolve()
    named_plan = Path(a.plan).resolve() if a.plan else None
    plan = named_plan or proj / "MUSIC-PLAN.json"
    out = out_path(a.out, a.plan_preview, proj, plan, video)
    if a.plan_preview:
        out.parent.mkdir(parents=True, exist_ok=True)
    clock = PausedClock() if a.plan_preview else project_clock(proj, a.scope)
    total = duration(video)
    hold = mix_files.end_card_hold(plan)
    voice = the_voice(a.vo, proj, video, lambda: hold.get("hold_until_sec"), total)
    mtotal = music_end(total, hold, clock)
    beds = resolve_beds(mix_files.music_beds(plan), clock, mtotal)
    duck_beds(beds, clock.inserts())
    # SFX rows from the event log (a --plan-preview lays the beds only: no event log, no transition SFX)
    log, transitions = ("", None) if a.plan_preview else (mix_files.event_log(proj), mix_files.transitions(proj))
    sfx, lib_sfx = resolve_sounds(log, transitions, proj, clock, voice.path, a.sfx_db, a.lib_sfx_db, a.lib_sfx_peak)
    print(f"MIX-PLAN beds={len(beds)} sfx={len(sfx)} lib_sfx={len(lib_sfx)}")
    if a.dry_run:      # resolve only: show where every bed starts and stops, render nothing, write nothing
        print_mix(beds, sfx)
        return

    # ── filter graph ────────────────────────────────────────────────────────────────────
    layers = layers_of(beds, [*sfx, *lib_sfx], a.sfx_max, first_input=2)
    clip_win = clock.clip_windows()
    clip_match = [] if a.no_clip_match else match_clips(voice.path, clip_win, voice_db)
    volume = volume_expr(0.0 if a.plan_preview else voice_db, clip_win, clip_match)
    fc = filter_text(layers, voice.pad, volume, total, mtotal, a.peak_ceiling)
    failed = render(video, voice.path, layers, fc, out)
    if failed is not None:
        refuse(1, "ffmpeg failed\n" + failed)
    li, _ = lufs_and_peak(voice.path)
    lo, po = lufs_and_peak(out)
    side = side_path(a.plan_preview, proj, out)
    write_record(side, MixPaths(video, voice.path, out, plan), a.plan_preview, clock, MixRows(beds, sfx, lib_sfx),
                 MixLevels(voice_db, clip_win, clip_match, a.peak_ceiling, li, lo, po), rerun_command(proj, video, a.plan_preview, named_plan))
    print(done_line(out, duration(out), li, lo, po, "spine" if voice.path != video else "video", a.plan_preview))
    print(f"WROTE {side}")
    print("PROGRESS 100%")


if __name__ == "__main__":
    main()
