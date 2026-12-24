"""spine_prep.py: the longform graph's spine stage, from the raw takes to a checked final spine.

compress -> defumble -> cover_blackout -> desilence_coarse -> gate_spine_review -> burst_removal -> desilence_final ->
transcribe -> verify_spine, with the prompts of its agents. longform_graph.py takes each node from here by its name.

What comes from `common` is read off the module when a node runs (`C.spawn_agent(...)`), never copied into a name here:
the checks and the tests put their stand-ins on `common`, and a copy would miss them (test_common_faked_names.py).
"""
import json
import sys
from collections.abc import Callable, Sequence
from pathlib import Path
from typing import Optional

import common as C
import spine_pads as SP
from longform_state import LongformState, project_dir as _proj, redo_requested as _redo
from media_probe import probe_duration
from raw_takes import take_boundaries, takes_for_proxy, takes_json
from spine_check import spine_check


# ── SPINE (Wave B, 2026-09-27) ───────────────────────────────────────────────
# The four shared spine-prep agents run HEADLESS from here, exactly like the strategists in
# the batch orchestrator: the prompt carries only facts (the fixed 13a paths + Mike's knobs);
# the agent's own skill doc is the method; the node verifies the ARTIFACT from disk. The
# chain is the ethereum-rwa shape Mike confirmed 2026-09-27: a COARSE desilence (one zone,
# ~700 ms) makes a reviewable spine -> Mike listens (bursts by ear, content flags) -> burst
# removal off that spine (never off the blackout) -> the FINAL two-zone tight pass ->
# transcribe -> verify -> Mike's transcript review. 13a letters: c.desilenced -> d.cleaned
# -> e.desilenced (no bursts: c.desilenced -> d.desilenced).

def _proxy_command(takes: Sequence[Path], lowbps: Path) -> list[str]:
    return [sys.executable, "-u", str(C.SCRIPTS / "to_low_bps.py"), *[str(t) for t in takes], "--out", str(lowbps)]


def _joined_length(takes: Sequence[Path]) -> Optional[float]:
    """How many seconds the takes are together, or None when ffprobe can't tell for one of them."""
    durs = [probe_duration(t) for t in takes]
    return sum(filter(None, durs)) if all(durs) else None


def _proxy_check(lowbps: Path, n_takes: int, d_in: Optional[float], d_out: Optional[float]) -> Optional[str]:
    """None when the proxy holds all its takes whole (`d_in` seconds of them, `d_out` of it), else the reason."""
    if d_in and d_out and abs(d_in - d_out) > 1.0 * n_takes:
        return f"proxy duration {d_out:.2f}s != master {d_in:.2f}s" + (f" ({n_takes} takes joined)" if n_takes > 1 else "")
    if n_takes > 1 and len(take_boundaries(lowbps)) != n_takes - 1:
        return f"{takes_json(lowbps).name} does not list the {n_takes} joined takes"
    return None


def compress(state: LongformState) -> C.NodeUpdate:
    """Phase 1: the low-bitrate working proxy (`scripts/to_low_bps.py`, NVENC, no cutting)."""
    node = "compress"
    if state.get("stub"):
        rc, out = C.run_streaming(C.stub_cmd(node, state["stub"], ["to_low_bps stub"]), state, node)
        return ({"steps": C.record_step(state, node, "stub")} if rc == 0
                else C.fail_node(state, node, "to_low_bps.py failed", out))
    proj, scope = _proj(state), state.get("scope", "ALL")
    lowbps = C.spine_paths(proj, scope)["lowbps"]
    if lowbps.is_file() and not _redo(state, node):
        return {"steps": C.record_step(state, node, "skipped", f"{lowbps.name} present")}
    takes = takes_for_proxy(C.raw_takes(proj), scope)
    if not takes:
        return C.fail_node(state, node, f"could not pick the raw take in raw/ (name it {scope}.mkv per comp-build.md 13a)")
    rc, out = C.run_streaming(_proxy_command(takes, lowbps), state, node)
    if rc != 0:
        return C.fail_node(state, node, "to_low_bps.py failed", out)
    if not lowbps.is_file():
        return C.fail_node(state, node, f"{lowbps} not written")
    d_in, d_out = _joined_length(takes), probe_duration(lowbps)
    if why := _proxy_check(lowbps, len(takes), d_in, d_out):
        return C.fail_node(state, node, why)
    joined = (f" = {len(takes)} takes joined in name order: " + ", ".join(t.name for t in takes)) if len(takes) > 1 else ""
    return {"steps": C.record_step(state, node, "ran", f"{lowbps.name} ({d_out or 0:.1f}s){joined}")}


