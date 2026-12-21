#!/usr/bin/env python3
"""lint-short-spans.py — MECHANICAL GATE + SNAPPER for the longform-to-short lane.

A short's cut plan arrives with boundaries chosen from a Whisper transcript, and Whisper word
boundaries are loose: measured on kaspa 30bps, a 180 ms "gap" between two words still contained
5 ms windows at -18 dBFS (plosive tails, breaths, the next word's onset). Cutting on the
transcript's number therefore clips. This tool measures the real audio and SNAPS each boundary
to the nearest genuine trough, so the plan does not have to be right to the millisecond.

⛔ **Do NOT expect real silence here.** The source is a DESILENCED spine: the silence was removed
on purpose, so what remains between words is 100-180 ms of breath and plosive tail with only a
NARROW instantaneous trough at the true word boundary (measured: -61 to -95 dBFS at the trough,
but only 5-15 ms wide). So the target is the deepest instantaneous trough, not a quiet band, and
the builder MUST crossfade ~12 ms at every splice (same principle as the desilencer's 8 ms
declick). A gate that demanded a quiet guard band would reject every boundary in the file.

⛔ **A snap never changes the words a span holds (kitchen, 2026-12-20).** The plan put a span's start
between "this." and "You", where Mike runs two sentences together and the audio only dips to
-36 dBFS. With no clean trough there, the old fallback took the deepest point anywhere in the
+/-1.2 s search: 0.385 s later, after "You have". The short shipped saying "to make sure that
you're not producing slop" and every gate passed. Two rules stop that:
  - with `--words` (the lane always passes it), a boundary only moves between the two words the plan
    put it between: no deeper than PAD into either word and never past a word's middle;
  - with no clean trough in reach, the cut is the deepest point within NEAR of the planned time, never
    a deeper one further off. If even that is above --hard the edge is mid-vowel and the gate fails.

    python lint-short-spans.py <cut-plan.json> <spine.mp4> --words <FINAL-TIME-words.json>
                               [--floor -45] [--hard -30] [--search 1.2] [--write-snapped out.json]

For every boundary it reports the requested time, the snapped time, the move, and the trough
depth. Exit 0 when every boundary found a trough at or below --floor; exit 1 when a boundary
cannot even reach --hard, which means it is mid-vowel and the span edge must move elsewhere.

Cut plan shape (the short-cut-strategist contract): {"spans":[{"start":s,"end":e,...}, ...]}
Times are FINAL-VIDEO seconds, the same clock as the paused spine and as the words file.
"""
import argparse
import io
import json
import math
import subprocess
import sys
import wave
from pathlib import Path
from typing import Any, NamedTuple, Optional

import numpy as np

WIN = 0.005          # 5 ms analysis window
NEAR = 0.15          # with no clean trough in reach, the cut stays this close to the planned time (seconds)
PAD = 0.08           # Whisper's word edges are loose by about this much: a snap goes no deeper into a word (seconds)

Word = tuple[float, float]   # (start, end) of one spoken word, seconds


class Limits(NamedTuple):
    floor: float     # trough depth (peak dBFS) that counts as a clean word boundary
    hard: float      # above this even the best trough is mid-vowel; the edge must move
    search: float    # how far either side of a planned boundary to hunt, seconds


def envelope(path: Path) -> tuple[Any, float]:
    """Decode to mono 16k and return a per-window peak-dBFS envelope + its rate."""
    pcm = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", str(path), "-ac", "1", "-ar", "16000", "-f", "wav", "-"],
        capture_output=True, check=True).stdout
    with wave.open(io.BytesIO(pcm)) as w:
        sr = w.getframerate()
        raw = w.readframes(w.getnframes())
    x = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    step = int(sr * WIN)
    n = len(x) // step
    frames = np.abs(x[:n * step].reshape(n, step)).max(axis=1)
    db = 20 * np.log10(np.maximum(frames, 1e-7))
    return db, 1.0 / WIN


def level_at(db: Any, hz: float, t: float) -> float:
    i = int(round(t * hz))
    return float(db[min(max(i, 0), len(db) - 1)])


def load_words(path: Path) -> list[Word]:
    """Every word's (start, end) from a Whisper words JSON, in time order. Takes the three shapes the repo writes:
    {"segments": [{"words": [...]}]}, {"words": [...]} and a bare list of words."""
    doc: Any = json.loads(path.read_text(encoding="utf-8"))
    rows: list[Any] = doc if isinstance(doc, list) else (
        doc.get("words") or [w for seg in doc.get("segments") or [] for w in seg.get("words") or []])
    return sorted((float(w["start"]), float(w["end"])) for w in rows if "start" in w and "end" in w)


def word_window(words: list[Word], t: float) -> tuple[float, float]:
    """The stretch a boundary planned at `t` may move in and still keep the same words on each side of it.

    A word is on the side its middle is on (the rule the short's captions use). The stretch runs from the last word
    before `t` to the first word after it: no deeper than PAD into either word and never past its middle, and it
    always holds `t`. With no word on a side (the file's start or end, or no words file) that side is open.
    """
    before = [w for w in words if (w[0] + w[1]) / 2 < t]
    after = [w for w in words if (w[0] + w[1]) / 2 >= t]
    lo = max(sum(before[-1]) / 2, before[-1][1] - PAD) if before else -math.inf
    hi = min(sum(after[0]) / 2, after[0][0] + PAD) if after else math.inf
    return min(lo, t), max(hi, t)


