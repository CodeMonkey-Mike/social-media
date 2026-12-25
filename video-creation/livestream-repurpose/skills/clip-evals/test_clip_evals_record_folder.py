"""Guards Mike's record while clip_evals.py is split (his order D3-1, roadmap D3): only clip_evals.py knows where the
record is kept.

evals/clip-verdicts.jsonl is the one record of every livestream clip Mike kept or killed. test_clip_evals.py keeps its
hands off it by SETTING clip_evals.EVALS to a temp folder, and record_path(), transcripts_dir(), replays_dir() and
scores_path() read EVALS each time they are called. A module cut from clip_evals.py that has a copy of its own (an
import, a definition, the variable CLIP_EVALS_DIR, the path spelled out, a way back into clip_evals) goes past that
temp folder and WRITES INTO THE REAL RECORD. So those five names stay in clip_evals.py for good, and a cut module gets
the path, or the lines already read, as an argument when it is called.

The first half reads source text with `ast` and runs nothing. The second half calls every function that writes, with
EVALS in a temp folder and the watch of fake_evals.py on, which refuses a write anywhere else before it happens. A replay
is one of them: a stand-in takes the place of batch_graph and its agent (fake_strategist.py).

Run: python -m pytest -q -p no:cacheprovider \
         video-creation/livestream-repurpose/skills/clip-evals/test_clip_evals_record_folder.py
"""
from __future__ import annotations

import argparse
import ast
import json
import re
import subprocess
import sys
from collections.abc import Callable, Iterator
from pathlib import Path
from typing import NamedTuple

import pytest

import clip_evals as ce
import fake_evals
from fake_evals import only_written_in, set_prompt_files
from fake_strategist import fake_strategist

HERE = Path(__file__).resolve().parent
OWNER = HERE / "clip_evals.py"
SET_BY_THE_TEST = "EVALS"                       # test_clip_evals.py sets it, and a test below proves that it still does
PATH_FUNCTIONS = frozenset({"record_path", "transcripts_dir", "replays_dir", "scores_path"})
KEPT = PATH_FUNCTIONS | {SET_BY_THE_TEST}
VARIABLE = "CLIP_EVALS_DIR"                     # what a process sets to the same end
ENVIRONMENT = frozenset({"environ", "environb", "getenv", "getenvb", "expandvars"})
# clip_evals under its two names (it is run by path too), and what imports a module by a text.
WAYS_BACK = frozenset({"clip_evals", "__main__", "importlib", "runpy"})
RECORD_PATHS = frozenset({"evals", "clip-verdicts.jsonl", "scores.jsonl"})
FUNCTIONS = (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)
# A body with names of its own: what it binds is not bound at module level.
OWN_SCOPE = (*FUNCTIONS, ast.ClassDef, ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp)


class Imported(NamedTuple):
    """One name an import statement binds."""
    line: int
    path: tuple[str, ...]     # every part of what is imported: (x, y, z) for `from x.y import z` and `import x.y.z`
    bound: str                # the name it has in the importing module


class Finding(NamedTuple):
    """One place where a cut module could miss the folder the test sets."""
    file: str
    line: int
    what: str


# ── reading a module ────────────────────────────────────────────────────────────────────────────────────────────────
def imports(tree: ast.Module) -> Iterator[Imported]:
    """Every name bound by an import, at any depth, also inside functions."""
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for a in node.names:
                yield Imported(a.lineno, tuple(a.name.split(".")), a.asname or a.name.split(".")[0])
        elif isinstance(node, ast.ImportFrom):
            source = tuple((node.module or "").split("."))
            for a in node.names:
                yield Imported(a.lineno, (*source, a.name), a.asname or a.name)


def cut_modules(start: Path) -> list[Path]:
    """The files of `start`'s folder that it imports, and that those import in turn. `start` itself is left out."""
    seen, waiting = {start.stem}, [start]
    found: list[Path] = []
    while waiting:
        tree = ast.parse(waiting.pop().read_text(encoding="utf-8"))
        for name in sorted({part for i in imports(tree) for part in i.path} - seen):
            path = start.parent / f"{name}.py"
            if path.is_file():
                seen.add(name)
                waiting.append(path)
                found.append(path)
    return found


def at_module_level(tree: ast.Module) -> Iterator[ast.AST]:
    """Every node that binds its names at module level: also inside an `if` or a `try`, never inside a function."""
    waiting: list[ast.AST] = list(tree.body)
    while waiting:
        node = waiting.pop()
        yield node
        if not isinstance(node, OWN_SCOPE):
            waiting.extend(ast.iter_child_nodes(node))


