"""Guards the split of longform_graph.py (Mike's order D3-1, roadmap D3): every name a file of this folder takes from
another file of the folder is really there.

short_graph.py and vertical_graph.py use longform_graph as `G.<name>`, run.py imports three names from it, and the tests
take more. Most of those uses sit inside a node's function, where a name lost in the split shows only when that node runs
on a live video. This reads every .py file of the folder with `ast`, collects what it takes from the others, and looks
each name up on the imported module. Importing them runs nothing, and nothing on them is called here.

Run: python -m pytest -q -p no:cacheprovider video-creation/longform-edited/graph/test_graph_outside_names.py
"""
from __future__ import annotations

import ast
import importlib
import sys
from collections.abc import Mapping, Set
from pathlib import Path
from types import ModuleType
from typing import NamedTuple

import pytest

GRAPH = Path(__file__).resolve().parent
sys.path.insert(0, str(GRAPH))

# Read like every other file, but a name taken FROM it is not looked up: run.py is the pipeline's command line, and the
# kitchen never runs it. No file takes a name from it today.
NEVER_IMPORTED = frozenset({"run"})


class Taken(NamedTuple):
    """One name taken from a module of the folder."""
    module: str
    name: str


def read_sources(folder: Path) -> dict[str, str]:
    """The source of every .py file in the folder, tests too, by module name."""
    return {path.stem: path.read_text(encoding="utf-8") for path in sorted(folder.glob("*.py"))}


def names_imported(tree: ast.Module, modules: Set[str]) -> set[Taken]:
    """The names in each `from <module> import ...`, at any depth."""
    return {Taken(node.module, a.name) for node in ast.walk(tree)
            if isinstance(node, ast.ImportFrom) and node.module is not None and node.module in modules
            for a in node.names}


def names_off_an_alias(tree: ast.Module, modules: Set[str]) -> set[Taken]:
    """Each `<alias>.<name>`, read or set, where `import <module>` or `import <module> as <alias>` bound the alias, at
    any depth."""
    aliases = {(a.asname or a.name, a.name) for node in ast.walk(tree) if isinstance(node, ast.Import)
               for a in node.names if a.name in modules}
    return {Taken(module, node.attr) for node in ast.walk(tree)
            if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name)
            for alias, module in aliases if alias == node.value.id}


def names_taken(source: str, modules: Set[str]) -> set[Taken]:
    """Every name `source` takes from one of `modules`."""
    tree = ast.parse(source)
    return names_imported(tree, modules) | names_off_an_alias(tree, modules)


def missing_names(reader: str, taken: Set[Taken], imported: Mapping[str, ModuleType]) -> list[str]:
    """One line for each taken name that its module doesn't have."""
    return [f"{reader}.py takes {name} from {module}" for module, name in sorted(taken)
            if not hasattr(imported[module], name)]


# ── the real files ──────────────────────────────────────────────────────────────────────────────────────────────────
def test_every_name_taken_inside_the_folder_is_there() -> None:
    sources = read_sources(GRAPH)
    modules = sources.keys() - NEVER_IMPORTED
    taken = {reader: names_taken(source, modules) for reader, source in sources.items()}
    wanted = sorted({t.module for names in taken.values() for t in names})
    imported = {module: importlib.import_module(module) for module in wanted}
    missing = [line for reader, names in taken.items() for line in missing_names(reader, names, imported)]
    assert not missing, "these names are gone:\n  " + "\n  ".join(missing)


@pytest.mark.parametrize("reader", ["short_graph", "vertical_graph"])
def test_the_collector_sees_what_the_other_graphs_take_from_longform_graph(reader: str) -> None:
    tree = ast.parse(read_sources(GRAPH)[reader])
    assert names_off_an_alias(tree, {"longform_graph"}), f"found no `G.<name>` use of longform_graph in {reader}.py"


# ── the collector and the resolver, on made-up sources ──────────────────────────────────────────────────────────────
def test_the_collector_finds_from_imports_and_alias_names_at_any_depth() -> None:
    source = '''
import json
import stage_a
import stage_b as B
from json import dumps
from stage_a import one, two as zwei

B.SETTING = json.loads("1")
stage_a.three(B.PATHS.parent)

def node(state):
    import stage_c as inner
    from stage_c import four
    return inner.five(four, dumps(state.six))
'''
    assert names_taken(source, {"stage_a", "stage_b", "stage_c"}) == {
        ("stage_a", "one"), ("stage_a", "two"), ("stage_a", "three"),
        ("stage_b", "SETTING"), ("stage_b", "PATHS"),
        ("stage_c", "four"), ("stage_c", "five")}


def test_a_module_that_is_not_in_the_folder_is_ignored(tmp_path: Path) -> None:
    (tmp_path / "stage.py").write_text("one = 1\n", encoding="utf-8")
    (tmp_path / "test_stage.py").write_text(
        "import json\nimport stage as S\nimport elsewhere as E\nfrom elsewhere import x\njson.dumps(S.one, E.two)\n",
        encoding="utf-8")
    (tmp_path / "notes.md").write_text("not Python", encoding="utf-8")
    sources = read_sources(tmp_path)
    assert list(sources) == ["stage", "test_stage"]
    assert names_taken(sources["test_stage"], sources.keys()) == {("stage", "one")}


def test_a_missing_name_is_reported_with_its_reader() -> None:
    stage = ModuleType("stage")
    setattr(stage, "one", 1)
    taken = {Taken("stage", "one"), Taken("stage", "gone")}
    assert missing_names("short_graph", taken, {"stage": stage}) == ["short_graph.py takes gone from stage"]
