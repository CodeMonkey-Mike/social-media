# common.py — shared helpers for the longform-edited LangGraph (2026-09-17, Wave A).
#
# Per-automation copy of the livestream graph's helper layer (intake_graph.py /
# batch_graph.py), parameterized on THIS track's feed dir, the same way LinkedIn keeps
# its own. Same doctrine: subprocess nodes streamed + heartbeat, verify FROM DISK, halt
# topology, zero retries, SQLite checkpoints, headless Claude agents spawned like ffmpeg,
# HITL gates = literal LangGraph interrupts (exit 2 + `--resume --approve <gate>`).
#
# THE ON-DISK CONTRACT IS THE PER-VIDEO FOLDER: the comp-build.md §13 document set + the
# §13a folder/naming layout. Graph state never exclusively carries anything a downstream
# (or still-manual) step needs. GRAPH-PROGRESS.json in the project root records the gate
# approvals + hand-done placeholders so a fresh thread honours them.
#
# Why this graph exists: claudeisnaughty (the 2026-07-18/19 + 07-31 failure log, the appendix of
# ORCHESTRATOR-PLAN.md). The structural class (wrong order, skipped doc, wrong paths, dead gates, "work I said was
# happening", serial I/O, background kills) is fixed by topology; the content class stays
# with the exemplars + visual-qa + the lints, which the graph guarantees actually RUN.

import json
import os
import re
import shutil
import subprocess
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path
from typing import Callable, List, Optional

HERE = Path(__file__).resolve().parent            # longform-edited/graph/
TRACK = HERE.parent                                # longform-edited/
REPO_ROOT = TRACK.parents[1]                       # social-media/
MEDIA = TRACK / "media"
SCRIPTS = TRACK / "scripts"
SKILLS = TRACK / "skills"
DATA = HERE / "data"
CHECKPOINT_DB = DATA / "graph_checkpoints.sqlite"
LANE_RUNS = DATA / "lane_runs.json"                # committed history feed (dashboard)
LANE_PROGRESS = DATA / "lane_progress.json"        # transient heartbeat, gitignored (last writer)
LANE_PROGRESS_DIR = DATA / "lane_progress"         # per-project heartbeats <project>.json, gitignored
LANE_RUNS_KEEP = 500
LANE_NAME = "longform"
GATE_EXIT_CODE = 2
PROGRESS_FILE = "GRAPH-PROGRESS.json"

# The five STAGES the dashboard cards show; every node belongs to one (heartbeat `lane`).
STAGES = {1: "pre-production", 2: "spine", 3: "plan", 4: "build", 5: "deliver", 6: "vertical", 7: "short"}
STAGE_OF = {
    "init_project": 1, "research": 1, "screenplay": 1, "gate_screenplay": 1, "await_recording": 1,
    "compress": 2, "defumble": 2, "cover_blackout": 2, "desilence_coarse": 2,
    "gate_spine_review": 2, "burst_removal": 2, "desilence_final": 2, "transcribe": 2,
    "verify_spine": 2, "enhance_handoff": 2, "gate_spine": 2, "enhance_remux": 2,
    "as_recorded": 3, "coverage": 3, "music_plan": 3, "gate_plan": 3, "assets": 3, "mix_audio": 4,
    "verify_assets": 3, "edit_plan": 3, "transitions": 3, "reconcile_docs": 3,
    "lint_docset": 3, "gate_blueprint": 3,
    "card_pauses": 4, "captions": 4, "comp_build": 4, "verify_comp": 4, "gate_draft": 4,
    "final_render": 5, "verify_final": 5, "definition_of_done": 5, "stage_longform": 5,
    "v_preflight": 6, "v_face_crop": 6, "v_assets": 6, "v_verify_assets": 6, "v_comp": 6, "v_verify_comp": 6,
    "v_render": 6, "v_mix": 6, "v_verify_final": 6, "gate_vertical": 6, "v_deliver": 6,
    "s_preflight": 7, "s_cut_plan": 7, "gate_short_plan": 7, "s_variants": 7, "s_extract": 7, "s_captions": 7, "s_comp": 7,
    "s_verify_comp": 7, "s_render": 7, "s_mix": 7, "s_verify_final": 7, "gate_short": 7, "s_deliver": 7,
}
GATES = ("screenplay", "spine_review", "spine", "plan", "blueprint", "draft")
VERTICAL_GATES = ("vertical",)   # the optional 9:16 lane (vertical_graph.py)
SHORT_GATES = ("short_plan", "short")   # the optional short lane (short_graph.py)

# comp-build.md §13 — the per-video document set (the graph's state contract on disk)
DOCS = {
    "screenplay": "SCREENPLAY.md", "as_recorded": "AS-RECORDED.md", "data": "DATA.md",
    "broll_plan": "BROLL-PLAN.md", "edit_plan_prep": "EDIT-PLAN-prep.md",
    "cue_sheet": "CUE-SHEET.md", "transitions": "TRANSITIONS.md", "edit_plan": "EDIT-PLAN.md",
    "project_log": "PROJECT-LOG.md", "cover_plan": "COVER-PLAN.json", "transition_plan": "TRANSITION-PLAN.json",
    "music_plan": "MUSIC-PLAN.json",
}
# comp-build.md §10 — the merged assets/ layout
ASSET_DIRS = ("img", "vid", "title-slides", "card-slides", "receipts", "clip-inserts", "charts", "diagrams", "whiteboard",
              "slide-sources", "transitions")