def bound_at_module_level(tree: ast.Module) -> Iterator[tuple[int, str]]:
    """Every name an assignment, a def or a class binds at module level."""
    for node in at_module_level(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            yield node.lineno, node.name
        elif isinstance(node, ast.Name) and isinstance(node.ctx, ast.Store):
            yield node.lineno, node.id


def base_name(node: ast.Attribute) -> str:
    """`x` in `x.y`, "" when it is not a plain name."""
    return node.value.id if isinstance(node.value, ast.Name) else ""


def strings(tree: ast.Module) -> Iterator[tuple[int, str]]:
    """Every string the module works with, an f-string's pieces too. A docstring is a statement of its own: left out."""
    docs = {id(node.value) for node in ast.walk(tree) if isinstance(node, ast.Expr)}
    for node in ast.walk(tree):
        if isinstance(node, ast.Constant) and isinstance(node.value, str) and id(node) not in docs:
            yield node.lineno, node.value


# ── what a cut module may not do ────────────────────────────────────────────────────────────────────────────────────
def imports_a_way_back(tree: ast.Module) -> Iterator[tuple[int, str]]:
    """Importing clip_evals, or what gives a module for a text: importlib, runpy."""
    for i in imports(tree):
        yield from ((i.line, f"imports {part}") for part in i.path if part in WAYS_BACK)


def looks_a_module_up(tree: ast.Module) -> Iterator[tuple[int, str]]:
    """sys.modules and __import__ give clip_evals for a text too."""
    yield from ((i.line, "uses sys.modules") for i in imports(tree) if i.path == ("sys", "modules"))
    sys_names = {i.bound for i in imports(tree) if i.path == ("sys",)}
    for node in ast.walk(tree):
        if isinstance(node, ast.Name) and node.id == "__import__":
            yield node.lineno, "uses __import__"
        elif isinstance(node, ast.Attribute) and node.attr == "modules" and base_name(node) in sys_names:
            yield node.lineno, "uses sys.modules"


def reads_the_environment(tree: ast.Module) -> Iterator[tuple[int, str]]:
    for i in imports(tree):
        yield from ((i.line, f"imports {part}") for part in i.path if part in ENVIRONMENT)
    for node in ast.walk(tree):
        if isinstance(node, ast.Attribute) and node.attr in ENVIRONMENT:
            yield node.lineno, f"reads {node.attr}"
    yield from ((line, f"names {VARIABLE}") for line, text in strings(tree) if VARIABLE in text)


def imports_a_kept_name(tree: ast.Module) -> Iterator[tuple[int, str]]:
    """EVALS or a path function out of any module, or any import given such a name."""
    for i in imports(tree):
        kept = next((name for name in (*i.path, i.bound) if name in KEPT), None)
        if kept is not None:
            yield i.line, f"imports {kept}"


def defines_a_kept_name(tree: ast.Module) -> Iterator[tuple[int, str]]:
    """EVALS or a path function bound at module level, or by a function's `global`."""
    yield from ((line, f"defines {name}") for line, name in bound_at_module_level(tree) if name in KEPT)
    for node in ast.walk(tree):
        if isinstance(node, ast.Global):
            yield from ((node.lineno, f"declares global {name}") for name in node.names if name in KEPT)


def reads_a_kept_name(tree: ast.Module) -> Iterator[tuple[int, str]]:
    """`x.EVALS` after `import x`, and the name as a text (for getattr). `folders.record_path()` is fine when `folders`
    is a parameter: it is passed in."""
    imported = {i.bound for i in imports(tree)}
    for node in ast.walk(tree):
        if isinstance(node, ast.Attribute) and node.attr in KEPT and base_name(node) in imported:
            yield node.lineno, f"reads {base_name(node)}.{node.attr}"
    yield from ((line, f"names {text}") for line, text in strings(tree) if text in KEPT)


def spells_the_folder(tree: ast.Module) -> Iterator[tuple[int, str]]:
    """A part of a path that is the record's folder or one of its files. A text with a line break in it is prose, not a
    path (the replay's prompt tells the agent which folder it must not open)."""
    for line, text in strings(tree):
        if "\n" not in text:
            yield from ((line, f"spells {part}") for part in re.split(r"[/\\]", text) if part.lower() in RECORD_PATHS)


def find_violations(file: str, source: str) -> list[Finding]:
    """Every place in one cut module's source that could reach the real record, by line."""
    tree = ast.parse(source, file)
    rules = (imports_a_way_back, looks_a_module_up, reads_the_environment, imports_a_kept_name, defines_a_kept_name,
             reads_a_kept_name, spells_the_folder)
    return sorted(Finding(file, line, what) for rule in rules for line, what in rule(tree))


# ── what clip_evals.py itself may not do ────────────────────────────────────────────────────────────────────────────
def run_at_import(tree: ast.Module) -> Iterator[ast.AST]:
    """Every node that runs when the module is imported: all but the bodies of its functions. A function's defaults and
    decorators run at import too."""
    waiting: list[ast.AST] = list(tree.body)
    while waiting:
        node = waiting.pop()
        yield node
        if isinstance(node, ast.Lambda):
            waiting.append(node.args)
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            waiting += [node.args, *node.decorator_list]
        else:
            waiting.extend(ast.iter_child_nodes(node))


def read_too_early(source: str) -> list[tuple[int, str]]:
    """Each kept name that clip_evals.py reads while it is imported, before a test can set EVALS: a constant made from
    it, or a default argument."""
    return sorted((node.lineno, node.id) for node in run_at_import(ast.parse(source))
                  if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load) and node.id in KEPT)


