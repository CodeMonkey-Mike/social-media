"""finish_graph.py: the finish segment of Lane 2 (Phase 5C fillers, Phase 6 caption source, render-assets staging) as a
LangGraph graph (cut from shorts_graph.py, order D3-1).

shorts_graph.py's header says what the four segment graphs of Lane 2 have in common. run.py takes this one from there.

No `from __future__ import annotations` in here: the hints of FinishState would be strings, and TypedDict finds no
Required in a string.
"""
import re
import sys
from collections.abc import Iterator
from pathlib import Path
from typing import Any, Optional, Required, TypedDict

from caption_source import end_fault, file_fault, last_word_end, text_fault, word_count
from clip_log import log_fault, slugs_in
from dashboard_page import Mark, chip_mark, dashboard_fault, status_mark
from final_spine import final_length_fault
from intake_graph import SCRIPTS, fail_node, ffprobe_duration, read_json, run_streaming, script_cmd
from intake_types import FailUpdate
from node_chain import chain_graph
from progress_gate import Gate, batch_fault, progress_fault
from script_lines import LOG_RE, finalize_said, first_value
from shorts_types import (AssetsOut, FillerRow, FillersOut, FinalizeOut, FinishExpected, FinishTranscribeOut, FinishUpdate,
                          SpineRow)
from staged_spine import source_fault, staged_length_fault
from stub_script import script_or_stub

FILLER_RE = re.compile(r"^FILLER n=(\d+) slug=(\S+) mode=(\S+) removed=([\d.]+) out=([\d.]+)")
SPINE_RE = re.compile(r"^SPINE slug=(\S+) src=(\S+) dur=([\d.]+)")
GATE_BUILD = Gate(phase="6-transcribed", gate="ready-for-build", called="ready-for-build")
STUB_PRINTS = {
    "fillers": ['print("FILLER n=1 slug=stub-clip mode=cut removed=1.20 out=40.800")',
                'print("PROGRESS 50% clip 1/2")',
                'print("FILLER n=2 slug=stub-clip-b mode=passthrough removed=0.00 out=21.000")',
                'print("PROGRESS 100% clip 2/2")',
                'print("LOG=stub_filler_log.json")',
                'print("STAGE-DONE fillers")'],
    "transcribe": ['print("  n=1 stub-clip: transcribing stub-clip-final.mp4 ...")',
                   'print("     -> 123 words, 1s -> whisper-words.json")',
                   'print("STAGE-DONE transcribe")'],
    "assets": ['print("RENDER-ASSETS=stub-render-assets")',
               'print("SPINE slug=stub-clip src=stub-clip-final.mp4 dur=40.800")',
               'print("SPINE slug=stub-clip-b src=stub-clip-b-final.mp4 dur=21.000")',
               'print("STAGE-DONE assets")'],
    "finalize": ['print("DASHBOARD=stub-dashboard.html")',
                 'print("PROGRESSFILE=stub-progress.json")',
                 'print("STAGE-DONE finalize")'],
}


class FinishState(TypedDict, total=False):
    # inputs (set by run.py, deterministic for the whole run)
    batch: Required[str]
    plan_path: Required[str]  # filler-plan.json ("" = none on disk = all passthrough)
    out_base: Required[str]  # shorts/<batch>/ (or its sandbox twin)
    assets_root: Required[str]  # "" = default shared assets root
    model: str               # whisper model for the caption source
    title: Optional[str]
    subtitle: Optional[str]
    force: bool
    test_sandbox: str        # "" = real run
    stub: Required[str]      # "" = real; ok|fail = structural test
    # derived by run.py from the validated plan + probed spines (nodes never re-derive)
    expected: list[FinishExpected]  # [{n, slug, base_s, removed_s, n_spans}] per clip
    # bookkeeping
    fillers_out: FillersOut
    transcribe_out: FinishTranscribeOut
    assets_out: AssetsOut
    finalize_out: FinalizeOut
    finish: dict[str, object]  # verify_finalize's final assembled summary
    status: str              # running | done | failed
    error: Optional[str]


