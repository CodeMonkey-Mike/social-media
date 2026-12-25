"""Pins what `run.py publish` refuses (Mike's order D3-1, roadmap D3): each refusal's words, its stream, its exit code, what
was said and made before it, and which of two faults it tells of. And when it loads publish-shorts.py. The same before and
after its code is cut into modules.

The batch is test_run_publish.py's. The checks of publish-meta.json are publish-shorts.py's own, for real.

Run: python -m pytest -q -p no:cacheprovider video-creation/livestream-repurpose/graph/test_run_publish_refusals.py
"""
from __future__ import annotations

import importlib
import importlib.util
import sys
from collections.abc import Generator
from pathlib import Path
from typing import Any

import pytest

import run
from fake_segments import GRAPH, FakeSegments, one_state
from test_run_publish import ASKED, ETF, GOOD_RUN, HALVING, HELD_BACK, META, PROGRESS, RATES, WORDS, batch_to_publish

FOLDER = "<root>/repo/video-creation/shorts/kaspa"
STAGED = "<root>/repo/schedule-tweets/shorts"
NEEDS_META = ("! The judgment fields (hook/caption/tags/title) must land on disk BEFORE the publish segment runs (the "
              "handoff contract).\n")
NOTHING_READY = "! no clip is at '7-built' with a PASS gate yet - nothing to publish.\n"
A_CLIP: dict[str, Any] = {"slug": "halving", **WORDS}


@pytest.fixture(name="repo")
def made_up_repo(tmp_path: Path) -> Generator[FakeSegments]:
    with batch_to_publish(tmp_path) as repo:
        yield repo


def put(repo: FakeSegments, name: str, data: object) -> None:
    """A file of the batch. None: it isn't there."""
    if data is None:
        (repo.shorts / name).unlink()
    else:
        repo.put_file(repo.shorts / name, data)


# ── each refusal ────────────────────────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize("options", [[], ["--batch", ""], ["--test-sandbox", "box"]])
def test_a_real_run_needs_a_batch(repo: FakeSegments, options: list[str]) -> None:
    call = repo.call("publish", *options)
    assert (call.said, call.code) == ("! --batch is required for a real run.\n", 1)
    assert repo.files(repo.here) == []                      # the sandbox isn't made either


@pytest.mark.parametrize(("name", "data", "said"), [
    ("publish-meta.json", None, f"! publish-meta.json not found: {FOLDER}/publish-meta.json\n{NEEDS_META}"),
    ("progress.json", '{"clips": ', "! progress.json unparseable: Expecting value: line 1 column 11 (char 10)\n"),
    ("progress.json", None, f"! progress.json missing/empty: {FOLDER}/progress.json\n"),
    ("progress.json", "[]", f"! progress.json missing/empty: {FOLDER}/progress.json\n"),
    ("progress.json", "[7]", f"! progress.json missing/empty: {FOLDER}/progress.json\n"),
    ("progress.json", {}, f"! progress.json missing/empty: {FOLDER}/progress.json\n"),
    ("progress.json", {"clips": []}, f"! progress.json missing/empty: {FOLDER}/progress.json\n"),
    ("progress.json", {"clips": [RATES, {**HALVING, "gate": "BLOCKED"}]},
     f"{NOTHING_READY}!   pending: ['rates', 'halving']\n")])
def test_a_refusal(repo: FakeSegments, name: str, data: object, said: str) -> None:
    put(repo, name, data)
    call = repo.call("publish", "--batch", "kaspa")
    assert (call.said, call.code, call.crash) == (ASKED + said, 1, None)
    assert (repo.invoked, repo.data.exists(), repo.files(repo.here)) == ([], False, [])


def test_a_place_of_its_own_that_is_not_there(repo: FakeSegments) -> None:
    call = repo.call("publish", "--batch", "kaspa", "--meta", "m.json")
    assert (call.said, call.code) == (f"{ASKED}! publish-meta.json not found: <root>/here/m.json\n{NEEDS_META}", 1)
    call = repo.call("publish", "--batch", "kaspa", "--progress-json", "p.json")
    assert (call.said, call.code) == (f"{ASKED}! progress.json missing/empty: p.json\n", 1)


