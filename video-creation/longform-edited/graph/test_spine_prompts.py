"""Pins, letter for letter, the prompts the longform graph's spine stage gives its agents, while longform_graph.py is split
into one module per stage (Mike's order D3-1, roadmap D3): the defumbler's, the cover-blackout's, the desilencer's in both
passes, the burst-removal's and the transcriber's. What the stage does around its agents is pinned in test_spine_prep.py.

The texts below are what longform_graph.py made before the split. A path inside the project is written «spine/ALL.a.mp4»,
and a {name} is filled by its test. A prompt that changes on purpose changes here in the same commit. Nothing real runs,
and the made-up project is in pytest's temp folder: `C.spawn_agent` and `subprocess.run`, which the stage uses for ffprobe
only, are replaced, and a `subprocess.Popen` fails the test.

Run: python -m pytest -q -p no:cacheprovider video-creation/longform-edited/graph/test_spine_prompts.py
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path
from typing import NamedTuple

import pytest

GRAPH = Path(__file__).resolve().parent
sys.path.insert(0, str(GRAPH))
import common as C  # noqa: E402
import longform_graph as G  # noqa: E402

DEFUMBLE = """\
Defumble the longform-edited recording for project `prompt-video`.
INPUT (the Phase-1 proxy): `«spine/ALL.lowbps.mp4»`
OUTPUT (fixed 13a path, write exactly here): `«spine/ALL.a.defumbled.mp4»` with its sidecars next to it.
Follow video-creation/skills/defumbler/defumbler.md exactly: chunk-map the takes, cut ONLY inside silence, keep the last clean take, no clipped words, sync-safe filter_complex. Run every render in the FOREGROUND. Finish with your automated QA (re-run the chunk map on the output: 0 surviving partials, 0 clipped joins, A/V drift) and print the numbers. Do not desilence and do not black out.
SPOKEN INSTRUCTIONS: Mike sometimes stops and tells the editor what to do (re-order a line, use a take, drop or keep something). Follow each one, cut the instruction itself from the spine, and list every one in your report with its timecode and what you did. A note you cannot carry out with a cut goes in the report as a flag."""

# added when the proxy is joined from several takes
THREE_TAKES = """\