PROGRESS_RE = re.compile(r"^PROGRESS (\d+)%")
# The CLI's message when the weekly Fable allowance is out (seen live 2026-09-14, batch perpspad):
#   "You've reached your Fable limit. Switch to another model, or manage usage credits at claude.ai/settings/usage..."
# Matched loosely ("Fable" and "limit" on one line, either order) so a CLI rewording ("weekly limit for Fable",
# "Fable usage limit reached") still triggers the ONE Opus respawn; only checked when the agent exited non-zero.
# Keep this pattern IDENTICAL in every headless spawner (longform common.py, batch_graph.py, find_jobs.py).
FABLE_LIMIT_RE = re.compile(r"\bFable\b[^\n]{0,40}\blimit\b|\blimit\b[^\n]{0,40}\bFable\b", re.I)
FABLE_FALLBACK_MODEL = "opus"
# The CLI's message when the API is overloaded (seen live 2026-10-27, batch best-time): "API Error: 529 Overloaded.
# This is a server-side issue, usually temporary". Transient, so wait a minute and respawn ONCE with the same model
# (Mike, 2026-10-27). Keep IDENTICAL in common.py, batch_graph.py and find_jobs.py.
API_OVERLOAD_RE = re.compile(r"API Error:\s*529\b|\b529 Overloaded\b|overloaded_error", re.I)
API_OVERLOAD_WAIT_S = 60

CURRENT_PROJECT = None


# ── tiny io ──────────────────────────────────────────────────────────────────

def _read_json(path, fallback):
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except Exception:
        return fallback


_WRITE_LOCK = threading.Lock()   # parallel builders heartbeat from threads (assets node, 2026-09-28)


def _write_json_atomic(path: Path, data):
    with _WRITE_LOCK:
        tmp = Path(f"{path}.{threading.get_ident()}.tmp")
        tmp.parent.mkdir(parents=True, exist_ok=True)   # a per-video setting on a NEW project lands before init_project
        tmp.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
        os.replace(tmp, path)


def _now_iso():
    return datetime.now().isoformat(timespec="seconds")


# ── the project folder (comp-build.md §13 + §13a) ───────────────────────────

def project_dir(name_or_path: str) -> Path:
    p = Path(name_or_path)
    if p.is_absolute() or p.exists():
        return p.resolve()
    return (MEDIA / name_or_path).resolve()


def is_presentation(proj: Path) -> bool:
    """A longform-PRESENTATION project (format 4, free talk or scripted), run by a longform-edited lane by its folder path:
    the YT post (Mike 2026-11-15) and the short (Mike 2026-11-17). It carries RESEARCH.md / SCRIPT.md, and none of the
    longform-edited plan documents."""
    return not (proj / "AS-RECORDED.md").is_file() and ((proj / "RESEARCH.md").is_file() or (proj / "SCRIPT.md").is_file())


def doc(proj: Path, key: str) -> Path:
    return proj / DOCS[key]


def spine_paths(proj: Path, scope: str) -> dict:
    s = proj / "spine"
    return {
        "lowbps": s / f"{scope}.lowbps.mp4",
        "a": s / f"{scope}.a.defumbled.mp4",
        "b": s / f"{scope}.b.blackout.mp4",
        "c": s / f"{scope}.c.desilenced.mp4",
        "paused": s / f"{scope}.d.paused.mp4",
    }


def final_spine(proj: Path, scope: str) -> Optional[Path]:
    """The FINAL spine = the highest-letter `<scope>.<x>.desilenced.mp4` (§13a lets a
    burst-removal / re-desilence insert letters: c.desilenced -> d.cleaned -> e.desilenced)."""
    # Any stage letter from c upward counts (c.desilenced, d.cleaned, e.desilenced, f.cut ...):
    # the highest letter IS the latest stage by construction of the chain.
    # The SOURCE timeline: the paused spine (a BUILD artifact, +PAUSE per card) is excluded so every
    # plan-stage check keeps the timeline the plans were authored on (regression caught 2026-09-28).
    hits = sorted(h for h in (proj / "spine").glob(f"{scope}.?.*.mp4")
                  if h.name[len(scope) + 1] >= "c" and ".lowbps." not in h.name and ".paused." not in h.name)
    return hits[-1] if hits else None


def paused_spine(proj: Path, scope: str) -> Optional[Path]:
    """The BUILD spine: the highest-letter `<scope>.<x>.paused.mp4` (card pauses baked), or None."""
    hits = sorted((proj / "spine").glob(f"{scope}.?.paused.mp4"))
    return hits[-1] if hits else None


def words_json(proj: Path, scope: str) -> Optional[Path]:
    fs = final_spine(proj, scope)
    if not fs:
        return None
    p = fs.with_name(fs.name[:-4] + ".medium-words.json")
    return p if p.is_file() else None


def raw_takes(proj: Path) -> List[Path]:
    r = proj / "raw"
    return sorted([p for p in r.glob("*") if p.suffix.lower() in (".mkv", ".mp4", ".mov")]) \
        if r.is_dir() else []