# ── what the test sets ──────────────────────────────────────────────────────────────────────────────────────────────
def names_set_on_clip_evals(source: str) -> set[str]:
    """The names `source` assigns on the clip_evals module: `ce.EVALS = x`."""
    tree = ast.parse(source)
    aliases = {i.bound for i in imports(tree) if i.path == ("clip_evals",)}
    return {n.attr for n in ast.walk(tree) if isinstance(n, ast.Attribute) and isinstance(n.ctx, ast.Store)
            and base_name(n) in aliases}


# ── the real files ──────────────────────────────────────────────────────────────────────────────────────────────────
def test_the_test_of_clip_evals_still_sets_just_the_name_that_is_kept() -> None:
    assert names_set_on_clip_evals((HERE / "test_clip_evals.py").read_text(encoding="utf-8")) == {SET_BY_THE_TEST}


def test_no_module_cut_from_clip_evals_can_reach_the_real_record() -> None:
    modules = cut_modules(OWNER)
    assert HERE / "clip_evals_types.py" in modules, "found no module of clip_evals.py to look at"
    findings = [f for path in modules for f in find_violations(path.name, path.read_text(encoding="utf-8"))]
    assert not findings, "goes past the folder that clip_evals.EVALS names:\n" + "\n".join(
        f"  {f.file}:{f.line} {f.what}" for f in findings)


def test_clip_evals_keeps_the_folder_and_reads_it_only_when_a_function_runs() -> None:
    source = OWNER.read_text(encoding="utf-8")
    assert KEPT <= {name for _, name in bound_at_module_level(ast.parse(source))}
    assert read_too_early(source) == []


# ── the checker itself, on made-up sources ──────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize(("source", "line", "what"), [
    ("import json\nimport clip_evals as ce\n", 2, "imports clip_evals"),
    ("def f():\n    from clip_evals import (\n        read_record,\n    )\n", 3, "imports clip_evals"),
    ("import skills.clip_evals\n", 1, "imports clip_evals"),
    ("from evals_record import clip_evals\n", 1, "imports clip_evals"),
    ("import __main__ as ce\n", 1, "imports __main__"),
    ("import importlib.util\n", 1, "imports importlib"),
    ("from importlib import import_module\n", 1, "imports importlib"),
    ("import runpy\n", 1, "imports runpy"),
    ("name = 'clip' + '_evals'\nce = __import__(name)\n", 2, "uses __import__"),
    ("import sys\n\nce = sys.modules['clip' + '_evals']\n", 3, "uses sys.modules"),
    ("def f():\n    import sys as s\n    return s.modules\n", 3, "uses sys.modules"),
    ("from sys import modules\n", 1, "uses sys.modules"),
    ("import os\n\nFOLDER = os.environ.get('X')\n", 3, "reads environ"),
    ("import os\n\ndef f():\n    return os.getenv('X')\n", 4, "reads getenv"),
    ("from os import environ as e\n", 1, "imports environ"),
    ("from os import getenv\n", 1, "imports getenv"),
    ("def f(read):\n    return read('CLIP_EVALS_DIR')\n", 2, "names CLIP_EVALS_DIR"),
    ("import json\nfrom folders import EVALS\n", 2, "imports EVALS"),
    ("from folders import record_path as path\n", 1, "imports record_path"),
    ("from folders import verdicts as scores_path\n", 1, "imports scores_path"),
    ("import json\nEVALS = 'x'\n", 2, "defines EVALS"),
    ("from pathlib import Path\nEVALS: Path = Path('x')\n", 2, "defines EVALS"),
    ("import json\n\ndef record_path():\n    return 0\n", 3, "defines record_path"),
    ("if 1:\n    a, transcripts_dir = 1, 2\n", 2, "defines transcripts_dir"),
    ("class replays_dir:\n    pass\n", 1, "defines replays_dir"),
    ("def f():\n    global EVALS\n    EVALS = 0\n", 2, "declares global EVALS"),
    ("import folders\n\ndef f():\n    return folders.record_path()\n", 4, "reads folders.record_path"),
    ("def f(owner):\n    return getattr(owner, 'record_path')\n", 2, "names record_path"),
    ("LSR = 1\nPATH = LSR / 'evals'\n", 2, "spells evals"),
    ("def f(root):\n    return root / 'livestream-repurpose/Evals/x'\n", 2, "spells Evals"),
    ("def f(root):\n    return f'{root}\\\\evals\\\\transcripts'\n", 2, "spells evals"),
    ("def f(folder):\n    return folder / 'clip-verdicts.jsonl'\n", 2, "spells clip-verdicts.jsonl"),
    ("NAME = 'scores.jsonl'\n", 1, "spells scores.jsonl"),
])
def test_a_way_to_the_real_record_is_found_on_its_line(source: str, line: int, what: str) -> None:
    assert find_violations("cut.py", source) == [Finding("cut.py", line, what)]


