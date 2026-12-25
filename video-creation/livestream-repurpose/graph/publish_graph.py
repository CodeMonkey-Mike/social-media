"""publish_graph.py: the publish segment of Lane 2 (Phase 8 exec: stage the queue; POSTING stays Mike's) as a LangGraph
graph (cut from shorts_graph.py, order D3-1).

shorts_graph.py's header says what the four segment graphs of Lane 2 have in common. run.py takes this one from there.

No `from __future__ import annotations` in here: the hints of PublishState would be strings, and TypedDict finds no
Required in a string.
"""
import re
import sys
from collections.abc import Iterable, Mapping
from pathlib import Path
from typing import Any, Optional, Required, TypedDict

from built_clips import BUILT, build_fault, rows_by_number
from intake_graph import REPO_ROOT, fail_node, ffprobe_duration, read_json, run_streaming
from intake_types import FailUpdate
from node_chain import chain_graph
from persona_copy import persona_copy_fault
from shorts_types import EntryRow, FrontierOut, FrontierRow, LintOut, PublishExpected, PublishOut, PublishUpdate
from staged_copy import copy_fault
from staged_entry import entry_length_fault, entry_path_fault, platforms_fault
from stub_script import script_or_stub

ENTRY_RE = re.compile(r"^\s*entry (ADDED|SKIP \(present\))\s*:\s*(\S+)")
STUB_PRINTS = {
    "publish": ['print("  copied            : 1-stub-clip.mp4 -> shorts/stub/1-stub-clip.mp4")',
                'print("  entry ADDED       : sb-20260101-stub-clip  (title=\'stub\', dur=42.0)")',
                'print("Done. added 1, skipped 0 existing, copied 1 file(s).")'],
    "lint": ['print("persona-lint: all clean")'],
}


class PublishState(TypedDict, total=False):
    # inputs (set by run.py, deterministic for the whole run)
    batch: Required[str]
    run_date: Required[str]  # publish date — MUST stay constant across re-runs
    only_slugs: str          # comma-separated ready slugs; publish stages ONLY these
    meta_path: Required[str]  # publish-meta.json (judgment, authored BEFORE the run)
    out_root: Required[str]  # remotion render root (contains <batch>/)
    dest_root: Required[str]  # schedule-tweets/shorts (or its sandbox twin)
    shorts_json: Required[str]
    progress_path: Required[str]
    id_prefix: Required[str]  # "" = derived from the batch name
    test_sandbox: str        # "" = real run
    stub: Required[str]      # "" = real; ok|fail = structural test
    # derived by run.py from progress + renders + meta (nodes never re-derive)
    expected: list[PublishExpected]  # [{n, slug, id, render, staged_name}] per clip
    # bookkeeping
    frontier_out: FrontierOut  # the in-graph builder-frontier check (added 2026-08-12; renamed from built_out same day)
    publish_out: PublishOut
    lint_out: LintOut
    publish: dict[str, object]  # verify_lint's final assembled summary
    status: str              # running | done | failed
    error: Optional[str]


# ── the scripts ──────────────────────────────────────────────────────────────

def _repo_script(name: str, *args: str) -> list[str]:
    """One of the repo's own scripts/, not of the livestream's (intake_graph.py's script_cmd)."""
    return [sys.executable, "-u", str(REPO_ROOT / "scripts" / name), *args]


def _publish_cmd(*, batch: str, run_date: str, meta_path: str, out_root: str, dest_root: str, shorts_json: str,
                 progress_path: str, only_slugs: str | None, id_prefix: str | None, stub: str | None) -> list[str]:
    """What the publish node starts: publish-shorts.py, or its stub."""
    real = _repo_script("publish-shorts.py",
                        batch, "--date", run_date, "--meta", meta_path,
                        "--out-root", out_root, "--dest-root", dest_root,
                        "--shorts-json", shorts_json,
                        "--progress-json", progress_path)
    if only_slugs:
        real += ["--only-slugs", only_slugs]
    if id_prefix:
        real += ["--id-prefix", id_prefix]
    return script_or_stub(real, stub=stub, pretends_to="publish", prints=STUB_PRINTS["publish"])


def _lint_cmd(shorts_json: str, stub: str | None) -> list[str]:
    """What the lint node starts: persona-lint.py, or its stub."""
    return script_or_stub(_repo_script("persona-lint.py", "--file", shorts_json),
                          stub=stub, pretends_to="publish", prints=STUB_PRINTS["lint"])


# ── nodes ────────────────────────────────────────────────────────────────────