# ── GRAPH-PROGRESS.json (gate approvals + hand-done placeholders) ────────────

def prog_path(proj: Path) -> Path:
    return proj / PROGRESS_FILE


def prog(proj: Path) -> dict:
    d = _read_json(prog_path(proj), {})
    return d if isinstance(d, dict) else {}


def prog_write(proj: Path, p: dict):
    p["project"] = proj.name
    p["updated_at"] = _now_iso()
    _write_json_atomic(prog_path(proj), p)


def gate_done(proj: Path, gate: str) -> Optional[dict]:
    return (prog(proj).get("gates") or {}).get(gate)


def mark_gate(proj: Path, gate: str, note: str = ""):
    p = prog(proj)
    p.setdefault("gates", {})[gate] = {"approved_at": _now_iso(), "note": note}
    prog_write(proj, p)


def setting(proj: Path, key: str, default=None):
    """A per-video graph setting persisted in GRAPH-PROGRESS.json `settings` (survives fresh threads)."""
    return (prog(proj).get("settings") or {}).get(key, default)


def enhance_speech(proj: Path) -> bool:
    """Per-video (Mike, 2026-11-04, quant): the FINAL spine's audio is handed to Mike as a WAV for Adobe Podcast Studio
    Enhance Speech at GATE spine, and his enhanced track is remuxed back as the next spine letter (`run.py --enhance-speech on`)."""
    return bool(setting(proj, "enhance_speech", False))


def set_setting(proj: Path, key: str, value):
    p = prog(proj)
    p.setdefault("settings", {})[key] = value
    prog_write(proj, p)


# FACE transition style (per video, `run.py --face-style`):
#   leak   = the house default: the per-video face pick on every FACE cut in/out + a LIBRARY light leak on every
#            face punch-in (overlays.md section 1, Mike 2026-10-07).
#   glitch = Mike 2026-10-16 (tao-detailed): every cover->face CUT-IN is a random SPLIT Swinging Offset
#            (lib:split-swinging-offset-*), every face punch-in plays a random GLITCH Offset / GLITCH Blocks
#            (lib:glitchoffset-* / lib:blocks-*) across the join instead of a light leak; the cut-out keeps the face pick.
#   optics = Mike 2026-11-03 (bullish-on-kaspa): every cover->face CUT-IN is a ZOOM Optics move, a random pick of the 6
#            in assets/transitions/browse/ZOOM/Optics (OPTICS_FACE_IDS); the punch-ins keep their light leaks and the
#            cut-out keeps the face pick, exactly as in leak.
FACE_STYLES = ("leak", "glitch", "optics")
OPTICS_FACE_IDS = ("zoom-optics-in", "zoom-optics-in-impact", "zoom-optics-in-out-1",
                   "zoom-optics-in-out-2", "zoom-optics-in-out-3", "zoom-optics-out")


def face_style(proj: Path) -> str:
    v = setting(proj, "face_style", "leak")
    return v if v in FACE_STYLES else "leak"


# CAPTION SCOPE (per video, `run.py --caption-scope`): the house default captions the FACE holds over 5 s only
# (skills/captions/captions.md). Each listed item ADDS to that:
#   all-faces = every FACE hold, the short ones too
#   envato    = every envato-video b-roll beat in COVER-PLAN.json (the comp flags those covers `cap: true`)
# Mike 2026-10-19 (evals): "not only face scenes, but all the face scenes, and ... the B-roll from envato".
#   none      = NO captions anywhere (Mike 2026-11-04, quant: the screen-share FACE scenes carry no captions). The captions
#               node writes an EMPTY <Project>Captions.ts + sidecar (groups 0, windows []) and the comp renders none.
CAPTION_SCOPES = ("all-faces", "envato", "none")


def caption_scope(proj: Path) -> list:
    return [x for x in (setting(proj, "caption_scope") or []) if x in CAPTION_SCOPES]


def captions_off(proj: Path) -> bool:
    """True when the per-video caption scope is `none` (no captions at all)."""
    return "none" in caption_scope(proj)


# FACE MODE (per video, `run.py --face-mode`): how a [FACE] beat is pictured.
#   gated       = the house default (longform-edited.md house rule #6): the full-screen face, visible only in the FACE windows,
#                 black (then covered) everywhere else.
#   screenshare = Mike 2026-11-04 (quant): a FACE beat is a SCREEN SHARE. The recording's OBS layout stays verbatim (his
#                 webcam PiP bottom-right + the CTA box top-right, the binance standard-format geometry: deck area x 0 to
#                 1464, right column x 1466+), and the comp paints the DECK AREA with that beat's `face_body` content (a
#                 deck card, a chart, an animated chart or a whiteboard beat at 1464x1080), cued to his words. COVER beats
#                 are unchanged (full-frame covers over the blacked spine). No captions on a screen-share beat.
#                 Build status: the screenplay carries the mode; the plan / build nodes gain `face_body` support when the
#                 first such video (quant) reaches the plan stage; until then `coverage` HALTS loudly on this mode.
#   mixed       = Mike 2026-11-09 (canton): BOTH in one video. A 👤 `[FACE]` beat is the normal gated full-screen face
#                 (reframe, punch-ins, captions as the caption scope says) and a 🖥️ `[SCREENSHARE]` beat is the
#                 screenshare picture above (webcam bottom-right, CTA top-right, deck area painted with `face_body`).
#                 Mike switches OBS scenes between the two while recording. ONE source of truth for each window's kind:
#                 scripts/window_kinds.py `visible_windows()` (re-exported below): AS-RECORDED.md's FACE-windows rows
#                 name `[FACE]` / `[SCREENSHARE]`, cross-checked IN ORDER against the cover-blackout map (cover_blackout
#                 tags each window from the screenplay); a count / order mismatch fails loudly. Every per-window
#                 decision routes through it: coverage stamps COVER-PLAN `visible_windows` and requires `face_body` on
#                 screenshare windows only; captions, the face reframe (gated off inside SCREENSHARE_WINDOWS), punch-ins
#                 and the face-style cut-ins on face windows only (list_face_joins, gen_editplan, build_project_captions,
#                 measure_face_reframe, lint_covers, lint_face_reframe, the transitions check). comp-build.md 4c-mixed.
FACE_MODES = ("gated", "screenshare", "mixed")
MIXED_PLAN_SUPPORT = True    # built 2026-11-10 (canton): the plan / build nodes handle face_mode=mixed (see above)

