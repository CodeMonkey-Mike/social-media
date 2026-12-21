"""test_cut_clips.py: cut_clips.py goes on when a phrase isn't in the transcript (order D1-8, ticket T9, 2026-12-21).

A script, not a pytest file: `python test_cut_clips.py` from this folder. Before T9, a phrase missing from the
transcript crashed cut_clips.py with a TypeError in the print after its lookup (`{None:.1f}`), before the run reached
its own `SKIP <slug> — missing timestamps`. Now that print says which phrase wasn't found and the run goes on; a clip
whose phrases are all found prints and cuts exactly as before.

Stand-ins only: a made-up Whisper-shaped transcript in a temp folder, every output path in that folder, and
subprocess.run replaced by a recorder, so no ffmpeg starts and no media file is written anywhere. The real transcript
and media are never read: cut_clips.main is only called with the temp paths.
"""
from __future__ import annotations

import io
import json
import os
import subprocess
import tempfile
from contextlib import redirect_stdout
from dataclasses import dataclass
from pathlib import Path
from unittest.mock import patch

import cut_clips

# (start, text): one segment each, every word 1 s long, so each phrase of cut_clips.py starts and ends on a whole
# second. Each topic's start phrase, then its end phrase.
LINES: list[tuple[float, str]] = [
    (640.0, "with caspa we if this year goes well"),                                   # 8a: 640 - 655
    (650.0, "we'll see what happens right"),
    (850.0, "memes are not going to do anything"),                                     # 10: 850 - 912
    (900.0, "it is risky to get into a meme in a bear market"),
    (1230.0, "we got this change of hands this change of hands happening"),            # 7: 1230 - 1276
    (1270.0, "it's probably before you know it"),
    (1360.0, "buy the good ones that are tried and tested"),                           # 11a: 1360 - 1388
    (1380.0, "non-stop no matter how low their prices go"),
    (1480.0, "we got 27 days before this"),                                            # 8b: 1480 - 1514
    (1500.0, "when the market does pump we have the best goddamn coin on planet earth"),
    (1900.0, "same thing with tau tau is going to be a massive play"),                 # 13: 1900 - 1958
    (1950.0, "the market cap of casper is lower right"),
    (2240.0, "like you know house coin you know i know they're sticking"),             # 11b: 2240 - 2311
    (2300.0, "it could easily go beyond a billion well beyond a billion"),
]

TOPIC_LINES = [
    "Topic 7  AI job market:     1230.0s – 1276.0s  (46s)",
    "Topic 8a Kaspa prices:      640.0s – 655.0s  (15s)",
    "Topic 8b Kaspa hard fork:   1480.0s – 1514.0s  (34s)",
    "Topic 10 Meme bear market:  850.0s – 912.0s  (62s)",
    "Topic 11a Meme holds seg1:  1360.0s – 1388.0s  (28s)",
    "Topic 11b Meme holds seg2:  2240.0s – 2311.0s  (71s)",
    "Topic 13  TAO:              1900.0s – 1958.0s  (58s)",
]
CUT_LINES = [
    "  ai-job-market (0m46s) ... OK",
    "  kaspa-hard-fork (0m49s) ... OK",
    "  meme-bear-market (1m02s) ... OK",
    "  meme-holds (1m39s) ... OK",
    "  tao-ai-play (0m58s) ... OK",
]


@dataclass(frozen=True)
class Paths:
    """The four paths cut_clips.main takes, all inside one temp folder. The source video is never created."""
    src: str
    out_base: str
    json_src: str
    dashboard: str

    def out(self, *parts: str) -> str:
        return os.path.join(self.out_base, *parts)


@dataclass
class Run:
    """What one run of cut_clips.main did."""
    paths: Paths
    printed: list[str]          # stdout, line by line
    commands: list[list[str]]   # every subprocess.run command, in order
    dashboard: str              # the dashboard file's text


def transcript(drop: tuple[str, ...]) -> dict[str, list[dict[str, object]]]:
    """LINES as a Whisper transcript: segments with start, end, text and words (each with a leading space, as
    Whisper writes them). A line holding any text in `drop` is left out, so its phrase isn't found."""
    segments: list[dict[str, object]] = []
    for start, text in LINES:
        if any(d in text for d in drop):
            continue
        words = [{"word": f" {w}", "start": start + i, "end": start + i + 1} for i, w in enumerate(text.split())]
        segments.append({"start": start, "end": start + len(words), "text": f" {text}", "words": words})
    return {"segments": segments}


