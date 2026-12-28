"""Pins scripts/publish-shorts.py (Mike's order D3-2, roadmap D3): its options, which renders it stages, the files it
copies, the bytes of the queue file, every line it prints and how it ends, the same before and after its main is split.

IT IS NEVER RUN: a run moves a finished batch into Mike's live posting queue. fake_shorts(), the only place that loads
it, first replaces all it reaches outside itself: the repo's root and the Remotion repo (folders under tmp_path),
ffprobe, the clock, and every start of a process. The queue is a made-up file, and the renders are a few bytes each. A
run that names no queue file is a dry one: with a stand-in missing it only reads the live queue. What stops a run:
test_publish_shorts_refusals.py, on the same made-up batch.

Run: python -m pytest -q -p no:cacheprovider scripts/test_publish_shorts.py
"""
from __future__ import annotations

import importlib.util
import json
import os
import shutil
import subprocess
import sys
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta
from pathlib import Path
from types import ModuleType, SimpleNamespace
from typing import Any, NoReturn

import pytest

SCRIPT = Path(__file__).resolve().parent / "publish-shorts.py"
TODAY, NOW = date(2026, 12, 26), datetime(2026, 12, 26, 9, 30, 0, 250_000)
OLD: list[dict[str, Any]] = [{"slug": "zebra", "id": "k-20261224-zebra", "title": "Zebra ₿"}, {"id": "a-1", "views": None}]
WORDS: dict[str, Any] = {"hook": "A hook", "caption": "A caption", "tags": ["kaspa", "btc"]}
META = {"batch": "kaspa", "clips": [{"slug": "halving", "title": "The halving", **WORDS}, {"slug": "etf", **WORDS}]}
PROGRESS = {"clips": [{"slug": "halving", "title": "Not this one"}, {"slug": "etf", "title": "ETF's day"}]}
HELP = """\
usage: publish-shorts.py [-h] [--date DATE] [--id-prefix ID_PREFIX] [--out-root OUT_ROOT]
                         [--dest-root DEST_ROOT] [--shorts-json SHORTS_JSON]
                         [--progress-json PROGRESS_JSON] [--meta META] [--only-slugs ONLY_SLUGS]
                         [--dry-run]
                         batch

Move a finalized shorts batch into the publishing queue.

positional arguments:
  batch                 batch name, e.g. meme-coins (matches <the Remotion repo>/out/<batch>/)

options:
  -h, --help            show this help message and exit
  --date DATE           YYYY-MM-DD (default: today)
  --id-prefix ID_PREFIX
                        id prefix (default: derived from batch, e.g. mc)
  --out-root OUT_ROOT
  --dest-root DEST_ROOT
  --shorts-json SHORTS_JSON
  --progress-json PROGRESS_JSON
                        default: video-creation/shorts/<batch>-progress.json
  --meta META           publish-meta.json with hook/caption/tags per clip (default: video-
                        creation/shorts/<batch>/publish-meta.json if present)
  --only-slugs ONLY_SLUGS
                        comma-separated slugs to stage; everything else in the render folder is
                        IGNORED. This is how INCREMENTAL publishing stays safe: a finished mp4 on
                        disk is NOT a completion signal (a blocked or superseded render can be
                        sitting right next to a good one), so the caller passes the set that is
                        actually 7-built with a PASS gate. Omit to stage every mp4 present.
  --dry-run             print what would happen; write nothing
"""
USAGE = HELP.partition("\n\n")[0] + "\n"
NO_TITLES, NO_META = "none found — title will be blank", "none — hook/caption/tags left blank"
NEXT_WITH_META = """
NEXT: entries were filled from publish-meta.json; run `python scripts/persona-lint.py` before posting.
"""
NEXT_WITHOUT_META = """
NEXT: fill in hook / caption / tags for the new stub entries in shorts.json
  -> Write them in Mike's PERSONA VOICE: read persona/persona.json first
     (no em dashes, cashtags, hashtags on their own line, etc.).
  -> Then run `python scripts/persona-lint.py` to catch any AI-tells before posting.
"""