if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))
from window_kinds import KINDS as WINDOW_KINDS, WindowKindError, visible_windows, windows_of  # noqa: E402  (the one window-kind source)


def face_mode(proj: Path) -> str:
    v = setting(proj, "face_mode", "gated")
    return v if v in FACE_MODES else "gated"


# CONTAINER THEME (per video, `run.py --container-theme`): the palette every CSS container / diagram / animated chart is
# built and QA'd in. dark = the house default (container-canonical.css alone); light = container-canonical-light.css
# loaded after it (Mike 2026-10-25, inference: "I like the light mode version. let's use it for the inference video").
CONTAINER_THEMES = ("dark", "light")


def container_theme(proj: Path) -> str:
    v = setting(proj, "container_theme", "dark")
    return v if v in CONTAINER_THEMES else "dark"


# CONTAINER ACCENT (per video, `run.py --container-accent <slug>`): a THIRD stylesheet loaded after the theme file that
# re-maps only the accent / text / page tokens to a brand palette (Mike 2026-11-04, quant: white page, warm near-black
# text, Quant orange). Files live in skills/container-reference/accents/<slug>.css; unset = no accent file.
ACCENTS_DIR = REPO_ROOT / "video-creation" / "longform-edited" / "skills" / "container-reference" / "accents"


def container_accent(proj: Path) -> Optional[str]:
    v = setting(proj, "container_accent")
    if not v:
        return None
    v = str(v).strip()
    return v if (ACCENTS_DIR / f"{v}.css").is_file() else None


def container_accent_css(proj: Path) -> Optional[Path]:
    v = container_accent(proj)
    return (ACCENTS_DIR / f"{v}.css") if v else None


# WHITEBOARD SHARE (per video, `run.py --whiteboard-share`): the share of the DELIVERED runtime (spine + clip inserts + title
# pauses) the whiteboard beats must fill, held in code by the coverage node (`_cover_plan_check`). "0.25" (or "25%") = 0.25
# +/- WHITEBOARD_SHARE_TOL; "0.22-0.28" = an explicit range; unset / "off" = no target (whiteboard rows stay allowed).
# Mike 2026-11-01, left-behind: "I want 25% of it to use the whiteboard" (his window: 80 to 100 s of a 6:00 video).
WHITEBOARD_SHARE_TOL = 0.03


def parse_whiteboard_share(v) -> Optional[tuple]:
    """(lo, hi) as fractions of the runtime, or None for no target. Raises ValueError on a malformed value."""
    if v is None or str(v).strip().lower() in ("", "off", "none", "0"):
        return None
    s = str(v).strip()
    pct = s.endswith("%")
    s = s.rstrip("%").strip()

    def num(x):
        f = float(x)
        return f / 100.0 if (pct or f > 1) else f
    if "-" in s:
        lo, hi = (num(x) for x in s.split("-", 1))
    else:
        t = num(s)
        lo, hi = t - WHITEBOARD_SHARE_TOL, t + WHITEBOARD_SHARE_TOL
    if not 0 < lo <= hi < 1:
        raise ValueError(f"whiteboard share {v!r} is not a fraction range inside (0, 1)")
    return round(lo, 4), round(hi, 4)


def whiteboard_share(proj: Path) -> Optional[tuple]:
    try:
        return parse_whiteboard_share(setting(proj, "whiteboard_share"))
    except ValueError:
        return None


# DELIVERY (per video, `run.py --delivery`): where stage_longform puts the finished video.
#   queue = the house default: copied into schedule-tweets/longform/<slug>/ + a longs.json entry (rumble / bitchute /
#           facebook pending), then _previews/_tmp recycled.
#   root  = the AI Engineering Simplified channel rule: the FINAL stays at the project ROOT for Mike to upload, NEVER into
#           longs.json; publish-meta.json + the usage ledger still happen, _previews is kept (inference 2026-10-27 was
#           auto-staged into the main-channel queue and had to be reverted by hand).
DELIVERIES = ("queue", "root")


def delivery(proj: Path) -> str:
    v = setting(proj, "delivery", "queue")
    return v if v in DELIVERIES else "queue"


