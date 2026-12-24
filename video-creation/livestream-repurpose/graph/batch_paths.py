"""batch_paths.py: says where a batch's files are (cut from batch_graph.py, order D3-1).

Nothing here opens a file or looks for one: a path is worked out from the names of the batch and its shorts, and from the
folders it is given. Those are batch_graph.py's, as they are at the call: the checks point them into a temp folder, and a
copy in here would go past them (test_batch_graph_faked_names.py).
"""
from __future__ import annotations

from collections.abc import Mapping
from pathlib import Path
from typing import Any, NamedTuple

from livestream_types import ClipFiles, MediaPaths


class BatchFiles(NamedTuple):
    """The files and folders of a batch, but for the intake's (media_paths) and one short's (clip_files)."""
    folder: Path        # its folder in video-creation/shorts, with a folder for each short
    progress: Path      # progress.json: how far the batch and each short is
    clip_plan: Path     # the clip-strategist's
    tighten_plan: Path  # the tighten-strategist's
    publish_meta: Path  # the publish-meta-author's
    dashboard: Path     # the page Mike reviews the shorts on at a gate
    lane3_plan: Path    # the lane3-drafter's
    lane3_log: Path     # what its lane 3 process prints
    lane3_pid: Path     # that process's pid


def batch_files(batch: str, *, shorts: Path, logs: Path, lane3_out: Path) -> BatchFiles:
    folder = shorts / batch
    return BatchFiles(
        folder=folder, progress=folder / "progress.json", clip_plan=folder / "clip-plan.json",
        tighten_plan=folder / "tighten-plan.json", publish_meta=folder / "publish-meta.json",
        dashboard=folder / "dashboard.html", lane3_plan=lane3_out / f"{batch}-lane3-plan.json",
        lane3_log=logs / f"lane3-{batch}.log", lane3_pid=logs / f"lane3-{batch}.pid")


def clip_files(project: Path, progress: Path, slug: str) -> ClipFiles:
    """One short's files. `project`: the batch's folder. `progress`: the batch's progress.json."""
    folder = project / slug
    return ClipFiles(
        folder=folder, plan=folder / "BROLL-PLAN.md", worklist=folder / "broll-images.json",
        report=folder / "broll-visual-qa.md", rejected=folder / "_qa" / "rejected", marker=folder / ".building.pid",
        project=project, assets=project / "render-assets", progress=progress)


def media_paths(batch: str, entry: Mapping[str, Any] | None, given_dir: str | None, source: str | None, *,
                media: Path, transcripts: Path, root: Path) -> MediaPaths:
    """Derive every intake artifact path from the media folder (the folder name is the
    artifact name — the intake graph's own rule)."""
    media_dir = Path(given_dir or (Path(source).parent if source else media / batch))
    name = media_dir.name
    tdir = Path(entry["transcripts_dir"]) if entry and entry.get("transcripts_dir") else (
        transcripts / f"{name} LOW BPS VERTICAL")
    if not tdir.is_absolute():
        tdir = root / tdir
    vertical = Path(entry["source_media"]) if entry and entry.get("source_media") else (
        media_dir / f"{name} LOW BPS VERTICAL.mp4")
    if not vertical.is_absolute():
        vertical = root / vertical
    return {
        "media_dir": media_dir, "name": name, "vertical": vertical, "tdir": tdir,
        "plain": tdir / f"{name} LOW BPS VERTICAL_plain.txt",
        "chunks": tdir / f"{name} LOW BPS VERTICAL_chunks_90s.txt",
        "words": tdir / f"{name} LOW BPS VERTICAL_words.txt",
        "words_json": tdir / f"{name} LOW BPS VERTICAL.json",
        "meta": media_dir / "longform-meta.json",
    }
