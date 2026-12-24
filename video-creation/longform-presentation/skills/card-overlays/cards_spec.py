"""cards_spec.py: the spec card_overlays.py renders (overlays/cards.json, cards-v.json), written from the cover runs. A part
of cover_runs.py. The order of the keys is kept from build to build: the file is read by people and by other tools."""
import json
import sys
from collections.abc import Iterable, Iterator
from pathlib import Path
from typing import Any, Literal

from card_files import label
from card_overlays_types import CardEntry, Layout, Run

Edge = Literal["fade_in", "fade_out"]
# what this script writes itself; every other key of the old spec is kept, first and as it stood
OWN_KEYS = ("cards", "region", "deck", "spine", "out", "layout", "face_reframe")


# ── the edges of a run that are a hard cut (card_overlays.py's opt-in keys), in the order the rules are asked ───────────
def _video_edges(run: Run, video_frames: int) -> Iterator[Edge]:
    """A run on the video's first / last frame has no recording to fade from / to."""
    if run["f_in"] == 0:
        yield "fade_in"
    if run["f_in"] + run["frames"] >= video_frames:
        yield "fade_out"


def _face_edges(run: Run, face_windows: list[list[float]]) -> Iterator[Edge]:
    """A FACE scene (the OBS switch to the full-camera scene) right after or before a run: the recording under the run's
    fade is still the OTHER scene (the screen share), so a fade would ghost the slide and the webcam in for 0.3 s before
    the face cut (livestream-aws short QA, 2026-11-25). Meet it with a HARD CUT."""
    for a, b in face_windows:
        if 0 <= a - run["out"] < 0.5:
            yield "fade_out"
        if 0 <= run["in"] - b < 0.5:
            yield "fade_in"


def _insert_edges(run: Run, inserts: list[dict[str, Any]]) -> Iterator[Edge]:
    """Clips spliced into the spine (clip_insert.py): a cover meets them with a HARD CUT, no fade to the recording."""
    for ins in inserts:
        if abs(run["out"] - ins["at"]) < 0.05:
            yield "fade_out"
        if abs(run["in"] - (ins["at"] + ins["dur"])) < 0.05:
            yield "fade_in"


def hard_cuts(run: Run, video_frames: int, face_windows: list[list[float]], inserts: list[dict[str, Any]]) -> Iterator[Edge]:
    yield from _video_edges(run, video_frames)
    yield from _face_edges(run, face_windows)
    yield from _insert_edges(run, inserts)


# ── the cards ────────────────────────────────────────────────────────────────────────────────────────────────────────
def run_card(run: Run, lines: list[dict[str, Any]], runs_folder: str, cuts: Iterable[Edge]) -> CardEntry:
    """The run as one `kind: clip` card. `lines`: cues.json's, for the words it covers."""
    by_n = {r["n"]: r for r in lines}
    first, last = by_n[run["lines"][0]], by_n[run["lines"][-1]]
    say = first["heard"][:70] + (" ... " + last["heard"][-50:] if last is not first else "")
    entry: CardEntry = {"id": run["id"], "in": run["in"], "out": run["out"], "say": say, "kind": "clip", "src": f"{runs_folder}/{run['id']}.mp4", "cover_cards": [label(s) for s in run["segments"]]}
    for edge in cuts:
        entry[edge] = False
    return entry


def other_cards(old_spec: dict[str, Any], runs: list[CardEntry]) -> list[dict[str, Any]]:
    """The cards of the old spec that are no cover runs: they are kept. One that overlaps a run stops the build."""
    others = [c for c in old_spec.get("cards", []) if not str(c.get("id", "")).startswith("run-")]
    for c in others:
        if any(c["in"] < r["out"] and r["in"] < c["out"] for r in runs):
            sys.exit(f"cards.json card {c['id']} ({c['in']}-{c['out']}) overlaps a cover run: move it or drop it")
    return others


# ── the file ─────────────────────────────────────────────────────────────────────────────────────────────────────────
def from_overlays(path: Path, proj: Path) -> str:
    """A path as a spec writes it: relative to the project's overlays/, or whole when it is outside the project."""
    try:
        return str(Path("..") / path.relative_to(proj)).replace("\\", "/")
    except ValueError:
        return str(path).replace("\\", "/")


def make_spec(old_spec: dict[str, Any], named: dict[str, str], layout: Layout | None, face_reframe: dict[str, Any] | None,
              cards: list[Any]) -> dict[str, Any]:
    """`named`: deck, spine and out. `layout`: the vertical frame, onto which card_overlays.py re-stacks the recording.
    `face_reframe`: the face scenes, the measured crop zoomed in the same encode."""
    spec = {k: v for k, v in old_spec.items() if k not in OWN_KEYS}
    spec.update(named)
    if layout:
        spec["layout"] = layout
    if face_reframe:
        spec["face_reframe"] = face_reframe
    spec["cards"] = sorted(cards, key=lambda c: c["in"])
    return spec


def write_spec(path: Path, spec: dict[str, Any]) -> None:
    path.write_text(json.dumps(spec, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