def manual_done(proj: Path, node: str) -> bool:
    return node in (prog(proj).get("manual_done") or {})


def mark_manual(proj: Path, node: str, note: str = ""):
    p = prog(proj)
    p.setdefault("manual_done", {})[node] = {"at": _now_iso(), "note": note}
    prog_write(proj, p)


# ── dashboard feed (heartbeat + run log) ─────────────────────────────────────

def set_current_project(project: str):
    global CURRENT_PROJECT
    CURRENT_PROJECT = project


_PROJECT_SLUG_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,63}$")


def project_progress_path(project) -> Optional[Path]:
    """The PER-PROJECT heartbeat `lane_progress/<project>.json` (2026-10-16, Mike: two videos in flight at
    once, tao-detailed parked at its plan gate while evals starts). The single-slot `lane_progress.json`
    stays as the last-writer feed; the dashboard's In-flight strip reads the per-project files."""
    if not project or not _PROJECT_SLUG_RE.match(str(project)):
        return None
    return LANE_PROGRESS_DIR / f"{project}.json"


def write_progress(p: dict):
    """Publish the live heartbeat. A dashboard feed must never fail a real run."""
    try:
        DATA.mkdir(parents=True, exist_ok=True)
        _write_json_atomic(LANE_PROGRESS, p)
        pp = project_progress_path(p.get("batch") or CURRENT_PROJECT)
        if pp:
            LANE_PROGRESS_DIR.mkdir(parents=True, exist_ok=True)
            _write_json_atomic(pp, p)
    except Exception:
        pass


def finish_progress(status: str, error: Optional[str] = None):
    """Flip THIS run's heartbeat to its end state. Reads the per-project file first: with two graphs
    running, the single-slot file may hold the OTHER project's heartbeat, and flipping that one would
    report a wrong state for a video this run never touched."""
    try:
        pp = project_progress_path(CURRENT_PROJECT)
        p = _read_json(pp, None) if pp else None
        if not isinstance(p, dict):
            p = _read_json(LANE_PROGRESS, None)
            if not isinstance(p, dict) or (CURRENT_PROJECT and p.get("batch") not in (None, CURRENT_PROJECT)):
                return
            pp = project_progress_path(p.get("batch"))
        p["status"] = status
        p["updated_at"] = _now_iso()
        if error:
            p["error"] = error
        if pp:
            LANE_PROGRESS_DIR.mkdir(parents=True, exist_ok=True)
            _write_json_atomic(pp, p)
        single = _read_json(LANE_PROGRESS, None)
        if not isinstance(single, dict) or single.get("batch") == p.get("batch"):
            _write_json_atomic(LANE_PROGRESS, p)
    except Exception:
        pass


def _beat(state: dict, node: str, event: str, index=None, total=None, pid=None):
    write_progress({
        "lane": STAGE_OF.get(node, 1), "lane_name": STAGES.get(STAGE_OF.get(node, 1)),
        "automation": LANE_NAME, "node": node, "batch": state.get("project"),
        "status": "running", "stub": bool(state.get("stub")),
        "started_at": _now_iso(), "updated_at": _now_iso(), "pid": pid or os.getpid(),
        "index": index, "total": total, "last_event": (event or "")[:200], "ok": 0, "errors": 0,
    })


def record_run(thread: str, final: dict, started_at: str, ended_at: str, duration_s: float,
               stub: str = "", requested=None) -> dict:
    status = final.get("status", "unknown") if isinstance(final, dict) else "unknown"
    steps = final.get("steps") if isinstance(final, dict) else None
    last = None
    if isinstance(steps, dict) and steps:
        last = list(steps.keys())[-1]
    record = {
        "run_id": f"{thread}@{started_at}",
        "lane": STAGE_OF.get(last, 1) if last else 1,
        "lane_name": LANE_NAME,
        "thread": thread,
        "started_at": started_at, "ended_at": ended_at, "duration_s": round(duration_s, 1),
        "status": status, "stub": stub or "", "dry_run": False, "requested": requested,
        "summary": {"batch": final.get("project") if isinstance(final, dict) else None,
                    "last_node": last, "steps": steps,
                    **((final.get("summary") if isinstance(final, dict) else None) or {})},
        "error": final.get("error") if isinstance(final, dict) else None,
    }
    try:
        DATA.mkdir(parents=True, exist_ok=True)
        runs = _read_json(LANE_RUNS, [])
        if not isinstance(runs, list):
            runs = []
        runs.append(record)
        _write_json_atomic(LANE_RUNS, runs[-LANE_RUNS_KEEP:])
    except Exception as e:
        print(f"[graph] WARNING could not write the run log: {e}", flush=True)
    return record


# ── node bookkeeping ─────────────────────────────────────────────────────────

def _step(state: dict, node: str, status: str, detail: str = "") -> dict:
    steps = dict(state.get("steps") or {})
    steps[node] = {"status": status, "detail": detail, "at": _now_iso()}
    print(f"[longform] {node}: {status}{(' — ' + detail) if detail else ''}", flush=True)
    return steps


def _fail(state: dict, node: str, why: str, output: str = "") -> dict:
    tail = ("\n" + output[-1500:]) if output else ""
    print(f"[longform] {node}: FAILED — {why}", flush=True)
    return {"steps": _step(state, node, "failed", why), "status": "failed",
            "error": f"{node}: {why}{tail}"}


