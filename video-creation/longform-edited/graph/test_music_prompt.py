"""Pins, letter for letter, the prompt the longform graph's music_plan node gives the music-placement-strategist, while
longform_graph.py is split into one module per stage (Mike's order D3-1, roadmap D3), and the chapters of AS-RECORDED.md that
it lists. What the node does around its agent is pinned in test_music_plan_node.py and test_music_plan_check.py.

The text below is what longform_graph.py made before the split. A path inside the project is written «DATA.md», and a {name}
is filled by its test. A prompt that changes on purpose changes here in the same commit.

Nothing real runs, and the made-up project is in pytest's temp folder: test_music_plan_node.py has the stand-ins. The agent
writes no plan here, so the node fails right after it.

Run: python -m pytest -q -p no:cacheprovider video-creation/longform-edited/graph/test_music_prompt.py
"""
from __future__ import annotations

import re
import sys
from collections.abc import Iterator
from pathlib import Path

import pytest

GRAPH = Path(__file__).resolve().parent
sys.path.insert(0, str(GRAPH))
import common as C  # noqa: E402
import longform_graph as G  # noqa: E402
from music_plan_samples import HEADERS, SPINE, make_project  # noqa: E402
from test_music_plan_node import CATALOG, AgentCall, Outside, run_state, stand_in  # noqa: E402

PROMPT = """\
Author the MUSIC bed plan for the longform-edited project `{name}` (folder `«.»`).
FINAL spine: `«{spine}»` ({length}s, 30 fps; every timecode in your plan is a FINAL-spine second, pre-card-pause; the comp routes them through sh()).
Chapter map (from AS-RECORDED.md `«AS-RECORDED.md»`, its FACE windows section tells you the face beats):
{chapters}
Register / gear map + the MUSIC-MOOD-PLAN with the track shortlist: `«SCREENPLAY.md»` (section MUSIC-MOOD-PLAN); rulings: `«PROJECT-LOG.md»`. Cover plan (the hard beats and marquee reveals the music must respect): `«COVER-PLAN.json»`.
Catalog with the precomputed waveform analysis: `{catalog}` (files under video-creation/assets/music/<folder>/).
Hard rules the graph verifies from disk: EVERY chapter above appears in `beds`; the beds cover the whole spine 0-{length}s with at most a 1.0s breath between them (no silent stretch); every `source_file` is an existing file path (absolute, or relative to the repo root); a bed whose file is shorter than its span MUST have cover 'loop' with a REMIX loop region: `loop_in_sec` and `loop_out_sec` on the beat grid, a whole number of bars apart inside one steady section, never a whole-file restart (music.md section LOOP); `level_db_under_vo` between -24 and -12; no em dashes anywhere. Prefer the instrumental variant under VO. Right-align the final bed so its ending lands on the last spoken word when the screenplay asks for it, and state the exact source_in that achieves it.
VARIETY RULE (the graph verifies it from disk with usage_ledger.py check): FIRST run `python video-creation/skills/usage-ledger/usage_ledger.py report --what music --exclude-project "{name}"` and pick against it. Anything it marks BLOCKED (the previous video used it) is off the table unless `«PROJECT-LOG.md»` records Mike waiving it (then add a top-level `usage_waivers` object naming it). Avoid what the last three videos used. Among the options that FIT the beat, prefer `fresh` (never used), then the least recently used. Fit comes first: never pick a wrong-mood option only because it is unused.
The screenplay's shortlist was written before this report existed: if a shortlisted track is BLOCKED or was used in the last three videos, replace it with a fresh track of the same role and say so in open_questions.
Return the JSON per your definition AND also save it to EXACTLY `«MUSIC-PLAN.json»` with Bash (a quoted heredoc)."""

THREE_CHAPTERS = """\
  - CH1 THE HOOK: 0.00-40.00s · card OFF · Bed A
  - CH2 THE DUMP: 40.00-70.00s · card ON "WHY IT DUMPED" · Bed B
  - CH3 THE END: 70.00-100.00s · card OFF · Bed C"""


@pytest.fixture
def project(tmp_path: Path) -> Path:
    return make_project(tmp_path / "music-video")


@pytest.fixture(autouse=True)
def outside(monkeypatch: pytest.MonkeyPatch, tmp_path: Path, project: Path) -> Iterator[Outside]:
    yield stand_in(monkeypatch, tmp_path, project)
    assert not (C.LANE_PROGRESS_DIR / f"{project.name}.json").exists(), "the node wrote the real dashboard heartbeat"


def expected(project: Path, chapters: str = THREE_CHAPTERS, spine: str = SPINE, length: str = "100.00") -> AgentCall:
    """The one call of the agent, each «path» of PROMPT made a path of the project."""
    text = PROMPT.format(name=project.name, spine=spine, length=length, chapters=chapters, catalog=CATALOG)
    prompt = re.sub("«(.+?)»", lambda path: str(project / path[1]), text)
    return AgentCall("music_plan", "music-placement-strategist", prompt, f"agent-music-{project.name}.log")


# ── the prompt ──────────────────────────────────────────────────────────────────────────────────────────────────────
def test_the_strategists_prompt(project: Path, outside: Outside) -> None:
    """None of the documents it names is opened, but for AS-RECORDED.md: they are not there."""
    G.music_plan(run_state(project))
    assert outside.calls == [expected(project)]