def frontier(state: PublishState) -> PublishUpdate:
    """The BUILDER-FRONTIER check, in-graph (added 2026-08-12, batch `johnny`).

    Phase 7 itself stays agent territory (remotion-builder subagents; a graph
    node cannot spawn them), but the frontier they leave behind IS mechanical:
    every clip at phase '7-built' with a PASS gate in progress.json, and every
    expected render on disk. That check used to live only in run.py's CLI front
    door, so the architecture diagram's 'gated renders · 7-built PASS' artifact
    had no graph-owned node behind it — and on `johnny` the whole handoff sat
    unobserved for an hour because the trigger lived in prose. Now the publish
    graph itself records the frontier as its entry node."""
    if state.get("stub"):
        return {"frontier_out": {"stub": True}, "status": "running"}
    prog = read_json(state["progress_path"], None)
    if not isinstance(prog, dict) or not prog.get("clips"):
        return {"status": "failed",
                "error": f"progress.json missing/empty: {state['progress_path']}"}
    by_n = rows_by_number(prog["clips"])
    rows: list[FrontierRow] = []
    for e in state.get("expected", []):
        if fault := build_fault(by_n.get(e["n"])):
            return {"status": "failed",
                    "error": f"clip {e['n']} ({e['slug']}): {fault}"}
        if not Path(e["render"]).is_file():
            return {"status": "failed",
                    "error": f"clip {e['n']} ({e['slug']}): render missing: {e['render']}"}
        print(f"FRONTIER n={e['n']} slug={e['slug']} phase=7-built gate=PASS render=ok",
              flush=True)
        rows.append({"n": e["n"], "slug": e["slug"], "phase": BUILT})
    return {"frontier_out": {"clips": rows, "frontier": True}, "status": "running"}


def verify_frontier(state: PublishState) -> PublishUpdate:
    """Re-check the frontier from disk (the verify twin, same doctrine as every
    other verify node: never trust the work node's summary)."""
    if state.get("stub"):
        return {"frontier_out": {**state.get("frontier_out", {}),
                              "verified": "(stub - skipped)"},
                "status": "running"}
    if not state.get("frontier_out", {}).get("frontier"):
        return {"status": "failed", "error": "frontier node reported no frontier"}
    prog = read_json(state["progress_path"], None)
    by_n = rows_by_number((prog or {}).get("clips", []))
    for e in state.get("expected", []):
        if build_fault(by_n.get(e["n"])) or not Path(e["render"]).is_file():
            return {"status": "failed",
                    "error": f"clip {e['n']} ({e['slug']}): frontier no longer holds on "
                             "re-check (progress.json or a render changed mid-run)"}
    if not Path(state["meta_path"]).is_file():
        return {"status": "failed",
                "error": f"publish-meta.json vanished mid-run: {state['meta_path']}"}
    return {"frontier_out": {**state.get("frontier_out", {}), "verified": True},
            "status": "running"}


def publish(state: PublishState) -> PublishUpdate | FailUpdate:
    """Phase 8 exec: copy renders into the queue folder + append complete entries
    (scripts/publish-shorts.py with --meta; idempotent, skips existing)."""
    cmd = _publish_cmd(batch=state["batch"], run_date=state["run_date"], meta_path=state["meta_path"],
                       out_root=state["out_root"], dest_root=state["dest_root"], shorts_json=state["shorts_json"],
                       progress_path=state["progress_path"], only_slugs=state.get("only_slugs"),
                       id_prefix=state.get("id_prefix"), stub=state.get("stub"))
    rc, output = run_streaming(cmd, lane=5, node="publish", stub=state.get("stub", ""))
    lines = output.splitlines()
    entries: list[EntryRow] = [{"action": m.group(1), "id": m.group(2)}
                               for m in map(ENTRY_RE.match, lines) if m]
    parsed: PublishOut = {"entries": entries,
                          "added": sum(1 for e in entries if e["action"] == "ADDED"),
                          "skipped": sum(1 for e in entries if e["action"] != "ADDED"),
                          "output_tail": output[-2000:]}
    if rc != 0:
        return fail_node("publish_out", parsed, rc, output, "publish-shorts.py")
    return {"publish_out": parsed, "status": "running"}


