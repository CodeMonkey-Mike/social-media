"""correction_lists.py: loads the three correction lists build_captions.py works with (order D3-1, 2026-12-23).

Each list is a JSON data file beside this module: an `about` text and its `rows`, every row with a `why`. A row of the
wrong shape stops the script with the file, the row's number and what is wrong, instead of doing nothing in silence.
How to add a row: captions.md, "Adding a correction".
"""
import json
from collections.abc import Callable
from pathlib import Path


class RowError(ValueError):
    """What is wrong with one row."""


def read_rows(path: Path) -> list[object]:
    """The rows of one data file, as they stand in it."""
    try:
        data: object = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as error:
        raise SystemExit(f"{path}: not valid JSON: {error}") from None
    rows = data.get("rows") if isinstance(data, dict) else None
    if not isinstance(rows, list):
        raise SystemExit(f"{path}: no list of `rows`")
    return rows


def fields(row: object, *names: str) -> list[object]:
    """The row's values under `names`, in that order. A row has these keys and a `why`, and no others."""
    expected = {*names, "why"}
    if not isinstance(row, dict) or set(row) != expected:
        found = sorted(map(str, row)) if isinstance(row, dict) else type(row).__name__
        raise RowError(f"a row is an object with the keys {sorted(expected)}, this one has {found}")
    text(row["why"], "why")
    return [row[name] for name in names]


def text(value: object, name: str) -> str:
    if not isinstance(value, str):
        raise RowError(f"`{name}` is a text, not {value!r}")
    return value


def words(value: object, name: str) -> list[str]:
    if not isinstance(value, list) or not value:
        raise RowError(f"`{name}` is a list of one or more words, not {value!r}")
    return [text(word, name) for word in value]


def correction(row: object) -> tuple[str, str]:
    """One row of corrections.json: (regex, replacement)."""
    pattern, replace = fields(row, "pattern", "replace")
    return text(pattern, "pattern"), text(replace, "replace")


def phrase_correction(row: object) -> tuple[tuple[str, ...], list[str]]:
    """One row of phrase-corrections.json: (word cores to match, replacement words)."""
    match, replace = fields(row, "match", "replace")
    cores, new_words = tuple(words(match, "match")), words(replace, "replace")
    if len(new_words) > len(cores):
        raise RowError(f"`replace` has {len(new_words)} words for the {len(cores)} in `match`: the extra ones have no "
                       "timings and would be lost")
    return cores, new_words


def protected_double(row: object) -> tuple[str, ...]:
    """One row of protected-doubles.json: a run of word cores."""
    [match] = fields(row, "match")
    return tuple(words(match, "match"))


def load_list[Row](path: Path, check: Callable[[object], Row]) -> list[Row]:
    """The file's rows, each through `check`, in the file's order. Stops the script on the first row that is wrong."""
    checked: list[Row] = []
    for number, row in enumerate(read_rows(path), 1):
        try:
            checked.append(check(row))
        except RowError as error:
            raise SystemExit(f"{path}: row {number}: {error}") from None
    return checked