# ── the script ───────────────────────────────────────────────────────────────

def _finish_cmd(stage: str, *, batch: str, out_base: str, model: str | None, plan_path: str | None,
                assets_root: str | None, title: str | None, subtitle: str | None, force: bool | None,
                stub: str | None) -> list[str]:
    """What the node of a `stage` starts: finish_batch.py, or its stub."""
    args = ["finish_batch.py", "--batch", batch, "--stage", stage,
            "--out-base", out_base, "--model", model or "medium"]
    if plan_path:
        args += ["--plan", plan_path]
    if assets_root:
        args += ["--assets-root", assets_root]
    if title:
        args += ["--title", title]
    if subtitle:
        args += ["--subtitle", subtitle]
    if force:
        args += ["--force"]
    return script_or_stub(script_cmd(*args), stub=stub, pretends_to="finish", prints=STUB_PRINTS[stage])


# ── nodes ────────────────────────────────────────────────────────────────────

def fillers(state: FinishState) -> FinishUpdate | FailUpdate:
    """Phase 5C exec: approved spans cut via the canonical cut_fillers.py, every
    other clip passthrough-copied — all end at <slug>-final.mp4
    (finish_batch.py --stage fillers)."""
    cmd = _finish_cmd("fillers", batch=state["batch"], out_base=state["out_base"], model=state.get("model"),
                      plan_path=state.get("plan_path"), assets_root=state.get("assets_root"), title=state.get("title"),
                      subtitle=state.get("subtitle"), force=state.get("force"), stub=state.get("stub"))
    rc, output = run_streaming(cmd, lane=4, node="fillers", stub=state.get("stub", ""))
    lines = output.splitlines()
    cuts: list[FillerRow] = [{"n": int(m.group(1)), "slug": m.group(2), "mode": m.group(3),
                              "removed_s": float(m.group(4)), "out_s": float(m.group(5))}
                             for m in map(FILLER_RE.match, lines) if m]
    parsed: FillersOut = {"clips_finished": len(cuts), "fillers": cuts,
                          "log": first_value(LOG_RE, lines),
                          "output_tail": output[-2000:]}
    if rc != 0:
        return fail_node("fillers_out", parsed, rc, output, "finish_batch.py --stage fillers")
    return {"fillers_out": parsed, "status": "running"}


def verify_fillers(state: FinishState) -> FinishUpdate:
    """Trust the disk: every clip has a -final.mp4 whose duration matches
    base minus the approved spans (snap tolerance), never below the 5C ceiling."""
    if state.get("stub"):
        return {"fillers_out": {**state.get("fillers_out", {}),
                                "verified": "(stub - skipped)"},
                "status": "running"}
    out_base = Path(state["out_base"])
    expected = state.get("expected", [])
    reported = {f["slug"]: f for f in state.get("fillers_out", {}).get("fillers", [])}

    log = read_json(out_base / "filler_log.json", None)
    if fault := log_fault("filler_log.json", log, len(expected), clips="clips"):
        return {"status": "failed", "error": fault}
    logged = slugs_in(log)

    total = 0.0
    for e in expected:
        slug = e["slug"]
        if slug not in logged:
            return {"status": "failed", "error": f"{slug}: no filler_log.json entry"}
        if slug not in reported:
            return {"status": "failed",
                    "error": f"{slug}: on disk but never reported by finish_batch "
                             "(output parsing broke?)"}
        final = out_base / slug / f"{slug}-final.mp4"
        d = ffprobe_duration(final)
        if d is None:
            return {"status": "failed", "error": f"final spine missing/unreadable: {final}"}
        if fault := final_length_fault(slug, d, n_spans=e["n_spans"], base_s=e["base_s"], removed_s=e["removed_s"]):
            return {"status": "failed", "error": fault}
        total += d
    return {"fillers_out": {**state.get("fillers_out", {}), "total_s": round(total, 1)}, "status": "running"}


