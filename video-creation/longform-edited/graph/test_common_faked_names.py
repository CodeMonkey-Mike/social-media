"""Guards the split of longform_graph.py (Mike's order D3-1, roadmap D3): no module of this folder keeps its own copy of
a name that a check or a test replaces with a fake on the `common` module.

scripts/check-fable-fallback.py and test_asset_qa_retry.py run the real graph code with its outside effects faked, by
setting names on that module (`C.spawn_agent = ...`). A fake only reaches code that reads the name off the module when it
runs: `C.spawn_agent(...)` inside a function. A module that says `from common import spawn_agent`, or
`SPAWN = C.spawn_agent` at its top, holds the real one from the moment it is imported. The fake misses it, and the check
or test then starts a real `claude` agent.

Everything here reads source text with `ast`. No graph module is imported, and no check is run.

Run: python -m pytest -q -p no:cacheprovider video-creation/longform-edited/graph/test_common_faked_names.py
"""
from __future__ import annotations

import ast
from collections.abc import Iterator
from pathlib import Path
from typing import NamedTuple

import pytest

GRAPH = Path(__file__).resolve().parent
FABLE_CHECK = GRAPH.parents[2] / "scripts" / "check-fable-fallback.py"

# The names the checks and tests replace with a fake on `common`. The first test proves the list is still right.
FAKED = frozenset({"DATA", "_beat", "claude_cmd", "spawn_agents_parallel", "spawn_agent", "fail_node", "record_step"})


class Finding(NamedTuple):
    """One place where a module takes its own copy of a faked name."""
    file: str
    line: int
    what: str


def read_source(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def modules_to_check(folder: Path) -> list[Path]:
    """Every module of the folder but `common`, where the names live, and the tests, which set the fakes."""
    return [p for p in sorted(folder.glob("*.py")) if p.name != "common.py" and not p.name.startswith("test_")]


def common_aliases(tree: ast.Module) -> set[str]:
    """The names the source has for the `common` module: `C` after `import common as C`, at any depth."""
    return {a.asname or a.name for node in ast.walk(tree) if isinstance(node, ast.Import)
            for a in node.names if a.name == "common"}


def names_set_on_common(source: str) -> set[str]:
    """The names `source` sets on `common`: `C.DATA = x`, both in `C.DATA, C._beat = x, y`, and the same thing said with
    `setattr(C, "DATA", x)` or pytest's `monkeypatch.setattr(C, "DATA", x)`."""
    tree = ast.parse(source)
    aliases = common_aliases(tree)
    names: set[str] = set()
    for node in ast.walk(tree):
        match node:
            case ast.Attribute(value=ast.Name(id=owner), attr=name, ctx=ast.Store()) if owner in aliases:
                names.add(name)
            case ast.Call(func=ast.Name(id="setattr") | ast.Attribute(attr="setattr"),
                          args=[ast.Name(id=owner), ast.Constant(value=str(name)), *_]) if owner in aliases:
                names.add(name)
            case _:
                pass
    return names


def run_on_import(tree: ast.Module) -> Iterator[ast.AST]:
    """Every node that runs when the module is imported. The body of a function or a lambda runs later, when it is
    called; its default values and decorators run on import."""
    waiting: list[ast.AST] = [tree]
    while waiting:
        node = waiting.pop()
        yield node
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            waiting += [node.args, *node.decorator_list]
        elif isinstance(node, ast.Lambda):
            waiting.append(node.args)
        else:
            waiting += ast.iter_child_nodes(node)


def copies_by_from_import(tree: ast.Module) -> Iterator[tuple[int, str]]:
    """`from common import spawn_agent`, with or without `as`, at any depth. `import *` takes them all."""
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom) and node.module == "common":
            for a in node.names:
                if a.name in FAKED or a.name == "*":
                    yield a.lineno, f"from common import {a.name}"


def copies_read_on_import(tree: ast.Module) -> Iterator[tuple[int, str]]:
    """`C.spawn_agent` read while the module is imported: `spawn = C.spawn_agent`, a handler table, a default value."""
    aliases = common_aliases(tree)
    for node in run_on_import(tree):
        match node:
            case ast.Attribute(value=ast.Name(id=owner), attr=name, ctx=ast.Load()) if owner in aliases and name in FAKED:
                yield node.lineno, f"reads {owner}.{name} on import"
            case _:
                pass


def find_copies(file: str, source: str) -> list[Finding]:
    """Every place in one module's source where a fake set on `common` would not reach it, by line."""
    tree = ast.parse(source, file)
    return sorted(Finding(file, line, what) for rule in (copies_by_from_import, copies_read_on_import)
                  for line, what in rule(tree))


