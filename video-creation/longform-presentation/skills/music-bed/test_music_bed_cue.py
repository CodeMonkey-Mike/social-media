"""music_bed.find_cue finds the temp folder itself, with no second `python` process (order D1-8, ticket T14, 2026-12-21).

find_cue used to start a `python` from PATH only to print tempfile.gettempdir(). Now it calls tempfile.gettempdir()
itself: the same wav path, one process fewer, and no dependence on which `python` comes first on PATH.

music_bed.py is never imported: its top level imports numpy and scipy, and scipy isn't on CI. find_cue is lifted from
its source with ast and run among stand-ins: subprocess.run only records each command (no ffmpeg, no python starts),
and `whisper` is a stand-in module in sys.modules that records the wav it was handed and answers a made-up word list.

Run: python -m pytest -q -p no:cacheprovider video-creation/longform-presentation/skills/music-bed/test_music_bed_cue.py
"""
import ast
import contextlib
import io
import re
import subprocess
import sys
import tempfile
from collections.abc import Callable
from pathlib import Path
from types import ModuleType
from unittest.mock import patch

MUSIC_BED = Path(__file__).resolve().parent / "music_bed.py"
WAV = str(Path(tempfile.gettempdir()) / "music_bed_cue.wav")

# A made-up head of a recording: the cue phrase said twice (find_cue takes the first), with Whisper's leading spaces,
# capitals and punctuation, which find_cue's normalising drops.
WORDS = [(" Hi", 0.0, 0.4), (" everyone.", 0.4, 0.9), (" This", 1.2, 1.4), (" is", 1.4, 1.5), (" a", 1.5, 1.6),
         (" cool", 1.6, 1.9), (" course!", 1.9, 2.75), (" Yes,", 3.0, 3.3), (" this", 3.4, 3.6), (" is", 3.6, 3.7),
         (" a", 3.7, 3.8), (" cool", 3.8, 4.0), (" course.", 4.0, 4.5)]


class Whisper:
    """The stand-in model: records the file it transcribes and answers WORDS as one segment."""
    def __init__(self) -> None:
        self.files: list[str] = []

    def load_model(self, name: str) -> "Whisper":
        return self

    def transcribe(self, path: str, **kwargs: object) -> dict[str, object]:
        self.files.append(path)
        return {"segments": [{"words": [{"word": w, "start": s, "end": e} for w, s, e in WORDS]}]}


class Runs:
    """subprocess.run's stand-in: records each command and starts nothing. A `python` asked for the temp folder
    (what find_cue did before the fix) gets it, so the rest of the old code runs too."""
    def __init__(self) -> None:
        self.commands: list[list[str]] = []

    def __call__(self, cmd: list[str], **kwargs: object) -> subprocess.CompletedProcess[str]:
        self.commands.append([str(c) for c in cmd])
        out = tempfile.gettempdir() + "\n" if "tempfile.gettempdir()" in " ".join(cmd) else ""
        return subprocess.CompletedProcess(cmd, 0, stdout=out, stderr="")


def find_cue() -> Callable[..., object]:
    """music_bed.find_cue, defined from its own source among stand-ins."""
    tree = ast.parse(MUSIC_BED.read_text(encoding="utf-8"), filename=str(MUSIC_BED))
    node = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "find_cue")
    namespace: dict[str, object] = {"__name__": "music_bed_cue_test", "Path": Path, "re": re, "sys": sys,
                                    "subprocess": subprocess, "tempfile": tempfile, "Callable": Callable}
    exec(compile(ast.Module(body=[node], type_ignores=[]), str(MUSIC_BED), "exec"), namespace)
    fn = namespace["find_cue"]
    assert callable(fn)
    return fn


def cue(phrase: str) -> tuple[object, Runs, Whisper, str]:
    """Run the lifted find_cue on a made-up video path -> (its answer, the commands, the stand-in model, what it printed)."""
    runs, model, printed = Runs(), Whisper(), io.StringIO()
    whisper = ModuleType("whisper")
    setattr(whisper, "load_model", model.load_model)
    with patch.dict(sys.modules, {"whisper": whisper}), patch.object(subprocess, "run", runs), \
            contextlib.redirect_stdout(printed):
        answer = find_cue()(Path("made-up/master.mkv"), phrase, 300.0)
    return answer, runs, model, printed.getvalue()


def test_no_second_python_is_started() -> None:
    _, runs, _, _ = cue("this is a cool course")
    firsts = [Path(c[0]).stem.lower() for c in runs.commands]
    assert "python" not in firsts, f"find_cue started a python process: {runs.commands}"
    assert firsts == ["ffmpeg"], runs.commands


def test_the_wav_is_the_temp_folders_music_bed_cue_wav() -> None:
    _, runs, model, _ = cue("this is a cool course")
    ffmpeg = next(c for c in runs.commands if Path(c[0]).stem.lower() == "ffmpeg")
    assert ffmpeg[-1] == WAV and model.files == [WAV], (ffmpeg, model.files)
    assert ffmpeg == ["ffmpeg", "-v", "error", "-y", "-t", "300.0", "-i", str(Path("made-up/master.mkv")), "-vn", "-ac", "1",
                      "-ar", "16000", WAV]


def test_the_cue_time_is_unchanged() -> None:
    answer, _, _, printed = cue("this is a cool course")
    assert answer == 2.75 and printed == "WARN: cue phrase heard 2 times, using the first\n", (answer, printed)
    answer, _, _, printed = cue("Hi everyone")
    assert answer == 0.9 and printed == "", (answer, printed)
