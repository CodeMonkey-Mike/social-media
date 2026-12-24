"""agent_json.py: saves the JSON an agent returned as text (cut from batch_graph.py, order D3-1).

batch_graph.py keeps the name `persist_agent_json`: skills/clip-evals/clip_evals.py takes it from there.
"""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from intake_graph import read_json, write_json_atomic


def persist_agent_json(out: str, dest: Path, want_key: str | None = None) -> bool:
    """Advisor contract: the agents' own definitions say "return the JSON, the orchestrator
    persists it" (they carry no Write tool). Fable happened to write the file via Bash; Opus
    (the Fable-limit fallback) returned it as chat text and batch `perpspad` failed on
    "clip-plan.json missing" (2026-09-14). So: when the agent did not write `dest`, pull the
    LAST JSON object out of its output (fenced or bare) and write it. Returns True if `dest`
    now holds a JSON object (with `want_key`, when given)."""
    if dest.is_file() and _usable(read_json(dest, None), want_key):
        return True
    data = _last_usable(_json_texts(out or ""), want_key)
    if data is None:
        return False
    dest.parent.mkdir(parents=True, exist_ok=True)
    write_json_atomic(dest, data)
    print(f"[batch] persisted agent-returned JSON -> {dest}", flush=True)
    return True


def _usable(d: object, want_key: str | None) -> bool:
    return isinstance(d, (dict, list)) and (not want_key or (isinstance(d, dict) and bool(d.get(want_key))))


def _json_texts(out: str) -> list[str]:
    """The pieces of the agent's text that may be JSON, in its order."""
    cands = re.findall(r"```(?:json)?\s*([\{\[].*?[\}\]])\s*```", out, flags=re.S)
    if not cands:
        m = re.search(r"[\{\[].*[\}\]]", out, flags=re.S)   # bare: first bracket to last
        cands = [m.group(0)] if m else []
    return cands


def _last_usable(texts: list[str], want_key: str | None) -> Any:
    """The last text's parsed JSON that can be used, None when there is none. An empty object or list can be."""
    for txt in reversed(texts):
        try:
            data = json.loads(txt)
        except Exception:
            continue
        if _usable(data, want_key):
            return data
    return None
