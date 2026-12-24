"""Pins where batch_graph.py looks for a batch's intake artifacts (media_paths), and what the `register` node writes of
those paths into batches.json (Mike's order D3-1, roadmap D3): the same before and after that code is cut into a module.

Every folder is in pytest's temp folder (fake_batch.py), and nothing here has to exist: a path is only worked out. The
register node's other endings are pinned in test_batch_registry_and_lanes.py, and the prompts that name these paths in
test_batch_agent_prompts.py.

Run: python -m pytest -q -p no:cacheprovider video-creation/livestream-repurpose/graph/test_batch_paths.py
"""
from __future__ import annotations

import json
from collections.abc import Generator
from pathlib import Path

import pytest

import batch_graph as bg
from fake_batch import FakeBatch, fake_batch, one_step, untimed


@pytest.fixture(name="batch")
def made_up_batch(tmp_path: Path) -> Generator[FakeBatch]:
    with fake_batch(tmp_path) as batch:
        yield batch


def expected(media_dir: Path, name: str, vertical: Path, tdir: Path) -> dict[str, object]:
    """Everything media_paths says, from the four things that differ. `name`: the media folder's."""
    stem = f"{name} LOW BPS VERTICAL"
    return {"media_dir": media_dir, "name": name, "vertical": vertical, "tdir": tdir,
            "plain": tdir / f"{stem}_plain.txt", "chunks": tdir / f"{stem}_chunks_90s.txt",
            "words": tdir / f"{stem}_words.txt", "words_json": tdir / f"{stem}.json",
            "meta": media_dir / "longform-meta.json"}


def in_root(batch: FakeBatch, values: dict[str, str]) -> dict[str, object]:
    """The values with `<root>` in them filled in: the parameters are written before there is a temp folder."""
    return {key: value.replace("<root>", str(batch.root)) for key, value in values.items()}


# ── from the media folder ───────────────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize(("given", "folder"), [
    ({}, "<root>/media/kaspa"),
    ({"source": "<root>/recordings/Kaspa Night/raw.mkv"}, "<root>/recordings/Kaspa Night"),
    ({"source": "<root>/recordings/Kaspa Night/raw.mkv", "media_dir": ""}, "<root>/recordings/Kaspa Night"),
    ({"source": "<root>/recordings/Kaspa Night/raw.mkv", "media_dir": "<root>/moved/Kaspa Day"}, "<root>/moved/Kaspa Day"),
    ({"media_dir": "<root>/moved/Kaspa Day"}, "<root>/moved/Kaspa Day")])
@pytest.mark.parametrize("entry", [None, {}, {"source_media": "", "transcripts_dir": None}])
def test_the_media_folders_name_is_the_name_of_every_artifact(batch: FakeBatch, given: dict[str, str], folder: str,
                                                              entry: dict[str, object] | None) -> None:
    if entry is not None:
        batch.put(batch.registry, {"batches": [{"batch": "kaspa", **entry}]})
    media_dir = Path(folder.replace("<root>", str(batch.root)))
    stem = f"{media_dir.name} LOW BPS VERTICAL"
    assert bg.media_paths(batch.state(**in_root(batch, given))) == expected(
        media_dir, media_dir.name, media_dir / f"{stem}.mp4", batch.root / "transcripts" / stem)


def test_a_media_folder_without_a_drive_stays_so_and_only_the_video_is_looked_for_in_the_repo(batch: FakeBatch) -> None:
    media_dir, stem = Path("recordings/Kaspa Night"), "Kaspa Night LOW BPS VERTICAL"
    said = expected(media_dir, "Kaspa Night", batch.root / media_dir / f"{stem}.mp4", batch.root / "transcripts" / stem)
    assert bg.media_paths(batch.state(media_dir=str(media_dir))) == said
    assert bg.media_paths(batch.state(source="recordings/Kaspa Night/raw.mkv")) == said


# ── from the registry entry ─────────────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize("start", ["", "<root>/", "<root>/../elsewhere/"])
def test_the_entry_says_where_the_video_and_the_transcripts_are(batch: FakeBatch, start: str) -> None:
    entry = in_root(batch, {"source_media": f"{start}videos/night.mp4", "transcripts_dir": f"{start}texts/night"})
    batch.put(batch.registry, {"batches": [{"batch": "nvidia", "source_media": "not/ours.mp4"},
                                           {"batch": "kaspa", **entry}]})
    folder = batch.root if start == "" else Path(start.replace("<root>", str(batch.root)))
    media_dir = batch.root / "recordings" / "Kaspa Night"
    # the file names still come from the media folder, not from the folder the entry names
    assert bg.media_paths(batch.state(source=str(media_dir / "raw.mkv"))) == expected(
        media_dir, "Kaspa Night", folder / "videos" / "night.mp4", folder / "texts" / "night")


def test_an_entry_with_only_one_of_the_two_leaves_the_other_to_the_media_folder(batch: FakeBatch) -> None:
    media_dir, stem = batch.root / "media" / "kaspa", "kaspa LOW BPS VERTICAL"
    for entry, vertical, tdir in (
            ({"source_media": "night.mp4"}, batch.root / "night.mp4", batch.root / "transcripts" / stem),
            ({"transcripts_dir": "texts"}, media_dir / f"{stem}.mp4", batch.root / "texts")):
        batch.put(batch.registry, {"batches": [{"batch": "kaspa", **entry}]})
        assert bg.media_paths(batch.state()) == expected(media_dir, "kaspa", vertical, tdir)


# ── what the register node writes of them ───────────────────────────────────────────────────────────────────────────
def test_a_recording_outside_the_repo_is_registered_by_its_way_there(
        batch: FakeBatch, capsys: pytest.CaptureFixture[str]) -> None:
    batch.put(batch.registry, {"batches": []})
    source = batch.root.parent / "other disk" / "Kaspa Night" / "raw.mkv"
    detail = "batches.json entry created"
    assert untimed(bg.register(batch.state(source=str(source)))) == one_step("register", "ran", detail)
    assert capsys.readouterr().out == f"[batch] register: ran — {detail}\n"
    entry, = json.loads(batch.registry.read_text(encoding="utf-8"))["batches"]
    stem = "Kaspa Night LOW BPS VERTICAL"
    assert {key: entry[key] for key in ("source_media", "transcript_plain", "transcripts_dir", "date", "note")} == {
        "source_media": f"../other disk/Kaspa Night/{stem}.mp4", "transcript_plain": f"transcripts/{stem}/{stem}_plain.txt",
        "transcripts_dir": f"transcripts/{stem}", "date": "2026-12-23",
        "note": "registered by the batch orchestrator 2026-12-23"}
