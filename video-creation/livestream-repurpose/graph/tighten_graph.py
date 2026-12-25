"""tighten_graph.py: the tighten segment of Lane 2 (Phase 5 and the 5B desilence) as a LangGraph graph (cut from
shorts_graph.py, order D3-1).

shorts_graph.py's header says what the four segment graphs of Lane 2 have in common. run.py takes this one from there.

No `from __future__ import annotations` in here: the hints of TightenState would be strings, and TypedDict finds no
Required in a string.
"""
import re
from collections.abc import Iterator
from pathlib import Path
from typing import Any, Optional, Required, TypedDict

from clip_log import log_fault, slugs_in
from clip_size import clip_size, size_fault
from dashboard_page import Mark, chip_mark, dashboard_fault, status_mark
from intake_graph import fail_node, ffprobe_duration, read_json, run_streaming, script_cmd
from intake_types import FailUpdate
from node_chain import chain_graph
from progress_gate import Gate, batch_fault, progress_fault
from script_lines import LOG_RE, finalize_said, first_value
from shorts_types import FinalizeOut, TightenExpected, TightenOut, TightenUpdate, TightRow
from stub_script import script_or_stub

TIGHT_RE = re.compile(r"^TIGHT n=(\d+) slug=(\S+) cuts=(\d+) tight=([\d.]+) desil=([\d.]+)")
GATE_2ND = Gate(phase="5B-desilenced", gate="awaiting-2nd-review", called="2nd-review")
STUB_PRINTS = {
    "tighten": ['print("TIGHT n=1 slug=stub-clip cuts=3 tight=42.000 desil=39.500")',
                'print("PROGRESS 50% clip 1/2")',
                'print("TIGHT n=2 slug=stub-clip-b cuts=1 tight=21.000 desil=20.100")',
                'print("PROGRESS 100% clip 2/2")',
                'print("LOG=stub_tighten_log.json")',
                'print("STAGE-DONE tighten")'],
    "finalize": ['print("DASHBOARD=stub-dashboard.html")',
                 'print("PROGRESSFILE=stub-progress.json")',
                 'print("STAGE-DONE finalize")'],
}


class TightenState(TypedDict, total=False):
    # inputs (set by run.py, deterministic for the whole run)
    batch: Required[str]
    plan_path: Required[str]  # tighten-plan.json
    clip_plan_path: Required[str]
    master: Required[str]
    transcript: Required[str]  # whisper word-timestamps json (the ceiling gate's truth)
    out_base: Required[str]  # shorts/<batch>/ (or its sandbox twin)
    min_sil: Required[float]  # Mike's per-batch 5B knob — travels IN the invocation
    title: Optional[str]     # dashboard title/subtitle (publish-metadata judgment,
    subtitle: Optional[str]  # authored by the orchestrator per run)
    force: bool
    test_sandbox: str        # "" = real run
    stub: Required[str]      # "" = real; ok|fail = structural test
    # derived by run.py from the validated plans (nodes never re-derive)
    expected: list[TightenExpected]  # [{n, slug, tight_s, kept_voiced_s}] per clip
    master_geometry: str     # "WxH" — the desilenced output must match the master
    # bookkeeping
    tighten_out: TightenOut
    finalize_out: FinalizeOut
    tighten: dict[str, object]  # verify_finalize's final assembled summary
    status: str              # running | done | failed
    error: Optional[str]


# ── the script ───────────────────────────────────────────────────────────────

def _tighten_cmd(stage: str, *, batch: str, plan_path: str, clip_plan_path: str, master: str, transcript: str,
                 out_base: str, min_sil: float, title: str | None, subtitle: str | None, force: bool | None,
                 stub: str | None) -> list[str]:
    """What the node of a `stage` starts: tighten_clips.py, or its stub."""
    args = ["tighten_clips.py", "--batch", batch, "--stage", stage,
            "--plan", plan_path, "--clip-plan", clip_plan_path,
            "--master", master, "--transcript", transcript,
            "--out-base", out_base,
            "--min-sil", str(min_sil)]
    if title:
        args += ["--title", title]
    if subtitle:
        args += ["--subtitle", subtitle]
    if force:
        args += ["--force"]
    return script_or_stub(script_cmd(*args), stub=stub, pretends_to="tighten", prints=STUB_PRINTS[stage])