@pytest.mark.parametrize(("clip", "said"), [
    ({**A_CLIP, "hook": "a — b"}, "ERROR: em/en dash in publish-meta.json entry 'halving' (persona hard rule) — fix the meta "
     "before publishing"),
    ({**A_CLIP, "caption": "a #tag"}, "ERROR: hashtag in publish-meta.json caption for 'halving' — captions are stored "
     "HASHTAG-FREE; tags[] is the source of truth"),
    ({**A_CLIP, "tags": []}, "ERROR: publish-meta.json entry 'halving' missing hook/caption/tags (meta entries must be "
     "complete)"),
    (WORDS, "ERROR: publish-meta.json clip without a slug")])
def test_a_meta_file_publish_shorts_refuses(repo: FakeSegments, clip: object, said: str) -> None:
    """It ends the run with a text of its own instead of an exit code."""
    put(repo, "publish-meta.json", {"clips": [clip]})
    call = repo.call("publish", "--batch", "kaspa")
    assert (call.said, call.code, repo.invoked) == (ASKED, said, [])


def test_a_ready_clip_without_its_render(repo: FakeSegments) -> None:
    (repo.renders / "4-etf.mp4").unlink()
    call = repo.call("publish", "--batch", "kaspa")
    assert (call.said, call.code) == (
        f"{ASKED}{HELD_BACK}! render missing for clip 4 (etf): <root>/remotion/out/kaspa/4-etf.mp4\n", 1)
    assert (repo.invoked, repo.data.exists()) == ([], False)


def test_a_ready_clip_without_its_words(repo: FakeSegments) -> None:
    put(repo, "publish-meta.json", {"clips": META["clips"][:1]})
    call = repo.call("publish", "--batch", "kaspa")
    assert (call.said, call.code) == (
        f"{ASKED}{HELD_BACK}! publish-meta.json has no entry for 'etf' — every surviving clip needs its judgment fields "
        "before the segment runs.\n", 1)
    assert (repo.invoked, repo.data.exists()) == ([], False)


def test_the_remotion_repo_is_asked_for_only_without_an_out_root(repo: FakeSegments) -> None:
    repo.no_remotion = RuntimeError("no Remotion repo")
    call = repo.call("publish", "--batch", "kaspa")
    assert (call.said, call.crash) == (ASKED, repo.no_remotion)
    call = repo.call("publish", "--batch", "kaspa", "--out-root", str(repo.renders.parent))
    assert (call.said, call.code) == (GOOD_RUN.replace(ASKED, ""), 0)


# ── the --date trap ─────────────────────────────────────────────────────────────────────────────────────────────────
def refused(others: list[str], date: str) -> str:
    """A path in a list is printed with its backslashes doubled."""
    shown = ", ".join(f"'<root>//repo//schedule-tweets//shorts//{name}'" for name in others)
    return (f"{ASKED}{HELD_BACK}! REFUSED: this batch is already staged under a different date: [{shown}]\n"
            f"! Pass --date {date} to resume that publish instead of double-queuing.\n")


def said_of(repo: FakeSegments, *options: str) -> str:
    """With the root also tidied where its backslashes are doubled."""
    call = repo.call("publish", "--batch", "kaspa", *options)
    return call.said.replace(str(repo.root).replace("\\", "//"), "<root>")


@pytest.mark.parametrize(("staged", "others", "date"), [
    (["kaspa-2026-12-01"], ["kaspa-2026-12-01"], "2026-12-01"),
    (["kaspa-2026-12-24", "kaspa-2026-12-20", "kaspa-2026-12-01"], ["kaspa-2026-12-01", "kaspa-2026-12-20"], "2026-12-01"),
    # another batch whose name begins with this one's: refused too, with a date that is none
    (["kaspa-vprogs-2026-12-01"], ["kaspa-vprogs-2026-12-01"], "vprogs-2026-12-01")])