def _agent_step(state: LongformState, node: str, agent: str, prompt: str, out_path: Path, check: Callable[[], Optional[str]], skip_detail: str) -> C.NodeUpdate:
    """Spawn a shared agent for ONE spine step, then verify its artifact from disk.
    `check()` returns None when the artifact is acceptable, else the reason."""
    if not state.get("stub") and out_path.is_file() and not _redo(state, node):
        why = check()
        if why is None:
            return {"steps": C.record_step(state, node, "skipped", skip_detail)}
        return C.fail_node(state, node, f"{out_path.name} on disk is not acceptable: {why}")
    rc, out = C.spawn_agent(state, node, agent, prompt, f"agent-{node}-{state['project']}.log")
    if state.get("stub"):
        return ({"steps": C.record_step(state, node, "stub")} if rc == 0
                else C.fail_node(state, node, "stub agent failure", out))
    if not out_path.is_file():
        return C.fail_node(state, node, f"{agent} did not write {out_path} (agent rc {rc})", out)
    why = check()
    if why is not None:
        return C.fail_node(state, node, f"{out_path.name} failed verification: {why}", out)
    return {"steps": C.record_step(state, node, "ran", f"{out_path.name} ({probe_duration(out_path) or 0:.1f}s)")}


def defumble(state: LongformState) -> C.NodeUpdate:
    node = "defumble"
    proj, scope = _proj(state), state.get("scope", "ALL")
    sp = C.spine_paths(proj, scope)
    prompt = (f"Defumble the longform-edited recording for project `{proj.name}`.\n"
              f"INPUT (the Phase-1 proxy): `{sp['lowbps']}`\n"
              f"OUTPUT (fixed 13a path, write exactly here): `{sp['a']}` with its sidecars next to it.\n"
              "Follow video-creation/skills/defumbler/defumbler.md exactly: chunk-map the takes, cut ONLY inside "
              "silence, keep the last clean take, no clipped words, sync-safe filter_complex. Run every render "
              "in the FOREGROUND. Finish with your automated QA (re-run the chunk map on the output: 0 surviving "
              "partials, 0 clipped joins, A/V drift) and print the numbers. Do not desilence and do not black out.\n"
              "SPOKEN INSTRUCTIONS: Mike sometimes stops and tells the editor what to do (re-order a line, use a take, drop or "
              "keep something). Follow each one, cut the instruction itself from the spine, and list every one in your "
              "report with its timecode and what you did. A note you cannot carry out with a cut goes in the report as a flag.")
    bounds = take_boundaries(sp["lowbps"])
    if bounds:
        prompt += ("\nRECORDING BOUNDARIES: this proxy is " + str(len(bounds) + 1) + " separate recordings joined in order (Mike "
                   "stopped the recorder and started it again): " + "; ".join(f"`{f}` starts at {t:.2f} s" for f, t in bounds)
                   + f" (`{takes_json(sp['lowbps'])}`). The join is a hard cut in picture and sound, not a pause Mike made: treat "
                   "each boundary as a take boundary. The tail of the recording before it (after its last clean sentence) and the "
                   "head of the recording after it (before its first clean sentence) are dead air to cut like any gap between takes, "
                   "the same line said at the end of one recording and again at the start of the next is a retake (keep the last "
                   "clean one), and no kept span may run across a boundary. List each boundary in your report with what you cut around it.")
    return _agent_step(state, node, "defumbler", prompt, sp["a"],
                       lambda: spine_check(sp["a"], shorter_than=sp["lowbps"]),
                       f"{sp['a'].name} present")