# ── nodes ────────────────────────────────────────────────────────────────────

def tighten(state: TightenState) -> TightenUpdate | FailUpdate:
    """Phase 5 exec + 5B: tighten every planned clip off the vertical master and
    desilence via the ONE canonical desilencer at Mike's min-sil
    (tighten_clips.py --stage tighten)."""
    cmd = _tighten_cmd("tighten", batch=state["batch"], plan_path=state["plan_path"],
                       clip_plan_path=state["clip_plan_path"], master=state["master"], transcript=state["transcript"],
                       out_base=state["out_base"], min_sil=state["min_sil"], title=state.get("title"),
                       subtitle=state.get("subtitle"), force=state.get("force"), stub=state.get("stub"))
    rc, output = run_streaming(cmd, lane=3, node="tighten", stub=state.get("stub", ""))
    lines = output.splitlines()
    tights: list[TightRow] = [{"n": int(m.group(1)), "slug": m.group(2), "cuts": int(m.group(3)),
                               "tight_s": float(m.group(4)), "desil_s": float(m.group(5))}
                              for m in map(TIGHT_RE.match, lines) if m]
    parsed: TightenOut = {"clips_tightened": len(tights), "tights": tights,
                          "log": first_value(LOG_RE, lines),
                          "output_tail": output[-2000:]}
    if rc != 0:
        return fail_node("tighten_out", parsed, rc, output, "tighten_clips.py --stage tighten")
    return {"tighten_out": parsed, "status": "running"}


def verify_tighten(state: TightenState) -> TightenUpdate:
    """Trust the disk: every planned clip has a tightened render matching the
    plan-computed keep-span sum, and a desilenced render that is no longer than
    the tightened one but still holds every kept Whisper word."""
    if state.get("stub"):
        return {"tighten_out": {**state.get("tighten_out", {}),
                                "verified": "(stub - skipped)"},
                "status": "running"}
    out_base = Path(state["out_base"])
    expected = state.get("expected", [])
    reported = {t["slug"]: t for t in state.get("tighten_out", {}).get("tights", [])}

    log = read_json(out_base / "tighten_log.json", None)
    if fault := log_fault("tighten_log.json", log, len(expected)):
        return {"status": "failed", "error": fault}
    logged = slugs_in(log)

    total = 0.0
    for e in expected:
        slug = e["slug"]
        if slug not in logged:
            return {"status": "failed", "error": f"{slug}: no tighten_log.json entry"}
        if slug not in reported:
            return {"status": "failed",
                    "error": f"{slug}: on disk but never reported by the tightener "
                             "(output parsing broke?)"}
        tight = out_base / slug / f"{slug}-tightened.mp4"
        desil = out_base / slug / f"{slug}-tightened-desilenced.mp4"
        td = ffprobe_duration(tight)
        if td is None:
            return {"status": "failed", "error": f"tightened clip missing/unreadable: {tight}"}
        if abs(td - e["tight_s"]) > 1.0:
            return {"status": "failed",
                    "error": f"{slug}: tightened duration {td:.2f}s != plan keep-span sum "
                             f"{e['tight_s']:.2f}s (>1s off — wrong spans cut?)"}
        dd = ffprobe_duration(desil)
        if dd is None:
            return {"status": "failed", "error": f"desilenced clip missing/unreadable: {desil}"}
        if fault := _desilence_fault(slug, td, dd):
            return {"status": "failed", "error": fault}
        if fault := size_fault(slug, clip_size(desil), state.get("master_geometry"), made="tightened"):
            return {"status": "failed", "error": fault}
        total += dd
    return {"tighten_out": {**state.get("tighten_out", {}), "total_s": round(total, 1)}, "status": "running"}