def test_a_batch_that_is_staged_under_another_date(repo: FakeSegments, staged: list[str], others: list[str],
                                                   date: str) -> None:
    for name in staged:
        (repo.repo / "schedule-tweets" / "shorts" / name).mkdir(parents=True)
    assert said_of(repo) == refused(others, date)
    assert (repo.invoked, repo.data.exists()) == ([], False)


def test_the_date_it_is_staged_under_goes_on(repo: FakeSegments) -> None:
    (repo.repo / "schedule-tweets" / "shorts" / "kaspa-2026-12-01").mkdir(parents=True)
    assert repo.call("publish", "--batch", "kaspa").code == 1
    assert repo.call("publish", "--batch", "kaspa", "--date", "2026-12-01").code == 0


def test_the_trap_is_looked_for_in_the_dest_root_given(repo: FakeSegments) -> None:
    (repo.here / "d" / "kaspa-2026-12-01").mkdir(parents=True)
    call = repo.call("publish", "--batch", "kaspa", "--dest-root", "d")
    assert "! REFUSED: this batch is already staged under a different date: ['d//kaspa-2026-12-01']\n" in call.said


# ── which of two faults it tells of ─────────────────────────────────────────────────────────────────────────────────
def test_the_first_fault_is_told(repo: FakeSegments) -> None:
    """All of them at once, then one less each time."""
    (repo.renders / "1-halving.mp4").unlink()
    put(repo, "publish-meta.json", None)
    put(repo, "progress.json", "[")
    (repo.repo / "schedule-tweets" / "shorts" / "kaspa-2026-12-01").mkdir(parents=True)
    said = [last_line(repo)]
    put(repo, "publish-meta.json", {"clips": [{**A_CLIP, "hook": ""}]})
    said.append(str(repo.call("publish", "--batch", "kaspa").code))
    put(repo, "publish-meta.json", {"clips": []})
    said.append(last_line(repo))
    put(repo, "progress.json", {"clips": [RATES]})
    said.append(last_line(repo))
    put(repo, "progress.json", {"clips": [HALVING, ETF]})
    said.append(last_line(repo))
    (repo.repo / "schedule-tweets" / "shorts" / "kaspa-2026-12-01").rmdir()
    said.append(last_line(repo))
    repo.put_file(repo.renders / "1-halving.mp4", "no real video")
    (repo.renders / "4-etf.mp4").unlink()                   # clip by clip: its render, then its words, then the next
    said.append(last_line(repo))
    put(repo, "publish-meta.json", {"clips": [A_CLIP]})
    said.append(last_line(repo))
    assert said == [
        NEEDS_META[:-1], "ERROR: publish-meta.json entry 'halving' missing hook/caption/tags (meta entries must be complete)",
        "! progress.json unparseable: Expecting value: line 1 column 2 (char 1)", "!   pending: ['rates']",
        "! Pass --date 2026-12-01 to resume that publish instead of double-queuing.",
        "! render missing for clip 1 (halving): <root>/remotion/out/kaspa/1-halving.mp4",
        "! publish-meta.json has no entry for 'halving' — every surviving clip needs its judgment fields before the segment "
        "runs.", "! render missing for clip 4 (etf): <root>/remotion/out/kaspa/4-etf.mp4"]
    assert repo.invoked == []


def last_line(repo: FakeSegments) -> str:
    return repo.call("publish", "--batch", "kaspa").said.splitlines()[-1]


# ── a clip without a slug, and a file of another shape ──────────────────────────────────────────────────────────────
def test_a_ready_clip_without_a_slug_stops_the_run_before_anything_is_said(repo: FakeSegments) -> None:
    for others in ([RATES], []):
        put(repo, "progress.json", {"clips": [HALVING, {"n": 2, "phase": "7-built", "gate": "PASS"}, *others]})
        call = repo.call("publish", "--batch", "kaspa")
        assert (call.said, repr(call.crash)) == (ASKED, "KeyError('slug')")


