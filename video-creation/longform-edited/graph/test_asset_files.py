"""Pins which files on the disk the longform graph takes for one asset of a cover plan, while longform_graph.py is split into one
module per stage (Mike's order D3-1, roadmap D3): the names that belong to an id, the types each kind of asset may have, and
their order. The assets node builds what has no file, verify_assets checks the files, and the vertical cut asks the same of
its own folder.

The files are made up, in pytest's temp folder.

Run: python -m pytest -q -p no:cacheprovider video-creation/longform-edited/graph/test_asset_files.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import pytest

GRAPH = Path(__file__).resolve().parent
sys.path.insert(0, str(GRAPH))
import longform_graph as G  # noqa: E402
from asset_samples import put  # noqa: E402

FILMS = ["BR-1.mov", "BR-1.mp4", "BR-1.webm"]
PICTURES = ["BR-1.jpeg", "BR-1.jpg", "BR-1.png", "BR-1.webp"]
NEITHER = ["BR-1.gif", "BR-1.html", "BR-1.md", "BR-1.mkv", "BR-1.svg", "BR-1", "BR-1.mp4.part"]


def found(project: Path, kind: str = "envato", ident: str = "BR-1", folder: str = "vid", base: Path | None = None) -> list[str]:
    """The files of one asset, by their place in the project."""
    files = G.asset_files(project, {"id": ident, "kind": kind, "folder": folder, "spec": ""}, base=base)
    return [path.relative_to(project).as_posix() for path in files]


@pytest.mark.parametrize(("kind", "types"), [
    ("envato", FILMS), ("clip-insert", FILMS), ("whiteboard", FILMS), ("receipt", FILMS + PICTURES), ("chatgpt", FILMS + PICTURES),
    ("chart", PICTURES), ("diagram", PICTURES), ("title", PICTURES), ("card", PICTURES), ("a new kind", PICTURES)])
def test_the_types_of_each_kind(tmp_path: Path, kind: str, types: list[str]) -> None:
    for name in FILMS + PICTURES + NEITHER:
        put(tmp_path, f"vid/{name}")
    assert found(tmp_path, kind) == [f"assets/vid/{name}" for name in sorted(types)]


@pytest.mark.parametrize(("name", "belongs"), [
    ("BR-1.mp4", True), ("BR-1-fog.mp4", True), ("BR-1_fog.mp4", True), ("BR-1-.mp4", True), ("BR-1-fog.mid.mp4", True),
    ("BR-1.MP4", True), ("BR-1-fog.Mov", True),
    ("BR-10.mp4", False), ("BR-10-fog.mp4", False), ("BR-1 fog.mp4", False), ("BR-1.fog.mp4", False), ("br-1.mp4", False),
    ("X-BR-1.mp4", False), ("BR.mp4", False)])
def test_the_names_of_an_id(tmp_path: Path, name: str, belongs: bool) -> None:
    put(tmp_path, f"vid/{name}")
    assert found(tmp_path) == ([f"assets/vid/{name}"] if belongs else [])


def test_the_files_come_in_the_order_of_their_names(tmp_path: Path) -> None:
    for name in ("BR-1_c.mp4", "BR-1.mp4", "BR-1-b.mov", "BR-1-a.webm", "BR-1-10.mp4", "BR-1-9.mp4"):
        put(tmp_path, f"vid/{name}")
    assert found(tmp_path) == [f"assets/vid/BR-1{end}" for end in ("-10.mp4", "-9.mp4", "-a.webm", "-b.mov", ".mp4", "_c.mp4")]


def test_a_folder_with_a_files_name_is_no_file(tmp_path: Path) -> None:
    put(tmp_path, "vid/BR-1.mp4/BR-1.mp4")
    assert found(tmp_path) == []


def test_only_the_folder_of_the_asset_is_looked_in(tmp_path: Path) -> None:
    for name in ("img/BR-1.mp4", "vid/old/BR-1.mp4", "BR-1.mp4"):
        put(tmp_path, name)
    put(tmp_path / "assets", "vid/BR-1.mp4")
    assert found(tmp_path) == []       # there is no assets/vid with a file of it
    assert found(tmp_path, folder="img") == ["assets/img/BR-1.mp4"]


def test_no_folder_is_no_file(tmp_path: Path) -> None:
    assert found(tmp_path) == []
    put(tmp_path, "vid")               # a file with the folder's name
    assert found(tmp_path) == []


def test_another_root(tmp_path: Path) -> None:
    """The vertical cut's files are in assets/vertical/, and only they count there."""
    put(tmp_path, "vid/BR-1.mp4")
    root = tmp_path / "assets" / "vertical"
    assert found(tmp_path, base=root) == []
    put(tmp_path, "vertical/vid/BR-1-tall.mp4")
    assert found(tmp_path, base=root) == ["assets/vertical/vid/BR-1-tall.mp4"]
    assert found(tmp_path) == ["assets/vid/BR-1.mp4"]


def test_an_asset_needs_no_text(tmp_path: Path) -> None:
    """The card pauses look for a clip insert with these three keys only."""
    path = put(tmp_path, "clip-inserts/CLIP-1-judge.mp4")
    assert G.asset_files(tmp_path, {"id": "CLIP-1", "kind": "clip-insert", "folder": "clip-inserts"}) == [path]