# ── the real files ──────────────────────────────────────────────────────────────────────────────────────────────────
def test_the_pinned_names_are_the_ones_the_checks_and_tests_fake() -> None:
    fakers = [FABLE_CHECK, *sorted(GRAPH.glob("test_*.py"))]
    faked = {name for path in fakers for name in names_set_on_common(read_source(path))}
    assert faked == FAKED


def test_no_module_has_its_own_copy_of_a_faked_name() -> None:
    modules = modules_to_check(GRAPH)
    assert GRAPH / "longform_graph.py" in modules
    findings = [f for path in modules for f in find_copies(path.name, read_source(path))]
    assert not findings, "a fake set on `common` would not reach these. Read it as `C.<name>` inside the function:\n" + (
        "\n".join(f"  {f.file}:{f.line} {f.what}" for f in findings))


# ── the finders, on made-up sources ─────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize(("source", "line", "what"), [
    ("import json\nfrom common import spawn_agent\n", 2, "from common import spawn_agent"),
    ("from common import (\n    SKILLS,\n    DATA as FEED,\n)\n", 3, "from common import DATA"),
    ("def f():\n    from common import _beat\n    _beat()\n", 2, "from common import _beat"),
    ("import json\nfrom common import *\n", 2, "from common import *"),
    ("import common as C\nspawn_agent = C.spawn_agent\n", 2, "reads C.spawn_agent on import"),
    ("import common\n\nspawn = common.spawn_agents_parallel\n", 3, "reads common.spawn_agents_parallel on import"),
    ("import common as C\nif True:\n    a, b = C.claude_cmd, C.TRACK\n", 3, "reads C.claude_cmd on import"),
    ("import common as C\nHANDLERS = {\n    'fail': C.fail_node,\n}\n", 3, "reads C.fail_node on import"),
    ("import common as C\n\ndef f(spawn=C.spawn_agent):\n    spawn()\n", 3, "reads C.spawn_agent on import"),
    ("import common as C\n\nasync def f(*, step=C.record_step):\n    step()\n", 3, "reads C.record_step on import"),
    ("import common as C\nf = lambda spawn=C.spawn_agent: spawn()\n", 2, "reads C.spawn_agent on import"),
    ("import common as C\n\nclass Node:\n    fail = C.fail_node\n", 4, "reads C.fail_node on import"),
    ("import common as C\n\nclass Node:\n    def run(self, data=C.DATA):\n        pass\n", 4, "reads C.DATA on import"),
])
def test_a_copy_is_found_on_its_line(source: str, line: int, what: str) -> None:
    assert find_copies("stage.py", source) == [Finding("stage.py", line, what)]


def test_a_module_that_reads_the_names_when_it_runs_is_clean() -> None:
    source = '''
import common as C
import other as O
from common import SKILLS
from other import DATA

TRACK = C.TRACK
FEED = O.DATA
retry = lambda state: C.spawn_agent(state)


def node(state, spawn=None, *, track=C.TRACK):
    def later(run=C.spawn_agent):
        return run(state, C.DATA / "a.log")
    parallel = C.spawn_agents_parallel
    return parallel(state) or C.fail_node(state, later())


class Node:
    def run(self):
        return C.record_step(self)
'''
    assert find_copies("stage.py", source) == []


def test_only_the_modules_that_must_not_copy_are_checked(tmp_path: Path) -> None:
    for name in ("common.py", "longform_graph.py", "assets_stage.py", "test_assets.py", "notes.md"):
        (tmp_path / name).write_text("", encoding="utf-8")
    assert modules_to_check(tmp_path) == [tmp_path / "assets_stage.py", tmp_path / "longform_graph.py"]


def test_the_names_a_test_sets_on_common_are_read_from_its_source() -> None:
    source = '''
import common as C
import longform_graph as G

def run(fakes, monkeypatch):
    C.spawn_agent = fakes.spawn_agent
    C.DATA, (C._beat, G.mid_frame) = 1, (2, 3)
    C.TRACK.name = C.SKILLS
    setattr(C, "claude_cmd", 4)
    monkeypatch.setattr(C, "fail_node", 5)
    monkeypatch.setattr(G, "qa_stem", 6)
    monkeypatch.setenv("C", "record_step")
'''
    assert names_set_on_common(source) == {"spawn_agent", "DATA", "_beat", "claude_cmd", "fail_node"}