def test_a_module_that_gets_the_path_passed_in_is_clean() -> None:
    source = '''
"""evals/clip-verdicts.jsonl is written with the path passed in."""
import json
import os
import sys
from pathlib import Path

from clip_evals_types import MissItem

NOTE = "\\n\\nDo not read `video-creation/livestream-repurpose/evals/`."


def add(record_path: Path, folders, plan) -> None:
    """Appends to evals/clip-verdicts.jsonl, in the folder clip_evals.EVALS names."""
    replays_dir = folders.replays_dir()
    print(replays_dir, plan["eval"], "the evals were read", file=sys.stderr)
    os.replace(record_path, folders.EVALS)
'''
    assert find_violations("cut.py", source) == []


def test_the_walk_finds_every_module_of_the_folder_and_only_those(tmp_path: Path) -> None:
    folder = tmp_path / "clip-evals"
    folder.mkdir()
    (tmp_path / "outside.py").write_text("import never_reached\n", encoding="utf-8")
    for name, source in {
        "clip_evals": "import json\nimport outside\nfrom a import plan\n",
        "a": "def plan():\n    from b import build\n    return build\n",
        "b": "import a\nimport clip_evals\nimport package.c\n",
        "c": "",
        "nobody_imports_me": "",
    }.items():
        (folder / f"{name}.py").write_text(source, encoding="utf-8")
    assert cut_modules(folder / "clip_evals.py") == [folder / "a.py", folder / "b.py", folder / "c.py"]


def test_a_path_that_is_read_too_early_is_found_on_its_line() -> None:
    source = '''
EVALS = make()
RECORD = record_path()
def f(path=scores_path()): return path
def g(*, folder=EVALS): return folder
h = lambda batch, folder=transcripts_dir: folder(batch)
@keeps(replays_dir)
def late(): return lambda: record_path() / EVALS
'''
    assert read_too_early(source) == [(3, "record_path"), (4, "scores_path"), (5, "EVALS"), (6, "transcripts_dir"),
                                      (7, "replays_dir")]


def test_the_names_set_on_clip_evals_are_read_from_the_source() -> None:
    source = "import clip_evals as ce\nimport json as js\n\nce.EVALS, js.x = 1, 2\nce.y.z = ce.LSR\n"
    assert names_set_on_clip_evals(source) == {"EVALS"}


# ── at run time: every function that writes ─────────────────────────────────────────────────────────────────────────
RECORD = {"evals/clip-verdicts.jsonl"}
TRANSCRIPTS = {f"evals/transcripts/demo/{name}"
               for name in ("chunks_90s.txt", "plain.txt", "words.txt", "meta.json.tmp", "meta.json")}
PLAN = {"clips": [{"clip_id": 1, "slug": "one", "segments": [[0, 60]]}],
        "deleted_at_gate": [{"gate": "4b", "clip_id": 2, "slug": "two"}]}


def sources(folder: Path) -> dict[str, Path | None]:
    """The transcript files the strategist read, written here."""
    files: dict[str, Path | None] = {}
    for key in ("chunks", "plain", "words"):
        file = folder / f"{key}.txt"
        file.write_text("[00:01.00] hi\n", encoding="utf-8")
        files[key] = file
    return files


