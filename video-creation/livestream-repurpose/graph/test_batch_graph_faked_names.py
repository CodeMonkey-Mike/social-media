"""Guards the split of batch_graph.py (Mike's order D3-1, roadmap D3): a module cut from it is GIVEN the names the
checks fake, and never has a copy of its own.

scripts/check-lane2-build.py runs the real batch graph with its outside effects faked, by setting names on the
batch_graph module (`bg.spawn_agent = ...`); check-fable-fallback.py, test_clip_evals.py and test_clip_images.py do the
same. A fake only reaches code that looks the name up in batch_graph.py. A cut module with its own copy of the name (an
import, a definition, a way back into batch_graph) goes past the fake, and the check then starts real agents and real
image generation in Mike's ChatGPT. So those names stay in batch_graph.py, and moved code gets them passed in when it
runs: as arguments, or as an object of values that batch_graph.py builds at call time.

The code behind some of those names is cut out too: the RUNNERS, which really start or look at a process. batch_graph.py
keeps a thin function under each faked name, and that function alone calls the runner. A module that reads a runner by
itself goes past the fake all the same, so only batch_graph.py may import one.

Everything here reads source text with `ast`. batch_graph is never imported, and no check is run.

Run: python -m pytest -q -p no:cacheprovider video-creation/livestream-repurpose/graph/test_batch_graph_faked_names.py
"""
from __future__ import annotations

import ast
from collections.abc import Iterator, Mapping
from pathlib import Path
from typing import NamedTuple

import pytest

GRAPH = Path(__file__).resolve().parent
ROOT = Path(__file__).resolve().parents[3]

# The names the checks replace with a fake on the batch_graph module. The first test proves the list is still right.
FAKED = frozenset({"SHORTS", "DATA", "spawn_agent", "_run_generator", "_stage_lock", "_beat", "pid_alive",
                   "CHATGPT_TURNS", "time", "claude_cmd", "write_progress", "REPO_ROOT", "BATCHES", "MEDIA",
                   "TRANSCRIPTS", "LANE3_OUT", "SHORTS_QUEUE", "LONGS_FILE", "date", "run_segment",
                   "_launch_lane3_process", "chatgpt_image_dir"})
FAKERS = ("scripts/check-lane2-build.py", "scripts/check-fable-fallback.py",
          "video-creation/livestream-repurpose/skills/clip-evals/test_clip_evals.py",
          "video-creation/livestream-repurpose/graph/test_clip_images.py",
          "video-creation/livestream-repurpose/graph/test_batch_registry_and_lanes.py",
          "video-creation/livestream-repurpose/graph/test_batch_agent_prompts.py",
          "video-creation/livestream-repurpose/graph/test_batch_select_gates_tighten.py",
          "video-creation/livestream-repurpose/graph/fake_clip_build.py",
          "video-creation/livestream-repurpose/graph/fake_batch.py",
          "video-creation/livestream-repurpose/graph/test_batch_lane3_process.py",
          "video-creation/livestream-repurpose/graph/fake_processes.py")
# There before the split, so not cut from batch_graph.py (intake_graph has a DATA and a write_progress of its own).
EXEMPT = frozenset({"intake_graph", "livestream_types"})


class Runner(NamedTuple):
    """What in a module really starts, ends or looks at a process."""
    names: frozenset[str] = frozenset()     # the functions that do; none named: the whole module is the runner
    readers: frozenset[str] = frozenset()   # the modules that may read it beside batch_graph.py


# Beside each: the faked function of batch_graph.py that hands it this moment's names. A test below proves that the
# list is complete.
RUNNERS = {
    "agent_run": Runner(),                                      # spawn_agent
    "image_generator": Runner(),                                # _run_generator
    "stage_lock_tool": Runner(),                                # _stage_lock
    "process_alive": Runner(),                                  # pid_alive
    "lane3_process": Runner(frozenset({"start_process"})),      # _launch_lane3_process
    # run_segment. The graphs of run.py's segments call it too, each by name: a segment runs in a process of its own, and
    # no batch runs through it. The four of Lane 2 were cut from shorts_graph.py, none from batch_graph.py.
    "intake_graph": Runner(frozenset({"run_streaming"}),
                           frozenset({"intake_graph", "cut_graph", "tighten_graph", "finish_graph", "publish_graph",
                                      "repurpose_graph", "posting_graph"})),
}
# What starts, ends or looks at a process. Not check_output: intake_graph.py asks ffprobe for a video's length with it.
PROCESS_CALLS = {"subprocess": frozenset({"Popen", "run", "call", "check_call"}),
                 "os": frozenset({"kill", "startfile", "system", "popen"})}
