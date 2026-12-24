"""cue_runs.py: groups the `[COVER]` lines into cover runs (a part of cue_script.py; script.md, step 6).

Consecutive `[COVER]` lines form one RUN (../card-overlays/cover_runs.py renders each run as one clip); consecutive lines on the
same card and state are one card window inside it.
"""
from collections.abc import Mapping

from cue_labels import card_label
from presentation_script_types import Card, CueRow, CueRun, CueSegment


def add_line(segments: list[CueSegment], r: CueRow, cards: Mapping[str, Card]) -> None:
    """Put a line in its run's last card window, or in a new one when the card or its state is another."""
    seg = segments[-1] if segments else None
    if seg and seg["card"] == r["card"] and seg["state"] == r["state"]:
        seg["tOut"] = r["tOut"]
        seg["lines"].append(r["n"])
    else:
        segments.append({"card": r["card"], "state": r["state"], "kind": cards.get(r["card"], {}).get("kind", "card"),
                         "tIn": r["tIn"], "tOut": r["tOut"], "lines": [r["n"]]})


def find_runs(live: list[CueRow], cards: Mapping[str, Card], cut_after: Mapping[int, object]) -> list[CueRun]:
    """The runs among the lines that have a window. Any other kind of line ends one, and so do the clips after a line."""
    runs: list[CueRun] = []
    cur: CueRun | None = None
    for r in live:
        if r["tag"] != "COVER":
            cur = None
            continue
        if cur is None:
            cur = {"id": f"run-{len(runs) + 1:02d}", "tIn": r["tIn"], "tOut": r["tOut"], "lines": [], "segments": []}
            runs.append(cur)
        cur["tOut"] = r["tOut"]
        cur["lines"].append(r["n"])
        add_line(cur["segments"], r, cards)
        if r["n"] in cut_after:
            cur = None                                       # the clips end the run: the next cover starts a new one
    return runs


def short_scene_flags(live: list[CueRow]) -> list[str]:
    """The scenes of his own that are up for under 1.5 s."""
    return [f"script line {r['n']}: a `[{r['tag']}]` scene of {r['tOut'] - r['tIn']:.2f} s between covers "
            "(the covers fade out and straight back in; consider making it a cover line)"
            for r in live if r["tag"] != "COVER" and r["tOut"] - r["tIn"] < 1.5]


def short_card_flags(runs: list[CueRun]) -> list[str]:
    """The cards that are up for under a second."""
    return [f"{run['id']}: card {card_label(seg['card'], seg['state'])} is up for only "
            f"{seg['tOut'] - seg['tIn']:.2f} s (script line {seg['lines'][0]})"
            for run in runs for seg in run["segments"] if seg["tOut"] - seg["tIn"] < 1.0]
