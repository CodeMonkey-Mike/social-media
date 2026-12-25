"""strategist_replay.py: replays the clip-strategist on an old batch's transcript (cut from clip_evals.py, order D3-1).

replay_batch() takes the steps in their order, up to the saved replay. It spawns nothing itself: the agent runs through
batch_graph.spawn_agent, so the Fable-to-Opus fallback and the API-overload respawn are the batch orchestrator's own.
clip_evals.py passes every folder in (test_clip_evals_record_folder.py says why).
"""
from __future__ import annotations

import json
import sys
from collections.abc import Callable
from pathlib import Path
from typing import Any, Optional

from json_on_disk import SCHEMA, write_json_atomic
from kept_transcripts import TRANSCRIPT_FILES
from replay_files import next_replay_file
from replay_plan import check_replay_plan, end_limit
from replay_prompt import replay_prompt
from strategist_version import fell_back, prompt_info


class ReplayError(Exception):
    """There is no replay to score: the message says why."""


def _transcript(batch: str, tdir: Path) -> dict[str, Path]:
    """The files the strategist read, as they were kept."""
    files = {k: tdir / name for k, name in TRANSCRIPT_FILES.items()}
    if not files["chunks"].is_file():
        raise ReplayError(f"no saved transcript for {batch} ({files['chunks']}); it cannot be replayed")
    return files


def _read_meta(path: Path) -> Any:
    """What was kept beside the transcript: the recording's length and Mike's brief."""
    return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}


def _ask_strategist(bg: Any, batch: str, prompt: str, dest: Path, log_name: str) -> None:
    """Runs the agent to its end. `dest` holds its plan then: it wrote the file itself, or returned the plan as text."""
    rc, out = bg.spawn_agent({"batch": batch, "no_heartbeat": True}, "evals_replay", "clip-strategist", prompt, log_name)
    if not bg.persist_agent_json(out, dest, want_key="clips"):
        raise ReplayError(f"replay failed: clip-strategist exit {rc} and no plan was written. tail:\n{out[-800:]}")


def _usable_plan(dest: Path, limit: Optional[float]) -> Any:
    """The plan in `dest`. One that can't be scored is kept under another name, so that it is no replay."""
    plan = json.loads(dest.read_text(encoding="utf-8"))
    problem = check_replay_plan(plan, limit)
    if problem:
        dest.rename(dest.with_suffix(".invalid.json"))
        raise ReplayError(f"replay plan INVALID ({problem}); kept as {dest.with_suffix('.invalid.json').name}, not scored")
    return plan


def replay_batch(batch: str, brief: Optional[str], *, transcript: Path, replays: Path, graph: Path,
                 now: Callable[[], str]) -> Path:
    """Asks for the batch's clips again, under the prompt as it is NOW, and saves the answer in the folder `replays`.
    Returns the file. `brief` is Mike's for this replay, None for the batch's own. `transcript` is the batch's folder
    with it, `graph` the folder of batch_graph.py."""
    files = _transcript(batch, transcript)
    meta = _read_meta(transcript / "meta.json")
    sys.path.insert(0, str(graph))
    import batch_graph as bg  # noqa: E402  (heavy import: only the replay needs it)

    info = prompt_info(bg.clip_prompt_template())
    replays.mkdir(parents=True, exist_ok=True)
    dest = next_replay_file(replays, batch, info["prompt_version"])
    brief = brief if brief is not None else meta.get("brief")
    master, last = meta.get("master_seconds"), meta.get("last_word_seconds")
    limit = end_limit(master, last)
    prompt = replay_prompt(
        bg.clip_prompt_text(batch, files["chunks"], files["plain"], files["words"], "NOT ON DISK (evaluation replay)",
                            dest, brief or "none"), master, last)
    log_name = f"agent-clip-strategist-replay-{batch}.log"
    log = bg.DATA / log_name
    offset = log.stat().st_size if log.is_file() else 0      # what an earlier replay of the batch left in it
    print(f"[clip-evals] replaying {batch} under prompt {info['prompt_version']} -> {dest.name}", flush=True)
    _ask_strategist(bg, batch, prompt, dest, log_name)
    plan = _usable_plan(dest, limit)
    if fell_back(log, offset, bg.FABLE_LIMIT_RE):
        info["model"] = f"{bg.FABLE_FALLBACK_MODEL} (Fable fallback)"
    write_json_atomic(dest, {"v": SCHEMA, "batch": batch, **info, "brief": brief, "replayed_at": now(), "plan": plan})
    return dest