def cover_blackout(state: LongformState) -> C.NodeUpdate:
    node = "cover_blackout"
    proj, scope = _proj(state), state.get("scope", "ALL")
    sp = C.spine_paths(proj, scope)
    cover_json = Path(str(sp["b"]) + ".cover.json")
    prompt = (f"Cover-blackout the defumbled spine for project `{proj.name}` (a gated-face video).\n"
              f"INPUT: `{sp['a']}`\nFACE/COVER tags: `{C.doc(proj, 'screenplay')}` (Convention 5 tagged beats; "
              "every line tagged 👤 `[FACE]` is a face window, however many this video has; everything else is COVER).\n"
              + ("FACE MODE = mixed (Mike, 2026-11-09): every line tagged 🖥️ `[SCREENSHARE]` is ALSO a visible window (Mike "
                 "screen sharing; the picture stays as recorded, never blacked). In the FACE/COVER map give EVERY visible window "
                 "a `kind` of `face` or `screenshare` from its tag, and frame-QA that a screenshare window's picture really is the "
                 "screen-share layout (webcam bottom-right) and a face window's the full camera; report any mismatch.\n"
                 if C.face_mode(proj) == "mixed" else "")
              + f"OUTPUT (fixed 13a path): `{sp['b']}` plus its FACE/COVER map `{cover_json}`.\n"
              "Follow video-creation/skills/cover-blackout/cover-blackout.md exactly: paint black under every COVER "
              "span, audio untouched, duration identical to the input, frame-QA every window midpoint. Foreground only.")
    return _agent_step(state, node, "cover-blackout", prompt, sp["b"],
                       lambda: spine_check(sp["b"], same_as=sp["a"], sidecars=[cover_json]),
                       f"{sp['b'].name} present")


def video_pads(state: LongformState) -> Optional[SP.Pads]:
    """The sentence residual of BOTH desilence passes (spine_pads.py: the video's pair from --pad-tail / --pad-head,
    plus the INTRO's own pair when the video has one). The coarse pass must carry it: the final pass runs on the
    coarse output and can only remove silence, never put it back."""
    return SP.read(state.get("pad_tail"), state.get("pad_head"), _proj(state))


def _face_pause_clause(proj: Path) -> str:
    """Per-video setting `keep_face_pauses` (run.py --keep-face-pauses, GRAPH-PROGRESS.json; Mike, lets-get-rich
    2026-10-31: "the face scenes are intentional"): BOTH desilence passes leave every pause between the first and the
    last spoken word of a FACE scene uncut (desilence.py --keep-face-pauses); the dead air before the first word and
    after the last word is still cut, and the cover scenes are desilenced as usual."""
    if not C.setting(proj, "keep_face_pauses", False):
        return ""
    return ("; AND add `--keep-face-pauses`: the FACE scenes are paced on purpose, so no pause between the first and "
            "the last spoken word of a face window is cut (only the cover scenes and the dead air at a face window's "
            "edges are desilenced); report the `keep-face-pauses:` line it prints")


def desilence_coarse(state: LongformState) -> C.NodeUpdate:
    node = "desilence_coarse"
    proj, scope = _proj(state), state.get("scope", "ALL")
    sp = C.spine_paths(proj, scope)
    map_json = Path(str(sp["c"])[:-4] + ".map.json")
    coarse, pads = float(state.get("coarse_sil") or 0.7), video_pads(state)
    prompt = (f"Desilence (COARSE pass) the blacked spine for project `{proj.name}`.\n"
              f"INPUT: `{sp['b']}`\nOUTPUT (fixed 13a path): `{sp['c']}` with the cut map `{map_json}` (--map-out).\n"
              f"SILENCE DEFINITION for this pass, {SP.coarse_zone(coarse, pads)}{SP.clause(pads)}{_face_pause_clause(proj)}. This is the reviewable spine Mike listens to "
              "for bursts and content; a tighter two-zone pass runs later on the cleaned spine.\n"
              "Follow video-creation/skills/desilencer/desilencer.md exactly (desilence.py, dual-threshold RMS, "
              "--nvenc). Foreground only. Finish with the swallowed-speech QA and print the numbers.")
    return _agent_step(state, node, "desilencer", prompt, sp["c"],
                       lambda: spine_check(sp["c"], shorter_than=sp["b"], sidecars=[map_json]),
                       f"{sp['c'].name} present")