def transcribe_finish(state: FinishState) -> FinishUpdate | FailUpdate:
    """Phase 6 caption source: canonical transcribe_clips.py --force on every
    -final spine (finish_batch.py --stage transcribe)."""
    cmd = _finish_cmd("transcribe", batch=state["batch"], out_base=state["out_base"], model=state.get("model"),
                      plan_path=state.get("plan_path"), assets_root=state.get("assets_root"), title=state.get("title"),
                      subtitle=state.get("subtitle"), force=state.get("force"), stub=state.get("stub"))
    rc, output = run_streaming(cmd, lane=4, node="transcribe", stub=state.get("stub", ""))
    parsed: FinishTranscribeOut = {"output_tail": output[-2000:]}
    if rc != 0:
        return fail_node("transcribe_out", parsed, rc, output,
                         "finish_batch.py --stage transcribe")
    return {"transcribe_out": parsed, "status": "running"}


def verify_transcribe_finish(state: FinishState) -> FinishUpdate:
    """From-disk: every clip's whisper-words.json exists, parses, holds words,
    and is NEWER than its -final spine (a stale caption source drifts every
    caption after the first 5C splice)."""
    if state.get("stub"):
        return {"transcribe_out": {**state.get("transcribe_out", {}),
                                   "verified": "(stub - skipped)"},
                "status": "running"}
    out_base = Path(state["out_base"])
    words_per: dict[str, int] = {}
    for e in state.get("expected", []):
        slug = e["slug"]
        final = out_base / slug / f"{slug}-final.mp4"
        ww = out_base / slug / "whisper-words.json"
        if fault := file_fault(slug, ww, final):
            return {"status": "failed", "error": fault}
        spoken = read_json(ww, None)
        if not isinstance(spoken, dict):
            return {"status": "failed", "error": f"{slug}: whisper-words.json unparseable"}
        segments = spoken.get("segments", [])
        if fault := text_fault(slug, segments):
            return {"status": "failed", "error": fault}
        d = ffprobe_duration(final) or 0
        if fault := end_fault(slug, last_word_end(segments), d):
            return {"status": "failed", "error": fault}
        words_per[slug] = word_count(segments)
    return {"transcribe_out": {**state.get("transcribe_out", {}), "words": words_per},
            "status": "running"}


def assets(state: FinishState) -> FinishUpdate | FailUpdate:
    """Stage render-assets/: GOP re-encoded final spines (finish_batch.py --stage
    assets -> canonical setup_render_assets.py)."""
    cmd = _finish_cmd("assets", batch=state["batch"], out_base=state["out_base"], model=state.get("model"),
                      plan_path=state.get("plan_path"), assets_root=state.get("assets_root"), title=state.get("title"),
                      subtitle=state.get("subtitle"), force=state.get("force"), stub=state.get("stub"))
    rc, output = run_streaming(cmd, lane=4, node="assets", stub=state.get("stub", ""))
    lines = output.splitlines()
    spines: list[SpineRow] = [{"slug": m.group(1), "src": m.group(2), "dur": float(m.group(3))}
                              for m in map(SPINE_RE.match, lines) if m]
    parsed: AssetsOut = {"spines": spines, "output_tail": output[-2000:]}
    if rc != 0:
        return fail_node("assets_out", parsed, rc, output, "finish_batch.py --stage assets")
    return {"assets_out": parsed, "status": "running"}


def verify_assets(state: FinishState) -> FinishUpdate:
    """From-disk: every staged spine exists, matches its -final duration, came
    from the -final source, and passes the seek-friendly GOP check (the
    'No frame found at position N' prevention)."""
    if state.get("stub"):
        return {"assets_out": {**state.get("assets_out", {}),
                               "verified": "(stub - skipped)"},
                "status": "running"}
    sys.path.insert(0, str(SCRIPTS))
    from setup_render_assets import verify_gop  # noqa: E402  (one source of truth)

    out_base = Path(state["out_base"])
    reported = {s["slug"]: s for s in state.get("assets_out", {}).get("spines", [])}
    for e in state.get("expected", []):
        slug = e["slug"]
        staged = out_base / "render-assets" / f"{slug}.mp4"
        final = out_base / slug / f"{slug}-final.mp4"
        if slug not in reported:
            return {"status": "failed",
                    "error": f"{slug}: no SPINE line reported (staging skipped it?)"}
        if fault := source_fault(slug, reported[slug]["src"]):
            return {"status": "failed", "error": fault}
        d = ffprobe_duration(staged)
        fd = ffprobe_duration(final)
        if fault := staged_length_fault(slug, staged, d, fd):
            return {"status": "failed", "error": fault}
        err = verify_gop(staged)
        if err:
            return {"status": "failed",
                    "error": f"{slug}: staged spine fails the GOP check — {err}"}
    return {"assets_out": {**state.get("assets_out", {}), "verified": True},
            "status": "running"}