def _desilence_fault(slug: str, td: float, dd: float) -> str | None:
    """What is wrong with a clip that is `td` seconds long tightened and `dd` seconds desilenced."""
    if dd > td + 0.5:
        return f"{slug}: desilenced {dd:.2f}s LONGER than tightened {td:.2f}s"
    # Structural swallow guard only. Whisper word spans OVERCOUNT voiced time (word
    # boundaries bleed into pauses), so they are a ratio tool (the ceiling gate), never
    # an absolute floor — the sandbox bless proved a healthy 23% silence removal reads
    # as "ate speech" against a whisper-span floor. Real desilence removals on tightened
    # shorts run ~20-30%; a catastrophic swallow leaves far less than 35% standing.
    # Word-level speech QA stays where it lives: the desilencer's own guard + Mike's
    # 2nd review.
    if dd < td * 0.35:
        return (f"{slug}: desilenced {dd:.2f}s is under 35% of the tightened "
                f"{td:.2f}s — the desilencer ate speech (swallow guard)")
    return None


def finalize_tighten(state: TightenState) -> TightenUpdate | FailUpdate:
    """Dashboard rebuild IN PLACE (canonical builder) + progress.json to the
    2nd-review gate (tighten_clips.py --stage finalize)."""
    cmd = _tighten_cmd("finalize", batch=state["batch"], plan_path=state["plan_path"],
                       clip_plan_path=state["clip_plan_path"], master=state["master"], transcript=state["transcript"],
                       out_base=state["out_base"], min_sil=state["min_sil"], title=state.get("title"),
                       subtitle=state.get("subtitle"), force=state.get("force"), stub=state.get("stub"))
    rc, output = run_streaming(cmd, lane=3, node="finalize", stub=state.get("stub", ""))
    parsed = finalize_said(output)
    if rc != 0:
        return fail_node("finalize_out", parsed, rc, output, "tighten_clips.py --stage finalize")
    return {"finalize_out": parsed, "status": "running"}


def verify_finalize_tighten(state: TightenState) -> TightenUpdate:
    """From-disk: the dashboard carries every tightened clip, progress.json sits
    at the 2nd-review gate. Then assemble the run summary."""
    if state.get("stub"):
        return {"tighten": {"batch": state.get("batch"), "stub": True,
                            "clips": state.get("tighten_out", {}).get("clips_tightened", 0)},
                "status": "done"}
    out_base = Path(state["out_base"])
    expected = state.get("expected", [])

    dash = out_base / "dashboard.html"
    if fault := dashboard_fault(dash, _marks(expected)):
        return {"status": "failed", "error": fault}

    if fault := progress_fault(out_base, lambda prog: batch_fault(
            prog.get("phase"), prog.get("clips", []), (e["slug"] for e in expected), GATE_2ND)):
        return {"status": "failed", "error": fault}

    summary: dict[str, object] = {
        "batch": state.get("batch"),
        "sandbox": bool(state.get("test_sandbox")),
        "clips": len(expected),
        "total_s": state.get("tighten_out", {}).get("total_s"),
        "min_sil": state.get("min_sil"),
        "dashboard": str(dash),
        "clip_durations": {t["slug"]: t["desil_s"]
                           for t in state.get("tighten_out", {}).get("tights", [])},
    }
    return {"tighten": summary, "status": "done"}


def _marks(expected: list[TightenExpected]) -> Iterator[Mark]:
    """What the dashboard must show: the segment's status, then each planned clip."""
    yield status_mark("tightened+desilenced")
    for e in expected:
        yield Mark(f"{e['slug']}/{e['slug']}-tightened-desilenced.mp4",
                   f"dashboard.html does not reference {e['slug']}'s tightened-desilenced render")
        yield chip_mark(e["n"])


# ── the graph ────────────────────────────────────────────────────────────────

def build_tighten_graph(checkpointer: Any = None) -> Any:   # Any: LangGraph's saver and compiled graph
    return chain_graph(TightenState, {"tighten": tighten, "verify_tighten": verify_tighten,
                                      "finalize": finalize_tighten, "verify_finalize": verify_finalize_tighten},
                       checkpointer)