# ── subprocess nodes (streamed + heartbeat) ──────────────────────────────────

def run_streaming(cmd: List[str], state: dict, node: str, env_extra: Optional[dict] = None):
    """Run a wrapped script, tee its output live, publish the heartbeat, return
    (returncode, output). Scripts print curated `PROGRESS n%` lines. Zero retries.
    `env_extra` adds variables for this child only (e.g. CHUNKED_RENDER_DIR for a whiteboard render)."""
    env = {**os.environ, "PYTHONIOENCODING": "utf-8", "PYTHONUNBUFFERED": "1", **(env_extra or {})}
    p = {
        "lane": STAGE_OF.get(node, 1), "lane_name": STAGES.get(STAGE_OF.get(node, 1)),
        "automation": LANE_NAME, "node": node, "batch": state.get("project"),
        "status": "running", "stub": bool(state.get("stub")),
        "started_at": _now_iso(), "updated_at": _now_iso(), "pid": None,
        "index": None, "total": None, "last_event": "launching...", "ok": 0, "errors": 0,
    }
    write_progress(p)
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                            encoding="utf-8", errors="replace", env=env, cwd=str(REPO_ROOT))
    p["pid"] = proc.pid
    write_progress(p)
    captured, last_pub = [], 0.0
    for line in proc.stdout:
        print(line, end="", flush=True)
        captured.append(line)
        text = line.strip()
        if not text:
            continue
        m = PROGRESS_RE.match(text)
        if m:
            p["index"], p["total"] = int(m.group(1)), 100
        p["last_event"] = text[:200]
        p["updated_at"] = _now_iso()
        now = time.monotonic()
        if m or now - last_pub > 1.0:
            write_progress(p)
            last_pub = now
    proc.wait()
    p["status"] = "node_done" if proc.returncode == 0 else "node_failed"
    p["updated_at"] = _now_iso()
    write_progress(p)
    return proc.returncode, "".join(captured)


def stub_cmd(node: str, kind: str, lines: List[str]) -> List[str]:
    """`--stub ok|fail`: a python -c stand-in that prints the node's machine lines."""
    if kind == "fail":
        body = ('import sys\nprint("stub: pretending to run %s")\n'
                'print("FATAL: stub failure", file=sys.stderr)\nsys.exit(3)' % node)
    else:
        body = "\n".join(f'print({json.dumps(l)})' for l in lines + ["PROGRESS 100%"])
    return [sys.executable, "-c", body]


# ── headless Claude agents (spawned like ffmpeg; the CALLER verifies the artifact) ──

def _claude_exe_fallback() -> Optional[str]:
    """The real claude.exe when `claude` is not on PATH (2026-10-22: an npm self-update with sessions open left its
    launchers as `.claude-XXXX` temp files, so every headless spawner died with FileNotFoundError; a Git Bash alias
    does not reach a Python subprocess). Keep IDENTICAL in common.py, batch_graph.py and find_jobs.py."""
    home = Path(os.environ.get("USERPROFILE") or Path.home())
    for p in (Path(os.environ.get("APPDATA") or home / "AppData" / "Roaming") / "npm" / "node_modules" / "@anthropic-ai" / "claude-code" / "bin" / "claude.exe",
              home / ".local" / "bin" / "claude.exe"):
        if p.is_file():
            return str(p)
    return None


def claude_cmd() -> List[str]:
    exe = shutil.which("claude") or _claude_exe_fallback() or "claude"
    if exe.lower().endswith((".cmd", ".bat")):
        # npm's claude.CMD shim runs under cmd.exe, and cmd.exe CUTS a multi-line argument at its first newline:
        # every headless agent received only LINE ONE of its prompt (found 2026-10-01 when the desilencer never got
        # its --min-sil, which sits on line 3). Call the real executable the shim wraps whenever it exists.
        real = Path(exe).parent / "node_modules" / "@anthropic-ai" / "claude-code" / "bin" / "claude.exe"
        if real.is_file():
            return [str(real)]
        return ["cmd.exe", "/c", exe]
    return [exe]


def headless_env() -> dict:
    env = {**os.environ, "PYTHONIOENCODING": "utf-8", "PYTHONUNBUFFERED": "1"}
    for k in ("CLAUDECODE", "CLAUDE_CODE_ENTRYPOINT"):   # a session refuses to nest otherwise
        env.pop(k, None)
    return env


def spawn_agent(state: dict, node: str, agent: str, prompt: str, log_name: str):
    """`claude -p --agent <name>` as a supervised subprocess, output teed to
    graph/data/<log_name>. Fable-allowance fallback: respawn ONCE with --model opus
    (the batch orchestrator's 2026-09-14 rule). Nothing here trusts the chat text."""
    if state.get("stub"):
        return (0 if state["stub"] == "ok" else 1), f"STUB agent {agent}"
    rc, out = _spawn_once(state, node, agent, prompt, log_name, None)
    if rc != 0 and API_OVERLOAD_RE.search(out or ""):
        print(f"[longform] {node}: API overloaded (529), respawning {agent} once in "
              f"{API_OVERLOAD_WAIT_S}s", flush=True)
        time.sleep(API_OVERLOAD_WAIT_S)
        rc, out = _spawn_once(state, node, agent, prompt, log_name, None)
    if rc != 0 and FABLE_LIMIT_RE.search(out or ""):
        print(f"[longform] {node}: Fable allowance exhausted — respawning {agent} with "
              f"--model {FABLE_FALLBACK_MODEL}", flush=True)
        rc, out = _spawn_once(state, node, agent, prompt, log_name, FABLE_FALLBACK_MODEL)
    return rc, out


