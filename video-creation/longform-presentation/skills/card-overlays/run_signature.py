"""run_signature.py: what a run's clip was made from, kept beside it as runs/<id>.json, so that an unchanged run is not
rendered again. A part of cover_runs.py. A file an earlier build left must still compare equal: a change to what is written
here renders every run of every video again."""
import json
from pathlib import Path

import card_files
from card_overlays_types import Run
from chart_clip import newest_change

Signature = dict[str, int | list[int] | list[list[str | int]]]


def signature(run: Run, dirs: list[Path], size: tuple[int, int], fps: int, crf: int) -> Signature:
    srcs: list[list[str | int]] = []
    for s in run["segments"]:
        src = card_files.card_file(dirs, s)
        assert src is not None
        st = src.stat()
        srcs.append([card_files.label(s), s["frames"], str(src), st.st_size,
                     int(newest_change(src)) if src.suffix == ".html" else int(st.st_mtime)])
    return {"v": 2, "frames": run["frames"], "fps": fps, "size": [*size], "crf": crf, "segments": srcs}


def is_unchanged(clip: Path, now: Signature) -> bool:
    """Whether the clip is there and was made from exactly this."""
    kept = clip.with_suffix(".json")
    return clip.is_file() and kept.is_file() and json.loads(kept.read_text(encoding="utf-8")) == now


def keep(clip: Path, now: Signature) -> None:
    clip.with_suffix(".json").write_text(json.dumps(now), encoding="utf-8")