def snap(db: Any, hz: float, t: float, floor: float, reach: tuple[float, float]) -> tuple[float, float, bool]:
    """Nearest trough at or below `floor` inside `reach` (seconds, lo-hi); if none, the deepest point within NEAR of t.

    Nearest-wins, not deepest-wins: a deeper trough 900 ms away would silently rewrite the
    editorial choice, so we take the first offset that qualifies. The fallback keeps to the same
    rule: it stays within NEAR of the planned time and inside `reach`.
    """
    i0 = int(round(t * hz))
    lo = math.ceil(max(reach[0], 0.0) * hz - 1e-6)                       # an open side ends at the audio's own edge
    hi = min(len(db) - 1, math.floor(min(reach[1], len(db) / hz) * hz + 1e-6))
    for off in range(0, max(i0 - lo, hi - i0, 0) + 1):
        for cand in ((i0,) if off == 0 else (i0 - off, i0 + off)):   # on a tie the earlier point wins
            if lo <= cand <= hi and db[cand] <= floor:
                return cand / hz, float(db[cand]), True
    b = min(hi, i0 + round(NEAR * hz))
    a = min(max(lo, i0 - round(NEAR * hz)), b)
    j = int(np.argmin(db[a:b + 1])) + a
    return j / hz, float(db[j]), False


def lint_edge(label: str, t: float, env: tuple[Any, float], limits: Limits, words: list[Word]) -> Optional[float]:
    """Snap one boundary and print its line. Returns the snapped time, or None when the edge is mid-vowel."""
    db, hz = env
    lo, hi = word_window(words, t)
    st, lvl, clean = snap(db, hz, t, limits.floor, (max(lo, t - limits.search), min(hi, t + limits.search)))
    at = level_at(db, hz, t)
    if lvl > limits.hard:
        print(f"  FAIL {label} {t:8.3f}s  as-planned {at:6.1f} dBFS  "
              f"-> best trough in reach is only {lvl:6.1f} dBFS (mid-vowel). Move this edge.")
        return None
    d = st - t
    tag = "OK  " if abs(d) <= 0.0005 else ("SNAP" if clean else "WEAK")
    note = "" if clean else "   (no clean trough in reach, took the deepest point near the planned time)"
    print(f"  {tag} {label} {t:8.3f}s  as-planned {at:6.1f} dBFS  "
          f"-> {st:8.3f}s ({d:+.3f}s) trough {lvl:6.1f} dBFS{note}")
    return st


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("plan")
    ap.add_argument("spine")
    ap.add_argument("--words", help="the Whisper words JSON on the spine's clock: a boundary then only moves between "
                                    "the two words the plan put it between")
    ap.add_argument("--floor", type=float, default=-45.0,
                    help="trough depth (peak dBFS) that counts as a clean word boundary")
    ap.add_argument("--hard", type=float, default=-30.0,
                    help="above this even the best trough is mid-vowel; the edge must move")
    ap.add_argument("--search", type=float, default=1.2,
                    help="how far either side of a requested boundary to hunt (default 1.2s)")
    ap.add_argument("--write-snapped", help="write a copy of the plan with boundaries snapped")
    a = ap.parse_args()

    plan = json.loads(Path(a.plan).read_text(encoding="utf-8"))
    spans = plan["spans"] if isinstance(plan, dict) else plan
    env = envelope(Path(a.spine))
    limits = Limits(a.floor, a.hard, a.search)
    words = load_words(Path(a.words)) if a.words else []

    print(f"lint-short-spans — {len(spans)} span(s), floor {a.floor} dBFS, hard limit {a.hard} dBFS, "
          f"search +/-{a.search}s, " + (f"{len(words)} words: a boundary stays between its two words\n" if words
                                       else "NO --words: a snap can cross a word, check every SNAP by ear\n"))
    fails, moved = 0, 0
    for i, s in enumerate(spans, 1):
        if s.get("silent"):
            # a SILENT span (a held still, e.g. a dated status stamp) plays picture only: its VO is generated silence,
            # so no word boundary is cut and there is nothing to snap
            print(f"  SKIP span {i} {float(s['start']):8.3f}-{float(s['end']):8.3f}s  silent (picture only, no VO cut)")
            continue
        for edge in ("start", "end"):
            t = float(s[edge])
            st = lint_edge(f"span {i} {edge:5s}", t, env, limits, words)
            if st is None:
                fails += 1
                continue
            moved += int(abs(st - t) > 0.0005)
            s[edge] = round(st, 4)

    total = sum(float(s["end"]) - float(s["start"]) for s in spans)
    print(f"\n  spans total after snapping: {total:.2f}s   ({moved} boundary/boundaries moved)")

    if fails:
        print(f"\nGATE FAILED — {fails} boundary/boundaries have no usable trough nearby.")
        return 1
    if a.write_snapped:
        out = plan if isinstance(plan, dict) else {"spans": spans}
        Path(a.write_snapped).write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
        print(f"  snapped plan -> {a.write_snapped}")
    print("\nGATE OK — every boundary sits in a trough.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
