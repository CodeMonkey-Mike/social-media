"""asset_reconcile.py: finds every place where a video's assets folder is not what its cover plan asks for.

asset_problems() gives them all in one list. The verify_assets node halts the video on it and shows the first ones, so the order
counts: ids without a file, files without an id, then the checks of one kind of asset after another, and visual-qa's verdicts
last. A film is measured only when its turn comes. A new kind of asset with a rule of its own is one more check in that row.
"""
import hashlib
import json
from collections.abc import Sequence, Set
from pathlib import Path
from typing import NamedTuple, Optional

from asset_expectations import Expectation, Row
from asset_files import IMAGE_EXT, VIDEO_EXT
from asset_folders import ASSET_FOLDERS
from media_probe import carries_audio, count_frames, probe_duration
from qa_verdicts import verdict_by_name
from whiteboard_beat import wb_window_frames

CLIP_TOLERANCE_S = 0.3
FRAME_TOLERANCE = 1


class Found(NamedTuple):
    """An asset the plan commits to, with its files on the disk."""
    expected: Expectation
    files: list[Path]


def claimed_files(found: Sequence[Found]) -> set[Path]:
    """Every file that belongs to an id."""
    return {f for _, files in found for f in files}


def _files_of(found: Sequence[Found], *kinds: str) -> list[tuple[Expectation, Path]]:
    """Each file of these kinds of asset, in the plan's order."""
    return [(e, f) for e, files in found if e["kind"] in kinds for f in files]


# ── ids without a file, files without an id ─────────────────────────────────────────────────────────────────────────
def _ids_without_a_file(found: Sequence[Found]) -> list[str]:
    return [f"{e['id']} has no file in assets/{e['folder']}/" for e, files in found if not files]


def _renderables(assets: Path) -> list[tuple[str, Path]]:
    """Every picture and film in the folders the plan's assets go in, each with its folder's name."""
    return [(sub, f) for sub in sorted(set(ASSET_FOLDERS.values())) if (assets / sub).is_dir()
            for f in sorted((assets / sub).iterdir()) if f.is_file() and f.suffix.lower() in VIDEO_EXT + IMAGE_EXT]


def _orphans(renderables: Sequence[tuple[str, Path]], claimed: Set[Path]) -> list[str]:
    return [f"orphan renderable not in the plan: assets/{sub}/{f.name}" for sub, f in renderables if f not in claimed]


# ── the b-roll ──────────────────────────────────────────────────────────────────────────────────────────────────────
def _content(f: Path) -> str:
    """The same text for two files only when they are the same byte for byte."""
    return hashlib.sha256(f.read_bytes()).hexdigest()


def _bad_broll(found: Sequence[Found]) -> list[str]:
    """The same picture or film twice, and a film with sound."""
    problems: list[str] = []
    seen: dict[str, str] = {}   # {content: the name of the last file with it}
    for _, f in _files_of(found, "envato", "chatgpt"):
        h = _content(f)
        if h in seen:
            problems.append(f"byte-duplicate b-roll: {f.name} == {seen[h]} (house rule #12)")
        seen[h] = f.name
        if f.suffix.lower() in VIDEO_EXT and carries_audio(f):
            problems.append(f"{f.name} still carries an audio stream (strip it: ffmpeg -c copy -an)")
    return problems


# ── the clip inserts ────────────────────────────────────────────────────────────────────────────────────────────────
def _bad_clip_insert(f: Path, want: Optional[float]) -> list[str]:
    """A silent clip isn't measured, and nor is one the plan gives no length. One of the wrong length is measured again, for the
    message."""
    if not carries_audio(f):
        return [f"{f.name} has NO audio stream (a clip insert plays with its own voice; recapture with capture_clip_insert.py)"]
    if want and abs((probe_duration(f) or 0) - want) > CLIP_TOLERANCE_S:
        return [f"{f.name} is {(probe_duration(f) or 0):.2f}s, the plan says {want:.2f}s"]
    return []


def _bad_clip_inserts(found: Sequence[Found], rows: Sequence[Row]) -> list[str]:
    # clip inserts are the opposite case: they MUST carry their own voice, at the planned length (skills/clip-inserts)
    want_len = {str(ci.get("id")): float(ci.get("seconds") or 0) for ci in rows}
    return [why for e, f in _files_of(found, "clip-insert") for why in _bad_clip_insert(f, want_len.get(e["id"]))]


# ── the whiteboard beats ────────────────────────────────────────────────────────────────────────────────────────────
def _bad_board_sound(name: str, sound: bool) -> list[str]:
    return [f"{name} carries an audio stream (whiteboard beats render with --no-audio)"] if sound else []


def _bad_board_length(name: str, got: Optional[int], row: Row) -> list[str]:
    want = wb_window_frames(row)
    if got is None or abs(got - want) > FRAME_TOLERANCE:
        return [f"{name} has {got} frames, its window is {want} ({float(row['tIn']):.2f}-{float(row['tOut']):.2f}s)"]
    return []


def _bad_whiteboard(e: Expectation, f: Path) -> list[str]:
    """Under another name nothing else of it is looked at."""
    # whiteboard beats: rendered silent (--no-audio; the draw-on SFX are post-mix rows), exactly the window's frames
    if f.name != f"{e['id']}.mp4":
        return [f"{f.name}: a whiteboard clip is assets/whiteboard/{e['id']}.mp4, nothing else"]
    return _bad_board_sound(f.name, carries_audio(f)) + _bad_board_length(f.name, count_frames(f), e["row"])


def _bad_whiteboards(found: Sequence[Found]) -> list[str]:
    return [why for e, f in _files_of(found, "whiteboard") for why in _bad_whiteboard(e, f)]


# ── visual-qa's verdicts ────────────────────────────────────────────────────────────────────────────────────────────
def _not_passed(files: Sequence[Path], verdict: dict[str, str]) -> list[str]:
    problems: list[str] = []
    for f in files:
        v = verdict.get(f.name) or verdict.get(f.stem)
        if v is None:
            problems.append(f"{f.name} was never opened by visual-qa")
        elif v != "PASS":
            problems.append(f"{f.name} visual-qa {v}")
    return problems


def _not_cleared(qa_p: Path, claimed: Set[Path]) -> list[str]:
    if not qa_p.is_file():
        return ["assets/VISUAL-QA.json missing (visual-qa never ran)"]
    return _not_passed(sorted(claimed), verdict_by_name(json.loads(qa_p.read_text(encoding="utf-8"))))


# ── the whole folder ────────────────────────────────────────────────────────────────────────────────────────────────
def asset_problems(assets: Path, found: Sequence[Found], clip_inserts: Sequence[Row]) -> list[str]:
    """Every problem of the `assets` folder, for the assets `found` in it and the plan's own rows of its clip inserts."""
    claimed = claimed_files(found)
    return [*_ids_without_a_file(found), *_orphans(_renderables(assets), claimed), *_bad_broll(found),
            *_bad_clip_inserts(found, clip_inserts), *_bad_whiteboards(found), *_not_cleared(assets / "VISUAL-QA.json", claimed)]
