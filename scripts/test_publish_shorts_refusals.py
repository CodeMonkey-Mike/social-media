"""Pins what stops scripts/publish-shorts.py (Mike's order D3-2, roadmap D3): each refusal's words and exit, what was said
before it, which of two faults it tells of, and that nothing was copied or written. The same before and after its main is
split.

The batch is test_publish_shorts.py's, and so is the rule: the script is loaded with everything it reaches replaced, and
never run.

Run: python -m pytest -q -p no:cacheprovider scripts/test_publish_shorts_refusals.py
"""
from __future__ import annotations

import json
import shutil
from pathlib import Path
from typing import NoReturn

import pytest

from test_publish_shorts import USAGE, WORDS, FakeShorts, Run, fake_shorts, staging_lines, with_two_renders

DASH = "ERROR: em/en dash in publish-meta.json entry 'etf' (persona hard rule) — fix the meta before publishing"
GAP = "ERROR: publish-meta.json entry 'etf' missing hook/caption/tags (meta entries must be complete)"


@pytest.fixture(name="shorts")
def made_up_batch(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> FakeShorts:
    return fake_shorts(tmp_path, monkeypatch, capsys)


@pytest.fixture(name="ready")
def made_up_batch_with_two_renders(shorts: FakeShorts) -> FakeShorts:
    return with_two_renders(shorts)


# ── its options and its renders ───────────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize(("argv", "error"), [
    ((), "the following arguments are required: batch"), (("kaspa", "--force"), "unrecognized arguments: --force")])
def test_an_option_argparse_refuses(shorts: FakeShorts, argv: tuple[str, ...], error: str) -> None:
    assert shorts.call(*argv) == Run("", 2, f"{USAGE}publish-shorts.py: error: {error}\n")


def test_it_looks_for_the_remotion_repo_with_an_out_root_too(ready: FakeShorts, monkeypatch: pytest.MonkeyPatch) -> None:
    def missing() -> NoReturn:
        raise RuntimeError("no Remotion repo")

    monkeypatch.setattr(ready.script, "remotion_dir", missing)
    with pytest.raises(RuntimeError, match="no Remotion repo"):
        ready.run()


def test_no_render_folder(shorts: FakeShorts) -> None:
    """Told of before the meta file, which is no JSON either."""
    shorts.put(shorts.batch / "publish-meta.json", b"not JSON")
    before = shorts.contents()
    assert shorts.run() == Run("", f"ERROR: render folder not found: {shorts.renders}")
    assert shorts.contents() == before


def test_a_render_folder_without_a_finished_render(shorts: FakeShorts) -> None:
    shorts.render("_draft-1-halving.mp4", "1-halving.mov", "again/1-halving.mp4")
    before = shorts.contents()
    assert shorts.run() == Run("", f"ERROR: no .mp4 files in {shorts.renders}")
    assert shorts.contents() == before


@pytest.mark.parametrize(("slugs", "wanted"), [("zebra, ape", "['ape', 'zebra']"), (" , ", "[]"), ("1-halving", "['1-halving']")])
def test_only_slugs_without_a_render(ready: FakeShorts, slugs: str, wanted: str) -> None:
    """Told of before the meta file, which is no JSON either."""
    ready.put(ready.batch / "publish-meta.json", b"not JSON")
    before = ready.contents()
    assert ready.run("--only-slugs", slugs) == Run(
        "", f"ERROR: --only-slugs matched no render in {ready.renders}; wanted: {wanted}")
    assert ready.contents() == before


# ── the meta file ─────────────────────────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize(("clip", "error"), [
    ({"hook": "no slug"}, "ERROR: publish-meta.json clip without a slug"),
    ({"slug": "", **WORDS}, "ERROR: publish-meta.json clip without a slug"),
    ({"slug": "etf", **WORDS, "caption": "up — #kaspa"}, DASH), ({"slug": "etf", **WORDS, "tags": ["2024–25"]}, DASH),
    ({"slug": "etf", **WORDS, "hook": "", "caption": "up #kaspa"}, "ERROR: hashtag in publish-meta.json caption for 'etf' — "
     "captions are stored HASHTAG-FREE; tags[] is the source of truth"),
    ({"slug": "etf", **WORDS, "hook": ""}, GAP), ({"slug": "etf", "hook": "A hook", "tags": ["btc"]}, GAP),
    ({"slug": "etf", **WORDS, "tags": []}, GAP)])
def test_a_meta_file_it_refuses(ready: FakeShorts, clip: dict[str, object], error: str) -> None:
    ready.put(ready.batch / "publish-meta.json", {"clips": [{"slug": "halving", **WORDS}, clip]})
    before = ready.contents()
    assert ready.run() == Run("", error)
    assert ready.contents() == before


def test_a_meta_file_that_is_no_json(ready: FakeShorts) -> None:
    """After what --only-slugs left out is said, and before the queue is read: here there is none."""
    ready.put(ready.batch / "publish-meta.json", b"not JSON")
    ready.queue.unlink()
    assert ready.run("--only-slugs", "etf") == Run(
        "  HELD   : 1 render(s) present but NOT staged (not in --only-slugs): 1-halving.mp4\n",
        "ERROR: publish-meta.json is not valid JSON: Expecting value: line 1 column 1 (char 0)")


# ── the queue and the copies ──────────────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize(("data", "error"), [
    (None, FileNotFoundError), (b"not JSON", json.JSONDecodeError), ({"clips": []}, KeyError)])
def test_a_queue_file_it_cannot_use(ready: FakeShorts, data: object, error: type[Exception]) -> None:
    """Python's own error comes out, before a line is printed or a file copied."""
    ready.queue.unlink()
    if data is not None:
        ready.put(ready.queue, data)
    before = ready.contents()
    with pytest.raises(error):
        ready.run()
    assert (ready.capsys.readouterr().out, ready.contents()) == ("", before)


def test_a_copy_that_fails_leaves_the_queue_alone(ready: FakeShorts, monkeypatch: pytest.MonkeyPatch) -> None:
    copy2 = shutil.copy2

    def full_disk(source: Path, to: Path) -> None:
        if source.name == "2-etf.mp4":
            raise OSError("no space left")
        copy2(source, to)

    monkeypatch.setattr(shutil, "copy2", full_disk)
    before = ready.queue.read_bytes()
    with pytest.raises(OSError, match="no space left"):
        ready.run()
    assert ready.capsys.readouterr().out == ready.header(2) + staging_lines("halving", "1-halving.mp4", "The halving")
    assert ready.queue.read_bytes() == before
    assert [p.name for p in ready.staged.iterdir()] == ["1-halving.mp4"]