def test_a_redo_gets_the_same_prompt(project: Path, outside: Outside) -> None:
    (project / "MUSIC-PLAN.json").write_text("{}", encoding="utf-8")
    G.music_plan(run_state(project, "music_plan"))
    assert outside.calls == [expected(project)]


def test_the_spine_of_the_scope_and_its_length(project: Path, outside: Outside) -> None:
    for name in ("CH1.c.desilenced.mp4", "CH1.e.enhanced.mp4", "CH1.f.paused.mp4"):   # the last is a film of the build
        (project / "spine" / name).write_text("", encoding="utf-8")
    outside.lengths[project / "spine" / "CH1.e.enhanced.mp4"] = 61.23456
    G.music_plan(run_state(project, scope="CH1"))
    assert outside.calls == [expected(project, spine="spine/CH1.e.enhanced.mp4", length="61.23")]


def test_a_spine_ffprobe_cant_measure(project: Path, outside: Outside) -> None:
    """As it is today: the agent is told the video is 0.00 seconds long."""
    outside.lengths[project / SPINE] = None
    G.music_plan(run_state(project))
    assert outside.calls == [expected(project, length="0.00")]


def test_the_transitions_are_planned_by_the_same_rule(project: Path, outside: Outside) -> None:
    """The transition-strategist's prompt has it word for word, for the transitions."""
    G.transitions(run_state(project))
    (rule,) = (line for line in expected(project).prompt.splitlines(keepends=True) if line.startswith("VARIETY RULE"))
    assert rule.replace("--what music", "--what transitions") in outside.calls[0].prompt


# ── its chapter lines ───────────────────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize(("header", "line"), [
    ("### CH1 - THE HOOK (0-40)", "  - CH1 THE HOOK: 0.00-40.00s "),   # nothing after the seconds: the line ends in a space
    ("###  CH 12 :  Why,  so   (7.5-40.126)   card ON  ", "  - CH12 Why,  so: 7.50-40.13s card ON"),
    ("### CH2: A - B (1.00-2.00)·x", "  - CH2 A - B: 1.00-2.00s ·x"),
    ("### CH1 - (0-40)", "  - CH1 : 0.00-40.00s "),
    ("### CH2 - ONE\n### CH3 - TWO (1-2)", "  - CH3 TWO: 1.00-2.00s "),
    ("### CH4 - LATE (90-100)\n### CH1 - EARLY (0-90)", "  - CH4 LATE: 90.00-100.00s \n  - CH1 EARLY: 0.00-90.00s ")])
def test_a_chapter_header(project: Path, outside: Outside, header: str, line: str) -> None:
    (project / "AS-RECORDED.md").write_text(f"# AS-RECORDED\n{header}\nwords\n", encoding="utf-8")
    G.music_plan(run_state(project))
    assert outside.calls == [expected(project, chapters=line)]


@pytest.mark.parametrize("header", [
    "## CH1 - THE HOOK (0-40)", "#### CH1 - THE HOOK (0-40)", " ### CH1 - THE HOOK (0-40)", "### Chapter 1 - THE HOOK (0-40)",
    "### CH1 THE HOOK (0-40)", "### CH1 – THE HOOK (0-40)", "### CH1 - THE HOOK (0:00-0:40)", "### CH1 - THE HOOK (0 - 40)",
    "### CH1 - THE HOOK (PART 1) (0-40)"])
def test_a_line_that_is_no_chapter_header(project: Path, outside: Outside, header: str) -> None:
    """The chapter is missing from the map without a word, as it is today: the last one, with its part, is easy to write."""
    (project / "AS-RECORDED.md").write_text(f"{header}\n### CH2 - B (40-100)\n", encoding="utf-8")
    G.music_plan(run_state(project))
    assert outside.calls == [expected(project, chapters="  - CH2 B: 40.00-100.00s ")]


# ── the title cards, which come from the same headers ───────────────────────────────────────────────────────────────
def test_a_project_without_as_recorded_has_no_cards(tmp_path: Path) -> None:
    assert G.card_titles(tmp_path) == ([], [])


def test_the_cards_of_the_sample(project: Path) -> None:
    assert HEADERS in (project / "AS-RECORDED.md").read_text(encoding="utf-8")
    assert G.card_titles(project) == ([(40.0, "WHY IT DUMPED")], [])


@pytest.mark.parametrize(("tail", "cards", "untitled"), [
    ('card  ON"A"', [(1.5, "A")], []), ('card ON  "A B" · card ON "C"', [(1.5, "A B")], []), ("card ON", [], ["CH2"]),
    ("card ON · 'A'", [], ["CH2"]), ('card ON the title "A"', [], ["CH2"]), ('card on "A"', [], []), ('card ONLY "A"', [], []),
    ('card OFF "A"', [], [])])
def test_what_a_header_says_of_its_card(project: Path, tail: str, cards: list[tuple[float, str]], untitled: list[str]) -> None:
    (project / "AS-RECORDED.md").write_text(f"### CH 2 - B (1.5-40) {tail}\n", encoding="utf-8")
    assert G.card_titles(project) == (cards, untitled)
