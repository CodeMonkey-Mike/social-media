"""mix_files.py: reads the JSON and text files a mix is made from: the project's settings, plans, event log and paused sidecar,
and the transition library. It decides nothing: what a row means is for the modules that get the rows."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from sound_files import TR_ROOT

LIB = TR_ROOT / "library.json"


def _json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def voice_db(proj: Path) -> float:
    """The project's own settings.voice_db, 2.0 when there is none it can read."""
    # per-video voice level (Mike 2026-11-02, left-behind draft: "raise the volume of my voice by 2 dB")
    try:
        return float((_json(proj / "GRAPH-PROGRESS.json").get("settings") or {}).get("voice_db", 2.0))
    except Exception:
        return 2.0


def last_sidecar(proj: Path, scope: str) -> Path | None:
    """The paused spine's sidecar, the last one of the scope by its name. None = there is none."""
    paused = sorted(proj.glob(f"spine/{scope}.*.paused.json"), key=lambda p: p.name)
    return paused[-1] if paused else None


def sidecar(path: Path) -> dict[str, Any]:
    return _json(path)


def end_card_hold(plan: Path) -> dict[str, Any]:
    """The music plan's `end_card_hold`, {} when it has none or isn't there: a mix with no plan stops at its beds, not here."""
    return (_json(plan).get("end_card_hold") or {}) if plan.is_file() else {}


def music_beds(plan: Path) -> list[Any]:
    """The beds of a music plan: the project's MUSIC-PLAN.json, or --plan. A plan that isn't there raises."""
    return _json(plan).get("beds") or []


def event_log(proj: Path) -> str:
    path = proj / "EDIT-PLAN.md"
    return path.read_text(encoding="utf-8") if path.is_file() else ""


def transitions(proj: Path) -> list[Any] | None:
    """The rows of TRANSITION-PLAN.json. None = there is no such file."""
    path = proj / "TRANSITION-PLAN.json"
    return (_json(path).get("transitions") or []) if path.is_file() else None


def transition_library() -> dict[str, dict[str, Any]]:
    """The transition library's rows by their id, {} when it isn't on this computer. The file is a list, or a dict that holds one."""
    if not LIB.is_file():
        return {}
    raw = _json(LIB)
    rows = raw if isinstance(raw, list) else (raw.get("rows") or raw.get("transitions") or next(iter(raw.values())))
    return {r["id"]: r for r in rows if isinstance(r, dict)}