# A body with names of its own: what it binds is not bound at module level.
OWN_SCOPE = (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Lambda,
             ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp)


class Imported(NamedTuple):
    """One name an import statement binds."""
    line: int
    top: str      # the module's top name: `x` in `import x.y` and in `from x.y import z`
    taken: str    # what a `from` import takes out of the module, "" for a plain `import x`
    bound: str    # the name it has in the importing module


class Finding(NamedTuple):
    """One place where a cut module has a faked name of its own, or a way back into batch_graph."""
    file: str
    line: int
    what: str


def read_source(path: Path) -> str:
    return path.read_text(encoding="utf-8")


# ── reading imports ─────────────────────────────────────────────────────────────────────────────────────────────────
def imports(tree: ast.Module) -> Iterator[Imported]:
    """Every name bound by an import, at any depth, also inside functions."""
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for a in node.names:
                top = a.name.split(".")[0]
                yield Imported(a.lineno, top, "", a.asname or top)
        elif isinstance(node, ast.ImportFrom):
            for a in node.names:
                yield Imported(a.lineno, (node.module or "").split(".")[0], a.name, a.asname or a.name)


def aliases_of(tree: ast.Module, module: str) -> set[str]:
    """The names the source has for `module` itself: `bg` after `import batch_graph as bg`."""
    return {i.bound for i in imports(tree) if i.top == module and not i.taken}


def cut_modules(start: Path) -> list[Path]:
    """The modules cut from `start`: the files of its folder that it imports, and that those import in turn. A module
    that was there before the split is left out, and its own imports are not followed."""
    seen = {start.stem}
    waiting = [start]
    found: list[Path] = []
    while waiting:
        source = read_source(waiting.pop())
        for name in sorted({i.top for i in imports(ast.parse(source))} - seen - EXEMPT):
            path = start.parent / f"{name}.py"
            if path.is_file():
                seen.add(name)
                waiting.append(path)
                found.append(path)
    return found


# ── what the checks fake ────────────────────────────────────────────────────────────────────────────────────────────
def names_set_on_batch_graph(source: str) -> set[str]:
    """The names `source` assigns on the batch_graph module: `bg.DATA = x`, or both in `bg.SHORTS, bg.DATA = x, y`."""
    tree = ast.parse(source)
    aliases = aliases_of(tree, "batch_graph")
    return {n.attr for n in ast.walk(tree) if isinstance(n, ast.Attribute) and isinstance(n.ctx, ast.Store)
            and isinstance(n.value, ast.Name) and n.value.id in aliases}


def swaps_keys(source: str) -> set[str]:
    """The string keys of the dict assigned to `swaps`, which test_clip_images.py sets on the module in a loop."""
    keys: set[str] = set()
    for node in ast.walk(ast.parse(source)):
        if not isinstance(node, (ast.Assign, ast.AnnAssign)) or not isinstance(node.value, ast.Dict):
            continue
        targets = node.targets if isinstance(node, ast.Assign) else [node.target]
        if any(isinstance(t, ast.Name) and t.id == "swaps" for t in targets):
            keys |= {k.value for k in node.value.keys if isinstance(k, ast.Constant) and isinstance(k.value, str)}
    return keys


# ── what a cut module may not do ────────────────────────────────────────────────────────────────────────────────────
def reaches_around(tree: ast.Module) -> Iterator[tuple[int, str]]:
    """A way to batch_graph that passes nothing in: importing it, or importlib, __import__ and sys.modules."""
    for i in imports(tree):
        for module in ("batch_graph", "importlib"):
            if module in (i.top, i.taken):
                yield i.line, f"imports {module}"
        if (i.top, i.taken) == ("sys", "modules"):
            yield i.line, "uses sys.modules"
    sys_names = aliases_of(tree, "sys")
    for node in ast.walk(tree):
        if isinstance(node, ast.Name) and node.id == "__import__":
            yield node.lineno, "uses __import__"
        if (isinstance(node, ast.Attribute) and node.attr == "modules"
                and isinstance(node.value, ast.Name) and node.value.id in sys_names):
            yield node.lineno, "uses sys.modules"