def run_cut(root: Path, drop: tuple[str, ...] = ()) -> Run:
    """cut_clips.main on the made-up transcript, with every path under `root` and subprocess.run recorded."""
    paths = Paths(str(root / "stream VERTICAL.mp4"), str(root / "clips"), str(root / "transcript.json"),
                  str(root / "dashboard.html"))
    Path(paths.json_src).write_text(json.dumps(transcript(drop)), encoding="utf-8")
    commands: list[list[str]] = []

    def fake_run(cmd: list[str], **kwargs: object) -> subprocess.CompletedProcess[str]:
        commands.append(cmd)
        return subprocess.CompletedProcess(cmd, 0, "", "")

    out = io.StringIO()
    with patch.object(subprocess, "run", new=fake_run), redirect_stdout(out):
        cut_clips.main(paths.src, paths.out_base, paths.json_src, paths.dashboard)
    return Run(paths, out.getvalue().splitlines(), commands, Path(paths.dashboard).read_text(encoding="utf-8"))


def cut_cmd(paths: Paths, start: str, seconds: str, out: str) -> list[str]:
    return ["ffmpeg", "-y", "-ss", start, "-i", paths.src, "-t", seconds, "-c", "copy", out]


def every_phrase_found_prints_and_cuts_as_before() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        run = run_cut(Path(tmp))
    p = run.paths
    assert run.printed == [*TOPIC_LINES, "", "== Cutting ==", *CUT_LINES, "", f"Dashboard: {p.dashboard}"], run.printed
    assert len(run.commands) == 9, run.commands          # 3 single clips, 2 clips of 2 segments + a concat each
    assert run.commands[0] == cut_cmd(p, "1230.0", "46.0", p.out("ai-job-market", "preview.mp4")), run.commands[0]
    assert run.commands[1:4] == [
        cut_cmd(p, "640.0", "15.0", p.out("_tmp0.mp4")),
        cut_cmd(p, "1480.0", "34.0", p.out("_tmp1.mp4")),
        ["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", p.out("_concat.txt"), "-c", "copy",
         p.out("kaspa-hard-fork", "preview.mp4")],
    ], run.commands[1:4]
    assert '"slug": "tao-ai-play"' in run.dashboard


def a_missing_start_phrase_skips_its_clip_and_the_run_goes_on() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        run = run_cut(Path(tmp), drop=("memes are not going",))
    assert "Topic 10 Meme bear market:  start phrase not found in the transcript" in run.printed, run.printed
    assert "  SKIP meme-bear-market — missing timestamps" in run.printed, run.printed
    cut = [ln for ln in CUT_LINES if "meme-bear-market" not in ln]
    assert [ln for ln in run.printed if ln.endswith(" ... OK")] == cut, run.printed
    assert len(run.commands) == 8, run.commands
    assert '"slug": "meme-bear-market"' in run.dashboard and '"times": [],' in run.dashboard
    assert run.printed[-1] == f"Dashboard: {run.paths.dashboard}", run.printed


def a_missing_end_phrase_or_both_say_which() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        run = run_cut(Path(tmp), drop=("before you know it", "tau tau", "casper"))
    assert "Topic 7  AI job market:     end phrase not found in the transcript" in run.printed, run.printed
    assert "Topic 13  TAO:              start and end phrases not found in the transcript" in run.printed, run.printed
    assert "  SKIP ai-job-market — missing timestamps" in run.printed, run.printed
    assert "  SKIP tao-ai-play — missing timestamps" in run.printed, run.printed
    assert len(run.commands) == 7, run.commands


def a_multi_clip_missing_one_segment_is_cut_from_the_other() -> None:
    """The filter before the cut keeps the segments with both ends, so kaspa-hard-fork is cut from 8a alone."""
    with tempfile.TemporaryDirectory() as tmp:
        run = run_cut(Path(tmp), drop=("we got 27 days",))
    p = run.paths
    assert "Topic 8b Kaspa hard fork:   start phrase not found in the transcript" in run.printed, run.printed
    assert "  kaspa-hard-fork (0m15s) ... OK" in run.printed, run.printed
    assert run.commands[1] == cut_cmd(p, "640.0", "15.0", p.out("kaspa-hard-fork", "preview.mp4")), run.commands
    assert len(run.commands) == 7, run.commands          # meme-holds is still 2 segments + a concat


def main() -> None:
    tests = [every_phrase_found_prints_and_cuts_as_before, a_missing_start_phrase_skips_its_clip_and_the_run_goes_on,
             a_missing_end_phrase_or_both_say_which, a_multi_clip_missing_one_segment_is_cut_from_the_other]
    for t in tests:
        t()
        print("ok  ", t.__name__)
    print(f"CUT-CLIPS PASS {len(tests)} tests")


if __name__ == "__main__":
    main()