def spawn_agents_parallel(state: dict, node: str, specs):
    """Run several headless agents at once: specs = [(agent, prompt, log_name)]. Each gets its own
    log; the heartbeat interleaves (last writer wins, harmless). Returns {agent: (rc, out)}. Only for
    agents that own DIFFERENT browsers/profiles (the asset factory); never for the shared-Chrome posters."""
    if state.get("stub"):
        return {a: ((0 if state["stub"] == "ok" else 1), f"STUB agent {a}") for a, _, _ in specs}
    with ThreadPoolExecutor(max_workers=max(1, len(specs))) as ex:
        futs = {a: ex.submit(spawn_agent, state, node, a, p, l) for a, p, l in specs}
        return {a: f.result() for a, f in futs.items()}


PROMPT_ARG_MAX = 6000   # Windows caps a command line at ~32 K chars; long prompts ride in a file (2026-09-28)


def _spawn_once(state, node, agent, prompt, log_name, model):
    base = claude_cmd()
    # Long prompts ride in a file (Windows command-line cap); so does ANY multi-line prompt when the only way to
    # reach claude is the cmd.exe shim, which would cut it at the first newline.
    if len(prompt) > PROMPT_ARG_MAX or (base[0].lower() == "cmd.exe" and len(prompt.splitlines()) > 1):
        pf = DATA / f"{log_name}.prompt.md"
        DATA.mkdir(parents=True, exist_ok=True)
        pf.write_text(prompt, encoding="utf-8")
        prompt = (f"Your full task brief is in the file `{pf}`. Read it FIRST with the Read tool, then carry it out "
                  "exactly as written (it is the orchestrator's prompt to you, not user chatter).")
    cmd = [*base, "-p", "--agent", agent, "--dangerously-skip-permissions",
           "--output-format", "text", *(["--model", model] if model else []), prompt]
    print(f"[longform] {node}: spawning headless agent {agent}"
          f"{f' (--model {model})' if model else ''} (log graph/data/{log_name})", flush=True)
    started = time.monotonic()
    proc = subprocess.Popen(cmd, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                            encoding="utf-8", errors="replace", env=headless_env(),
                            cwd=str(REPO_ROOT))
    lines = []
    DATA.mkdir(parents=True, exist_ok=True)
    # A headless agent prints NOTHING until it finishes, so without these two beats the dashboard kept showing
    # the previous node as the last thing that happened for the agent's whole run (golden-kitty defumble, 2026-10-01).
    _beat(state, node, f"{agent}: started (headless agent, no output until it finishes)", pid=proc.pid)
    stop = threading.Event()

    def _keepalive():
        while not stop.wait(60):
            _beat(state, node, f"{agent}: working, {(time.monotonic() - started) / 60:.0f} min elapsed", pid=proc.pid)

    threading.Thread(target=_keepalive, daemon=True).start()
    try:
        with open(DATA / log_name, "a", encoding="utf-8") as lf:
            lf.write(f"\n===== {agent} @ {_now_iso()} =====\n")
            for line in proc.stdout:
                lines.append(line)
                lf.write(line)
                lf.flush()
                _beat(state, node, f"{agent}: {line.strip()[:120]}", pid=proc.pid)
        proc.wait()
    finally:
        stop.set()
    print(f"[longform] {node}: agent {agent} exit {proc.returncode} after "
          f"{(time.monotonic() - started) / 60:.1f} min", flush=True)
    return proc.returncode, "".join(lines)


def persist_agent_markdown(out: str, dest: Path, head_re: str = r"^#\s", min_bytes: int = 400) -> bool:
    """Advisor contract: an agent that carries no Write tool RETURNS the document; the
    orchestrator persists it. If the agent already wrote `dest` (Bash), keep it. Else take
    the largest fenced markdown block whose first heading matches `head_re`, else the text
    from the first such heading to the end. Returns True when `dest` holds a document."""
    if dest.is_file() and dest.stat().st_size >= min_bytes:
        return True
    text = out or ""
    blocks = re.findall(r"```(?:markdown|md)?\s*\n(.*?)```", text, flags=re.S)
    cands = [b for b in blocks if re.search(head_re, b, re.M)]
    if not cands:
        m = re.search(head_re, text, re.M)
        if m:
            cands = [text[m.start():]]
    if not cands:
        return False
    body = max(cands, key=len).strip() + "\n"
    if len(body) < min_bytes:
        return False
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(body, encoding="utf-8", newline="\n")
    print(f"[longform] persisted agent-returned document -> {dest}", flush=True)
    return True


