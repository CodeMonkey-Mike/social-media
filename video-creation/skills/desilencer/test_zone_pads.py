"""test_zone_pads.py: the intro can keep its own pads (desilence.py --pad-pre / --pad-head-pre, 2026-12-19).

A script, not a pytest file: `python test_zone_pads.py` from this folder. desilence.py re-wraps sys.stdout when it is
imported, which a test runner's output capture does not survive. No ffmpeg and no media: the cut planner is fed
silence regions by hand, and the one command-line case fails before the tool opens a file.
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "scripts"))
import desilence as D  # noqa: E402

# a 1 s pause that starts in the intro (2.0), and one that starts after the split (10.0); the split is at 5.0
REGS: list[list[Any]] = [["aud", 0.0, 2.0], ["sil", 2.0, 3.0], ["aud", 3.0, 10.0], ["sil", 10.0, 11.0],
                         ["aud", 11.0, 12.0]]


def cuts(regs: list[list[Any]], split: float, sil_pre: float, sil_post: float, pad: float,
         pad_head: float | None = None, face: list[tuple[float, float]] | None = None,
         pad_pre: float | None = None, pad_head_pre: float | None = None) -> list[tuple[float, float]]:
    """zone_cuts, rounded to the millisecond so the expected values read as written."""
    return [(round(a, 3), round(b, 3))
            for a, b in D.zone_cuts(regs, split, sil_pre, sil_post, pad, pad_head, face, pad_pre, pad_head_pre)]


def one_pair_for_the_whole_file_is_unchanged() -> None:
    assert cuts(REGS, 5.0, 0.3, 0.5, 0.1) == [(2.1, 2.9), (10.1, 10.9)]
    assert cuts(REGS, 5.0, 0.3, 0.5, 0.2, 0.1) == [(2.2, 2.9), (10.2, 10.9)]
    assert cuts(REGS, float("inf"), 0.7, 0.7, 0.0) == [(2.0, 3.0), (10.0, 11.0)]


def the_intro_keeps_its_own_pads() -> None:
    assert cuts(REGS, 5.0, 0.3, 0.5, 0.1, pad_pre=0.05) == [(2.05, 2.95), (10.1, 10.9)]
    assert cuts(REGS, 5.0, 0.3, 0.5, 0.1, pad_pre=0.05, pad_head_pre=0.0) == [(2.05, 3.0), (10.1, 10.9)]
    assert cuts(REGS, 5.0, 0.7, 0.7, 0.1, pad_pre=0.05) == [(2.05, 2.95), (10.1, 10.9)]   # the coarse pass: one length


def the_defaults_chain() -> None:
    assert D.zone_pads(0.1, None, None, None) == ((0.1, 0.1), (0.1, 0.1))
    assert D.zone_pads(0.2, 0.1, None, None) == ((0.2, 0.1), (0.2, 0.1))
    assert D.zone_pads(0.1, None, 0.05, None) == ((0.05, 0.05), (0.1, 0.1))
    assert D.zone_pads(0.1, None, 0.05, 0.0) == ((0.05, 0.0), (0.1, 0.1))
    assert D.zone_pads(0.1, 0.1, None, 0.02) == ((0.1, 0.02), (0.1, 0.1))


def the_min_silence_still_goes_by_zone() -> None:
    regs: list[list[Any]] = [["aud", 0.0, 2.0], ["sil", 2.0, 2.4], ["aud", 2.4, 10.0], ["sil", 10.0, 10.4],
                             ["aud", 10.4, 12.0]]
    assert cuts(regs, 5.0, 0.3, 0.5, 0.1, pad_pre=0.05) == [(2.05, 2.35)]    # 0.4 s: cut in the intro, kept after it


def a_face_window_gets_no_pad_in_either_zone() -> None:
    face = [(1.5, 2.5), (10.5, 11.5)]       # the intro cut STARTS in a face window, the body cut ENDS in one
    assert cuts(REGS, 5.0, 0.3, 0.5, 0.1, face=face, pad_pre=0.05) == [(2.0, 2.95), (10.1, 11.0)]


def an_intro_pad_without_a_split_is_refused() -> None:
    r = subprocess.run([sys.executable, str(HERE / "scripts" / "desilence.py"), "no-such-file.mp4", "--out", "x.mp4",
                        "--pad-pre", "0.05"], capture_output=True, text=True, encoding="utf-8", errors="replace")
    assert r.returncode == 2, r.returncode
    assert "give --split" in r.stderr, r.stderr


def main() -> None:
    tests = [one_pair_for_the_whole_file_is_unchanged, the_intro_keeps_its_own_pads, the_defaults_chain,
             the_min_silence_still_goes_by_zone, a_face_window_gets_no_pad_in_either_zone,
             an_intro_pad_without_a_split_is_refused]
    for t in tests:
        t()
        print("ok  ", t.__name__)
    print(f"ZONE-PADS PASS {len(tests)} tests")


if __name__ == "__main__":
    main()