def imports_faked(tree: ast.Module) -> Iterator[tuple[int, str]]:
    """`import time`, anything out of it (`from time import sleep` is past the fake `bg.time` too), a faked name out of
    any module, or any import given a faked name."""
    for i in imports(tree):
        faked = next((name for name in (i.top, i.taken, i.bound) if name in FAKED), None)
        if faked is not None:
            yield i.line, f"imports {faked}"


def at_module_level(tree: ast.Module) -> Iterator[ast.AST]:
    """Every node that binds its names at module level: also inside an `if` or a `try`, never inside a function."""
    waiting: list[ast.AST] = list(tree.body)
    while waiting:
        node = waiting.pop()
        yield node
        if not isinstance(node, OWN_SCOPE):
            waiting.extend(ast.iter_child_nodes(node))


def defines_faked(tree: ast.Module) -> Iterator[tuple[int, str]]:
    """A faked name bound at module level by an assignment, a def or a class, or by a function's `global`."""
    for node in at_module_level(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and node.name in FAKED:
            yield node.lineno, f"defines {node.name}"
        elif isinstance(node, ast.Name) and isinstance(node.ctx, ast.Store) and node.id in FAKED:
            yield node.lineno, f"defines {node.id}"
    for node in ast.walk(tree):
        if isinstance(node, ast.Global):
            for name in FAKED.intersection(node.names):
                yield node.lineno, f"declares global {name}"


def reads_faked_off_an_import(tree: ast.Module) -> Iterator[tuple[int, str]]:
    """`ig.DATA` after `import intake_graph as ig`. `deps.DATA` is fine when `deps` is a parameter: it is passed in."""
    imported = {i.bound for i in imports(tree)}
    for node in ast.walk(tree):
        if (isinstance(node, ast.Attribute) and node.attr in FAKED
                and isinstance(node.value, ast.Name) and node.value.id in imported):
            yield node.lineno, f"reads {node.value.id}.{node.attr}"


def find_violations(file: str, source: str) -> list[Finding]:
    """Every place in one cut module's source where a fake set on batch_graph would not reach it, by line."""
    tree = ast.parse(source, file)
    rules = (reaches_around, imports_faked, defines_faked, reads_faked_off_an_import)
    return sorted(Finding(file, line, what) for rule in rules for line, what in rule(tree))


# ── who may read a runner ───────────────────────────────────────────────────────────────────────────────────────────
def is_exempt(module: str) -> bool:
    """batch_graph.py hands the runners their names. A test, or a stand-in made for one, never runs in a batch."""
    return module == "batch_graph" or module.startswith(("test_", "fake_"))


def imports_runner(tree: ast.Module, barred: frozenset[str], homes: frozenset[str]) -> Iterator[tuple[int, str]]:
    """An import that names something barred anywhere, `import x.runner` and `from . import runner` too, or that takes
    `*` out of a module of `homes`, where a barred function is."""
    for node in ast.walk(tree):
        if not isinstance(node, (ast.Import, ast.ImportFrom)):
            continue
        source = (node.module or "").split(".") if isinstance(node, ast.ImportFrom) else []
        for a in node.names:
            path = [*source, *a.name.split(".")]
            yield from ((a.lineno, f"imports {name}") for name in path if name in barred)
            if a.name == "*":
                yield from ((a.lineno, f"imports all of {name}") for name in source if name in homes)


def reads_runner_off_an_import(tree: ast.Module, barred: frozenset[str]) -> Iterator[tuple[int, str]]:
    """`lp.start_process` after `import lane3_process as lp`, and `bg.agent_run` after `import batch_graph as bg`, at any
    depth (`bg.lane3_process.start_process`). `tools.start_process` is fine when `tools` is a parameter."""
    imported = {i.bound for i in imports(tree)}
    for node in ast.walk(tree):
        if isinstance(node, ast.Attribute) and node.attr in barred:
            root = node.value
            while isinstance(root, ast.Attribute):
                root = root.value
            if isinstance(root, ast.Name) and root.id in imported:
                yield node.lineno, f"reads {node.attr}"


def reads_its_own_runner(tree: ast.Module, own: frozenset[str]) -> Iterator[tuple[int, str]]:
    """lane3_process.py's own nodes get `start_process` handed in as well: a plain read of the name goes past the fake."""
    for node in ast.walk(tree):
        if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load) and node.id in own:
            yield node.lineno, f"reads {node.id}"


