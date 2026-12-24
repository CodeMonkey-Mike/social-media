"""json_on_disk.py: the form the evals' JSON has on disk (cut from clip_evals.py, order D3-1).

A .jsonl file holds one object per line and only ever grows: the record of Mike's verdicts is one. Any other file is
one object, replaced whole.

clip_evals.py says which file, when it calls. A path of the record's folder in here would go past the temp folder that
test_clip_evals.py sets, and into the real record (test_clip_evals_record_folder.py).
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path
from typing import Any

SCHEMA = 1               # the "v" in every line and file


def warn(msg: str) -> None:
    print(f"[clip-evals] WARNING: {msg}", file=sys.stderr, flush=True)


def write_json_atomic(path: Path, data: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8", newline="\n")
    os.replace(tmp, path)


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    if not path.is_file():
        return []
    out = []
    for i, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        raw = raw.strip()
        if not raw:
            continue
        try:
            out.append(json.loads(raw))
        except ValueError:
            warn(f"line {i} of {path.name} is not JSON, skipped")
    return out


def append_jsonl(path: Path, lines: list[dict[str, Any]]) -> None:
    """Append only. Nothing in this module rewrites or trims a .jsonl file."""
    if not lines:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    lead = ""
    if path.is_file() and path.stat().st_size:
        with open(path, "rb") as f:
            f.seek(-1, os.SEEK_END)
            if f.read(1) != b"\n":
                lead = "\n"          # a hand edit left no final newline: never glue two records together
    with open(path, "a", encoding="utf-8", newline="\n") as f:
        f.write(lead)
        for line in lines:
            f.write(json.dumps(line, ensure_ascii=False, separators=(",", ":")) + "\n")