RECORDING BOUNDARIES: this proxy is 3 separate recordings joined in order (Mike stopped the recorder and started it again): `take2.mkv` starts at 61.50 s; `take10.mkv` starts at 180.26 s (`«spine/ALL.lowbps.takes.json»`). The join is a hard cut in picture and sound, not a pause Mike made: treat each boundary as a take boundary. The tail of the recording before it (after its last clean sentence) and the head of the recording after it (before its first clean sentence) are dead air to cut like any gap between takes, the same line said at the end of one recording and again at the start of the next is a retake (keep the last clean one), and no kept span may run across a boundary. List each boundary in your report with what you cut around it."""

COVER_BLACKOUT = """\
Cover-blackout the defumbled spine for project `prompt-video` (a gated-face video).
INPUT: `«spine/ALL.a.defumbled.mp4»`
FACE/COVER tags: `«SCREENPLAY.md»` (Convention 5 tagged beats; every line tagged 👤 `[FACE]` is a face window, however many this video has; everything else is COVER).
{mixed}OUTPUT (fixed 13a path): `«spine/ALL.b.blackout.mp4»` plus its FACE/COVER map `«spine/ALL.b.blackout.mp4.cover.json»`.
Follow video-creation/skills/cover-blackout/cover-blackout.md exactly: paint black under every COVER span, audio untouched, duration identical to the input, frame-QA every window midpoint. Foreground only."""

# in COVER_BLACKOUT when the video has both kinds of face scene
MIXED = """\
FACE MODE = mixed (Mike, 2026-11-09): every line tagged 🖥️ `[SCREENSHARE]` is ALSO a visible window (Mike screen sharing; the picture stays as recorded, never blacked). In the FACE/COVER map give EVERY visible window a `kind` of `face` or `screenshare` from its tag, and frame-QA that a screenshare window's picture really is the screen-share layout (webcam bottom-right) and a face window's the full camera; report any mismatch.
"""

COARSE = """\
Desilence (COARSE pass) the blacked spine for project `prompt-video`.
INPUT: `«spine/ALL.b.blackout.mp4»`
OUTPUT (fixed 13a path): `«spine/ALL.c.desilenced.mp4»` with the cut map `«spine/ALL.c.desilenced.map.json»` (--map-out).
SILENCE DEFINITION for this pass, {silence}. This is the reviewable spine Mike listens to for bursts and content; a tighter two-zone pass runs later on the cleaned spine.
Follow video-creation/skills/desilencer/desilencer.md exactly (desilence.py, dual-threshold RMS, --nvenc). Foreground only. Finish with the swallowed-speech QA and print the numbers."""

BURSTS = """\
Burst removal on the coarse spine for project `prompt-video`.
INPUT: `«spine/ALL.c.desilenced.mp4»` (the COARSE desilenced spine; never go back to the blackout).
OUTPUT (fixed 13a path): `«spine/ALL.d.cleaned.mp4»` plus `«spine/ALL.d.cleaned.mp4.cuts.json»`.
Mike located these bursts by ear (seconds on the INPUT's timeline, approximate): 12.5-13.1, 40-41. Follow video-creation/skills/burst-removal/burst-removal.md exactly: profile each, cut end-of-word-A to start-of-word-B inside the silence troughs, ONE sync-safe multi-segment pass, both tracks together; VERIFY every join on the rendered output. Foreground only.
A span may also be a REPEATED WORD or false start Mike heard (a word said twice: the span holds the FIRST take; Mike, evals 2026-10-19): treat the speech island(s) inside the span exactly like a burst, cut from the silence trough before the span to the trough after it, and keep the take that follows. Whisper naming the island as a word is expected here, not a reason to stop."""

FINAL = """\
Desilence (FINAL tight pass) for project `prompt-video`.
INPUT: `«spine/ALL.{source}.mp4»`
OUTPUT (fixed 13a path): `«spine/ALL.{letter}.desilenced.mp4»` with the cut map `«spine/ALL.{letter}.desilenced.map.json»` (--map-out).
SILENCE DEFINITION, Mike's knob: {silence}.
Follow video-creation/skills/desilencer/desilencer.md exactly (desilence.py, dual-threshold RMS, --nvenc). Foreground only. Finish with the swallowed-speech QA and print the numbers."""

TRANSCRIBE = """\
Transcribe the FINAL spine for project `prompt-video` (word-level, Whisper medium, GPU).
INPUT (transcribe THIS file, it is what the comp will load): `«spine/ALL.d.desilenced.mp4»`
OUTPUT: `«spine/ALL.d.desilenced.medium-words.json»` (the word-time JSON, never hand-edited) plus the human breakdown `«spine/ALL.d.desilenced.segments.txt»` with the persona mishears corrected in TEXT only.
Map segments to the chapters of `«SCREENPLAY.md»`; report total duration, chapter opener timecodes, the FACE windows, and every substitution you made. Foreground only."""

# how a desilence pass is told what a silence is: the zone, then what is added to it, in this order
COARSE_ONE_ZONE = "ONE zone, Mike's knob: min-silence 0.700 s (`--min-sil 0.7`; no --split, no two-zone)"
COARSE_TWO_ZONES = "ONE silence length for the whole video, Mike's knob: min-silence 0.700 s, run as TWO zones because the intro keeps its own residual: `--split <hook-end> --sil-pre 0.7 --sil-post 0.7`, the hook end measured by you. The hook = the WHOLE of CH1 (the intro chapter): find the last spoken line of CH1 in SCREENPLAY.md on the input (a local Whisper pass over the first ~3 min), and split in the pause after it. NEVER a face-window or black-picture boundary (evals 2026-10-19: a split at the first face line's end, 4.2 s, left the whole intro on the body setting). If no clear CH1 end exists, stop and report it (do not guess a split)"
FINAL_MEASURED = "two-zone with the hook end measured by you: `--split <hook-end> --sil-pre 0.25 --sil-post 0.5`. The hook = the WHOLE of CH1 (the intro chapter): find the last spoken line of CH1 in SCREENPLAY.md on the input (a local Whisper pass over the first ~3 min), and split in the pause after it. NEVER a face-window or black-picture boundary (evals 2026-10-19: a split at the first face line's end, 4.2 s, left the whole intro on the body setting). If no clear CH1 end exists, ONE zone at `--min-sil 0.5`"
FINAL_GIVEN = "two-zone: `--split 41.2 --sil-pre 0.3 --sil-post 0.6` (intro 0.3 s / body 0.6 s, split at the measured hook end 41.2s)"
FINAL_ONE_ZONE = "ONE zone: `--min-sil 0.5` (Mike gave one silence definition for the whole video, so no hook split)"
FINAL_TWO_ZONES_FOR_THE_PADS = "two-zone with the hook end measured by you: `--split <hook-end> --sil-pre 0.5 --sil-post 0.5`. The hook = the WHOLE of CH1 (the intro chapter): find the last spoken line of CH1 in SCREENPLAY.md on the input (a local Whisper pass over the first ~3 min), and split in the pause after it. NEVER a face-window or black-picture boundary (evals 2026-10-19: a split at the first face line's end, 4.2 s, left the whole intro on the body setting). If no clear CH1 end exists, stop and report it (do not guess a split)"
PADS = "; PLUS the sentence residual on COVER scenes only, every cut runs with `--pad 0.1 --pad-head 0.05 --pad-cover-only` (100 ms kept after the sentence before the cut, 50 ms before the next, on black/cover picture only; a cut edge inside a FACE window gets no pad, exactly the normal pad-0 cut)"
INTRO_PADS = "; AND the INTRO keeps its OWN residual: add `--pad-pre 0.05 --pad-head-pre 0.05` (50 ms after the sentence, 50 ms before the next, for every cut BEFORE the split; cover scenes only, the same rule)"
KEEP_FACE_PAUSES = "; AND add `--keep-face-pauses`: the FACE scenes are paced on purpose, so no pause between the first and the last spoken word of a face window is cut (only the cover scenes and the dead air at a face window's edges are desilenced); report the `keep-face-pauses:` line it prints"


class AgentCall(NamedTuple):
    """What a node hands to C.spawn_agent, but for the state."""
    node: str
    agent: str
    prompt: str
    log_name: str


@pytest.fixture
def project(tmp_path: Path) -> Path:
    folder = tmp_path / "prompt-video"
    (folder / "spine").mkdir(parents=True)
    return folder


@pytest.fixture(autouse=True)
def no_program(monkeypatch: pytest.MonkeyPatch) -> None:
    """subprocess.run, replaced by an ffprobe that can't tell anything about a film, and subprocess.Popen, refused."""
    def no_answer(cmd: list[str], **_options: object) -> subprocess.CompletedProcess[str]:
        return subprocess.CompletedProcess(cmd, 1, "", "")

    def refuse(cmd: list[str], **_options: object) -> None:
        pytest.fail(f"a real program was about to start: {cmd}")

    monkeypatch.setattr(subprocess, "run", no_answer)
    monkeypatch.setattr(subprocess, "Popen", refuse)


@pytest.fixture(autouse=True)
def agent_calls(monkeypatch: pytest.MonkeyPatch) -> list[AgentCall]:
    """C.spawn_agent, replaced by one that keeps each call. It writes no file, so the node fails right after."""
    calls: list[AgentCall] = []

    def spawn_agent(_state: object, node: str, agent: str, prompt: str, log_name: str) -> tuple[int, str]:
        calls.append(AgentCall(node, agent, prompt, log_name))
        return 1, ""

    monkeypatch.setattr(C, "spawn_agent", spawn_agent)
    return calls


def run_state(project: Path) -> G.LongformState:
    return {"project": project.name, "project_dir": str(project), "stub": "", "until": ""}


def call(project: Path, node: str, agent: str, text: str) -> AgentCall:
    """The call with this text as its prompt, each «path» in it made a path of the project."""
    prompt = re.sub("«(.+?)»", lambda path: str(project / path[1]), text)
    return AgentCall(node, agent, prompt, f"agent-{node}-prompt-video.log")


def write_takes(project: Path, takes_json: str) -> None:
    (project / "spine" / "ALL.lowbps.takes.json").write_text(takes_json, encoding="utf-8")


# ── defumble ────────────────────────────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize("takes_json", [
    None, "no JSON", "[]", "{}", '{"takes": null}', '{"takes": [{"file": "ALL.mkv", "start": 0}]}',
    '{"takes": [{"file": "take1.mkv", "start": 0}, {"file": "take2.mkv"}]}'])
