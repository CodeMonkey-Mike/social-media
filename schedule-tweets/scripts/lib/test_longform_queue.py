"""Tests for longform_queue.record_longform_post (order D1-8, ticket T11, 2026-12-21) on a made-up longs.json in a temp
folder (LONGS_JSON patched): a written file is never reported as a failed write.

Run: python -m pytest -q -p no:cacheprovider schedule-tweets/scripts/lib/test_longform_queue.py
"""
import json
from pathlib import Path
from unittest.mock import patch

import longform_queue

URL = "https://rumble.com/v6demo-a-made-up-long.html"


def made_up_longs(folder: Path) -> Path:
    path = folder / "longs.json"
    path.write_text(json.dumps({"longs": [{"title": "A made-up long", "platforms": {
        "rumble": {"status": "pending", "url": None}, "bitchute": {"status": "pending", "url": None}}}]},
        indent=2) + "\n", encoding="utf-8")
    return path


def rumble_row(path: Path) -> dict[str, object]:
    return json.loads(path.read_text(encoding="utf-8"))["longs"][0]["platforms"]["rumble"]


class Console:
    """Stands in for print. With `cant_encode`, the success line raises as a console that can't encode it would."""

    def __init__(self, cant_encode: bool):
        self.cant_encode = cant_encode
        self.lines: list[str] = []

    def __call__(self, *args: object, **_kwargs: object) -> None:
        line = " ".join(str(a) for a in args)
        self.lines.append(line)
        if self.cant_encode and line.startswith("longs.json updated"):
            raise UnicodeEncodeError("charmap", line, line.index("\u2713"), line.index("\u2713") + 1,
                                     "character maps to <undefined>")


def record(path: Path, console: Console) -> bool | BaseException:
    """record_longform_post's answer for a rumble URL, or the exception it let out."""
    with patch.object(longform_queue, "LONGS_JSON", path), patch.object(longform_queue, "print", console, create=True):
        try:
            return longform_queue.record_longform_post("rumble", "A made-up long", URL)
        except UnicodeEncodeError as e:
            return e


def test_a_print_error_after_the_write_is_never_reported_as_a_failed_write(tmp_path: Path) -> None:
    path = made_up_longs(tmp_path)
    console = Console(cant_encode=True)
    answer = record(path, console)
    assert not any("write failed" in line for line in console.lines), console.lines
    assert answer is not False
    assert isinstance(answer, UnicodeEncodeError)       # the print's own error leaves the function, as it is
    assert (rumble_row(path)["status"], rumble_row(path)["url"]) == ("posted", URL)


def test_a_written_file_is_reported_written(tmp_path: Path) -> None:
    path = made_up_longs(tmp_path)
    console = Console(cant_encode=False)
    assert record(path, console) is True
    assert console.lines == ["longs.json updated \u2713 (rumble -> posted)"]
    assert (rumble_row(path)["status"], rumble_row(path)["url"]) == ("posted", URL)


def test_a_write_that_fails_is_still_reported_failed(tmp_path: Path) -> None:
    path = tmp_path / "longs.json"
    path.write_text("{not json", encoding="utf-8")
    console = Console(cant_encode=False)
    assert record(path, console) is False
    assert len(console.lines) == 1 and console.lines[0].startswith("WARNING: longs.json write failed")
