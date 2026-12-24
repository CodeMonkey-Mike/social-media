"""enhance_speech.py: the final spine's sound on its round trip through Adobe Podcast Studio.

enhance_handoff -> gate_spine -> enhance_remux. longform_graph.py takes each node from here by its name. A video goes
through it when it runs with --enhance-speech on; for the others gate_spine is only the gate.

What comes from `common` is read off the module when a node runs (`C.run_streaming(...)`), never copied into a name here:
the checks and the tests put their stand-ins on `common`, and a copy would miss them (test_common_faked_names.py).
"""
import re
import shutil
import sys
from pathlib import Path
from typing import Optional

import common as C
from longform_state import LongformState, project_dir as _proj, redo_requested as _redo
from media_probe import probe_duration
from spine_check import spine_check


# ── Adobe Podcast Studio Enhance Speech handoff (Mike, 2026-11-04, quant: "in the end, the final process of the spine, I'm going
# to upload this to Adobe Podcast Studio so we can enhance the audio. You're going to have to drop a WAV file for me").
# Per video (`run.py --enhance-speech on`). The longform-presentation standard format did this by hand on binance
# (card-overlays.md procedure step 1); here it is two graph nodes around GATE spine, and the remux tool is shared.
ENHANCE_TOL = 0.25  # s; AAC priming/padding slack between a spine and its decoded / re-encoded audio (a real mismatch is a cut)
REMUX_ENHANCED = C.REPO_ROOT / "video-creation" / "longform-presentation" / "skills" / "card-overlays" / "remux_enhanced.py"
ENHANCED_EXT = (".wav", ".mp3", ".m4a", ".aac", ".flac", ".mp4", ".mov")


def _enhance_wav(proj: Path) -> Path:
    return proj / "spine" / f"{proj.name} FINAL.wav"


def _is_enhanced_return(name: str, scope: str) -> bool:
    """Mike's file back from Adobe: anything with 'enhanced' in its name, or carrying Adobe Podcast Studio's own export tag
    (`<name>-esv2-50p-bg-10p-music-10p.wav`, seen on quant 2026-11-04), that is not our own remux output."""
    return (Path(name).suffix.lower() in ENHANCED_EXT
            and ("nhanced" in name or re.search(r"-esv\d", name) is not None)
            and not re.match(rf"^{re.escape(scope)}\.[a-z]\.enhanced\.mp4$", name))


def _newest_enhanced(proj: Path, scope: str) -> Optional[Path]:
    """The newest of Mike's files in spine/, or None while there is none."""
    found = sorted((p for p in (proj / "spine").iterdir() if p.is_file() and _is_enhanced_return(p.name, scope)),
                   key=lambda p: p.stat().st_mtime)
    return found[-1] if found else None


def _seconds(path: Path) -> float:
    """The file's length, or 0 when ffprobe can't tell."""
    return probe_duration(path) or 0.0


def _wav_is_current(wav: Path, spine: Path) -> bool:
    """The WAV is there, and the spine has not changed since."""
    return wav.is_file() and wav.stat().st_mtime >= spine.stat().st_mtime


def _wav_command(spine: Path, wav: Path) -> list[str]:
    # A decode that HONOURS the timestamps (aresample async): desilence.py renders a long spine in parts and joins them
    # stream-copied, and a plain decode keeps ~23 ms of AAC priming per later part as audio, so the WAV (and the enhanced
    # track remuxed from it) would run late against the picture toward the end (measured on clip-evals 2026-11-16:
    # 236 ms over 8 parts). A spine with no part joins decodes the same either way.
    return ["ffmpeg", "-v", "error", "-y", "-i", str(spine), "-vn", "-map", "0:a:0",
            "-af", "aresample=async=1:min_hard_comp=0.010:first_pts=0",
            "-c:a", "pcm_s16le", str(wav)]


def enhance_handoff(state: LongformState) -> C.NodeUpdate:
    """Drops the FINAL spine's audio as `spine/<project> FINAL.wav` (pcm_s16le, the spine's own rate and channels) for Mike's
    Adobe Podcast Studio pass. Skipped unless the video runs with --enhance-speech on."""
    node = "enhance_handoff"
    proj, scope = _proj(state), state.get("scope", "ALL")
    if state.get("stub"):
        return {"steps": C.record_step(state, node, "stub")}
    if not C.enhance_speech(proj):
        return {"steps": C.record_step(state, node, "skipped", "not requested for this video (run.py --enhance-speech on)")}
    fs = C.final_spine(proj, scope)
    if not fs:
        return C.fail_node(state, node, "final spine missing")
    if ".enhanced." in fs.name:
        return {"steps": C.record_step(state, node, "skipped", f"{fs.name} already carries the enhanced track")}
    wav = _enhance_wav(proj)
    if not _wav_is_current(wav, fs) or _redo(state, node):
        rc, out = C.run_streaming(_wav_command(fs, wav), state, node)
        if rc != 0 or not wav.is_file():
            return C.fail_node(state, node, f"ffmpeg could not write {wav.name}", out)
    d_fs, d_wav = _seconds(fs), _seconds(wav)
    # the WAV is the AAC stream decoded in full, which runs ~50-100 ms past the stream's declared length (encoder
    # priming + padding): a real mismatch is a whole cut, so the tolerance is ENHANCE_TOL, not a frame (quant, 2026-11-04)
    if abs(d_fs - d_wav) > ENHANCE_TOL:
        return C.fail_node(state, node, f"{wav.name} is {d_wav:.3f}s, the spine is {d_fs:.3f}s")
    return {"steps": C.record_step(state, node, "ran", f"WAV for Adobe Podcast Studio: {wav} ({d_wav:.1f}s). Enhance it and drop the result "
                                                f"into {proj / 'spine'} with 'enhanced' in its name, or Adobe's own export name (wav / mp3 / m4a / mp4, the same length)")}