def test_the_defumblers_prompt_for_one_take(project: Path, agent_calls: list[AgentCall], takes_json: str | None) -> None:
    if takes_json is not None:
        write_takes(project, takes_json)
    G.defumble(run_state(project))
    assert agent_calls == [call(project, "defumble", "defumbler", DEFUMBLE)]


def test_the_defumblers_prompt_for_three_takes(project: Path, agent_calls: list[AgentCall]) -> None:
    write_takes(project, json.dumps({"takes": [{"file": "take1.mkv", "start": 0}, {"file": "take2.mkv", "start": 61.5},
                                               {"file": "take10.mkv", "start": "180.257"}]}))
    G.defumble(run_state(project))
    assert agent_calls == [call(project, "defumble", "defumbler", DEFUMBLE + THREE_TAKES)]


# ── cover_blackout ──────────────────────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize(("face_mode", "clause"), [(None, ""), ("gated", ""), ("screenshare", ""), ("mixed", MIXED)])
def test_the_cover_blackouts_prompt(project: Path, agent_calls: list[AgentCall], face_mode: str | None, clause: str) -> None:
    if face_mode is not None:
        C.set_setting(project, "face_mode", face_mode)
    G.cover_blackout(run_state(project))
    assert agent_calls == [call(project, "cover_blackout", "cover-blackout", COVER_BLACKOUT.format(mixed=clause))]