def gate_spine_review(state: LongformState) -> C.NodeUpdate:
    proj, scope = _proj(state), state.get("scope", "ALL")
    sp = C.spine_paths(proj, scope)
    return C.gate(state, "spine_review",
                  "the COARSE spine: listen for bursts (give timestamps with --bursts a-b,c-d on the resume), flag content, "
                  "AND give the FINAL silence definition on the same resume (--sil-pre <intro s> --sil-post <body s>, "
                  "defaults 0.25 / 0.5; the sentence residual --pad-tail/--pad-head is NOT given here: it is set at "
                  "launch because the coarse pass already carries it, so changing it now needs --redo desilence_coarse "
                  "and a fresh listen; the same goes for the INTRO's own residual, a setting saved with spine_pads.py): the cleanup + the tight two-zone pass + the transcription run right after this gate, "
                  "so a silently defaulted value costs a full redo (Mike, 2026-10-10)",
                  [sp["c"], C.doc(proj, "project_log")])


def burst_removal(state: LongformState) -> C.NodeUpdate:
    node = "burst_removal"
    proj, scope = _proj(state), state.get("scope", "ALL")
    sp = C.spine_paths(proj, scope)
    bursts = [x.strip() for x in (state.get("bursts") or "").split(",") if x.strip()]
    cleaned = proj / "spine" / f"{scope}.d.cleaned.mp4"
    if state.get("stub"):
        return {"steps": C.record_step(state, node, "stub")}
    if not bursts and not cleaned.is_file():
        return {"steps": C.record_step(state, node, "skipped", "no bursts given at the spine review")}
    cuts_json = Path(str(cleaned) + ".cuts.json")
    prompt = (f"Burst removal on the coarse spine for project `{proj.name}`.\n"
              f"INPUT: `{sp['c']}` (the COARSE desilenced spine; never go back to the blackout).\n"
              f"OUTPUT (fixed 13a path): `{cleaned}` plus `{cuts_json}`.\n"
              f"Mike located these bursts by ear (seconds on the INPUT's timeline, approximate): {', '.join(bursts)}. "
              "Follow video-creation/skills/burst-removal/burst-removal.md exactly: profile each, cut end-of-word-A "
              "to start-of-word-B inside the silence troughs, ONE sync-safe multi-segment pass, both tracks together; "
              "VERIFY every join on the rendered output. Foreground only.\n"
              "A span may also be a REPEATED WORD or false start Mike heard (a word said twice: the span holds the FIRST "
              "take; Mike, evals 2026-10-19): treat the speech island(s) inside the span exactly like a burst, cut from the "
              "silence trough before the span to the trough after it, and keep the take that follows. Whisper naming the "
              "island as a word is expected here, not a reason to stop.")
    return _agent_step(state, node, "burst-removal", prompt, cleaned,
                       lambda: spine_check(cleaned, shorter_than=sp["c"], sidecars=[cuts_json]),
                       f"{cleaned.name} present")


