"""render_short.video_facts on a frame rate ffprobe can't give (order D1-8, ticket T13, 2026-12-21).

ffprobe prints r_frame_rate=0/0 for a stream whose rate it doesn't know, and N/A when it has none. video_facts divided
the two fields as numbers, so either one ended the tool in a ZeroDivisionError or ValueError traceback. Now it ends in
the tool's own FATAL line, naming the file and the rate it read. A good rate gives the same fps as before.

render_short is never imported: its top level does more than imports and definitions (it reconfigures stdout, edits
sys.path and finds the Remotion repo beside this one). video_facts and the functions of the file it calls (fatal, and
frame_rate once the fix adds it) are lifted from its source with ast and run with a stand-in probe, so no ffprobe ever
starts and no file is read but the script itself.

Run: python -m pytest -q -p no:cacheprovider video-creation/livestream-repurpose/skills/remotion-shorts-build/scripts/test_render_short_frame_rate.py
"""
import ast
import io
import sys
from contextlib import redirect_stderr
from pathlib import Path
from typing import NoReturn

SCRIPT = Path(__file__).resolve().parent / "render_short.py"
LIFTED = ("fatal", "video_facts", "frame_rate")
CLIP = Path("made-up-render.mp4")          # never opened: probe is a stand-in
SIZE = {"width": "1080", "height": "1920"}


def facts_for(rate: str | None) -> object:
    """The lifted video_facts(CLIP), with a probe whose video stream reports r_frame_rate=<rate> (None: no such line)."""
    def probe(path: Path, entries: str, select: str) -> dict[str, str]:
        assert path == CLIP and select == "v:0" and "r_frame_rate" in entries, (path, entries, select)
        return {**SIZE, **({} if rate is None else {"r_frame_rate": rate})}

    tree = ast.parse(SCRIPT.read_text(encoding="utf-8"), filename=str(SCRIPT))
    nodes: list[ast.stmt] = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in LIFTED]
    namespace: dict[str, object] = {"__name__": "render_short_test", "Path": Path, "NoReturn": NoReturn, "sys": sys,
                                    "probe": probe}
    exec(compile(ast.Module(body=nodes, type_ignores=[]), str(SCRIPT), "exec"), namespace)
    fn = namespace["video_facts"]
    assert callable(fn)
    return fn(CLIP)


def test_a_rate_ffprobe_cannot_give_ends_in_the_fatal_line() -> None:
    for rate in ("0/0", "N/A", "30/0", "x/1", ""):
        err = io.StringIO()
        try:
            with redirect_stderr(err):
                facts_for(rate)
        except SystemExit as e:
            line = err.getvalue().strip()
            assert e.code == 1, (rate, e.code)
            assert line.startswith("FATAL: ") and str(CLIP) in line and f"r_frame_rate={rate!r}" in line, line
        else:
            raise AssertionError(f"r_frame_rate={rate!r} did not stop with the FATAL line")


def test_a_good_rate_gives_the_same_fps_as_before() -> None:
    # before the fix: fps = float(num) / float(den or 1), the rate "0/1" when ffprobe printed none
    for rate, fps in (("30/1", 30.0), ("30000/1001", 30000 / 1001), ("25", 25.0), ("30/", 30.0), ("0/1", 0.0),
                      (None, 0.0)):
        got = facts_for(rate)
        assert got == ({**SIZE, **({} if rate is None else {"r_frame_rate": rate})}, fps), (rate, got)
