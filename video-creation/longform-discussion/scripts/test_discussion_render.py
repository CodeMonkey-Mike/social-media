"""The two Markdown files discussion.py writes, pinned whole: CIRCUMSTANCES.md (`lint`) and RUNDOWN.md (`render`), with
what the commands print (order D3-1, ticket T19, 2026-12-24).

Each command runs on made-up data in a temp folder. Nothing outside is reached: `date` says it is 2026-11-20, no command
here loads market data, and the session is one Mike has already ruled on, so TOPICS.docx is never built. The real
circumstances/ and media/ folders are never read or written.

Run: python -m pytest -q -p no:cacheprovider video-creation/longform-discussion/scripts/test_discussion_render.py
"""
import argparse
import json
from datetime import date
from pathlib import Path
from typing import Self

import pytest

import discussion
from discussion_types import Json

FACT: Json = {"text": "Blocks are full", "source": "https://example.com/blocks", "read": "2026-11-19"}
OWN_FACT: Json = {"text": "KAS closed up 4%", "source": "computed: KAS", "read": "2026-11-18"}
CLIP: Json = {"kind": "clip", "label": "The founder", "id": "CLIP-1", "url": "https://example.com/v?x=1", "start": "1:10",
              "end": "1:25", "words": "it just works", "caption": "The founder, 2026", "context": "asked about speed"}
CHART: Json = {"kind": "chart", "label": "KAS weekly", "url": "https://example.com/kas"}


class Clock(date):
    @classmethod
    def today(cls) -> Self:
        return cls.fromisoformat("2026-11-20")


# ── the dataset ───────────────────────────────────────────────────────────────────────────────────────────────────────
def entry(eid: str, title: str, *tabs: Json, **more: object) -> Json:
    return {"id": eid, "title": title, "kind": "pattern", "status": "verified", "added": "2026-11-05",
            "when": {"summary": f"When {eid}.", "checks": []}, "point_out": [f"Look at {eid}"], "tabs": list(tabs),
            "sources": ["made up"], **more}


DATASET: Json = {
    "entries": [
        entry("full", "The full one", CHART, {**CHART, "kind": "x-post", "show": "Read the top line."}, CLIP,
              {"kind": "local", "label": "Our own chart", "url": "pending: after approval", "show": "One bar."},
              {"kind": "local", "label": "Another", "url": "pending"},
              point_out=["First", "Second"], mike_note="I like this one", mike_angle="Speed matters", careful=["Not a rule"],
              numbers=[{"text": "4 of 19", "basis": "computed: SPX", "read": "2026-11-05"}, {"text": "2 of 3", "basis": "b", "read": "r"}]),
        entry("bare", "The bare one", CHART, kind="precedent", status="unverified")],
    "videos": [
        {"scanned": "2026-11-05", "title": "Reality", "url": "https://example.com/r", "creator": "Ben", "published": "2026-11-04",
         "entries": ["full", "bare"]},
        {"scanned": "2026-11-06", "title": "Here", "url": "https://example.com/h", "creator": "Zack", "published": "2026-11-06",
         "entries": ["full"]}]}
TOP = ("# Market circumstances: what Mike can point out, and when\n\n"
       "_GENERATED from `circumstances.json`, do not hand-edit. Last scan {day}. Run `python scripts/discussion.py scan` for the "
       "live read._\n\n")
FULL_BODY = """
**Mike:** I like this one

**Point out:**
- First
- Second

**Checked numbers:**
- 4 of 19 (computed: SPX, read 2026-11-05)
- 2 of 3 (b, read r)

**Angle:** Speed matters

**Careful:**
- Not a rule

**Tabs:**
- Chart: [KAS weekly](https://example.com/kas).
- X-post: [KAS weekly](https://example.com/kas). Read the top line.
- Clip (15 s): [The founder](https://example.com/v?x=1&t=70s). "it just works"
- Local: Our own chart. One bar.
- Local: Another.

**Where it came from:**
- made up

"""
BARE_BODY = """
**Point out:**
- Look at bare

**Tabs:**
- Chart: [KAS weekly](https://example.com/kas).

**Where it came from:**
- made up

"""
VIDEOS = """## Videos scanned into this dataset

- 2026-11-05: [Reality](https://example.com/r), Ben (2026-11-04). Added: full, bare
- 2026-11-06: [Here](https://example.com/h), Zack (2026-11-06). Added: full
"""


