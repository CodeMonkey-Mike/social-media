"""fake_strategist.py: a stand-in for batch_graph, whose agent says what a test tells it to. For the tests of
clip_evals.py's replay only (order D3-1): nothing else imports it.

`clip_evals.py replay` puts livestream-repurpose/graph/ first on sys.path, imports batch_graph there and starts a real
Claude agent with it. fake_strategist(monkeypatch, folder) puts a FakeGraph in sys.modules, where that import finds it,
and takes both back after the test. The real batch_graph is never imported. The watch of fake_evals.py refuses the start
of a process, should a replay ever find another way to one.
"""
from __future__ import annotations

import re
import sys
from collections.abc import Mapping
from pathlib import Path
from types import ModuleType

import pytest

INSTRUCTION = "PICK CLIPS OF {} FROM {} AND {} AND {}, MASTER {}, INTO {}, BRIEF {}"


class FakeGraph(ModuleType):
    """The names a replay takes from batch_graph. A test sets what the agent does; `calls` is what was asked of it."""
    FABLE_LIMIT_RE = re.compile("Fable limit")
    FABLE_FALLBACK_MODEL = "opus"

    def __init__(self, data: Path) -> None:
        super().__init__("batch_graph")
        self.DATA = data
        self.writes: str | None = None        # what the agent writes into the plan file itself
        self.says: tuple[int, str] = (0, "")  # its exit code and its text
        self.logs = ""                        # what it adds to its log
        self.calls: list[object] = []

    def clip_prompt_template(self) -> str:
        return INSTRUCTION

    def clip_prompt_text(self, batch: str, chunks: Path, plain: Path, words: Path, vertical: str, out_path: Path,
                         brief: str) -> str:
        self.dest = out_path
        return INSTRUCTION.format(batch, chunks, plain, words, vertical, out_path, brief)

    def spawn_agent(self, state: Mapping[str, object], node: str, agent: str, prompt: str, log_name: str) -> tuple[int, str]:
        self.calls.append((dict(state), node, agent, prompt, log_name))
        if self.logs:
            with open(self.DATA / log_name, "a", encoding="utf-8", newline="\n") as f:
                f.write(self.logs)
        if self.writes is not None:
            self.dest.write_text(self.writes, encoding="utf-8", newline="\n")
        return self.says

    def persist_agent_json(self, out: str, dest: Path, want_key: str | None = None) -> bool:
        self.calls.append(("persist", out, dest.name, want_key))
        if not dest.is_file() and out.startswith("{"):
            dest.write_text(out, encoding="utf-8", newline="\n")
        return dest.is_file()


def fake_strategist(monkeypatch: pytest.MonkeyPatch, data: Path) -> FakeGraph:
    """The stand-in, in the place of batch_graph until the test ends. `data` is the folder with the agents' logs."""
    graph = FakeGraph(data)
    data.mkdir(parents=True, exist_ok=True)
    monkeypatch.setitem(sys.modules, "batch_graph", graph)
    monkeypatch.setattr(sys, "path", [*sys.path])
    return graph