def find_runner_reads(file: str, source: str, runners: Mapping[str, Runner]) -> list[Finding]:
    """Every place in a module of the graph folder that reaches a runner without batch_graph.py, by line."""
    module = Path(file).stem
    if is_exempt(module):
        return []
    others = {name: runner for name, runner in runners.items() if module not in runner.readers}
    homes = frozenset(name for name, runner in others.items() if runner.names)
    barred = frozenset(others).difference(homes).union(*(runner.names for runner in others.values()))
    own = others[module].names if module in others else frozenset[str]()
    tree = ast.parse(source, file)
    found = [*imports_runner(tree, barred, homes), *reads_runner_off_an_import(tree, barred),
             *reads_its_own_runner(tree, own)]
    return sorted(Finding(file, line, what) for line, what in found)


def process_starters(source: str) -> set[str]:
    """The functions of a module that make one of PROCESS_CALLS themselves, "" for code outside a function."""
    tree = ast.parse(source)
    aliases = {module: aliases_of(tree, module) for module in PROCESS_CALLS}
    taken = {i.bound for i in imports(tree) if i.taken in PROCESS_CALLS.get(i.top, ())}

    def starts(node: ast.AST) -> bool:
        if isinstance(node, ast.Name):
            return node.id in taken
        return isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name) and any(
            node.value.id in aliases[module] and node.attr in calls for module, calls in PROCESS_CALLS.items())
    return {getattr(part, "name", "") for part in tree.body if any(starts(node) for node in ast.walk(part))}


# ── the real files ──────────────────────────────────────────────────────────────────────────────────────────────────
def test_the_pinned_names_are_the_ones_the_checks_fake() -> None:
    faked: dict[str, set[str]] = {}
    for path in FAKERS:
        source = read_source(ROOT / path)
        faked[path] = names_set_on_batch_graph(source) | swaps_keys(source)
    assert [path for path, names in faked.items() if not names] == [], "found no faked name in these files"
    assert frozenset[str]().union(*faked.values()) == FAKED


def test_no_module_cut_from_batch_graph_has_a_faked_name_of_its_own() -> None:
    findings = [f for path in cut_modules(GRAPH / "batch_graph.py")
                for f in find_violations(path.name, read_source(path))]
    assert not findings, "a fake set on batch_graph would not reach:\n" + "\n".join(
        f"  {f.file}:{f.line} {f.what}" for f in findings)


def test_only_batch_graph_reads_a_runner() -> None:
    findings = [f for path in sorted(GRAPH.glob("*.py"))
                for f in find_runner_reads(path.name, read_source(path), RUNNERS)]
    assert not findings, "a fake set on batch_graph would not stop:\n" + "\n".join(
        f"  {f.file}:{f.line} {f.what}" for f in findings)


def test_no_module_of_a_batch_is_an_older_reader() -> None:
    """Who may read a runner beside batch_graph.py runs in a process of its own. Were one of them imported by
    batch_graph.py, or by one of its modules, a batch would start real programs past the fakes, and no test above would
    see it: the list lets it through."""
    readers = frozenset[str]().union(*(runner.readers for runner in RUNNERS.values()))
    assert readers.intersection(path.stem for path in cut_modules(GRAPH / "batch_graph.py")) == frozenset()


def test_the_list_of_runners_is_complete() -> None:
    """Every module batch_graph.py imports that starts a process is on it, with each function that does."""
    used = [*cut_modules(GRAPH / "batch_graph.py"), *(GRAPH / f"{name}.py" for name in EXEMPT)]
    starters = {path.stem: found for path in used if (found := process_starters(read_source(path)))}
    assert starters.keys() == RUNNERS.keys()
    assert {name: found - RUNNERS[name].names for name, found in starters.items()
            if RUNNERS[name].names and not found <= RUNNERS[name].names} == {}


