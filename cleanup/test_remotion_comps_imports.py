"""remotion_comps reads an import written without a space the way it reads the same import with the space (order D1-8,
ticket T15, 2026-12-21).

TypeScript lets an import go without the space after `import` (`import{X} from './y'`, `import*as N from './y'`,
`import"./side"`) and before `from` (`import {X}from'./y'`). parse_root, which reads the imports at the top of the
Remotion repo's Root.tsx, stopped on such a line with an AssertionError. IMPORT_RE, which build_graph uses to find which
file under src/ imports which, found no edge for it (nor for `export{X}from'./y'` or `from'./y'`), so a file only such a
line imports looked imported by nothing.

remotion_comps.py is never imported: its top level finds the Remotion repo beside this one and builds paths into it, and
the module moves files to the Recycle Bin. The names in LIFTED are defined from its source with ast in a namespace of
their own, with SRC (the Remotion repo's src/) pointed at a stand-in folder made in a temp folder. Every Root.tsx and
.ts text here is made up: nothing reads the Remotion repo, and nothing moves.

Run: python -m pytest -q -p no:cacheprovider cleanup/test_remotion_comps_imports.py
"""
import __future__
import ast
import os
import re
from pathlib import Path

COMPS = Path(__file__).resolve().parent / "remotion_comps.py"
LIFTED = {"Abort", "read", "resolve", "build_graph", "import_locals", "import_statement", "element_end", "parse_root",
          "IMPORT_RE", "IDENT_RE", "STRING_RE"}
ROOT_BODY = "\nexport const RemotionRoot: React.FC = () => {\n  return (\n    <>\n    </>\n  );\n};\n"
HEAD = "// the comment above the import\n"
TAIL = "\nimport Kept from './y';\n"

# (written without a space, the same import with the spaces written)
PAIRS = [
    ("import{Y} from './y';", "import {Y} from './y';"),
    ("import{Y}from'./y';", "import {Y} from './y';"),
    ("import{Y, Z as W}from\"./y\"", "import {Y, Z as W} from \"./y\""),
    ("import*as N from './y';", "import * as N from './y';"),
    ("import {Y}from'./y';", "import {Y} from './y';"),
    ("import Y,{Z}from'./y';", "import Y, {Z} from './y';"),
    ("import type {T}from'./y';", "import type {T} from './y';"),
    ("import\"./side\";", "import \"./side\";"),
    ("import'./side'", "import './side'"),
    ("import{\n  A,\n  B,\n}from'./dir';", "import {\n  A,\n  B,\n} from './dir';"),
]

# for the import graph: (written without a space, the same line with the spaces written), each naming ./y
EDGE_PAIRS = [
    ("import{X} from './y';", "import {X} from './y';"),
    ("import{X}from'./y';", "import {X} from './y';"),
    ("import {X}from'./y';", "import {X} from './y';"),
    ("import X from'./y';", "import X from './y';"),
    ("import*as N from './y';", "import * as N from './y';"),
    ("import type{T}from'./y';", "import type {T} from './y';"),
    ("import\"./y\";", "import \"./y\";"),
    ("export{X} from './y';", "export {X} from './y';"),
    ("export{X}from\"./y\"", "export {X} from \"./y\""),
    ("export*from'./y';", "export * from './y';"),
]


def lifted_name(node: ast.stmt) -> str | None:
    """The name a top-level definition or a one-name assignment defines, or None."""
    if isinstance(node, (ast.FunctionDef, ast.ClassDef)):
        return node.name
    if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
        return node.targets[0].id
    return None


def lifted(src: Path) -> dict[str, object]:
    """remotion_comps.py's own definitions of the names in LIFTED, with SRC at `src` and nothing else of the module.
    Its annotations are compiled as strings, so the types they name are not needed here."""
    tree = ast.parse(COMPS.read_text(encoding="utf-8"), filename=str(COMPS))
    body = [n for n in tree.body if lifted_name(n) in LIFTED]
    namespace: dict[str, object] = {"__name__": "comp_imports_test", "re": re, "os": os, "SRC": src}
    code = compile(ast.Module(body=body, type_ignores=[]), str(COMPS), "exec",
                   flags=__future__.annotations.compiler_flag, dont_inherit=True)
    exec(code, namespace)
    return namespace


def stand_in_src(tmp_path: Path) -> Path:
    """A made-up src/ with the files the imports here name: y.tsx, side.ts and dir/index.ts."""
    src = tmp_path / "src"
    (src / "dir").mkdir(parents=True)
    for name in ("y.tsx", "side.ts", "dir/index.ts"):
        (src / name).write_text("export const X = 1;\n", encoding="utf-8")
    return src


def imports_of(namespace: dict[str, object], imports_text: str) -> list[dict[str, object]]:
    """parse_root's imports for a Root.tsx made of `imports_text` and an empty RemotionRoot."""
    parse_root = namespace["parse_root"]
    assert callable(parse_root)
    out = parse_root(imports_text + ROOT_BODY)
    assert isinstance(out, tuple) and len(out) == 2 and out[1] == [], out
    imports = out[0]
    assert isinstance(imports, list)
    return imports