def stamp(folder: Path) -> object:
    plan = folder / "clip-plan.json"
    plan.write_text(json.dumps(PLAN), encoding="utf-8")
    return ce.stamp_selection("demo", plan, "the instruction", None, sources(folder))


def replay(folder: Path) -> object:
    """A whole replay: the transcript is kept, a made-up agent writes its plan, and the replay is saved."""
    ce.save_transcripts("demo", sources(folder), 3600.0)
    with pytest.MonkeyPatch.context() as patch:
        set_prompt_files(patch, folder / "gone.md", {})
        fake_strategist(patch, folder / "logs").writes = json.dumps(PLAN)
        return ce.cmd_replay(argparse.Namespace(batch="demo", brief=None))


# The number in the name is the prompt version: the first 12 of the sha1 of "template=<the sha1 of INSTRUCTION>".
REPLAY = "evals/replays/demo--3cf89a5c40ad--r1.json"
WRITERS: dict[str, tuple[Callable[[Path], object], set[str]]] = {
    "append_jsonl": (lambda _: ce.append_jsonl(ce.record_path(), [{"v": 1}]), RECORD),
    "record_gate": (lambda _: ce.record_gate("demo", "4b", PLAN, missed="1:00 the rant"), RECORD),
    "record_missed": (lambda _: ce.record_missed("demo", "2:00 the call"), RECORD),
    "record_reasons": (lambda _: (ce.record_gate("demo", "4b", PLAN), ce.record_reasons("demo", "2: weak hook")), RECORD),
    "save_transcripts": (lambda folder: ce.save_transcripts("demo", sources(folder)),
                         TRANSCRIPTS | {"chunks.txt", "plain.txt", "words.txt"}),
    "stamp_selection": (stamp, TRANSCRIPTS | {"chunks.txt", "plain.txt", "words.txt", "clip-plan.json",
                                              "clip-plan.json.tmp"}),
    "save_score": (lambda _: ce.save_score({"rows": [], "unmatched": [], "left_out_batches": []},
                                           {"rows": [], "replays": []}), {"evals/scores.jsonl"}),
    "cmd_replay": (replay, TRANSCRIPTS | {"chunks.txt", "plain.txt", "words.txt", REPLAY, REPLAY + ".tmp"}),
}


@pytest.mark.parametrize("name", WRITERS)
def test_a_function_that_writes_goes_where_evals_points_at_that_moment(
        name: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    write, expected = WRITERS[name]
    for turn in ("first", "second"):      # a path kept from the first call would show in the second
        folder = tmp_path / turn
        folder.mkdir()
        monkeypatch.setattr(ce, "EVALS", folder / "evals")
        with only_written_in(folder) as watch:
            write(folder)
        assert watch.files() == expected


def test_the_watch_refuses_a_write_outside_its_folder_a_look_into_the_real_one_and_a_process(
        tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    assert fake_evals.REAL_EVALS == ce.LSR / "evals" and (fake_evals.REAL_EVALS / "clip-verdicts.jsonl").is_file()
    inside, real = tmp_path / "in", tmp_path / "in" / "real"
    real.mkdir(parents=True)
    (real / "record.jsonl").write_text("{}\n", encoding="utf-8")
    monkeypatch.setattr(fake_evals, "REAL_EVALS", real)
    attempts: list[Callable[[], object]] = [
        lambda: (tmp_path / "file.txt").write_text("x", encoding="utf-8"),
        lambda: (tmp_path / "folder").mkdir(),
        lambda: (inside / "kept.txt").replace(tmp_path / "moved.txt"),
        lambda: (tmp_path / "in-not").unlink(),
        lambda: ce.append_jsonl(real / "record.jsonl", [{"v": 1}]),
        lambda: ce.read_jsonl(real / "record.jsonl"),
        lambda: subprocess.run([sys.executable, "-c", ""], check=False),
    ]
    for attempt in attempts:
        with pytest.raises(AssertionError), only_written_in(inside) as watch:
            (inside / "kept.txt").write_text("x", encoding="utf-8")
            with pytest.raises(PermissionError, match="refused by the watch"):
                attempt()
        assert watch.files() == {"kept.txt"}
    assert sorted(path.name for path in tmp_path.rglob("*")) == ["in", "kept.txt", "real", "record.jsonl"]
    assert (real / "record.jsonl").read_text(encoding="utf-8") == "{}\n"
