"""cut_graph.py: the cut segment of Lane 2 (Phase 4) as a LangGraph graph (cut from shorts_graph.py, order D3-1).

shorts_graph.py's header says what the four segment graphs of Lane 2 have in common. run.py takes this one from there.

No `from __future__ import annotations` in here: the hints of CutState would be strings, and TypedDict finds no Required
in a string.
"""
import re
from collections.abc import Iterator
from pathlib import Path
from typing import Any, Optional, Required, TypedDict

from clip_log import log_fault
from clip_size import clip_size, size_fault
from dashboard_page import Mark, chip_mark, dashboard_fault
from intake_graph import fail_node, ffprobe_duration, read_json, run_streaming, script_cmd
from intake_types import FailUpdate
from node_chain import chain_graph
from progress_gate import Gate, Row, clips_fault, progress_fault
from script_lines import DASHBOARD_RE, PROGRESSFILE_RE, first_value
from shorts_types import CutExpected, CutOut, CutRow, CutUpdate, FinalizeOut
from stub_script import script_or_stub

CUT_RE = re.compile(r"^CUT n=(\d+) slug=(\S+) segs=(\d+) dur=([\d.]+)")
REGISTERED_RE = re.compile(r"^REGISTERED=(.+)")
GATE_4B = Gate(phase="cut", gate="awaiting-4b-review", called="4b")
STUB_PRINTS = {
    "cut": ['print("CUT n=1 slug=stub-clip segs=2 dur=42.000")',
            'print("PROGRESS 50% clip 1/2")',
            'print("CUT n=2 slug=stub-clip-b segs=1 dur=21.000")',
            'print("PROGRESS 100% clip 2/2")',
            'print("RESULTS=stub_cut_results.json")',
            'print("STAGE-DONE cut")'],
    "finalize": ['print("DASHBOARD=stub-dashboard.html")',
                 'print("REGISTERED=stub-batch")',
                 'print("PROGRESSFILE=stub-progress.json")',
                 'print("STAGE-DONE finalize")'],
}


class CutState(TypedDict, total=False):
    # inputs (set by run.py, deterministic for the whole run)
    batch: Required[str]
    plan_path: Required[str]
    master: Required[str]
    out_base: Required[str]  # shorts/<batch>/ (or its sandbox twin)
    registry_root: Required[str]  # dir holding batches.json (repo root, or the sandbox)
    run_date: Required[str]
    note: Optional[str]
    no_register: bool
    force: bool
    test_sandbox: str        # "" = real run
    stub: Required[str]      # "" = real; ok|fail = structural test
    # derived by run.py from the validated plan (nodes never re-derive)
    expected: list[CutExpected]  # [{n, slug, sum_s}] per clip, from the plan's segments
    master_geometry: str     # "WxH" — every cut clip must match the master
    # bookkeeping
    cut_out: CutOut
    finalize_out: FinalizeOut
    cut: dict[str, object]   # verify_finalize's final assembled summary
    status: str              # running | done | failed
    error: Optional[str]


# ── the script ───────────────────────────────────────────────────────────────

def _cut_cmd(stage: str, *, batch: str, plan_path: str, master: str, out_base: str, registry_root: str, run_date: str,
             note: str | None, no_register: bool | None, force: bool | None, stub: str | None) -> list[str]:
    """What the node of a `stage` starts: cut_topics.py, or its stub."""
    args = ["cut_topics.py", "--batch", batch, "--stage", stage,
            "--plan", plan_path, "--master", master,
            "--out-base", out_base,
            "--registry-root", registry_root,
            "--date", run_date]
    if note:
        args += ["--note", note]
    if no_register:
        args += ["--no-register"]
    if force:
        args += ["--force"]
    return script_or_stub(script_cmd(*args), stub=stub, pretends_to="cut", prints=STUB_PRINTS[stage])


# ── nodes ────────────────────────────────────────────────────────────────────

def cut(state: CutState) -> CutUpdate | FailUpdate:
    """Phase 4 exec: cut every planned clip from the vertical master
    (cut_topics.py --stage cut; re-encode, never -c copy)."""
    cmd = _cut_cmd("cut", batch=state["batch"], plan_path=state["plan_path"], master=state["master"],
                   out_base=state["out_base"], registry_root=state["registry_root"], run_date=state["run_date"],
                   note=state.get("note"), no_register=state.get("no_register"), force=state.get("force"),
                   stub=state.get("stub"))
    rc, output = run_streaming(cmd, lane=2, node="cut", stub=state.get("stub", ""))
    lines = output.splitlines()
    cuts: list[CutRow] = [{"n": int(m.group(1)), "slug": m.group(2), "segs": int(m.group(3)), "dur": float(m.group(4))}
                          for m in map(CUT_RE.match, lines) if m]
    parsed: CutOut = {"clips_cut": len(cuts), "cuts": cuts, "output_tail": output[-2000:]}
    if rc != 0:
        return fail_node("cut_out", parsed, rc, output, "cut_topics.py --stage cut")
    return {"cut_out": parsed, "status": "running"}