class Shelf:
    """The dataset's three files, in a temp folder."""
    def __init__(self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
        self.dataset, self.view, self.scan = (tmp_path / n for n in ("circumstances.json", "CIRCUMSTANCES.md", "last-scan.json"))
        monkeypatch.setattr(discussion, "DATASET", self.dataset)
        monkeypatch.setattr(discussion, "DATASET_MD", self.view)
        monkeypatch.setattr(discussion, "LAST_SCAN", self.scan)
        monkeypatch.setattr(discussion, "date", Clock)

    def lint(self, data: Json) -> str:
        """Runs `lint` -> the view it wrote."""
        self.dataset.write_text(json.dumps(data), encoding="utf-8")
        assert discussion.cmd_lint(argparse.Namespace()) == 0
        return self.view.read_text(encoding="utf-8")


@pytest.fixture
def shelf(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> Shelf:
    return Shelf(monkeypatch, tmp_path)


def test_the_dataset_view_before_any_scan(shelf: Shelf, capsys: pytest.CaptureFixture[str]) -> None:
    assert shelf.lint(DATASET) == (
        TOP.format(day="2026-11-20")
        + "## The full one\n`full` · not scanned · pattern · verified · Mike flagged\n\n**When:** When full.\n" + FULL_BODY
        + "## The bare one\n`bare` · not scanned · precedent · unverified\n\n**When:** When bare.\n" + BARE_BODY + VIDEOS)
    assert capsys.readouterr().out == f"DATASET-LINT PASS entries=2 videos=2 view={shelf.view}\n"


def test_the_dataset_view_after_a_scan(shelf: Shelf) -> None:
    """The scan's day and states. A live entry shows its readings and a quiet one doesn't."""
    def scanned(full: str, bare: str) -> None:
        shelf.scan.write_text(json.dumps({"scanned": "2026-11-12", "results": [
            {"id": "full", "state": full, "readings": ["BTC -25.00%", "midterm"]},
            {"id": "bare", "state": bare, "readings": ["by hand"]}, {"id": "gone", "state": "LIVE", "readings": []}]}), encoding="utf-8")
    scanned("LIVE", "QUIET")
    assert shelf.lint(DATASET) == (
        TOP.format(day="2026-11-12")
        + "## The full one\n`full` · LIVE · pattern · verified · Mike flagged\n\n**When:** When full.\n- Now: BTC -25.00%\n- Now: midterm\n"
        + FULL_BODY + "## The bare one\n`bare` · QUIET · precedent · unverified\n\n**When:** When bare.\n" + BARE_BODY + VIDEOS)
    scanned("QUIET", "MANUAL")
    text = shelf.lint(DATASET)
    assert "`full` · QUIET · pattern · verified · Mike flagged\n\n**When:** When full.\n\n**Mike:**" in text
    assert "`bare` · MANUAL · precedent · unverified\n\n**When:** When bare.\n- Now: by hand\n\n**Point out:**" in text


def test_the_view_of_an_empty_dataset(shelf: Shelf, capsys: pytest.CaptureFixture[str]) -> None:
    assert shelf.lint({"entries": []}) == TOP.format(day="2026-11-20") + "## Videos scanned into this dataset\n\n"
    assert capsys.readouterr().out == f"DATASET-LINT PASS entries=0 videos=0 view={shelf.view}\n"


# ── a session ─────────────────────────────────────────────────────────────────────────────────────────────────────────
def topic(tid: int, title: str, *tabs: Json, **more: object) -> Json:
    return {"id": tid, "title": title, "status": "APPROVED", "why_now": "Today", "angle": "Speed", "tabs": list(tabs), **more}


def ruled_session(code_path: str) -> Json:
    """Mike's order is 3 then 1. Topic 2 is rejected, though the order still names it."""
    code = {"kind": "code", "label": "The graph", "path": code_path, "line": 2, "anchor": "def go", "url": f"vscode://file/{code_path}:2",
            "show": "Walk the loop.", "prompts": ["This is the loop"]}
    captured = {**CLIP, "file": "clips/01.mp4", "inspiring": ["You were early"], "facts": [{**FACT, "dropped": True}]}
    full = {**CHART, "highlights": ["blocks are full"], "inspiring": ["Patience pays"], "prompts": ["Look here", "And here"],
            "facts": [FACT, {**FACT, "text": "Gone", "dropped": True}, OWN_FACT], "careful": ["One week is not a trend"],
            "mike_notes": ["show the 4h"], "mike_edits": [{"was": "x", "now": "my own words"}]}
    return {
        "session": "demo", "channel": "ai", "researched": "2026-11-19", "approved_on": "2026-11-20", "order": [3, 2, 1],
        "video": {"titles": ["A", "B"], "kept": ["Title A", "Thumbnail B"]},
        "topics": [
            topic(1, "The code", code, {**CHART, "label": "Dropped", "prompts": ["p"], "dropped": True}, captured),
            topic(2, "Not this one", {**CHART, "facts": [FACT]}, status="REJECTED"),
            topic(3, "Full blocks", full, no_tab={"prompts": ["Say hello"], "careful": ["No dates"]}, mike_notes=["open big"],
                  mike_edits=[{"was": "y", "now": "bigger"}])]}


RUNDOWN = """# Rundown: demo

_Generated from TOPICS.json. Talking points, not a script: say it your way._

**Title and thumbnail you kept:**
- Title A
- Thumbnail B

## 1. Full blocks

**Your notes:**
- open big
- bigger


### No tab, on camera

- Say hello

**Careful:**
- No dates

### Tab 1, chart: KAS weekly

https://example.com/kas

**Your notes:**
- show the 4h
- my own words

- **Highlight:** "blocks are full"
- **Inspiring:** Patience pays
- Look here
- And here

**Facts:**
- Blocks are full ([source](https://example.com/blocks), read 2026-11-19)
- KAS closed up 4% (computed: KAS, read 2026-11-18)

**Careful:**
- One week is not a trend

## 2. The code

### Tab 2, code: The graph

{code}:2 Walk the loop.

- This is the loop

### Tab 3, clip: The founder

clips/01.mp4

- **Inspiring:** You were early
"""


@pytest.fixture
def folder(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> Path:
    """media/demo/ in a temp folder, with the code file the session's code tab cites beside it."""
    monkeypatch.setattr(discussion, "MEDIA", tmp_path / "media")
    (tmp_path / "graph.py").write_text("import os\ndef go():\n", encoding="utf-8")
    made = tmp_path / "media" / "demo"
    made.mkdir(parents=True)
    return made


def render(folder: Path, s: Json) -> int:
    (folder / "TOPICS.json").write_text(json.dumps(s), encoding="utf-8")
    return discussion.cmd_render(argparse.Namespace(session="demo"))


def test_the_rundown(folder: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    code = (tmp_path / "graph.py").as_posix()
    assert render(folder, ruled_session(code)) == 0
    assert (folder / "RUNDOWN.md").read_text(encoding="utf-8") == RUNDOWN.format(code=code)
    assert capsys.readouterr().out == (f"TOPICS-LINT PASS topics=3 approved=2 wrote={[str(folder / 'RUNDOWN.md')]}\n"
                                       "Length: 3 tabs, around 4 minutes at a source a minute.\n")
    assert sorted(f.name for f in folder.iterdir()) == ["RUNDOWN.md", "TOPICS.json"]


def test_the_smallest_rundown(folder: Path) -> None:
    """No kept titles, no notes, a clip not captured yet: its link stands in for the file."""
    s: Json = {"session": "small", "approved_on": "2026-11-20", "order": [1], "topics": [topic(1, "One", {**CLIP, "prompts": ["p"]})]}
    assert render(folder, s) == 0
    assert (folder / "RUNDOWN.md").read_text(encoding="utf-8") == (
        "# Rundown: small\n\n_Generated from TOPICS.json. Talking points, not a script: say it your way._\n\n"
        "## 1. One\n\n### Tab 1, clip: The founder\n\nhttps://example.com/v?x=1\n\n- p\n")


def test_his_notes_alone_and_his_rewordings_alone(folder: Path) -> None:
    """Either one gives a "Your notes" block, on a topic and on a tab."""
    said = {**CLIP, "prompts": ["p"]}
    s: Json = {"session": "notes", "approved_on": "2026-11-20", "order": [1, 2], "topics": [
        topic(1, "One", {**said, "mike_edits": [{"now": "tab edit"}]}, mike_notes=["topic note"]),
        topic(2, "Two", {**said, "mike_notes": ["tab note"]}, mike_edits=[{"now": "topic edit"}])]}
    assert render(folder, s) == 0
    _, one, two = (folder / "RUNDOWN.md").read_text(encoding="utf-8").split("\n## ")
    link = "clip: The founder\n\nhttps://example.com/v?x=1"
    assert one == f"1. One\n\n**Your notes:**\n- topic note\n\n\n### Tab 1, {link}\n\n**Your notes:**\n- tab edit\n\n- p\n"
    assert two == f"2. Two\n\n**Your notes:**\n- topic edit\n\n\n### Tab 2, {link}\n\n**Your notes:**\n- tab note\n\n- p\n"


def test_a_session_with_nothing_approved_gets_no_rundown(folder: Path, capsys: pytest.CaptureFixture[str]) -> None:
    s: Json = {"session": "none", "approved_on": "2026-11-20", "topics": [topic(1, "One", CLIP, status="REJECTED")]}
    assert render(folder, s) == 0
    assert not (folder / "RUNDOWN.md").exists()
    assert capsys.readouterr().out.splitlines()[0] == "TOPICS-LINT PASS topics=1 approved=0 wrote=[]"


def test_status_counts_the_topics_and_the_tabs(folder: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    (folder / "TOPICS.json").write_text(json.dumps(ruled_session((tmp_path / "graph.py").as_posix())), encoding="utf-8")
    assert discussion.cmd_status(argparse.Namespace(session="demo")) == 0
    first, *rest = capsys.readouterr().out.splitlines()
    assert first.startswith("SESSION demo researched=2026-11-19 {")
    for count in ("'APPROVED': 2", "'REJECTED': 1", "'PROPOSED': 0"):       # they come in any order: TOPIC_STATUS is a set
        assert count in first
    assert rest == ["Order: Full blocks > The code", "Clips: 1/1 captured · Tabs: 3"]
