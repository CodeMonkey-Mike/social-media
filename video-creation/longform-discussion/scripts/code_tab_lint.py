"""code_tab_lint.py: does every line a code tab cites still hold the text the tab says it does (cut out of discussion.py,
order D3-1, ticket T19, 2026-12-24).

Two users: discussion_lint.py, for each `code` tab it meets, and discussion.py's `tabs --check`.
"""
from pathlib import Path
from typing import Any

from discussion_types import Json

REPO = Path(__file__).resolve().parents[3]   # the repo root: a code tab's `path` is relative to it


def code_url(path: str, line: int) -> str:
    """VS Code's own link format (the `vscode://` handler it registers on install): opens the file at that line."""
    return f"vscode://file/{(REPO / path).as_posix()}:{line}"


def cited_lines(t: Json) -> list[tuple[str, Any, Any]]:
    """[(path, line, text)]: the tab's own line, then its `anchors`. An anchor without a path is in the tab's file."""
    return [(t["path"], t["line"], t["anchor"])] + [(a.get("path") or t["path"], a.get("line"), a.get("text")) for a in t.get("anchors", [])]


def file_lines(path: str) -> list[str] | None:
    """The file as it is on disk now, or None when it isn't there."""
    f = REPO / path
    return f.read_text(encoding="utf-8", errors="replace").splitlines() if f.is_file() else None


def lint_cited_line(path: str, line: Any, text: Any, rows: list[str] | None, w: str) -> list[str]:
    """`text` must be on that line of `rows`, the file's lines. If it isn't, the message says where it is now."""
    if rows is None:
        return [f"{w}: no file {path}"]
    if not 1 <= int(line) <= len(rows) or text not in rows[int(line) - 1]:
        now = [i + 1 for i, x in enumerate(rows) if text in x]
        return [f"{w}: '{text}' is not on line {line} of {path} " + (f"(it is on line {now[0]} now)" if now else "(it is not in the file)")]
    return []


def lint_anchors(t: Json, w: str) -> list[str]:
    """Every line the tab cites, against the files as they are now. Each file is read once."""
    errs: list[str] = []
    files: dict[str, list[str] | None] = {}
    for path, line, text in cited_lines(t):
        if not (line and text):
            errs.append(f"{w}: an anchor needs line + text")
            continue
        if path not in files:
            files[path] = file_lines(path)
        errs += lint_cited_line(path, line, text, files[path], w)
    return errs


def lint_code_tab(t: Json, w: str) -> list[str]:
    """A line number is true only until the next edit of that file, so every line a code tab cites is re-read on each render
    and each `tabs --check`: `anchor` must be on `line`, and each `anchors[]` text ({line, text, path?}) on its own line."""
    errs = [f"{w}: code tab without {k}" for k in ("path", "line", "anchor") if not t.get(k)]
    if errs:
        return errs
    errs = lint_anchors(t, w)
    if t.get("end") and int(t["end"]) < int(t["line"]):
        errs.append(f"{w}: end is before line")
    if not errs and t.get("url") != code_url(t["path"], int(t["line"])):
        errs.append(f"{w}: url must be {code_url(t['path'], int(t['line']))}")
    return errs