def verify_publish(state: PublishState) -> PublishUpdate:
    """Trust the disk, mechanizing the standing manual sweeps: every staged copy
    md5-matches the render AS IT IS NOW (the 2026-07-23 stale-stage hazard —
    a builder re-render after staging MUST fail here), every entry is complete
    (hook/caption/tags/title), duration matches ffprobe, all 7 platforms pending,
    persona hard rules hold."""
    if state.get("stub"):
        return {"publish_out": {**state.get("publish_out", {}),
                                "verified": "(stub - skipped)"},
                "status": "running"}
    dest_dir = Path(state["dest_root"]) / f"{state['batch']}-{state['run_date']}"
    by_id = _entries_by_id(state["shorts_json"])
    if by_id is None:
        return {"status": "failed", "error": f"shorts.json unreadable: {state['shorts_json']}"}

    for e in state.get("expected", []):
        slug, id_ = e["slug"], e["id"]
        render = Path(e["render"])
        staged = dest_dir / e["staged_name"]
        if fault := copy_fault(slug, render, staged):
            return {"status": "failed", "error": fault}
        entry = by_id.get(id_)
        if entry is None:
            return {"status": "failed", "error": f"{slug}: no shorts.json entry {id_}"}
        if fault := persona_copy_fault(id_, entry):
            return {"status": "failed", "error": fault}
        # "all 7 platforms pending" is only meaningful for an entry THIS run just added.
        # Under incremental publish (2026-08-18) `expected` also carries clips staged by an
        # earlier run, and Mike posts from the queue as soon as a clip lands — so those
        # legitimately read posting/posted/posted_unverified. Asserting pending on them turned
        # a healthy re-run into a hard GRAPH FAILED the moment posting began. The md5 and
        # completeness checks above still run for EVERY expected clip: those catch the real
        # hazard (a render that changed after staging) and stay valid after posting starts.
        said = (state.get("publish_out") or {}).get("entries", [])
        if id_ in _added_ids(said) and (fault := platforms_fault(id_, entry.get("platforms", {}))):
            return {"status": "failed", "error": fault}
        if fault := entry_length_fault(id_, entry.get("duration_seconds"), ffprobe_duration(staged)):
            return {"status": "failed", "error": fault}
        want_path = f"shorts/{state['batch']}-{state['run_date']}/{e['staged_name']}"
        if fault := entry_path_fault(id_, entry.get("video_path"), want_path):
            return {"status": "failed", "error": fault}
    return {"publish_out": {**state.get("publish_out", {}), "verified": True},
            "status": "running"}


def _entries_by_id(shorts_json: str) -> dict[object, Mapping[str, Any]] | None:
    """What the queue file has, None when it can't be read or has no shorts. The last entry of an id counts."""
    shorts = read_json(shorts_json, None)
    if not isinstance(shorts, dict) or "shorts" not in shorts:
        return None
    return {s.get("id"): s for s in shorts["shorts"]}


def _added_ids(said: Iterable[EntryRow]) -> set[str | None]:
    """The entries this run added itself. `said`: publish-shorts.py's lines, one for each entry it looked at."""
    return {e.get("id") for e in said
            if e.get("action") == "ADDED"}


def lint(state: PublishState) -> PublishUpdate | FailUpdate:
    """Persona gate on the queue file (scripts/persona-lint.py, read-only;
    exit 1 = violations — the run halts and the violations are in the tail)."""
    cmd = _lint_cmd(state["shorts_json"], stub=state.get("stub"))
    rc, output = run_streaming(cmd, lane=5, node="lint", stub=state.get("stub", ""))
    parsed: LintOut = {"output_tail": output[-2000:]}
    if rc != 0:
        return fail_node("lint_out", parsed, rc, output,
                         "persona-lint.py (queue violations — fix them, then re-run)")
    return {"lint_out": {**parsed, "clean": True}, "status": "running"}


def verify_lint(state: PublishState) -> PublishUpdate:
    """Assemble the run summary (the lint node already halted on violations)."""
    if state.get("stub"):
        return {"publish": {"batch": state.get("batch"), "stub": True,
                            "added": state.get("publish_out", {}).get("added", 0)},
                "status": "done"}
    shorts = read_json(state["shorts_json"], {})
    summary: dict[str, object] = {
        "batch": state.get("batch"),
        "sandbox": bool(state.get("test_sandbox")),
        "date": state.get("run_date"),
        "clips": len(state.get("expected", [])),
        "added": state.get("publish_out", {}).get("added"),
        "skipped": state.get("publish_out", {}).get("skipped"),
        "dest_dir": str(Path(state["dest_root"]) / f"{state['batch']}-{state['run_date']}"),
        "queue_total": len(shorts.get("shorts", [])) if isinstance(shorts, dict) else None,
        "lint": "clean",
    }
    return {"publish": summary, "status": "done"}


# ── the graph ────────────────────────────────────────────────────────────────

def build_publish_graph(checkpointer: Any = None) -> Any:   # Any: LangGraph's saver and compiled graph
    return chain_graph(PublishState, {"frontier": frontier, "verify_frontier": verify_frontier,
                                      "publish": publish, "verify_publish": verify_publish,
                                      "lint": lint, "verify_lint": verify_lint}, checkpointer)