# ── desilence_coarse ────────────────────────────────────────────────────────────────────────────────────────────────
def coarse_call(project: Path, silence: str) -> AgentCall:
    return call(project, "desilence_coarse", "desilencer", COARSE.format(silence=silence))


def test_the_coarse_desilencers_prompt(project: Path, agent_calls: list[AgentCall]) -> None:
    G.desilence_coarse(run_state(project))
    assert agent_calls == [coarse_call(project, COARSE_ONE_ZONE)]


def test_the_coarse_desilencers_prompt_with_pads(project: Path, agent_calls: list[AgentCall]) -> None:
    state = run_state(project)
    state.update(pad_tail=0.1, pad_head=0.05)
    G.desilence_coarse(state)
    assert agent_calls == [coarse_call(project, COARSE_ONE_ZONE + PADS)]


def test_the_coarse_desilencers_prompt_with_pads_of_the_intro(project: Path, agent_calls: list[AgentCall]) -> None:
    C.set_setting(project, "pad_tail_intro", 0.05)
    state = run_state(project)
    state.update(pad_tail=0.1, pad_head=0.05)
    G.desilence_coarse(state)
    assert agent_calls == [coarse_call(project, COARSE_TWO_ZONES + PADS + INTRO_PADS)]


def test_the_coarse_desilencers_prompt_with_the_face_pauses_kept(project: Path, agent_calls: list[AgentCall]) -> None:
    C.set_setting(project, "keep_face_pauses", True)
    G.desilence_coarse(run_state(project))
    assert agent_calls == [coarse_call(project, COARSE_ONE_ZONE + KEEP_FACE_PAUSES)]