def stops(namespace: dict[str, object], imports_text: str) -> str:
    """The exception parse_root stops with on this Root.tsx, as `Name: message`."""
    try:
        imports_of(namespace, imports_text)
    except Exception as e:                  # any: which one it is, is the answer
        return f"{type(e).__name__}: {e}"
    raise AssertionError(f"parse_root read {imports_text!r} as an import")


def graph_of(namespace: dict[str, object]) -> dict[str, object]:
    """build_graph over the stand-in src/: {file: the src/ files it imports}."""
    build_graph = namespace["build_graph"]
    assert callable(build_graph)
    graph = build_graph()
    assert isinstance(graph, dict)
    return graph


def moved(imp: dict[str, object], by: int, after: int) -> dict[str, object]:
    """`imp` with each offset past `after` moved back `by` characters."""
    return {k: v - by if k in ("start", "end", "first") and isinstance(v, int) and v > after else v for k, v in imp.items()}


def test_an_import_without_a_space_reads_like_the_one_with_it(tmp_path: Path) -> None:
    namespace = lifted(stand_in_src(tmp_path))
    for tight, spaced in PAIRS:
        want = imports_of(namespace, HEAD + spaced + TAIL)
        got = imports_of(namespace, HEAD + tight + TAIL)
        assert got == [moved(imp, len(spaced) - len(tight), len(HEAD)) for imp in want], tight
        assert got[0]["start"] == len(HEAD) and got[0]["end"] == len(HEAD + tight) + 1, tight


def test_imports_with_the_spaces_read_as_before(tmp_path: Path) -> None:
    namespace = lifted(stand_in_src(tmp_path))
    statements = ["import React from 'react';\n", "import {Composition} from \"remotion\"\n",
                  "import * as N from './y';\n", "import type {T} from './y';\n",
                  "import Y, {type Z, A as B} from './y';\n", "import {\n  C,\n  D,\n} from './dir';\n",
                  "import './side';\n"]
    reads = [("react", ["React"], None), ("remotion", ["Composition"], None), ("./y", ["N"], "y.tsx"),
             ("./y", ["T"], "y.tsx"), ("./y", ["Z", "B", "Y"], "y.tsx"), ("./dir", ["C", "D"], "dir/index.ts"),
             ("./side", [], "side.ts")]
    text = HEAD + "".join(statements)
    want: list[dict[str, object]] = []
    for n, (statement, (spec, names, file)) in enumerate(zip(statements, reads)):
        start = len(HEAD + "".join(statements[:n]))
        want.append({"start": start, "end": start + len(statement), "first": 0 if n == 0 else start, "spec": spec,
                     "locals": names, "file": file})
    assert imports_of(namespace, text) == want


def test_a_line_that_only_starts_with_the_letters_import_still_stops(tmp_path: Path) -> None:
    namespace = lifted(stand_in_src(tmp_path))
    assert stops(namespace, "importX from './y';\n") == "AssertionError: "
    assert stops(namespace, "import from './y';\n") == "AssertionError: "
    assert stops(namespace, "importantThing();\nimport Y from './y';\n") == "AssertionError: "
    assert stops(namespace, "importantThing();\n") == "Abort: Root.tsx: unterminated import at line 1"


def test_an_import_without_a_space_is_an_edge_of_the_graph(tmp_path: Path) -> None:
    src = stand_in_src(tmp_path)
    for n, (tight, spaced) in enumerate(EDGE_PAIRS):
        (src / f"tight{n}.ts").write_text(tight + "\nexport const A = 1;\n", encoding="utf-8")
        (src / f"spaced{n}.ts").write_text(spaced + "\nexport const A = 1;\n", encoding="utf-8")
    graph = graph_of(lifted(src))
    for n, (tight, spaced) in enumerate(EDGE_PAIRS):
        assert graph[f"spaced{n}.ts"] == ["y.tsx"], spaced
        assert graph[f"tight{n}.ts"] == ["y.tsx"], tight


def test_the_edges_written_with_spaces_stay(tmp_path: Path) -> None:
    src = stand_in_src(tmp_path)
    (src / "comp.tsx").write_text("import React from 'react';\nimport {A} from './y';\nexport * from './dir';\n"
                                  "const s = require('./side');\nconst later = () => import(\"./dir/index\");\n"
                                  "import type {T} from '../outside';\n", encoding="utf-8")
    # master reads `import './side'` inside this comment, not the first import's text: that one is kept too
    (src / "note.ts").write_text("// import{x}from'./y, then import './side'\nexport const B = 2;\n", encoding="utf-8")
    graph = graph_of(lifted(src))
    assert graph["comp.tsx"] == ["dir/index.ts", "side.ts", "y.tsx"]
    assert graph["note.ts"] == ["side.ts"]
    assert graph["y.tsx"] == graph["side.ts"] == graph["dir/index.ts"] == []
