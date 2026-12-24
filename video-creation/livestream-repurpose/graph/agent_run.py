"""agent_run.py: runs one headless agent to its end (cut from batch_graph.py, order D3-1).

WHAT run_agent STARTS IS REAL: a `claude` agent that reads, writes and spends. Only batch_graph.spawn_agent may call it:
the checks set their fakes on that name, and a call from anywhere else goes past them (test_batch_graph_faked_names.py
fails on one). Everything that differs with the caller comes in as an argument, the claude program and the clock too.
How an agent is started and when it is run again are the toolkit's rules (headless_agent.py).
"""
from __future__ import annotations

import subprocess
import sys
from collections.abc import Callable
from pathlib import Path
from typing import IO, cast

from intake_graph import now_iso

sys.path.append(str(Path(__file__).resolve().parents[3] / "scripts"))
from sibling_repos import headless_agent_dir
sys.path.insert(0, str(headless_agent_dir()))
from headless_agent import agent_cmd, headless_env, needs_one_line, one_line, run_with_fallbacks


def _command(base: list[str], agent: str, prompt: str, model: str | None) -> list[str]:
    if needs_one_line(base):
        # Only the cmd.exe shim is available: it would cut the prompt at its first newline, so flatten it to one line.
        prompt = one_line(prompt)
    return agent_cmd(base, agent, prompt, model=model)


def _start(cmd: list[str], folder: Path) -> subprocess.Popen[str]:
    return subprocess.Popen(cmd, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                            text=True, encoding="utf-8", errors="replace", env=headless_env(), cwd=str(folder))


def _write_marker(marker: Path | None, pid: int) -> None:
    if marker is not None:
        try:
            marker.parent.mkdir(parents=True, exist_ok=True)
            marker.write_text(f"{pid} {now_iso()}", encoding="utf-8")
        except Exception:
            pass


def _remove_marker(marker: Path | None) -> None:
    if marker is not None:
        try:
            marker.unlink()
        except Exception:
            pass


def _tee(proc: subprocess.Popen[str], agent: str, log: Path, beat: Callable[[str], None]) -> str:
    """All the agent prints, until it stops: each line goes into its log, then into a heartbeat."""
    lines: list[str] = []
    with open(log, "a", encoding="utf-8") as lf:
        lf.write(f"\n===== {agent} @ {now_iso()} =====\n")
        for line in cast(IO[str], proc.stdout):   # stdout=PIPE, so never None
            lines.append(line)
            lf.write(line)
            lf.flush()
            beat(f"{agent}: {line.strip()[:120]}")
    return "".join(lines)


def run_agent(agent: str, prompt: str, *, claude: Callable[[], list[str]], folder: Path, logs: Path, log_name: str,
              marker: Path | None, node: str, beat: Callable[[str], None],
              clock: Callable[[], float]) -> tuple[int, str]:
    """Spawn a headless Claude agent (`claude -p --agent <name>`) like any other tool,
    tee its output to graph/data/<log_name>, and return (rc, output). The CALLER verifies
    the agent's artifact from disk; nothing here trusts the chat text. `marker` = a file
    that holds the agent's pid while it runs (a resumed supervisor reads it to avoid
    double-spawning the same work); removed on exit.

    The toolkit's retry rules (headless_agent.run_with_fallbacks): API OVERLOAD (Mike, 2026-10-27, after batch
    `best-time` clip 3's remotion-builder died 3 min in on "API Error: 529 Overloaded" and sat unbuilt for an hour)
    = wait a minute and run once more on the same model; FABLE ALLOWANCE (Mike, 2026-08-09; in code 2026-09-14 after
    both Lane 2 + 3 advisors of batch `perpspad` died in 6s) = run once more with --model opus (the CLI flag beats the
    agent frontmatter; the definitions are never edited).

    `claude` gives the command that starts claude, `folder` is where the agent works, `logs` is graph/data, and `node`
    is the step of the graph named in what is printed."""
    def say(m: str) -> None:
        print(f"[batch] {node}: {m}", flush=True)
    def once(model: str | None) -> tuple[int, str]:
        cmd = _command(claude(), agent, prompt, model)
        say(f"spawning headless agent {agent}{f' (--model {model})' if model else ''} (log {log_name})")
        started = clock()
        proc = _start(cmd, folder)
        _write_marker(marker, proc.pid)
        logs.mkdir(parents=True, exist_ok=True)
        out = _tee(proc, agent, logs / log_name, beat)
        proc.wait()
        _remove_marker(marker)
        say(f"agent {agent} exit {proc.returncode} after {(clock() - started) / 60:.1f} min")
        return proc.returncode, out
    return run_with_fallbacks(once, agent=agent, say=say)