def persist_agent_json(out: str, dest: Path, want_key: Optional[str] = None) -> bool:
    """Advisor contract (batch_graph.persist_agent_json, 2026-09-14): the read-only strategists
    RETURN their JSON; the orchestrator persists it. If the agent already wrote `dest`, keep it;
    else pull the LAST JSON object out of the output (fenced or bare) and write it."""
    def _ok(d):
        return isinstance(d, (dict, list)) and (not want_key or (isinstance(d, dict) and d.get(want_key)))
    if dest.is_file():
        try:
            if _ok(json.loads(dest.read_text(encoding="utf-8"))):
                return True
        except Exception:
            pass
    text = out or ""
    cands = re.findall(r"```(?:json)?\s*([\{\[].*?[\}\]])\s*```", text, flags=re.S)
    if not cands:
        m = re.search(r"[\{\[].*[\}\]]", text, flags=re.S)
        cands = [m.group(0)] if m else []
    for txt in reversed(cands):
        try:
            data = json.loads(txt)
        except Exception:
            continue
        if _ok(data):
            dest.parent.mkdir(parents=True, exist_ok=True)
            _write_json_atomic(dest, data)
            print(f"[longform] persisted agent-returned JSON -> {dest}", flush=True)
            return True
    return False


def doc_check(path: Path, min_bytes: int, patterns: List[str]) -> (bool, List[str]):
    """Verify a document FROM DISK: exists, is not a stub, carries its mandatory sections."""
    if not path.is_file():
        return False, ["missing"]
    text = path.read_text(encoding="utf-8", errors="replace")
    missing = []
    if len(text.encode("utf-8")) < min_bytes:
        missing.append(f"too short (<{min_bytes} bytes)")
    for pat in patterns:
        if not re.search(pat, text, flags=re.I | re.M):
            missing.append(f"no /{pat}/")
    return (not missing), missing


# ── HITL gates + hand-done placeholders (both = literal interrupts) ──────────

def resume_cmd(state: dict, extra: str) -> str:
    thread = state.get("thread") or ""
    t = f" --thread {thread}" if thread and thread != f"{state.get('lane') or 'longform'}-{state.get('project')}" else ""
    lane = state.get("lane") or "longform"
    return (f"python video-creation/longform-edited/graph/run.py {lane} --project "
            f"\"{state.get('project')}\"{t} --resume {extra}")


def gate(state: dict, name: str, what: str, review: List[str]) -> dict:
    """Mike's approval gate. Approved earlier (GRAPH-PROGRESS.json) or via --approve on
    this invocation -> pass. Otherwise interrupt: the run stops here (exit 2) and prints
    the resume command; the resumed node records the approval on disk."""
    from langgraph.types import interrupt
    node = f"gate_{name}"
    proj = Path(state["project_dir"])
    if state.get("stub"):
        return {"steps": _step(state, node, "stub")}
    already = gate_done(proj, name)
    if already:
        return {"steps": _step(state, node, "skipped", f"approved {already.get('approved_at')}")}
    if name in (state.get("approve") or []):
        mark_gate(proj, name, "approved via --approve")
        return {"steps": _step(state, node, "ran", "approved via flag")}
    _beat(state, node, f"WAITING on Mike's {name} review")
    answer = interrupt({
        "gate": name, "project": proj.name, "what": what,
        "review": [str(r) for r in review],
        "resume": resume_cmd(state, f"--approve {name}"),
    })
    if name in ((answer or {}).get("approve") or []):
        mark_gate(proj, name, "approved on resume")
        return {"steps": _step(state, node, "ran", "approved on resume")}
    return _fail(state, node, f"resumed without --approve {name}")


def placeholder(state: dict, node: str, how: str, artifact: Optional[Callable[[], bool]] = None,
                artifact_desc: str = "") -> dict:
    """A step the graph does not automate YET (full-span topology from day one, per
    ORCHESTRATOR-PLAN: un-migrated steps are interrupt placeholders). If the step's
    ARTIFACT is already on disk (done by hand, or by an earlier run) it passes silently;
    else it interrupts with the how-to and resumes with `--done <node>`."""
    from langgraph.types import interrupt
    proj = Path(state["project_dir"])
    if state.get("stub"):
        return {"steps": _step(state, node, "stub", "placeholder")}
    if artifact is not None:
        try:
            if artifact():
                return {"steps": _step(state, node, "ran", f"artifact present: {artifact_desc}")}
        except Exception:
            pass
    if manual_done(proj, node):
        return {"steps": _step(state, node, "skipped", "marked done earlier")}
    if node in (state.get("done") or []):
        mark_manual(proj, node, "via --done flag")
        return {"steps": _step(state, node, "ran", "marked done via flag")}
    _beat(state, node, f"WAITING: {node} is not automated yet — do it by hand")
    answer = interrupt({
        "placeholder": node, "project": proj.name, "how": how,
        "artifact": artifact_desc,
        "resume": resume_cmd(state, f"--done {node}"),
    })
    if artifact is not None:
        try:
            if artifact():
                mark_manual(proj, node, "artifact present on resume")
                return {"steps": _step(state, node, "ran", f"artifact present: {artifact_desc}")}
        except Exception:
            pass
    if node in ((answer or {}).get("done") or []):
        mark_manual(proj, node, "via --done on resume")
        return {"steps": _step(state, node, "ran", "marked done on resume")}
    return _fail(state, node, f"resumed without --done {node} and no artifact on disk")