def sized(width: object, height: object, seconds: object) -> bytes:
    """What ffprobe says of a file."""
    return json.dumps({"streams": [{"width": width, "height": height}], "format": {"duration": seconds}}).encode()


def queue_bytes(*new: dict[str, object]) -> bytes:
    """The queue file as the script writes it: the old entries as they were, then the new ones."""
    data = {"$note": "made up", "shorts": [*OLD, *new], "after": "₿"}
    return (json.dumps(data, indent=2, ensure_ascii=False) + "\n").replace("\n", os.linesep).encode()


def entry(slug: str, file: str, **fields: object) -> dict[str, object]:
    """One new entry, key for key in the order they are written. A field that isn't named here goes at the end."""
    waiting = {"status": "pending", "posted_at": None, "url": None, "views": None, "views_captured_at": None,
               "caption_override": None}
    platforms = ("yt_shorts", "ig_reels", "x", "tiktok", "facebook", "rumble", "bitchute")
    return {"id": f"k-20261224-{slug}", "batch": "kaspa", "slug": slug, "source_livestream": "kaspa-2026-12-24",
            "source_clip": slug, "video_path": f"shorts/kaspa-2026-12-24/{file}", "thumbnail_path": None,
            "duration_seconds": 42.13, "width": 1080, "height": 1920, "title": "", "hook": "", "caption": "", "tags": [],
            "platforms": dict.fromkeys(platforms, waiting), "created_at": "2026-12-26T09:30:00", **fields}


def staging_lines(slug: str, file: str, title: str = "", seconds: float = 42.13) -> str:
    """What is said of a render that is copied and gets a new entry."""
    return (f"  copied            : {file} -> shorts/kaspa-2026-12-24/{file}\n"
            f"  entry ADDED       : k-20261224-{slug}  (title={title!r}, dur={seconds})\n\n")


@dataclass(frozen=True)
class Run:
    said: str
    error: object = None                # what it exits with: None when it came to its end
    stderr: str = ""                    # argparse's words only


@dataclass
class FakeShorts:
    """The batch `kaspa`: a queue with two old entries in it, and no render yet."""
    script: ModuleType
    root: Path
    patch: pytest.MonkeyPatch
    capsys: pytest.CaptureFixture[str]
    answers: dict[str, bytes | Exception] = field(default_factory=dict[str, "bytes | Exception"])    # ffprobe's, by file
    probed: list[tuple[list[str], int]] = field(default_factory=list[tuple[list[str], int]])
    now: datetime = NOW

    def __post_init__(self) -> None:
        self.repo = self.root / "repo"
        self.batch = self.repo / "video-creation" / "shorts" / "kaspa"
        self.renders = self.root / "out" / "kaspa"
        self.staged = self.root / "posts" / "kaspa-2026-12-24"
        self.queue = self.put(self.root / "queue.json", {"$note": "made up", "shorts": OLD, "after": "₿"})

    def put(self, path: Path, data: object) -> Path:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data if isinstance(data, bytes) else json.dumps(data).encode())
        return path

    def render(self, *files: str) -> None:
        for file in files:
            self.put(self.renders / file, f"the render {file}".encode())

    def contents(self) -> dict[str, bytes | None]:
        """Every file under the root and what is in it, and every folder."""
        return {p.relative_to(self.root).as_posix(): p.read_bytes() if p.is_file() else None for p in self.root.rglob("*")}

    def added(self) -> list[dict[str, Any]]:
        return json.loads(self.queue.read_bytes())["shorts"][len(OLD):]

    def run(self, *options: str) -> Run:
        """main() with a made-up place for all it reads and writes, but for the titles and the meta file."""
        return self.call("kaspa", "--date", "2026-12-24", "--out-root", str(self.root / "out"), "--dest-root",
                         str(self.root / "posts"), "--shorts-json", str(self.queue), *options)

    def call(self, *argv: str) -> Run:
        self.patch.setattr(sys, "argv", ["publish-shorts.py", *argv])
        error = None
        try:
            self.script.main()
        except SystemExit as stop:
            error = stop.code
        said, stderr = self.capsys.readouterr()
        return Run(said, error, stderr)

    def header(self, found: int, titles: str = "progress JSON", meta: str = "publish-meta.json") -> str:
        return f"""\
Batch 'kaspa'  date 2026-12-24  prefix 'k'
  source : {self.renders}
  dest   : {self.staged}
  queue  : {self.queue}
  titles : {titles}
  meta   : {meta}
  found  : {found} mp4(s)

"""

    # ── the stand-ins ──
    def probe(self, command: list[str], stderr: int) -> bytes:
        self.probed.append((command, stderr))
        answer = self.answers.get(Path(command[-1]).name, sized(1080, 1920, "42.126"))
        if isinstance(answer, Exception):
            raise answer
        return answer

    def look_at_the_clock(self) -> datetime:
        """Each look is a minute later than the one before."""
        now, self.now = self.now, self.now + timedelta(minutes=1)
        return now


