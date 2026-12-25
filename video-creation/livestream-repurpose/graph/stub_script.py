"""stub_script.py: puts a stand-in in the place of a Lane 2 script when a run is a structural test (`run.py <segment>
--stub`: no ffmpeg, no writes; cut from shorts_graph.py, order D3-1).
"""
from __future__ import annotations

import sys
from collections.abc import Sequence


def script_or_stub(real_cmd: list[str], *, stub: str | None, pretends_to: str, prints: Sequence[str]) -> list[str]:
    """The command a node starts: the real one, unless the state has a `stub` (ok|fail).

    `prints`: the print statements of the good stub, with the lines the real script would say. `pretends_to`: what the
    failing one says it does, whichever node starts it."""
    if not stub:
        return real_cmd
    return [sys.executable, "-c", _failing(pretends_to) if stub == "fail" else "\n".join(prints)]


def _failing(pretends_to: str) -> str:
    return ("import sys\n"
            f'print("stub: pretending to {pretends_to}")\n'
            'print("FATAL: stub failure", file=sys.stderr)\n'
            "sys.exit(3)")
