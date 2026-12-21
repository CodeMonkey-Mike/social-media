"""clip_insert.py bake stops on a malformed `[INSERT]` line before it looks for any clip, and names the script line
(order D1-8, ticket T14, 2026-12-21).

script_common.parse gives an `[INSERT]` line with no `CLIP-<NAME>:` id the id None. bake used to go on with it, glob
`None-*.mp4` and end in "no clips: expected .../None-<n>-<slug>.mp4", which sent Mike looking for clip files when the
script line was what was wrong.

clip_insert.py is never imported: its top level does more than imports and definitions (it reconfigures stdout, edits
sys.path and imports cue_script). bake, and the helper that picks the one insert when the file has it, are lifted from
its source with ast and run among stand-ins: the real script_common (its top level is imports, constants and
definitions only) parses a made-up SCRIPT.md in a temp folder, find_clips only records its call, and every name past
it (ffprobe, ffmpeg, the aligner) fails the test if it is ever reached.

Run: python -m pytest -q -p no:cacheprovider video-creation/longform-presentation/skills/clip-insert/test_clip_insert_bake.py
"""
import argparse
import ast
import importlib
import sys
from pathlib import Path
from types import ModuleType
from unittest.mock import patch

from clip_insert_types import Insert, ParsedScript

HERE = Path(__file__).resolve().parent
CLIP_INSERT = HERE / "clip_insert.py"
SCRIPT_DIR = HERE.parent / "script"
LIFTED = ("bake", "one_insert")          # one_insert is the helper the fix adds; master has bake only
ONE_PER_VIDEO = "one `[INSERT]` per video for now: clip_insert.py splices one montage (script.md 'The extras')"


def script_common() -> ModuleType:
    """The real parser, imported from its own folder (its top level is imports, constants and definitions)."""
    with patch.object(sys, "path", [str(SCRIPT_DIR), *sys.path]):
        return importlib.import_module("script_common")


def never(*args: object, **kwargs: object) -> object:
    raise AssertionError(f"bake went past the clip lookup: {args} {kwargs}")


class Never:
    """A module stand-in (subprocess, json): any use of it fails the test."""
    def __getattr__(self, name: str) -> object:
        raise AssertionError(f"bake went past the clip lookup: it used {name}")


class Finder:
    """find_clips' stand-in: records each call and finds no clip, as the real one does in an empty folder."""
    def __init__(self) -> None:
        self.calls: list[tuple[Path, object]] = []

    def __call__(self, clips_dir: Path, cid: object) -> list[Path]:
        self.calls.append((clips_dir, cid))
        return []


def lifted(finder: Finder) -> dict[str, object]:
    """bake (and one_insert, where the file has it), defined from clip_insert.py's own source among stand-ins."""
    tree = ast.parse(CLIP_INSERT.read_text(encoding="utf-8"), filename=str(CLIP_INSERT))
    nodes: list[ast.stmt] = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in LIFTED]
    namespace: dict[str, object] = {"__name__": "clip_insert_bake_test", "SC": script_common(), "Path": Path, "sys": sys,
                                    "argparse": argparse, "ParsedScript": ParsedScript, "Insert": Insert,
                                    "find_clips": finder, "subprocess": Never(), "json": Never()}
    for name in ("fps_of", "probe", "splice_point", "mean_db", "integrated_lufs", "shift_words"):
        namespace[name] = never
    exec(compile(ast.Module(body=nodes, type_ignores=[]), str(CLIP_INSERT), "exec"), namespace)
    return namespace


def script(tmp_path: Path, *inserts: str) -> tuple[argparse.Namespace, list[int]]:
    """A made-up SCRIPT.md with the given `[INSERT]` lines under one spoken line -> (bake's arguments, their line numbers)."""
    sc = script_common()
    share, ins = f"{sc.EMOJI['SCREENSHARE']} `[SCREENSHARE]`", sc.EMOJI["INSERT"]
    lines = ["# demo", "", "## CH1 - THE DEMO", "", f"{share} Two months ago, everybody was calling the bottom."]
    lines += [f"{ins} {x}" for x in inserts]
    lines += [f"{share} They were early."]
    path = tmp_path / "SCRIPT.md"
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    a = argparse.Namespace(script=str(path), spine=str(tmp_path / "spine.mp4"), words=str(tmp_path / "spine.medium-words.json"),
                           clips_dir=None, out_dir=None, at=None, allow_noisy=False)
    return a, [i for i, x in enumerate(lines, 1) if "[INSERT" in x]


def bake_exit(a: argparse.Namespace, finder: Finder) -> str:
    """Run the lifted bake to its first stop and return the message it stopped with."""
    bake = lifted(finder)["bake"]
    assert callable(bake)
    try:
        bake(a)
    except SystemExit as e:
        return str(e.code)
    raise AssertionError("bake ran to the end with every tool faked")


MALFORMED = ("`[INSERT]` a montage of people calling the bottom",     # no id at all
             "`[INSERT]` CLIP-BOTTOM a montage, no colon after the id",  # the id with no colon
             "`[INSERT CLIP-BOTTOM]`: the id inside the brackets")       # an argument in the tag


def test_a_malformed_insert_stops_before_any_clip_is_looked_for(tmp_path: Path) -> None:
    for line in MALFORMED:
        a, (n,) = script(tmp_path, line)
        finder = Finder()
        msg = bake_exit(a, finder)
        assert f"script line {n}:" in msg and "`[INSERT]` CLIP-<NAME>: what plays" in msg, msg
        assert finder.calls == [], f"bake looked for clips of a line with no id: {finder.calls}"


def test_the_two_old_stops_are_unchanged_and_checked_first(tmp_path: Path) -> None:
    a, _ = script(tmp_path)
    assert bake_exit(a, Finder()) == "the script has no `[INSERT]` line"
    for pair in ((MALFORMED[0], "`[INSERT]` CLIP-BOTTOM: four clips"), ("`[INSERT]` CLIP-BOTTOM: four clips", MALFORMED[0])):
        a, _ = script(tmp_path, *pair)
        finder = Finder()
        assert bake_exit(a, finder) == ONE_PER_VIDEO
        assert finder.calls == []


def test_a_well_formed_insert_goes_on_to_its_clips(tmp_path: Path) -> None:
    a, _ = script(tmp_path, "`[INSERT]` CLIP-BOTTOM: four clips of people calling the bottom")
    finder = Finder()
    msg = bake_exit(a, finder)
    clips_dir = Path(a.script).resolve().parent / "assets" / "clip-inserts"
    assert finder.calls == [(clips_dir, "CLIP-BOTTOM")]
    assert msg == f"no clips: expected {clips_dir}/CLIP-BOTTOM-<n>-<slug>.mp4 (captured with capture_clip_insert.py --no-caption)"