def no_process(*command: object, **_: object) -> NoReturn:
    pytest.fail(f"a test tried to start {command}")


def fake_shorts(root: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> FakeShorts:
    """The script, loaded, with a stand-in for everything it reaches outside itself."""
    monkeypatch.setattr(sys, "path", [*sys.path])           # the script adds its folder to it
    monkeypatch.setattr(subprocess, "Popen", no_process)
    spec = importlib.util.spec_from_file_location("publish_shorts", SCRIPT)
    assert spec is not None
    assert spec.loader is not None
    script = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(script)
    shorts = FakeShorts(script, root, monkeypatch, capsys)
    monkeypatch.setattr(script, "REPO_ROOT", shorts.repo)
    monkeypatch.setattr(script, "remotion_dir", lambda: root / "remotion")
    monkeypatch.setattr(script, "dt", SimpleNamespace(date=SimpleNamespace(today=lambda: TODAY),
                                                      datetime=SimpleNamespace(now=shorts.look_at_the_clock)))
    monkeypatch.setattr(shutil, "which", {"ffprobe": "C:/ffprobe.exe"}.get)
    monkeypatch.setattr(subprocess, "check_output", shorts.probe)
    monkeypatch.setenv("COLUMNS", "100")
    monkeypatch.chdir(root)
    return shorts


def with_two_renders(shorts: FakeShorts) -> FakeShorts:
    """And their words and titles."""
    shorts.render("1-halving.mp4", "2-etf.mp4")
    shorts.answers["2-etf.mp4"] = sized(720, 1280, "61.5")
    shorts.put(shorts.batch / "publish-meta.json", META)
    shorts.put(shorts.batch / "progress.json", PROGRESS)
    return shorts


@pytest.fixture(name="shorts")
def made_up_batch(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> FakeShorts:
    return fake_shorts(tmp_path, monkeypatch, capsys)


@pytest.fixture(name="ready")
def made_up_batch_with_two_renders(shorts: FakeShorts) -> FakeShorts:
    return with_two_renders(shorts)


# ── a whole run ───────────────────────────────────────────────────────────────────────────────────────────────────────
def test_a_run(ready: FakeShorts) -> None:
    os.utime(ready.renders / "1-halving.mp4", (1_700_000_000, 1_700_000_000))
    assert ready.run() == Run(f"""\
{ready.header(2)}\
  copied            : 1-halving.mp4 -> shorts/kaspa-2026-12-24/1-halving.mp4
  entry ADDED       : k-20261224-halving  (title='The halving', dur=42.13)

  copied            : 2-etf.mp4 -> shorts/kaspa-2026-12-24/2-etf.mp4
  entry ADDED       : k-20261224-etf  (title="ETF's day", dur=61.5)

Done. added 2, skipped 0 existing, copied 2 file(s). shorts.json has 4 entries.
{NEXT_WITH_META}""")
    assert ready.queue.read_bytes() == queue_bytes(
        entry("halving", "1-halving.mp4", title="The halving", **WORDS),
        entry("etf", "2-etf.mp4", title="ETF's day", **WORDS, duration_seconds=61.5, width=720, height=1280,
              created_at="2026-12-26T09:31:00"))
    assert {p.name: p.read_bytes() for p in ready.staged.iterdir()} == {
        "1-halving.mp4": b"the render 1-halving.mp4", "2-etf.mp4": b"the render 2-etf.mp4"}
    assert (ready.staged / "1-halving.mp4").stat().st_mtime == 1_700_000_000       # copied with its own time


def test_a_second_run_adds_and_copies_nothing(ready: FakeShorts) -> None:
    ready.run()
    ready.put(ready.renders / "2-etf.mp4", b"rendered again since")
    ready.put(ready.queue, json.loads(ready.queue.read_bytes()))      # in another layout: a write would show
    before = ready.contents()
    ready.probed.clear()
    assert ready.run() == Run(f"""\
{ready.header(2)}\
  copy SKIP (exists): 1-halving.mp4
  entry SKIP (present): k-20261224-halving

  copy SKIP (exists): 2-etf.mp4
  entry SKIP (present): k-20261224-etf

Done. added 0, skipped 2 existing, copied 0 file(s). shorts.json has 4 entries.
""")
    assert (ready.contents(), ready.probed) == (before, [])


def test_an_entry_in_the_queue_still_gets_its_missing_file(shorts: FakeShorts) -> None:
    shorts.render("3-zebra.mp4", "4-new.mp4")
    assert shorts.run() == Run(f"""\
{shorts.header(2, NO_TITLES, NO_META)}\
  copied            : 3-zebra.mp4 -> shorts/kaspa-2026-12-24/3-zebra.mp4
  entry SKIP (present): k-20261224-zebra

  copied            : 4-new.mp4 -> shorts/kaspa-2026-12-24/4-new.mp4
  entry ADDED       : k-20261224-new  (title='', dur=42.13)

Done. added 1, skipped 1 existing, copied 2 file(s). shorts.json has 3 entries.
{NEXT_WITHOUT_META}""")
    assert (shorts.staged / "3-zebra.mp4").read_bytes() == b"the render 3-zebra.mp4"
    assert shorts.queue.read_bytes() == queue_bytes(entry("new", "4-new.mp4"))


def test_a_dry_run_writes_nothing(ready: FakeShorts) -> None:
    ready.render("3-zebra.mp4")
    before = ready.contents()
    assert ready.run("--dry-run") == Run(f"""\
{ready.header(3)}\
  copy [dry-run]    : 1-halving.mp4 -> shorts/kaspa-2026-12-24/1-halving.mp4
  entry [dry-run]   : k-20261224-halving  (title='The halving', dur=42.13)

  copy [dry-run]    : 2-etf.mp4 -> shorts/kaspa-2026-12-24/2-etf.mp4
  entry [dry-run]   : k-20261224-etf  (title="ETF's day", dur=61.5)

  copy [dry-run]    : 3-zebra.mp4 -> shorts/kaspa-2026-12-24/3-zebra.mp4
  entry SKIP (present): k-20261224-zebra

Done. would add 2, skipped 1 existing, copied 0 file(s). shorts.json has 2 entries.
""")
    assert ready.contents() == before


def test_a_dry_run_sees_a_copy_that_is_there(shorts: FakeShorts) -> None:
    shorts.render("1-halving.mp4")
    shorts.put(shorts.staged / "1-halving.mp4", b"staged before")
    assert shorts.run("--dry-run") == Run(f"""\
{shorts.header(1, NO_TITLES, NO_META)}\
  copy SKIP (exists): 1-halving.mp4
  entry [dry-run]   : k-20261224-halving  (title='', dur=42.13)

Done. would add 1, skipped 0 existing, copied 0 file(s). shorts.json has 2 entries.
""")


def test_two_renders_of_one_slug(shorts: FakeShorts) -> None:
    """Both are copied, and the second finds the first one's id in the queue. A dry run adds no id, so it counts both."""
    shorts.render("1-halving.mp4", "2-halving.mp4")
    assert shorts.run("--dry-run").said.endswith(
        "\nDone. would add 2, skipped 0 existing, copied 0 file(s). shorts.json has 2 entries.\n")
    assert shorts.run() == Run(f"""\
{shorts.header(2, NO_TITLES, NO_META)}\
{staging_lines('halving', '1-halving.mp4')}\
  copied            : 2-halving.mp4 -> shorts/kaspa-2026-12-24/2-halving.mp4
  entry SKIP (present): k-20261224-halving

Done. added 1, skipped 1 existing, copied 2 file(s). shorts.json has 3 entries.
{NEXT_WITHOUT_META}""")
    assert [e["video_path"] for e in shorts.added()] == ["shorts/kaspa-2026-12-24/1-halving.mp4"]


# ── which renders ─────────────────────────────────────────────────────────────────────────────────────────────────────
def test_the_order_of_the_renders(shorts: FakeShorts) -> None:
    """By the number in front, then by name. One without a number comes after 9998."""
    shorts.render("b.mp4", "10-ten.mp4", "2-two.mp4", "10000-last.mp4", "a.mp4", "_a.mp4", "2-second.mp4", "9998-end.mp4")
    order = {"second": "2-second.mp4", "two": "2-two.mp4", "ten": "10-ten.mp4", "end": "9998-end.mp4", "a": "a.mp4",
             "b": "b.mp4", "last": "10000-last.mp4"}
    assert shorts.run() == Run(f"""\
{shorts.header(7, NO_TITLES, NO_META)}\
{''.join(staging_lines(slug, file) for slug, file in order.items())}\
Done. added 7, skipped 0 existing, copied 7 file(s). shorts.json has 9 entries.
{NEXT_WITHOUT_META}""")
    assert [e["slug"] for e in shorts.added()] == [*order]
    assert shorts.script.sort_key(Path("out/a.mp4")) == (9999, "a")


def test_only_some_slugs(ready: FakeShorts) -> None:
    ready.render("3-mining.mp4", "10-rates.mp4")
    assert ready.run("--only-slugs", " etf ,zebra,, halving,ape,mole, cat,fox ") == Run(f"""\
  NOTE   : 5 requested slug(s) have no render yet: ape, cat, fox, mole, zebra
  HELD   : 2 render(s) present but NOT staged (not in --only-slugs): 3-mining.mp4, 10-rates.mp4
{ready.header(2)}\
{staging_lines('halving', '1-halving.mp4', 'The halving')}{staging_lines('etf', '2-etf.mp4', "ETF's day", 61.5)}\
Done. added 2, skipped 0 existing, copied 2 file(s). shorts.json has 4 entries.
{NEXT_WITH_META}""")
    assert [e["slug"] for e in ready.added()] == ["halving", "etf"]
    assert sorted(p.name for p in ready.staged.iterdir()) == ["1-halving.mp4", "2-etf.mp4"]


@pytest.mark.parametrize(("slugs", "said"), [
    ("", ""), ("halving,etf", ""),
    ("halving,etf,ape", "  NOTE   : 1 requested slug(s) have no render yet: ape\n"),
    ("etf", "  HELD   : 1 render(s) present but NOT staged (not in --only-slugs): 1-halving.mp4\n")])
def test_what_only_slugs_says(ready: FakeShorts, slugs: str, said: str) -> None:
    assert ready.run("--only-slugs", slugs).said.startswith(f"{said}Batch 'kaspa'")


# ── an entry's fields ─────────────────────────────────────────────────────────────────────────────────────────────────
def test_a_link_to_the_long_video(ready: FakeShorts) -> None:
    clips = [{"slug": "halving", **WORDS, "related_longform_url": "https://youtu.be/x"},
             {"slug": "etf", **WORDS, "related_longform_url": ""}]
    ready.put(ready.batch / "publish-meta.json", {"clips": clips})
    ready.run()
    halving, etf = ready.added()
    assert (list(halving)[-1], halving["related_longform_url"]) == ("related_longform_url", "https://youtu.be/x")
    assert "related_longform_url" not in etf


def test_words_and_titles_are_found_with_and_without_the_number(shorts: FakeShorts) -> None:
    """A clip's folder has a number in front (`02-etf`), a render's slug has lost its own."""
    shorts.render("1-halving.mp4", "2-etf.mp4", "3-70-percent.mp4", "4-rates.mp4")
    shorts.put(shorts.batch / "progress.json", {"clips": [
        {"slug": "01-halving", "title": "Halving"}, {"slug": "02-etf", "title": "ETF"}, {"slug": "70-percent", "title": "70%"}]})
    shorts.put(shorts.batch / "publish-meta.json", {"clips": [
        {"slug": "02-etf", **WORDS, "title": ""}, {"slug": "70-percent", **WORDS, "title": "Seventy"}]})
    shorts.run()
    assert [(e["title"], e["hook"], e["tags"]) for e in shorts.added()] == [
        ("Halving", "", []), ("ETF", "A hook", ["kaspa", "btc"]), ("Seventy", "A hook", ["kaspa", "btc"]), ("", "", [])]


def test_a_slug_as_it_is_written_goes_before_one_that_lost_its_number(shorts: FakeShorts) -> None:
    slugs = ("etf", "01-etf", "02-rates", "rates", "2-rates")
    titles = shorts.put(shorts.root / "titles.json", {"clips": [
        *({"slug": slug, "title": f"T {slug}"} for slug in slugs), {"title": "no slug"}, {"slug": "untitled"}]})
    keys = {"etf": "etf", "01-etf": "01-etf", "02-rates": "02-rates", "rates": "rates", "2-rates": "2-rates"}
    assert shorts.script.load_titles(titles) == {**{k: f"T {slug}" for k, slug in keys.items()}, "untitled": ""}
    meta = shorts.put(shorts.root / "meta.json", {"clips": [{"slug": slug, **WORDS} for slug in slugs]})
    assert {k: clip["slug"] for k, clip in shorts.script.load_meta(meta).items()} == keys


@pytest.mark.parametrize(("answer", "size"), [
    (sized(None, 1280, 7), (1080, 1280, 7.0)), (sized(720, None, "8.004"), (720, 1920, 8.0)),
    (sized(720, 1280, None), (720, 1280, None)), (b'{"streams": [{"width": 720}]}', (720, 1920, None)),
    (b'{"streams": [], "format": {"duration": "9"}}', (1080, 1920, 9.0)), (b'{"format": {}}', (1080, 1920, None)),
    (b"not JSON", (1080, 1920, None)), (sized(720, 1280, "N/A"), (1080, 1920, None)),
    (subprocess.CalledProcessError(1, "ffprobe"), (1080, 1920, None))])
def test_what_ffprobe_says(shorts: FakeShorts, answer: bytes | Exception, size: tuple[int, int, float | None]) -> None:
    shorts.render("1-halving.mp4")
    shorts.answers["1-halving.mp4"] = answer
    assert f"  (title='', dur={size[2]})\n\nDone." in shorts.run().said
    made, = shorts.added()
    assert (made["width"], made["height"], made["duration_seconds"]) == size
    assert shorts.probed == [(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                               "stream=width,height:format=duration", "-of", "json",
                               str(shorts.renders / "1-halving.mp4")], subprocess.STDOUT)]


def test_no_ffprobe_on_this_machine(shorts: FakeShorts, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(shutil, "which", {}.get)
    shorts.render("1-halving.mp4")
    assert "(title='', dur=None)\n" in shorts.run().said
    assert (shorts.queue.read_bytes(), shorts.probed) == (
        queue_bytes(entry("halving", "1-halving.mp4", duration_seconds=None)), [])


# ── its options and the places it uses without them ───────────────────────────────────────────────────────────────────
def test_the_help(shorts: FakeShorts) -> None:
    assert shorts.call("--help") == Run(HELP, 0)


def test_the_places_it_uses_when_no_option_names_one(shorts: FakeShorts) -> None:
    render = shorts.put(shorts.root / "remotion" / "out" / "market-update" / "1-halving.mp4", b"a render")
    queue = shorts.put(shorts.repo / "schedule-tweets/data/shorts.json", {"shorts": []})    # the live queue's place: dry runs only
    assert shorts.call("market-update", "--dry-run") == Run(f"""\
Batch 'market-update'  date 2026-12-26  prefix 'mu'
  source : {render.parent}
  dest   : {shorts.repo / 'schedule-tweets' / 'shorts' / 'market-update-2026-12-26'}
  queue  : {queue}
  titles : {NO_TITLES}
  meta   : {NO_META}
  found  : 1 mp4(s)

  copy [dry-run]    : 1-halving.mp4 -> shorts/market-update-2026-12-26/1-halving.mp4
  entry [dry-run]   : mu-20261226-halving  (title='', dur=42.13)

Done. would add 1, skipped 0 existing, copied 0 file(s). shorts.json has 0 entries.
""")


@pytest.mark.parametrize(("batch", "prefix"), [("meme-coins", "mc"), ("toccata", "t"), ("a--b", "ab"), ("---", "--")])
def test_the_prefix_of_a_batch(shorts: FakeShorts, batch: str, prefix: str) -> None:
    assert shorts.script.derive_prefix(batch) == prefix


def test_a_prefix_of_your_own(ready: FakeShorts) -> None:
    assert ready.run("--id-prefix", "mine").said.startswith("Batch 'kaspa'  date 2026-12-24  prefix 'mine'\n")
    assert [e["id"] for e in ready.added()] == ["mine-20261224-halving", "mine-20261224-etf"]


@pytest.mark.parametrize(("files", "options", "title"), [
    (("kaspa/progress.json", "kaspa-progress.json", "own.json"), (), "kaspa/progress.json"),
    (("kaspa-progress.json", "own.json"), (), "kaspa-progress.json"),
    (("kaspa/progress.json", "kaspa-progress.json", "own.json"), ("--progress-json", "own.json"), "own.json"),
    (("kaspa/progress.json",), ("--progress-json", "not-there.json"), "")])
def test_which_file_has_the_titles(shorts: FakeShorts, files: tuple[str, ...], options: tuple[str, ...], title: str) -> None:
    shorts.render("1-halving.mp4")
    for file in files:
        place = shorts.root if file == "own.json" else shorts.batch.parent
        shorts.put(place / file, {"clips": [{"slug": "halving", "title": file}]})
    said = shorts.run(*options).said
    assert f"\n  titles : {'progress JSON' if title else 'none found — title will be blank'}\n" in said
    assert [e["title"] for e in shorts.added()] == [title]


@pytest.mark.parametrize("data", [b"not JSON", {"batch": "kaspa"}, {"clips": []}])
def test_a_progress_file_without_titles(ready: FakeShorts, data: object) -> None:
    ready.put(ready.batch / "progress.json", data)
    assert "\n  titles : none found — title will be blank\n" in ready.run().said
    assert [e["title"] for e in ready.added()] == ["The halving", ""]


def test_a_meta_file_of_your_own(ready: FakeShorts) -> None:
    own = ready.put(ready.root / "own-meta.json", {"clips": [{"slug": "etf", **WORDS, "hook": "Mine"}]})
    assert "\n  meta   : own-meta.json\n" in ready.run("--meta", str(own)).said
    assert [e["hook"] for e in ready.added()] == ["", "Mine"]


@pytest.mark.parametrize(("name", "data"), [("not-there.json", None), ("own.json", {"batch": "kaspa"}), ("own.json", {"clips": []})])
def test_a_meta_file_without_words(ready: FakeShorts, name: str, data: object) -> None:
    if data is not None:
        ready.put(ready.root / name, data)
    said = ready.run("--meta", name).said
    assert "\n  meta   : none — hook/caption/tags left blank\n" in said
    assert said.endswith(f" shorts.json has 4 entries.\n{NEXT_WITHOUT_META}")