def test_the_coarse_desilencers_prompt_with_another_length_and_everything_added(project: Path,
                                                                               agent_calls: list[AgentCall]) -> None:
    C.set_setting(project, "keep_face_pauses", True)
    state = run_state(project)
    state.update(coarse_sil=0.45, pad_tail=0.1, pad_head=0.05)
    G.desilence_coarse(state)
    zone = COARSE_ONE_ZONE.replace("0.700", "0.450").replace("0.7`", "0.45`")
    assert agent_calls == [coarse_call(project, zone + PADS + KEEP_FACE_PAUSES)]


# ── burst_removal ───────────────────────────────────────────────────────────────────────────────────────────────────
def test_the_burst_removers_prompt(project: Path, agent_calls: list[AgentCall]) -> None:
    state = run_state(project)
    state["bursts"] = " 12.5-13.1,40-41, ,"
    G.burst_removal(state)
    assert agent_calls == [call(project, "burst_removal", "burst-removal", BURSTS)]


# ── desilence_final ─────────────────────────────────────────────────────────────────────────────────────────────────
def final_call(project: Path, source: str, letter: str, silence: str) -> AgentCall:
    return call(project, "desilence_final", "desilencer", FINAL.format(source=source, letter=letter, silence=silence))


@pytest.mark.parametrize(("cleaned", "source", "letter"), [(False, "c.desilenced", "d"), (True, "d.cleaned", "e")])
def test_the_final_desilencers_prompt(project: Path, agent_calls: list[AgentCall], cleaned: bool, source: str,
                                      letter: str) -> None:
    if cleaned:
        (project / "spine" / "ALL.d.cleaned.mp4").write_bytes(b"")
    state = run_state(project)
    G.desilence_final(state)
    state.update(split=41.2, sil_pre=0.3, sil_post=0.6)
    G.desilence_final(state)
    state.update(split=None, sil_pre=0.5, sil_post=0.5)
    G.desilence_final(state)
    assert agent_calls == [final_call(project, source, letter, silence)
                           for silence in (FINAL_MEASURED, FINAL_GIVEN, FINAL_ONE_ZONE)]


def test_the_final_desilencers_prompt_with_pads(project: Path, agent_calls: list[AgentCall]) -> None:
    state = run_state(project)
    state.update(pad_tail=0.1, pad_head=0.05, split=41.2, sil_pre=0.3, sil_post=0.6)
    G.desilence_final(state)
    assert agent_calls == [final_call(project, "c.desilenced", "d", FINAL_GIVEN + PADS)]


def test_the_final_desilencers_prompt_with_everything_added(project: Path, agent_calls: list[AgentCall]) -> None:
    C.set_setting(project, "pad_tail_intro", 0.05)
    C.set_setting(project, "keep_face_pauses", True)
    state = run_state(project)
    state.update(pad_tail=0.1, pad_head=0.05, sil_pre=0.5, sil_post=0.5)
    G.desilence_final(state)
    silence = FINAL_TWO_ZONES_FOR_THE_PADS + PADS + INTRO_PADS + KEEP_FACE_PAUSES
    assert agent_calls == [final_call(project, "c.desilenced", "d", silence)]


# ── transcribe ──────────────────────────────────────────────────────────────────────────────────────────────────────
def test_the_transcribers_prompt(project: Path, agent_calls: list[AgentCall]) -> None:
    (project / "spine" / "ALL.d.desilenced.mp4").write_bytes(b"")
    G.transcribe(run_state(project))
    assert agent_calls == [call(project, "transcribe", "transcriber", TRANSCRIBE)]


# ── a run of some chapters only ─────────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize("name", ["defumble", "cover_blackout", "desilence_coarse", "burst_removal", "desilence_final",
                                  "transcribe"])
def test_another_scope_names_its_own_files(project: Path, agent_calls: list[AgentCall], name: str) -> None:
    for scope in ("ALL", "CH1-CH3"):
        (project / "spine" / f"{scope}.d.desilenced.mp4").write_bytes(b"")   # for the transcriber
        state = run_state(project)
        state.update(scope=scope, bursts="12.5-13.1", redo=["desilence_final"])
        G.NODES[name](state)
    of_all, of_chapters = (made.prompt for made in agent_calls)
    assert of_chapters == of_all.replace("ALL.", "CH1-CH3.") != of_all