# ── the checker itself, on made-up sources ──────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize(("source", "line", "what"), [
    ("import json\nimport batch_graph as bg\n", 2, "imports batch_graph"),
    ("def f():\n    from batch_graph import (\n        reg_entry,\n    )\n", 3, "imports batch_graph"),
    ("import json\nimport importlib.util\n", 2, "imports importlib"),
    ("from importlib import import_module\n", 1, "imports importlib"),
    ("name = 'batch_graph'\nbg = __import__(name)\n", 2, "uses __import__"),
    ("import sys\n\nbg = sys.modules['batch_graph']\n", 3, "uses sys.modules"),
    ("from sys import modules\n", 1, "uses sys.modules"),
    ("import json\nimport time\n\ntime.sleep(1)\n", 2, "imports time"),
    ("def f():\n    import time as t\n    t.sleep(1)\n", 2, "imports time"),
    ("from time import sleep\n", 1, "imports time"),
    ("import json\nfrom intake_graph import DATA\n", 2, "imports DATA"),
    ("from intake_graph import write_progress as wp\n", 1, "imports write_progress"),
    ("from agents import spawn as spawn_agent\n", 1, "imports spawn_agent"),
    ("import json\nSHORTS = 'shorts'\n", 2, "defines SHORTS"),
    ("import json\nDATA: str = 'data'\n", 2, "defines DATA"),
    ("import os\nif os.name == 'nt':\n    other, _beat = 1, 2\n", 3, "defines _beat"),
    ("import json\n\ndef spawn_agent():\n    return 0\n", 3, "defines spawn_agent"),
    ("class CHATGPT_TURNS:\n    pass\n", 1, "defines CHATGPT_TURNS"),
    ("def f():\n    global pid_alive\n    pid_alive = None\n", 2, "declares global pid_alive"),
    ("import intake_graph as ig\n\ndef f():\n    return ig.DATA\n", 4, "reads ig.DATA"),
    ("import intake_graph\nintake_graph.write_progress(1)\n", 2, "reads intake_graph.write_progress"),
])
def test_a_faked_name_of_its_own_is_found_on_its_line(source: str, line: int, what: str) -> None:
    assert find_violations("cut.py", source) == [Finding("cut.py", line, what)]


def test_a_module_that_gets_the_names_passed_in_is_clean() -> None:
    source = '''
import json
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

import intake_graph as ig
from livestream_types import ClipUpdate


@dataclass
class Effects:
    spawn_agent: Callable[..., int]
    DATA: Path


def clip_plan(spawn_agent, shorts, sleep):
    sleep(30)
    time = ig.now_iso()
    print(json.dumps({"time": time}), file=sys.stderr)
    return spawn_agent(shorts / "clip-1")


def clip_build(effects, write_progress):
    write_progress(effects.DATA)
    return ClipUpdate(rc=effects.spawn_agent(effects.DATA))
'''
    assert find_violations("cut.py", source) == []


def test_the_walk_finds_the_cut_modules_and_only_those(tmp_path: Path) -> None:
    graph = tmp_path / "graph"
    graph.mkdir()
    (tmp_path / "outside.py").write_text("import never_reached\n", encoding="utf-8")
    for name, source in {
        "batch_graph": "import json\nimport outside\nimport intake_graph as ig\nfrom a import plan\n",
        "a": "def plan():\n    from b import build\n    return build\n",
        "b": "import a\nimport batch_graph\n",
        "intake_graph": "import intake_only\n",
        "intake_only": "",
        "nobody_imports_me": "",
    }.items():
        (graph / f"{name}.py").write_text(source, encoding="utf-8")
    assert cut_modules(graph / "batch_graph.py") == [graph / "a.py", graph / "b.py"]


