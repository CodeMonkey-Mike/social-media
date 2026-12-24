"""Mike's gate pinned: `discussion.py approve`, both ways he can rule, what refuses to run before he has, and what `render`
says when it can't write his document (order D3-1, ticket T25, 2026-12-24).

Every case runs the command line (main) on a made-up session in a temp folder. The Word document is never read or built:
rule_from_doc, apply_ruling, build_doc and open_in answer from the case, the day is 2026-11-20, and a process or a browser
that would start fails the test. No real session is read or written.

Run: python -m pytest -q -p no:cacheprovider video-creation/longform-discussion/scripts/test_discussion_approve.py
"""
import hashlib
import json
import subprocess
import sys
from datetime import date
from pathlib import Path
from types import ModuleType
from typing import Self

import pytest

import discussion
from discussion_types import Json

FACT: Json = {"text": "Blocks are full", "source": "https://example.com/blocks", "read": "2026-11-19"}
LENGTH = "Length: 1 tabs, around 1 minutes at a source a minute."
NOT_YET = "GATE waiting on Mike: no approved topics in demo. Run after he rules: discussion.py approve demo --from-doc"


class Clock(date):
    @classmethod
    def today(cls) -> Self:
        return cls.fromisoformat("2026-11-20")


def clip(cid: str, **more: object) -> Json:
    return {"kind": "clip", "label": f"The founder, {cid}", "id": cid, "url": "https://example.com/v", "start": "1:10", "end": "1:25",
            "words": "it just works", "caption": "The founder, 2026", "context": "asked about speed", **more}


def chart(**more: object) -> Json:
    return {"kind": "chart", "label": "KAS weekly", "url": "https://example.com/kas", "facts": [FACT], **more}


def topic(tid: int, *tabs: Json, status: str = "PROPOSED") -> Json:
    return {"id": tid, "title": f"Topic {tid} · né", "status": status, "why_now": "Today", "angle": "Speed", "tabs": list(tabs)}


def session(*topics: Json, **more: object) -> Json:
    return {"session": "demo", "researched": "2026-11-19", "topics": list(topics), "order": [], **more}


class Desk:
    """One session's folder, and the command line run on it."""
    def __init__(self, patch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str], folder: Path) -> None:
        self.patch, self.capsys, self.folder = patch, capsys, folder
        self.topics, self.doc = folder / "TOPICS.json", folder / "TOPICS.docx"

    def write(self, s: Json) -> str:
        """Saves the session -> the text now on disk."""
        self.topics.write_text(json.dumps(s, ensure_ascii=False), encoding="utf-8")
        return self.topics.read_text(encoding="utf-8")

    def run(self, *argv: str) -> tuple[int, list[str]]:
        """`discussion.py <argv>` -> (its exit code, the lines it printed)."""
        self.patch.setattr(sys, "argv", ["discussion.py", *argv])
        try:
            rc = discussion.main()
        except SystemExit as stop:
            assert isinstance(stop.code, int)
            rc = stop.code
        return rc, self.capsys.readouterr().out.splitlines()

    def saved_text(self) -> str:
        return self.topics.read_text(encoding="utf-8")

    def document_open_in(self, app: str | None) -> None:
        def open_in(path: Path) -> str | None:
            assert path == self.doc
            return app
        self.patch.setattr(discussion, "open_in", open_in)

    def document_says(self, ruling: Json, changed: bool = True, report: list[str] | None = None) -> None:
        """What rule_from_doc reads out of the document, and what apply_ruling makes of it: topic 1 approved, 2 rejected."""
        def rule_from_doc(path: Path, s: Json) -> Json:
            assert path == self.doc and s["session"] == "demo"
            return ruling

        def apply_ruling(s: Json, r: Json) -> tuple[bool, list[str]]:
            assert r is ruling
            s["order"] = [1]
            s["topics"][0]["status"], s["topics"][1]["status"] = "APPROVED", "REJECTED"
            return changed, report or []
        self.patch.setattr(discussion, "rule_from_doc", rule_from_doc)
        self.patch.setattr(discussion, "apply_ruling", apply_ruling)