def gate_spine(state: LongformState) -> C.NodeUpdate:
    proj, scope = _proj(state), state.get("scope", "ALL")
    fs = C.final_spine(proj, scope)
    what = "the FINAL spine, its transcript, and the review flags in PROJECT-LOG"
    review = [fs or "spine/", C.words_json(proj, scope) or "spine/", C.doc(proj, "project_log")]
    if C.enhance_speech(proj) and fs and ".enhanced." not in fs.name:
        what += (f"; ENHANCE SPEECH: run Adobe Podcast Studio on `{_enhance_wav(proj)}` and drop the enhanced file into "
                 f"`{proj / 'spine'}` (any name containing 'enhanced') BEFORE resuming: the next node remuxes it onto the spine")
        review.append(_enhance_wav(proj))
    return C.gate(state, "spine", what, review)


def _remux_target(proj: Path, scope: str, spine: Path) -> Path:
    """The spine's next letter, for the enhanced track: ALL.d.desilenced.mp4 -> ALL.e.enhanced.mp4."""
    letter = chr(ord(spine.name.split(".")[1]) + 1)
    return proj / "spine" / f"{scope}.{letter}.enhanced.mp4"


def _remux_command(spine: Path, enhanced: Path, out: Path) -> list[str]:
    return [sys.executable, "-u", str(REMUX_ENHANCED), str(spine), str(enhanced), "--out", str(out),
            "--tolerance", str(ENHANCE_TOL)]


def _remux_verified(rc: int, log: str) -> bool:
    """The remux tool measures the file it wrote, and says OK or CHECK FAILED."""
    return rc == 0 and "CHECK FAILED" not in log and "OK" in log


def _carry_sidecars(spine: Path, out: Path) -> list[str]:
    """Copies the spine's transcript files to the new stem, and gives the ones there were."""
    copied: list[str] = []
    for sfx in (".medium-words.json", ".segments.txt"):
        s_p = spine.with_name(spine.name[:-4] + sfx)
        if s_p.is_file():
            shutil.copy2(s_p, out.with_name(out.name[:-4] + sfx))
            copied.append(sfx)
    return copied


def _why_not_final(proj: Path, scope: str, out: Path) -> Optional[str]:
    """None when the new file is the FINAL spine and a good one, else the reason."""
    if C.final_spine(proj, scope) != out:
        return f"{out.name} is not the highest-letter spine after the remux (chain: {sorted(p.name for p in (proj / 'spine').glob(scope + '.?.*.mp4'))})"
    why = spine_check(out, drift_ref=C.spine_paths(proj, scope)["lowbps"])
    return f"{out.name}: {why}" if why else None


def enhance_remux(state: LongformState) -> C.NodeUpdate:
    """After GATE spine: Mike's enhanced track goes back onto the FINAL spine's video stream (copied, never re-encoded) as the
    next spine letter `<scope>.<x>.enhanced.mp4`, the transcript sidecars copied to the new stem (same timeline, the remux tool
    refuses a length mismatch). Waits (exit 2, the how-to printed) while the enhanced file is not in spine/ yet."""
    node = "enhance_remux"
    proj, scope = _proj(state), state.get("scope", "ALL")
    if state.get("stub"):
        return {"steps": C.record_step(state, node, "stub")}
    if not C.enhance_speech(proj):
        return {"steps": C.record_step(state, node, "skipped", "not requested for this video")}
    fs = C.final_spine(proj, scope)
    if not fs:
        return C.fail_node(state, node, "final spine missing")
    if ".enhanced." in fs.name:
        return {"steps": C.record_step(state, node, "skipped", f"{fs.name} already carries the enhanced track")}
    src = _newest_enhanced(proj, scope)
    if src is None:
        return C.placeholder(state, node,
                             how=f"Run Adobe Podcast Studio Enhance Speech on `{_enhance_wav(proj)}` and drop the enhanced file into "
                                 f"`{proj / 'spine'}` with 'enhanced' in its name, or Adobe's own export name (wav / mp3 / m4a / mp4; the same length as the spine). "
                                 "Then re-run: the node remuxes it. `--done enhance_remux` skips the enhancement for this video.",
                             artifact=lambda: _newest_enhanced(proj, scope) is not None, artifact_desc="the enhanced track in spine/")
    out = _remux_target(proj, scope, fs)
    rc, log = C.run_streaming(_remux_command(fs, src, out), state, node)
    if not (_remux_verified(rc, log) and out.is_file()):
        out.unlink(missing_ok=True)
        return C.fail_node(state, node, f"remux of {src.name} onto {fs.name} did not verify (length mismatch, or the video stream changed); "
                                    "the spine is unchanged", log)
    copied = _carry_sidecars(fs, out)
    if why := _why_not_final(proj, scope, out):
        return C.fail_node(state, node, why)
    return {"steps": C.record_step(state, node, "ran", f"{src.name} remuxed onto {fs.name} -> {out.name} (video stream copied, "
                                                f"sidecars {'+'.join(copied) or 'none'} carried); the FINAL spine is now {out.name}")}