def finalize_finish(state: FinishState) -> FinishUpdate | FailUpdate:
    """Dashboard rebuild IN PLACE + progress.json to the ready-for-build gate
    (finish_batch.py --stage finalize)."""
    cmd = _finish_cmd("finalize", batch=state["batch"], out_base=state["out_base"], model=state.get("model"),
                      plan_path=state.get("plan_path"), assets_root=state.get("assets_root"), title=state.get("title"),
                      subtitle=state.get("subtitle"), force=state.get("force"), stub=state.get("stub"))
    rc, output = run_streaming(cmd, lane=4, node="finalize", stub=state.get("stub", ""))
    parsed = finalize_said(output)
    if rc != 0:
        return fail_node("finalize_out", parsed, rc, output, "finish_batch.py --stage finalize")
    return {"finalize_out": parsed, "status": "running"}


def verify_finalize_finish(state: FinishState) -> FinishUpdate:
    """From-disk: dashboard carries every -final clip at the filler-cut status,
    progress.json sits at the ready-for-build gate. Then assemble the summary."""
    if state.get("stub"):
        return {"finish": {"batch": state.get("batch"), "stub": True,
                           "clips": state.get("fillers_out", {}).get("clips_finished", 0)},
                "status": "done"}
    out_base = Path(state["out_base"])
    expected = state.get("expected", [])

    dash = out_base / "dashboard.html"
    if fault := dashboard_fault(dash, _marks(expected)):
        return {"status": "failed", "error": fault}

    if fault := progress_fault(out_base, lambda prog: batch_fault(
            prog.get("phase"), prog.get("clips", []), (e["slug"] for e in expected), GATE_BUILD)):
        return {"status": "failed", "error": fault}

    summary: dict[str, object] = {
        "batch": state.get("batch"),
        "sandbox": bool(state.get("test_sandbox")),
        "clips": len(expected),
        "total_s": state.get("fillers_out", {}).get("total_s"),
        "filler_cuts": sum(1 for f in state.get("fillers_out", {}).get("fillers", [])
                           if f.get("mode") == "cut"),
        "words": state.get("transcribe_out", {}).get("words"),
        "dashboard": str(dash),
        "clip_durations": {f["slug"]: f["out_s"]
                           for f in state.get("fillers_out", {}).get("fillers", [])},
    }
    return {"finish": summary, "status": "done"}


def _marks(expected: list[FinishExpected]) -> Iterator[Mark]:
    """What the dashboard must show: the segment's status, then each finished clip."""
    yield status_mark("filler-cut (final)")
    for e in expected:
        yield Mark(f"{e['slug']}/{e['slug']}-final.mp4",
                   f"dashboard.html does not reference {e['slug']}'s final spine")
        yield chip_mark(e["n"])


# ── the graph ────────────────────────────────────────────────────────────────

def build_finish_graph(checkpointer: Any = None) -> Any:   # Any: LangGraph's saver and compiled graph
    return chain_graph(FinishState, {"fillers": fillers, "verify_fillers": verify_fillers,
                                     "transcribe": transcribe_finish, "verify_transcribe": verify_transcribe_finish,
                                     "assets": assets, "verify_assets": verify_assets,
                                     "finalize": finalize_finish, "verify_finalize": verify_finalize_finish},
                       checkpointer)