def test_the_names_a_check_sets_on_batch_graph_are_read_from_its_source() -> None:
    source = '''
import batch_graph as bg
import common as C

def run(world):
    bg.SHORTS = world.root
    bg.DATA, (bg._beat, C.claude_cmd) = 1, (2, 3)
    bg.DATA.mkdir(exist_ok=True)
    world.pid_alive = bg.pid_alive
'''
    assert names_set_on_batch_graph(source) == {"SHORTS", "DATA", "_beat"}
    swaps = "swaps: dict[str, object] = {'time': 1, 'DATA': 2}\nswaps = {'_beat': 3}\nother = {'SHORTS': 4}\n"
    assert swaps_keys(swaps) == {"time", "DATA", "_beat"}


MADE_UP = {"runner": Runner(), "half": Runner(frozenset({"start"}), frozenset({"older"}))}


@pytest.mark.parametrize(("source", "line", "what"), [
    ("import json\nimport runner\n", 2, "imports runner"),
    ("import runner as r\n\nr.go()\n", 1, "imports runner"),
    ("import graph.runner\n", 1, "imports runner"),
    ("import json\nfrom runner import go\n", 2, "imports runner"),
    ("from runner import go as run_it\n", 1, "imports runner"),
    ("from runner import *\n", 1, "imports runner"),
    ("from graph.runner import go\n", 1, "imports runner"),
    ("from . import runner\n", 1, "imports runner"),
    ("def f():\n    import runner\n    runner.go()\n", 2, "imports runner"),
    ("def f():\n    from runner import (\n        go as g,\n    )\n", 3, "imports runner"),
    ("from batch_graph import runner as r\n", 1, "imports runner"),
    ("import batch_graph as bg\n\nbg.runner.go()\n", 3, "reads runner"),
    ("from half import node, start\n", 1, "imports start"),
    ("def f():\n    from half import start as s\n    return s\n", 2, "imports start"),
    ("from half import *\n", 1, "imports all of half"),
    ("import half\n\nhalf.start()\n", 3, "reads start"),
    ("import half as h\n\ndef f(launch=h.start):\n    return launch\n", 3, "reads start"),
    ("def f():\n    import half as h\n    return h.start\n", 3, "reads start"),
    ("import batch_graph\n\nbatch_graph.half.start()\n", 3, "reads start"),
])
def test_a_runner_read_outside_batch_graph_is_found_on_its_line(source: str, line: int, what: str) -> None:
    assert find_runner_reads("cut.py", source, MADE_UP) == [Finding("cut.py", line, what)]
    for left_alone in ("batch_graph.py", "test_cut.py", "fake_cut.py"):
        assert find_runner_reads(left_alone, source, MADE_UP) == []


def test_a_module_that_starts_a_process_and_has_nodes_may_not_start_it_in_a_node() -> None:
    source = "def start():\n    return 1\n\n\ndef node(tools):\n    tools.launch()\n    return start()\n"
    assert find_runner_reads("half.py", source, MADE_UP) == [Finding("half.py", 7, "reads start")]


def test_what_is_handed_in_and_an_older_reader_are_clean() -> None:
    handed_in = "import half\n\ndef node(tools):\n    tools.start()\n    tools.runner.go()\n    return half.node\n"
    assert find_runner_reads("cut.py", handed_in, MADE_UP) == []
    assert find_runner_reads("older.py", "from half import start\n\nstart()\n", MADE_UP) == []
    assert find_runner_reads("older.py", "import runner\n", MADE_UP) == [Finding("older.py", 1, "imports runner")]


def test_the_functions_that_start_a_process_are_found_in_every_form() -> None:
    source = '''
import os
import subprocess
import subprocess as sp
from os import startfile
from subprocess import PIPE, Popen as P

QUIET = subprocess.DEVNULL

def by_attribute(): return subprocess.run(["x"])
def by_alias(): return sp.Popen(["x"], stdout=PIPE)
def by_name(): P(["x"])
def handed_on(): return helper(start=startfile)
def by_signal(pid): os.kill(pid, 0)
def outer():
    def inner(): os.system("x")
    return inner
def clean(os_like): return os.getpid(), subprocess.check_output(["ffprobe"]), os_like.kill(1)

class Tool:
    def go(self): subprocess.call(["x"])
'''
    assert process_starters(source) == {"by_attribute", "by_alias", "by_name", "handed_on", "by_signal", "outer", "Tool"}
    assert process_starters("import os\nos.startfile('x')\n") == {""}
