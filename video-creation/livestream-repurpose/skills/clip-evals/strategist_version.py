"""strategist_version.py: which strategist made a plan (cut from clip_evals.py, order D3-1).

A score only means something per version of the clip-strategist: the text that steers it, and the model it ran on. A run
that fell back from Fable to Opus is a different strategist.
"""
from __future__ import annotations

import hashlib
import re
from pathlib import Path
from typing import Optional

from clip_evals_types import PromptInfo

LSR = Path(__file__).resolve().parents[2]   # video-creation/livestream-repurpose
AGENT = LSR.parents[1] / ".claude" / "agents" / "clip-strategist.md"
# What the prompt version is made of. persona.json is left out on purpose: it changes for reasons that have
# nothing to do with clip selection, and it would make every batch look like a new prompt.
PROMPT_FILES = {
    "agent": AGENT,
    "topic_finding": LSR / "skills" / "topic-finding" / "SKILL.md",
    "clip_selection": LSR / "skills" / "clip-selection-dashboard" / "SKILL.md",
}


def git_blob_hash(path: Path) -> str:
    """The hash Git gives this file's content (line endings normalised), so a committed version can be read
    back later with `git cat-file -p <hash>`."""
    data = path.read_bytes().replace(b"\r\n", b"\n")
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def agent_model() -> Optional[str]:
    """`model/effort` from the clip-strategist's frontmatter, e.g. "fable/max"."""
    try:
        head = AGENT.read_text(encoding="utf-8").split("---", 2)[1]
    except (OSError, IndexError):
        return None
    got = {k: (re.search(rf"^{k}:\s*(\S+)", head, re.M) or [None, None])[1] for k in ("model", "effort")}
    return "/".join(v for v in (got["model"], got["effort"]) if v) or None


def prompt_info(template: str) -> PromptInfo:
    """The version of everything that steers the strategist: its agent file, the two doctrine skills it reads,
    and the instruction text the graph sends (`template` = that text with placeholders for the paths)."""
    parts = {k: (git_blob_hash(p) if p.is_file() else None) for k, p in PROMPT_FILES.items()}
    parts["template"] = hashlib.sha1(template.replace("\r\n", "\n").encode("utf-8")).hexdigest()
    joined = "|".join(f"{k}={parts[k]}" for k in sorted(parts))
    return {"prompt_version": hashlib.sha1(joined.encode("utf-8")).hexdigest()[:12],
            "prompt_parts": parts, "model": agent_model()}


def fell_back(log: Path, offset: int, limit_re: re.Pattern[str]) -> bool:
    """True when the agent log shows the Fable-limit refusal since `offset` (so the run finished on Opus)."""
    try:
        with open(log, "rb") as f:
            f.seek(offset)
            return bool(limit_re.search(f.read().decode("utf-8", "replace")))
    except OSError:
        return False
