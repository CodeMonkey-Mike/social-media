"""sound_files.py: finds the file of a sound on this computer: in the sound library by its name or its id, and a library
transition's own sound."""
from __future__ import annotations

from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
SFX_ROOT = REPO / "video-creation" / "assets" / "sfx"
TR_ROOT = REPO / "video-creation" / "assets" / "transitions"
# effects-library sound ids whose catalog file has another name (assets/effects/library.json -> assets/sfx)
SFX_ALIAS = {"punch-1-2023": "punch-1"}


def find_sfx(name: str) -> Path | None:
    for p in SFX_ROOT.rglob(name):
        if "_source" not in p.parts:
            return p
    return None


def find_by_id(sound_id: str) -> Path | None:
    """The file of a sound that is named by its id alone, the .wav before the .mp3."""
    stem = SFX_ALIAS.get(sound_id, sound_id)
    return find_sfx(stem + ".wav") or find_sfx(stem + ".mp3")


def find_transition_sfx(proj: Path, rel: str) -> Path | None:
    """A library transition's sound: the project's own copy first, then the transition library, then the assets folder."""
    for base in (proj / "assets", TR_ROOT, TR_ROOT.parent):
        cand = base / rel
        if cand.is_file():
            return cand
    return None