def verify_cut(state: CutState) -> CutUpdate:
    """Trust the disk: every planned clip exists, matches its plan-sum duration,
    and carries the master's exact geometry (a wrong-master cut ships stretched)."""
    if state.get("stub"):
        return {"cut_out": {**state.get("cut_out", {}), "verified": "(stub - skipped)"}, "status": "running"}
    out_base = Path(state["out_base"])
    expected = state.get("expected", [])
    reported = {c["slug"]: c for c in state.get("cut_out", {}).get("cuts", [])}
    results = read_json(out_base / "_cut_results.json", None)
    if fault := log_fault("_cut_results.json", results, len(expected)):
        return {"status": "failed", "error": fault}
    total = 0.0
    for e in expected:
        mp4 = out_base / e["slug"] / f"{e['slug']}-full.mp4"
        d = ffprobe_duration(mp4)
        if d is None:
            return {"status": "failed", "error": f"cut clip missing/unreadable: {mp4}"}
        if abs(d - e["sum_s"]) > 1.0:
            return {"status": "failed",
                    "error": f"{e['slug']}: duration {d:.2f}s != plan segment sum "
                             f"{e['sum_s']:.2f}s (>1s off — wrong segments cut?)"}
        if fault := size_fault(e["slug"], clip_size(mp4), state.get("master_geometry"), made="cut"):
            return {"status": "failed", "error": fault}
        if e["slug"] not in reported:
            return {"status": "failed",
                    "error": f"{e['slug']}: on disk but never reported by the cutter "
                             "(output parsing broke?)"}
        total += d
    return {"cut_out": {**state.get("cut_out", {}), "total_s": round(total, 1)}, "status": "running"}


def finalize(state: CutState) -> CutUpdate | FailUpdate:
    """Dashboard (canonical builder, in place) + batches.json registration
    (cleanup protection) + progress.json init (cut_topics.py --stage finalize)."""
    cmd = _cut_cmd("finalize", batch=state["batch"], plan_path=state["plan_path"], master=state["master"],
                   out_base=state["out_base"], registry_root=state["registry_root"], run_date=state["run_date"],
                   note=state.get("note"), no_register=state.get("no_register"), force=state.get("force"),
                   stub=state.get("stub"))
    rc, output = run_streaming(cmd, lane=2, node="finalize", stub=state.get("stub", ""))
    lines = output.splitlines()
    parsed: FinalizeOut = {
        "dashboard": first_value(DASHBOARD_RE, lines),
        "registered": first_value(REGISTERED_RE, lines),
        "progress_file": first_value(PROGRESSFILE_RE, lines),
        "output_tail": output[-1500:],
    }
    if rc != 0:
        return fail_node("finalize_out", parsed, rc, output, "cut_topics.py --stage finalize")
    return {"finalize_out": parsed, "status": "running"}


def verify_finalize(state: CutState) -> CutUpdate:
    """From-disk: dashboard carries every clip, the registry protects the batch,
    progress.json is initialized at the 4b gate. Then assemble the run summary."""
    if state.get("stub"):
        return {"cut": {"batch": state.get("batch"), "stub": True,
                        "clips": state.get("cut_out", {}).get("clips_cut", 0)},
                "status": "done"}
    out_base = Path(state["out_base"])
    expected = state.get("expected", [])

    dash = out_base / "dashboard.html"
    if fault := dashboard_fault(dash, _marks(expected)):
        return {"status": "failed", "error": fault}

    registered = False
    if not state.get("no_register"):
        reg = read_json(Path(state["registry_root"]) / "batches.json", {})
        entry = next((b for b in reg.get("batches", [])
                      if b.get("batch") == state["batch"]), None)
        if not entry:
            return {"status": "failed",
                    "error": f"batches.json has no entry for {state['batch']} after register"}
        if entry.get("status") != "active":
            return {"status": "failed",
                    "error": f"registered batch status {entry.get('status')!r} != 'active' "
                             "(cleanup would not protect it)"}
        registered = True

    if fault := progress_fault(out_base, lambda prog: _rows_fault(prog.get("clips", []), len(expected))):
        return {"status": "failed", "error": fault}

    summary: dict[str, object] = {
        "batch": state.get("batch"),
        "sandbox": bool(state.get("test_sandbox")),
        "clips": len(expected),
        "total_s": state.get("cut_out", {}).get("total_s"),
        "dashboard": str(dash),
        "registered": registered,
        "clip_durations": {c["slug"]: c["dur"]
                           for c in state.get("cut_out", {}).get("cuts", [])},
    }
    return {"cut": summary, "status": "done"}


def _marks(expected: list[CutExpected]) -> Iterator[Mark]:
    """What the dashboard must show of each planned clip."""
    for e in expected:
        yield Mark(e["slug"], f"dashboard.html does not reference clip {e['slug']}")
        yield chip_mark(e["n"])


def _rows_fault(rows: list[Row], planned: int) -> str | None:
    """What is wrong with the clips of progress.json: this segment wrote them all, so each one must be at the gate."""
    if len(rows) != planned:
        return f"progress.json has {len(rows)} clips, plan has {planned}"
    return clips_fault(((row.get("slug"), row) for row in rows), GATE_4B)


# ── the graph ────────────────────────────────────────────────────────────────

def build_cut_graph(checkpointer: Any = None) -> Any:   # Any: LangGraph's saver and compiled graph
    return chain_graph(CutState, {"cut": cut, "verify_cut": verify_cut,
                                  "finalize": finalize, "verify_finalize": verify_finalize}, checkpointer)