def desilence_final(state: LongformState) -> C.NodeUpdate:
    node = "desilence_final"
    proj, scope = _proj(state), state.get("scope", "ALL")
    sp = C.spine_paths(proj, scope)
    if state.get("stub"):
        return {"steps": C.record_step(state, node, "stub")}
    cleaned = proj / "spine" / f"{scope}.d.cleaned.mp4"
    src = cleaned if cleaned.is_file() else sp["c"]
    letter = "e" if cleaned.is_file() else "d"
    out = proj / "spine" / f"{scope}.{letter}.desilenced.mp4"
    map_json = Path(str(out)[:-4] + ".map.json")
    pre, post = float(state.get("sil_pre") or 0.25), float(state.get("sil_post") or 0.5)
    split = state.get("split")
    coarse = float(state.get("coarse_sil") or 0.7)
    if abs(pre - coarse) < 1e-6 and abs(post - coarse) < 1e-6 and not out.is_file():
        # Mike's final definition IS the coarse one (AI destroying lives, 2026-11-10: "700 ms for the entire video,
        # regardless of chapter"): the coarse pass already cut every pause >= that length with the same pads, so a
        # second pass finds nothing to cut (and would fail the shorter-than check). The coarse (or burst-cleaned)
        # spine is the final spine as is: C.final_spine() resolves to it, and it skips one more encode generation.
        return {"steps": C.record_step(state, node, "skipped",
                                 f"final definition = the coarse pass ({coarse:.3f} s, whole video): "
                                 f"{src.name} is the final spine")}
    pads = video_pads(state)
    zone = SP.final_zone(pre, post, split, pads) + SP.clause(pads) + _face_pause_clause(proj)
    prompt = (f"Desilence (FINAL tight pass) for project `{proj.name}`.\n"
              f"INPUT: `{src}`\nOUTPUT (fixed 13a path): `{out}` with the cut map `{map_json}` (--map-out).\n"
              f"SILENCE DEFINITION, Mike's knob: {zone}.\n"
              "Follow video-creation/skills/desilencer/desilencer.md exactly (desilence.py, dual-threshold RMS, "
              "--nvenc). Foreground only. Finish with the swallowed-speech QA and print the numbers.")
    return _agent_step(state, node, "desilencer", prompt, out,
                       lambda: spine_check(out, shorter_than=src, sidecars=[map_json]),
                       f"{out.name} present")


def transcribe(state: LongformState) -> C.NodeUpdate:
    node = "transcribe"
    proj, scope = _proj(state), state.get("scope", "ALL")
    if state.get("stub"):
        return {"steps": C.record_step(state, node, "stub")}
    fs = C.final_spine(proj, scope)
    if not fs:
        return C.fail_node(state, node, "no final desilenced spine in spine/")
    words = fs.with_name(fs.name[:-4] + ".medium-words.json")
    prompt = (f"Transcribe the FINAL spine for project `{proj.name}` (word-level, Whisper medium, GPU).\n"
              f"INPUT (transcribe THIS file, it is what the comp will load): `{fs}`\n"
              f"OUTPUT: `{words}` (the word-time JSON, never hand-edited) plus the human breakdown "
              f"`{fs.with_name(fs.name[:-4] + '.segments.txt')}` with the persona mishears corrected in TEXT only.\n"
              f"Map segments to the chapters of `{C.doc(proj, 'screenplay')}`; report total duration, chapter "
              "opener timecodes, the FACE windows, and every substitution you made. Foreground only.")
    return _agent_step(state, node, "transcriber", prompt, words,
                       lambda: None if words.stat().st_size > 500 else "word JSON is empty",
                       f"{words.name} present")


def verify_spine(state: LongformState) -> C.NodeUpdate:
    """Mechanical: the FINAL spine + its word JSON exist, fps is 30/1 (the ethereum-rwa
    29.97 trap clipped the last words), A/V durations agree, the letter chain is intact."""
    node = "verify_spine"
    if state.get("stub"):
        return {"steps": C.record_step(state, node, "stub")}
    proj, scope = _proj(state), state.get("scope", "ALL")
    fs = C.final_spine(proj, scope)
    wj = C.words_json(proj, scope)
    if not fs or not wj:
        return C.fail_node(state, node, "final spine or its .medium-words.json missing")
    why = spine_check(fs, drift_ref=C.spine_paths(proj, scope)["lowbps"])  # drift the whole chain ADDED over the proxy
    if why:
        return C.fail_node(state, node, f"{fs.name}: {why}")
    try:
        words = json.loads(wj.read_text(encoding="utf-8"))
        segs = words.get("segments", []) if isinstance(words, dict) else words
        n = sum(len(sg.get("words", [])) for sg in segs) or len(segs)
    except Exception:
        n = "?"
    sp = C.spine_paths(proj, scope)
    chain = [k for k in ("lowbps", "a", "b", "c") if sp[k].is_file()]
    return {"steps": C.record_step(state, node, "ran", f"{fs.name} ok ({probe_duration(fs) or 0:.1f}s), {n} words, "
                                                f"fps 30, chain {'+'.join(chain)}+{fs.name.split('.')[1]}")}