@pytest.fixture(autouse=True)
def browsers(monkeypatch: pytest.MonkeyPatch) -> list[str]:
    """The browsers a case asked for. Playwright is a made-up module here, which writes the call down and refuses it."""
    asked: list[str] = []

    def sync_playwright() -> None:
        asked.append("sync_playwright")
        raise AssertionError("a real browser was about to start")
    playwright = ModuleType("playwright.sync_api")
    vars(playwright)["sync_playwright"] = sync_playwright
    monkeypatch.setitem(sys.modules, "playwright", ModuleType("playwright"))
    monkeypatch.setitem(sys.modules, "playwright.sync_api", playwright)
    return asked


@pytest.fixture
def desk(monkeypatch: pytest.MonkeyPatch, tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> Desk:
    def refuse(*cmd: object, **_: object) -> None:
        raise AssertionError(f"a real process was about to start: {cmd}")
    for name in ("run", "Popen"):
        monkeypatch.setattr(subprocess, name, refuse)
    monkeypatch.setattr(discussion, "MEDIA", tmp_path / "media")
    monkeypatch.setattr(discussion, "date", Clock)
    folder = tmp_path / "media" / "demo"
    folder.mkdir(parents=True)
    return Desk(monkeypatch, capsys, folder)


# ── approve, when he rules in words ───────────────────────────────────────────────────────────────────────────────────
def test_approve_needs_one_of_its_two_ways(desk: Desk) -> None:
    before = desk.write(session(topic(1, chart())))
    assert desk.run("approve", "demo", "--reject", "1", "--drop-clip", "CLIP-1") == (2, ["FAIL give --from-doc or --order"])
    assert desk.saved_text() == before


def test_an_unknown_topic_changes_nothing(desk: Desk) -> None:
    before = desk.write(session(topic(1, chart()), topic(2, chart())))
    assert desk.run("approve", "demo", "--order", "1,9", "--reject", "8,2") == (2, ["FAIL unknown topic id(s) [9, 8]"])
    assert desk.run("approve", "demo", "--order", "1", "--reject", "7") == (2, ["FAIL unknown topic id(s) [7]"])
    assert desk.saved_text() == before


def test_a_ruling_in_words(desk: Desk) -> None:
    """The order is his. A topic he didn't name stays PROPOSED, and only the clip he named is dropped."""
    desk.write(session(topic(1, clip("CLIP-1"), clip("CLIP-2")), topic(2, chart()), topic(3, chart(), clip("CLIP-3")), topic(4, chart()),
                       note="kept"))
    assert desk.run("approve", "demo", "--order", "3,,1,", "--reject", "2", "--drop-clip", "CLIP-3,CLIP-1,") == (0, [
        "GATE-APPROVED session=demo order=[3, 1] rejected=[2] dropped_clips=['CLIP-1', 'CLIP-3']",
        "Next: add talking-point prompts to each approved topic, then: render, clips, tabs --check"])
    want = session(topic(1, clip("CLIP-1", dropped=True), clip("CLIP-2"), status="APPROVED"), topic(2, chart(), status="REJECTED"),
                   topic(3, chart(), clip("CLIP-3", dropped=True), status="APPROVED"), topic(4, chart()), note="kept",
                   approved_on="2026-11-20")
    want["order"] = [3, 1]
    assert desk.saved_text() == json.dumps(want, indent=2, ensure_ascii=False) + "\n"


def test_a_ruling_of_an_order_alone(desk: Desk) -> None:
    desk.write(session(topic(1, chart()), topic(2, chart())))
    rc, lines = desk.run("approve", "demo", "--order", "2")
    assert (rc, lines[0]) == (0, "GATE-APPROVED session=demo order=[2] rejected=[] dropped_clips=[]")
    saved = json.loads(desk.saved_text())
    assert saved["order"] == [2] and [t["status"] for t in saved["topics"]] == ["PROPOSED", "APPROVED"]


def test_a_topic_ordered_and_rejected_is_rejected(desk: Desk) -> None:
    """As it is: the reject wins, and the id stays in the order that is saved."""
    desk.write(session(topic(1, chart()), topic(2, chart())))
    assert desk.run("approve", "demo", "--order", "2,1", "--reject", "2")[0] == 0
    saved = json.loads(desk.saved_text())
    assert saved["order"] == [2, 1] and [t["status"] for t in saved["topics"]] == ["APPROVED", "REJECTED"]


def test_an_unknown_clip_saves_nothing(desk: Desk) -> None:
    """The topics and CLIP-1 were ruled on in memory by then. The file isn't touched. A chart's id is no clip's."""
    before = desk.write(session(topic(1, clip("CLIP-1"), chart(id="CHART-1")), topic(2, chart())))
    assert desk.run("approve", "demo", "--order", "1", "--reject", "2", "--drop-clip", "CLIP-9,CLIP-1,CHART-1") == (
        2, ["FAIL unknown clip id(s) ['CHART-1', 'CLIP-9']"])
    assert desk.saved_text() == before


def test_a_session_that_is_not_there(desk: Desk) -> None:
    missing = discussion.MEDIA / "nowhere" / "TOPICS.json"
    assert desk.run("approve", "nowhere", "--order", "1") == (1, [f"FAIL no {missing}"])


# ── approve --from-doc, when he narrowed the document ─────────────────────────────────────────────────────────────────
def two_topics() -> Json:
    return session(topic(1, chart()), topic(2, chart()))


def test_from_doc_without_a_document(desk: Desk) -> None:
    before = desk.write(two_topics())
    assert desk.run("approve", "demo", "--from-doc", "--order", "1") == (
        2, [f"GATE no {desk.doc}. Run: discussion.py render demo"])
    assert desk.saved_text() == before


def test_from_doc_while_it_is_open(desk: Desk) -> None:
    before = desk.write(two_topics())
    desk.doc.write_bytes(b"his document")
    desk.doc.with_suffix(".odt").write_bytes(b"")       # that it is open is said first
    desk.document_open_in("LibreOffice")
    assert desk.run("approve", "demo", "--from-doc") == (2, [
        "GATE TOPICS.docx is open in LibreOffice, so unsaved deletions would be missed. Save and close it, then run this again."])
    assert desk.saved_text() == before


def test_from_doc_beside_an_odt(desk: Desk) -> None:
    before = desk.write(two_topics())
    desk.doc.write_bytes(b"his document")
    desk.doc.with_suffix(".odt").write_bytes(b"")
    desk.document_open_in(None)
    assert desk.run("approve", "demo", "--from-doc") == (2, [
        "GATE there is a TOPICS.odt next to TOPICS.docx, so the edits may be in the wrong file. Save as .docx (Keep Current Format)."])
    assert desk.saved_text() == before


def test_from_doc_that_cannot_be_read_as_a_ruling(desk: Desk) -> None:
    before = desk.write(two_topics())
    desk.doc.write_bytes(b"his document")
    desk.document_open_in(None)
    desk.document_says({"errors": ["topic 1 appears twice in the document", "no topics are left in the document"]})
    assert desk.run("approve", "demo", "--from-doc") == (
        2, ["FAIL topic 1 appears twice in the document", "FAIL no topics are left in the document"])
    assert desk.saved_text() == before


def test_from_doc_nobody_touched(desk: Desk) -> None:
    before = desk.write(two_topics())
    desk.doc.write_bytes(b"his document")
    desk.document_open_in(None)
    desk.document_says({"errors": []}, changed=False)
    assert desk.run("approve", "demo", "--from-doc") == (2, [
        "GATE TOPICS.docx is exactly as delivered, which is not a ruling. If Mike wants all of it, he says so: approve --order ..."])
    assert desk.saved_text() == before


def test_from_doc_that_he_narrowed(desk: Desk) -> None:
    desk.write(two_topics())
    desk.doc.write_bytes(b"his document")
    desk.document_open_in(None)
    desk.document_says({"errors": []}, report=["REMOVED tab from topic 1: KAS weekly", "GENERAL NOTE: open big"])
    assert desk.run("approve", "demo", "--from-doc") == (0, [
        "GATE-APPROVED session=demo order=[1] rejected=[2] from=TOPICS.docx", "REMOVED tab from topic 1: KAS weekly",
        "GENERAL NOTE: open big", LENGTH,
        "Next: relay this to Mike, act on any NOTE, CHANGED or NEW TOPIC, add talking-point prompts, then: render, clips, tabs --check"])
    want = session(topic(1, chart(), status="APPROVED"), topic(2, chart(), status="REJECTED"), approved_on="2026-11-20",
                   ruled_from="TOPICS.docx")
    want["order"] = [1]
    assert desk.saved_text() == json.dumps(want, indent=2, ensure_ascii=False) + "\n"
    assert desk.doc.read_bytes() == b"his document"


# ── the gate ──────────────────────────────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize("order", [[], [2, 1]])
def test_nothing_runs_before_his_ruling(desk: Desk, browsers: list[str], order: list[int]) -> None:
    """An order that names topics he hasn't approved is no ruling: the real `solana` session has that shape."""
    before = desk.write({**session(topic(1, clip("CLIP-1")), topic(2, chart())), "order": order})
    rc, lines = desk.run("status", "demo")
    assert rc == 2 and lines[0].startswith("SESSION demo researched=2026-11-19 {") and "'PROPOSED': 2" in lines[0]
    assert lines[1:] == ["GATE waiting on Mike's ruling on demo/TOPICS.docx"]
    assert desk.run("clips", "demo") == (2, [NOT_YET])
    assert desk.run("clips", "demo", "--only", "CLIP-1") == (2, [NOT_YET])
    assert desk.run("tabs", "demo", "--check", "--open") == (2, [NOT_YET])
    assert browsers == []
    assert desk.saved_text() == before and [f.name for f in desk.folder.iterdir()] == ["TOPICS.json"]


def test_a_proposed_topic_in_his_order_is_left_out(desk: Desk) -> None:
    """Topic 2 was never approved, so its tabs aren't numbered or listed and its clip isn't one of the clips."""
    desk.write({**session(topic(1, chart(), status="APPROVED"), topic(2, clip("CLIP-2")), topic(3, chart(), status="APPROVED")),
                "order": [2, 3, 1]})
    rc, lines = desk.run("status", "demo")
    assert rc == 0 and lines[1:] == ["Order: Topic 3 · né > Topic 1 · né", "Clips: 0/0 captured · Tabs: 2"]
    assert desk.run("clips", "demo") == (0, ["CLIPS done, 0 failed"])
    assert desk.run("tabs", "demo") == (0, [f" {n}. [chart] Topic {t} · né :: KAS weekly :: https://example.com/kas"
                                            for n, t in ((1, 3), (2, 1))])


# ── render, when his document can't be written ────────────────────────────────────────────────────────────────────────
def building(desk: Desk, fails: Exception | None = None) -> None:
    def build_doc(s: Json, out: Path) -> None:
        assert s["session"] == "demo" and out == desk.doc
        if fails:
            raise fails
        out.write_bytes(b"delivered")
    desk.patch.setattr(discussion, "build_doc", build_doc)


def test_render_writes_the_document_and_remembers_it(desk: Desk) -> None:
    desk.write(two_topics())
    building(desk)
    rc, lines = desk.run("render", "demo")
    assert (rc, lines[0]) == (0, f"TOPICS-LINT PASS topics=2 approved=0 wrote={[str(desk.doc)]}")
    want = {**two_topics(), "docx_sha256": hashlib.sha256(b"delivered").hexdigest()}
    assert desk.saved_text() == json.dumps(want, indent=2, ensure_ascii=False) + "\n"
    desk.doc.write_bytes(b"his own edits")
    rc, lines = desk.run("render", "demo")
    assert rc == 0 and lines[:2] == [f"KEPT {desk.doc}: it has been edited since I wrote it, so it was not regenerated",
                                     "TOPICS-LINT PASS topics=2 approved=0 wrote=[]"]
    assert desk.doc.read_bytes() == b"his own edits"


def test_render_while_the_document_is_open(desk: Desk) -> None:
    before = desk.write({**two_topics(), "docx_sha256": hashlib.sha256(b"delivered").hexdigest()})
    desk.doc.write_bytes(b"delivered")
    building(desk)
    desk.document_open_in("LibreOffice")
    assert desk.run("render", "demo") == (1, [f"FAIL {desk.doc} is open in LibreOffice, close it and run this again"])
    desk.document_open_in(None)
    building(desk, PermissionError("locked"))           # the write itself is refused, and no lock says by whom
    assert desk.run("render", "demo") == (1, [f"FAIL {desk.doc} is open in another app, close it and run this again"])
    assert desk.saved_text() == before and desk.doc.read_bytes() == b"delivered"


def test_render_without_python_docx(desk: Desk) -> None:
    before = desk.write(two_topics())
    building(desk, ModuleNotFoundError("No module named 'docx'"))
    assert desk.run("render", "demo") == (
        1, ["FAIL python-docx is not installed. Run: pip install --no-deps --no-cache-dir python-docx"])
    assert desk.saved_text() == before and not desk.doc.exists()
