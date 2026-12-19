"""The sentence residual of the two desilence passes, per zone (spine_pads.py, 2026-12-19).

A video with ONE pair of pads must get the same words as before the intro could have its own (the three wordings below
are copied from the graph as it was on 2026-12-18). A video with an intro pair must be told to split at the hook end in
BOTH passes. Everything runs in a temp folder: no ffmpeg, no media, no network.
"""
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as C  # noqa: E402
import longform_graph as G  # noqa: E402
import spine_pads as SP  # noqa: E402

OLD_CLAUSE = ("; PLUS the sentence residual on COVER scenes only, every cut runs with `--pad 0.15 --pad-head "
              "0.15 --pad-cover-only` (150 ms kept after the sentence before the cut, "
              "150 ms before the next, on black/cover picture only; a cut edge inside a FACE window "
              "gets no pad, exactly the normal pad-0 cut)")
OLD_COARSE = "ONE zone, Mike's knob: min-silence 0.700 s (`--min-sil 0.7`; no --split, no two-zone)"
OLD_MEASURED = ("two-zone with the hook end measured by you: `--split <hook-end> --sil-pre 0.25 --sil-post 0.5`. The "
                "hook = the WHOLE of CH1 (the intro chapter): find the last spoken line of CH1 in SCREENPLAY.md on the input "
                "(a local Whisper pass over the first ~3 min), and split in the pause after it. NEVER a face-window or "
                "black-picture boundary (evals 2026-10-19: a split at the first face line's end, 4.2 s, left the whole intro "
                "on the body setting). If no clear CH1 end exists, ONE zone at `--min-sil 0.5`")


def _intro(proj: Path, tail: float, head: float | None = None) -> None:
    C.set_setting(proj, "pad_tail_intro", tail)
    C.set_setting(proj, "pad_head_intro", head)


def test_one_pair_reads_as_before(tmp_path: Path) -> None:
    assert SP.read(None, None, tmp_path) is None and SP.clause(None) == ""
    assert SP.read(0, 0.1, tmp_path) is None            # no tail pad = no pads, the rule the graph always had
    pads = SP.read(0.15, None, tmp_path)
    assert pads is not None and pads == SP.Pads(0.15, 0.15) and not pads.zoned
    assert SP.clause(pads) == OLD_CLAUSE
    assert SP.coarse_zone(0.7, pads) == OLD_COARSE == SP.coarse_zone(0.7, None)


def test_the_final_zone_reads_as_before() -> None:
    assert SP.final_zone(0.25, 0.5, None, None) == OLD_MEASURED
    assert SP.final_zone(0.25, 0.5, 41.2, None) == ("two-zone: `--split 41.2 --sil-pre 0.25 --sil-post 0.5` "
                                                    "(intro 0.25 s / body 0.5 s, split at the measured hook end 41.2s)")
    assert SP.final_zone(0.5, 0.5, None, SP.Pads(0.1, 0.1)) == ("ONE zone: `--min-sil 0.5` (Mike gave one silence "
                                                                "definition for the whole video, so no hook split)")


def test_an_intro_pair_splits_both_passes(tmp_path: Path) -> None:
    _intro(tmp_path, 0.05)
    pads = SP.read(0.1, 0.1, tmp_path)
    assert pads is not None and pads == SP.Pads(0.1, 0.1, (0.05, 0.05)) and pads.zoned
    assert "`--pad 0.1 --pad-head 0.1 --pad-cover-only`" in SP.clause(pads)
    assert "`--pad-pre 0.05 --pad-head-pre 0.05`" in SP.clause(pads)
    coarse = SP.coarse_zone(0.7, pads)
    assert "`--split <hook-end> --sil-pre 0.7 --sil-post 0.7`" in coarse and SP.HOOK_END in coarse
    same = SP.final_zone(0.5, 0.5, None, pads)          # one length, but the pads still need the hook end
    assert "`--split <hook-end> --sil-pre 0.5 --sil-post 0.5`" in same and "do not guess a split" in same
    assert "`--split 41.2 --sil-pre 0.3 --sil-post 0.5`" in SP.final_zone(0.3, 0.5, 41.2, pads)


def test_an_intro_pair_equal_to_the_video_pair_changes_nothing(tmp_path: Path) -> None:
    _intro(tmp_path, 0.15, 0.15)
    pads = SP.read(0.15, 0.15, tmp_path)
    assert pads is not None and not pads.zoned
    assert SP.clause(pads) == OLD_CLAUSE and SP.coarse_zone(0.7, pads) == OLD_COARSE


def test_an_intro_pair_alone_still_pads_the_intro(tmp_path: Path) -> None:
    _intro(tmp_path, 0.05, 0.0)
    pads = SP.read(None, None, tmp_path)
    assert pads is not None and pads == SP.Pads(0.0, 0.0, (0.05, 0.0)) and pads.zoned
    assert "`--pad 0.0 --pad-head 0.0 --pad-cover-only`" in SP.clause(pads)
    assert "`--pad-pre 0.05 --pad-head-pre 0.0`" in SP.clause(pads)


def test_the_graph_reads_the_saved_intro_pair(tmp_path: Path) -> None:
    _intro(tmp_path, 0.05)
    state: G.LongformState = {"project": "t", "project_dir": str(tmp_path), "until": "", "stub": "", "pad_tail": 0.1}
    assert G.video_pads(state) == SP.Pads(0.1, 0.1, (0.05, 0.05))


def test_the_command_saves_shows_and_clears(tmp_path: Path) -> None:
    tool = str(Path(__file__).resolve().parent / "spine_pads.py")

    def run(*args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run([sys.executable, tool, "--project", str(tmp_path), *args], capture_output=True, text=True,
                              encoding="utf-8", errors="replace")

    C.set_setting(tmp_path, "pad_tail", 0.1)
    r = run("--intro-tail", "0.05")
    assert r.returncode == 0 and "intro=[tail 0.05 s, head 0.05 s] body=[tail 0.1 s, head 0.1 s]" in r.stdout, r.stdout + r.stderr
    assert C.setting(tmp_path, "pad_tail_intro") == 0.05 and C.setting(tmp_path, "pad_head_intro") is None
    assert "intro=[tail 0.05 s, head 0.05 s]" in run().stdout
    assert run("--intro-head", "0.02").returncode == 2          # a head pad alone names no intro pair
    assert run("--intro-tail", "-1").returncode == 2
    assert "intro=[the video's own pair]" in run("--clear").stdout
    assert C.setting(tmp_path, "pad_tail_intro") is None