def test_a_held_back_clip_without_a_slug_stops_the_run_when_it_is_named(repo: FakeSegments) -> None:
    put(repo, "progress.json", {"clips": [RATES, {"n": 3}]})
    call = repo.call("publish", "--batch", "kaspa")
    assert (call.said, repr(call.crash)) == (ASKED + NOTHING_READY, "KeyError('slug')")
    put(repo, "progress.json", {"clips": [HALVING, RATES, {"n": 3}, ETF]})
    call = repo.call("publish", "--batch", "kaspa")
    assert (call.said, repr(call.crash)) == (
        ASKED + HELD_BACK[:HELD_BACK.index("    - mining")], "KeyError('slug')")


@pytest.mark.parametrize(("name", "data", "said", "crash"), [
    ("publish-meta.json", "[]", ASKED, AttributeError), ("progress.json", {"clips": ["halving"]}, ASKED, AttributeError),
    ("progress.json", {"clips": 7}, ASKED, TypeError),
    ("progress.json", {"clips": [{**HALVING, "slug": 7}]}, ASKED, TypeError)])
def test_a_file_of_another_shape_breaks_before_the_graph(repo: FakeSegments, name: str, data: object, said: str,
                                                         crash: type[Exception]) -> None:
    put(repo, name, data)
    call = repo.call("publish", "--batch", "kaspa")
    assert (call.said, type(call.crash)) == (said, crash)
    assert (repo.invoked, repo.data.exists()) == ([], False)


# ── publish-shorts.py ───────────────────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize("options", [["--help"], ["--stub", "ok"], [], ["--no-such-option"]])
def test_the_script_is_loaded_before_it_reads_its_options(repo: FakeSegments, options: list[str]) -> None:
    (repo.repo / "scripts" / "publish-shorts.py").unlink()
    call = repo.call("publish", *options)
    assert (call.said, type(call.crash)) == ("", FileNotFoundError)


def test_run_py_comes_without_the_script(monkeypatch: pytest.MonkeyPatch) -> None:
    """`run.py status` never loads it: run.py and every module beside it, loaded anew, doesn't."""
    def load(name: str, *_: object) -> None:
        raise AssertionError(f"{name} is loaded by its path")
    monkeypatch.setattr(importlib.util, "spec_from_file_location", load)
    monkeypatch.setattr(sys, "path", [*sys.path])
    for name, module in [*sys.modules.items()]:
        if Path(vars(module).get("__file__") or "").parent == GRAPH:
            monkeypatch.delitem(sys.modules, name)
    assert importlib.import_module("run") is not run


def test_the_meta_the_prefix_and_the_number_are_the_scripts_own(repo: FakeSegments) -> None:
    """What the subcommand takes from publish-shorts.py, loaded anew for each run, and what it asks it with."""
    repo.put_file(repo.repo / "scripts" / "publish-shorts.py", '''\
import re
NUM_PREFIX = re.compile("^h")
print(f"<{__name__} loaded>")
def load_meta(path):
    print(f"<meta of {path!r}>")
    return ["alving", "04-etf"]
def derive_prefix(batch):
    return f"<{batch}>"
''')
    for render in ("1-alving.mp4", "4-04-etf.mp4"):
        repo.put_file(repo.renders / render, "no real video")
    put(repo, "progress.json", PROGRESS)
    call = repo.call("publish", "--batch", "kaspa")
    kind = type(repo.root).__name__
    assert call.said == (f"<publish_shorts loaded>\n{ASKED}<meta of {kind}('{repo.root.as_posix()}/repo/video-creation/shorts/"
                         "kaspa/publish-meta.json')>\n" + GOOD_RUN.replace(ASKED, ""))
    assert [clip["id"] for clip in one_state(repo)["expected"]] == ["<kaspa>-20261224-alving", "<kaspa>-20261224-04-etf"]
    assert repo.call("publish", "--stub", "ok").said.startswith("<publish_shorts loaded>\n<publish graph built>\n")
