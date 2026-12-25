"""fake_finish.py: a made-up batch the finish graph of Lane 2 has no complaint about: what finish_batch.py says in each
stage, the files it leaves, and the states the nodes get. For test_finish_graph.py and test_finish_checks.py only (order
D3-1): nothing else imports it.
"""
from __future__ import annotations

from collections.abc import Generator
from contextlib import contextmanager
from pathlib import Path
from typing import Any

from fake_shorts import FakeShorts, fake_shorts, node
from shorts_graph import build_finish_graph

FINAL, ETF_FINAL = "halving-2028/halving-2028-final.mp4", "etf/etf-final.mp4"
WORDS, ETF_WORDS = "halving-2028/whisper-words.json", "etf/whisper-words.json"
STAGED, ETF_STAGED = "render-assets/halving-2028.mp4", "render-assets/etf.mp4"

# ── what finish_batch.py prints ─────────────────────────────────────────────────────────────────────────────────────
FILLERS_SAID = """\
{"in_s": 42.0, "out_s": 40.812, "removed_s": 1.19, "removed_pct": 2.8, "cuts": [[3.1, 3.7], [20.2, 20.8]]}
FILLER n=1 slug=halving-2028 mode=cut removed=1.19 out=40.812
PROGRESS 50% clip 1/2
FILLER n=12 slug=etf mode=passthrough removed=0.00 out=21
PROGRESS 100% clip 2/2
LOG=C:\\Users\\Mike Smith\\shorts\\kaspa\\filler_log.json
STAGE-DONE fillers
"""
LOG_PATH = "C:\\Users\\Mike Smith\\shorts\\kaspa\\filler_log.json"
FILLERS = [{"n": 1, "slug": "halving-2028", "mode": "cut", "removed_s": 1.19, "out_s": 40.812},
           {"n": 12, "slug": "etf", "mode": "passthrough", "removed_s": 0.0, "out_s": 21.0}]
TRANSCRIBE_SAID = """\
  n=1 halving-2028: transcribing halving-2028-final.mp4 ...
     -> 3 words, 9s -> whisper-words.json
  n=12 etf: transcribing etf-final.mp4 ...
     -> 1 words, 4s -> whisper-words.json
STAGE-DONE transcribe
"""
ASSETS_SAID = """\
RENDER-ASSETS=C:\\Users\\Mike Smith\\shorts\\kaspa\\render-assets
SPINE slug=etf src=etf-final.mp4 dur=21 reused
PROGRESS 50% spine 1/2
SPINE slug=halving-2028 src=halving-2028-final.mp4 dur=40.800
PROGRESS 100% spine 2/2

Render this batch with:
  --public-dir video-creation/shorts/kaspa/render-assets
STAGE-DONE assets
"""
SPINES = [{"slug": "etf", "src": "etf-final.mp4", "dur": 21.0},
          {"slug": "halving-2028", "src": "halving-2028-final.mp4", "dur": 40.8}]
FINALIZE_SAID = """\
DASHBOARD=C:\\Users\\Mike Smith\\shorts\\kaspa\\dashboard.html
PROGRESSFILE=C:\\Users\\Mike Smith\\shorts\\kaspa\\progress.json
STAGE-DONE finalize
"""

# ── what it leaves ──────────────────────────────────────────────────────────────────────────────────────────────────
LOG = {"filler_log.json": [{"slug": "halving-2028"}, {"slug": "etf"}]}
SPINES_ON_DISK = {FINAL: "no real video", ETF_FINAL: "no real video"}
HALVING_SAYS = {"segments": [{"words": [{"word": "Kaspa", "end": 1.5}, {"word": "wins", "end": 2.0}]},
                             {"words": [{"word": "again", "end": 40.25}]}]}
ETF_SAYS = {"segments": [{"words": [{"word": "ETF", "end": 20.5}]}]}
TRANSCRIBED = {WORDS: HALVING_SAYS, ETF_WORDS: ETF_SAYS}
PAGE = f"filler-cut (final) <b>Clip 1</b> {FINAL} <b>Clip 12</b> {ETF_FINAL}"
FOR_THE_BUILD = {"phase": "6-transcribed", "gate": "ready-for-build"}
FINALIZED: dict[str, object] = {
    "dashboard.html": PAGE,
    "progress.json": {"batch": "kaspa", "phase": "6-transcribed", "clips": [
        {"n": 1, "slug": "halving-2028", **FOR_THE_BUILD}, {"n": 5, "slug": "deleted at the 2nd gate", "phase": "cut"},
        {"n": 12, "slug": "etf", **FOR_THE_BUILD}]}}


@contextmanager
def batch_after_the_2nd_review(root: Path) -> Generator[FakeShorts]:
    """Each script ends well and leaves its files, and every spine has the length it should."""
    with fake_shorts(root) as world:
        world.says = {"fillers": (0, FILLERS_SAID), "transcribe": (0, TRANSCRIBE_SAID), "assets": (0, ASSETS_SAID),
                      "finalize": (0, FINALIZE_SAID)}
        world.leaves = {"fillers": {**LOG, **SPINES_ON_DISK}, "transcribe": TRANSCRIBED, "finalize": FINALIZED}
        world.lengths = {FINAL: 40.81, ETF_FINAL: 21.0, STAGED: 40.8, ETF_STAGED: 21.04}
        yield world


# ── the states ──────────────────────────────────────────────────────────────────────────────────────────────────────
def finish_state(world: FakeShorts, **changes: object) -> dict[str, Any]:
    return {"batch": "kaspa", "plan_path": "plans/filler-plan.json", "out_base": str(world.folder), "assets_root": "",
            "model": "medium", "title": None, "subtitle": None, "force": False, "test_sandbox": "", "stub": "",
            "expected": [{"n": 1, "slug": "halving-2028", "base_s": 42.0, "removed_s": 1.2, "n_spans": 2},
                         {"n": 12, "slug": "etf", "base_s": 21.0, "removed_s": 0.0, "n_spans": 0}],
            "status": "running", **changes}


def after_the_scripts(world: FakeShorts, **changes: object) -> dict[str, Any]:
    """The state a verify node gets: what each script before it said."""
    return finish_state(world, **{
        "fillers_out": {"clips_finished": 2, "fillers": FILLERS, "log": LOG_PATH, "output_tail": "tail"},
        "transcribe_out": {"output_tail": "tail"},
        "assets_out": {"spines": SPINES, "output_tail": "tail"}, **changes})


def call(name: str, state: dict[str, Any]) -> dict[str, Any]:
    return node(build_finish_graph(), name)(state)


def summary(world: FakeShorts, **changes: object) -> dict[str, object]:
    """What verify_finalize says of the run."""
    return {"batch": "kaspa", "sandbox": False, "clips": 2, "total_s": None, "filler_cuts": 1, "words": None,
            "dashboard": str(world.folder / "dashboard.html"),
            "clip_durations": {"halving-2028": 40.812, "etf": 21.0}, **changes}
