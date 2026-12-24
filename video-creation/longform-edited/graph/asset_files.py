"""asset_files.py: finds the files on the disk that belong to one asset of a cover plan."""
from collections.abc import Container
from pathlib import Path
from typing import Any, Optional

VIDEO_EXT = (".mp4", ".mov", ".webm")
IMAGE_EXT = (".png", ".jpg", ".jpeg", ".webp")
# the types a kind of asset may have; a kind that is not here is pictures only
EXT_OF_KIND = {
    "envato": VIDEO_EXT, "clip-insert": VIDEO_EXT, "whiteboard": VIDEO_EXT, "receipt": VIDEO_EXT + IMAGE_EXT,
    # a ChatGPT still may also carry its MOTION version (Higgsfield/Seedance image-to-video, e.g. IMG-5-<slug>-slowmo.mp4,
    # Mike 2026-10-16): it belongs to the same id, so it is claimed (and audio/duplicate-checked) instead of an orphan
    "chatgpt": VIDEO_EXT + IMAGE_EXT,
}


def _belongs(f: Path, ident: str, exts: Container[str]) -> bool:
    """Whether the file is one of the id's, by its name."""
    if f.suffix.lower() not in exts:
        return False
    return f.stem == ident or f.stem.startswith(ident + "-") or f.stem.startswith(ident + "_")


def asset_files(proj: Path, e: dict[str, Any], base: Optional[Path] = None) -> list[Path]:
    """Files on disk for one expectation: <folder>/<id>.<ext> or <folder>/<id>-*.<ext> (states, slugs).
    `base` overrides the asset root (the vertical lane reads assets/vertical/)."""
    d = (base or (proj / "assets")) / e["folder"]
    if not d.is_dir():
        return []
    exts = EXT_OF_KIND.get(e["kind"], IMAGE_EXT)
    return [f for f in sorted(d.iterdir()) if f.is_file() and _belongs(f, e["id"], exts)]
