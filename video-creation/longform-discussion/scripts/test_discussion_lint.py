"""discussion.py's lints pinned, message for message: they gate what Mike says on camera (order D3-1, ticket T19, 2026-12-24).

One made-up dataset entry and one made-up session are clean. Each case breaks one rule, and the lint must answer with that
rule's message and nothing else. They go in by the three lints the script's commands call: lint_dataset (`lint`),
lint_session (`render`) and lint_code_tab (`tabs --check`). A code tab cites a made-up file in a temp folder. The real
dataset and sessions are never read.

Run: python -m pytest -q -p no:cacheprovider video-creation/longform-discussion/scripts/test_discussion_lint.py
"""
import argparse
import json
from pathlib import Path

import pytest

import discussion
from discussion_types import Json

FACT: Json = {"text": "Blocks are full", "source": "https://example.com/blocks", "read": "2026-11-19"}
CLIP: Json = {"kind": "clip", "label": "The founder", "id": "CLIP-1", "url": "https://example.com/v", "start": "1:10",
              "end": "1:25", "words": "it just works", "caption": "The founder, 2026", "context": "asked about speed"}


def tab(**more: object) -> Json:
    return {"kind": "chart", "label": "The chart", "url": "https://example.com/c", "facts": [FACT], **more}


def entry(**more: object) -> Json:
    return {"id": "fade", "title": "The fade", "kind": "pattern", "status": "verified", "added": "2026-11-05",
            "when": {"summary": "always", "checks": [{"type": "always"}]}, "point_out": ["Look at the volume"],
            "tabs": [tab()], "sources": ["made up"], "numbers": [{"text": "4 of 19", "basis": "computed", "read": "2026-11-05"}],
            **more}


def topic(tid: int = 1, **more: object) -> Json:
    return {"id": tid, "title": "Full blocks", "status": "PROPOSED", "why_now": "It happened today", "angle": "Speed matters",
            "tabs": [tab()], **more}


def session(*topics: Json, **more: object) -> Json:
    return {"session": "demo", "topics": list(topics), **more}


def without(thing: Json, *keys: str) -> Json:
    return {k: v for k, v in thing.items() if k not in keys}


def lint_entries(*entries: Json) -> list[str]:
    return discussion.lint_dataset({"entries": list(entries)})


# ── the persona rules on every string ─────────────────────────────────────────────────────────────────────────────────
def test_clean_data_has_no_errors() -> None:
    assert lint_entries(entry()) == []
    assert lint_entries() == []
    assert discussion.lint_session(session(topic(), topic(2))) == []
    assert discussion.lint_session(session()) == []


def test_an_em_dash_is_named_with_its_place() -> None:
    dash = "up \u2014 then down"
    assert lint_entries(entry(careful=["fine", dash]), entry(id="b", when={"summary": dash, "checks": []}, mike_note=dash)) == [
        "dataset: entries[0].careful[1]: em dash", "dataset: entries[1].when.summary: em dash", "dataset: entries[1].mike_note: em dash"]
    assert discussion.lint_session(session(topic(), note=dash)) == ["session: note: em dash"]


@pytest.mark.parametrize("key", ["mike_notes", "mike_edits", "mike_new_topics"])
def test_mike_s_own_words_from_the_document_are_left_alone(key: str) -> None:
    his = [{"now": "Honestly, he was wrong \u2014 about 5 times"}]
    assert discussion.lint_session(session({**topic(), key: his}, **{key: his})) == []


HONEST = "'honest' (persona: say 'Here's the thing')"
ABOUT = "'about <number>' (persona: say 'around')"


@pytest.mark.parametrize(("text", "said"), [
    ("Honestly, look", HONEST), ("to be honest", HONEST), ("dishonest money", None),
    ("about 5 times", ABOUT), ("About $5", ABOUT), ("about five times", None), ("around 5 times", None),
])
def test_the_two_words_he_does_not_say(text: str, said: str | None) -> None:
    """Only in the lines he speaks: a fact or a title may have them."""
    want = [] if said is None else [f"dataset: entries[0].point_out[0]: {said}"]
    assert lint_entries(entry(point_out=[text])) == want
    assert lint_entries(entry(title=text, careful=[text])) == []
    for key in ("prompts", "inspiring"):
        want = [] if said is None else [f"session: topics[0].tabs[0].{key}[0]: {said}"]
        assert discussion.lint_session(session(topic(tabs=[tab(**{key: [text]})]))) == want
    assert discussion.lint_session(session(topic(angle=text))) == ([] if said is None else [f"session: topics[0].angle: {said}"])
    assert lint_entries(entry(mike_angle=text)) == ([] if said is None else [f"dataset: entries[0].mike_angle: {said}"])


def calls_out(place: str, words: str) -> str:
    return f"{place}: '{words}' reads as correcting someone. Mike never calls out a creator"


@pytest.mark.parametrize(("text", "words"), [
    ("He was wrong", "was wrong"), ("They ARE wrong", "ARE wrong"), ("this is wrong", "is wrong"), ("they were wrong", "were wrong"),
    ("I correct him", "correct him"), ("it corrects the record", "corrects the record"), ("correcting them", "correcting them"),
    ("corrected that", "corrected that"), ("a correction first", "a correction"), ("debunked", "debunk"), ("the claim fails", "fails"),
    ("it may fail", "fail"), ("what he left out", "left out"), ("hold Ben to it", "hold Ben to"), ("break from him", "break from him"),
    ("I push back", "push back"), ("what he actually said", "actually said"), ("the one who read it", "the one who read"),
    ("worse than he said", "worse than he said"), ("I name him", "name him"),
    ("hold on to your coins", "hold on to"),      # nobody is called out here: pinned as it is, not as it should be
])
def test_a_line_that_calls_out_a_creator(text: str, words: str) -> None:
    assert lint_entries(entry(point_out=[text])) == [calls_out("dataset: entries[0].point_out[0]", words)]


def test_where_a_call_out_is_looked_for() -> None:
    bad = "He was wrong"
    assert lint_entries(entry(title=bad, mike_angle=bad, careful=[bad], sources=[bad])) == [
        calls_out("dataset: entries[0].title", "was wrong"), calls_out("dataset: entries[0].mike_angle", "was wrong")]
    said = topic(why_now=bad, angle=bad, tabs=[tab(facts=[{**FACT, "text": bad}], prompts=[bad], inspiring=[bad], careful=[bad])])
    assert discussion.lint_session(session(said)) == [calls_out(f"session: topics[0].{k}", "was wrong") for k in (
        "why_now", "angle", "tabs[0].prompts[0]", "tabs[0].inspiring[0]")]
    for clean in ("he was right", "a wrong turn", "the correct answer", "hold on tight", "the name of it"):
        assert lint_entries(entry(title=clean)) == []


def test_one_line_can_break_every_rule_at_once() -> None:
    assert lint_entries(entry(point_out=["Honestly \u2014 he was wrong about 5 times"])) == [
        "dataset: entries[0].point_out[0]: em dash", f"dataset: entries[0].point_out[0]: {HONEST}",
        f"dataset: entries[0].point_out[0]: {ABOUT}", calls_out("dataset: entries[0].point_out[0]", "was wrong")]


# ── the tabs ──────────────────────────────────────────────────────────────────────────────────────────────────────────
TAB_KINDS = "['article', 'chart', 'clip', 'code', 'local', 'odds', 'x-post']"


@pytest.mark.parametrize(("bad", "said"), [
    (tab(kind="video"), [f"kind must be one of {TAB_KINDS}"]),
    (without(tab(), "kind"), [f"kind must be one of {TAB_KINDS}"]),
    (tab(label=""), ["no label"]),
    (without(tab(), "url"), ["no url"]),
    ({}, [f"kind must be one of {TAB_KINDS}", "no label", "no url"]),
    (CLIP, []),
    ({"kind": "clip", "label": "x"}, [f"clip without {k}" for k in ("id", "url", "start", "end", "words", "caption", "context")]),
    ({**CLIP, "words": ""}, ["clip without words"]),
    ({**CLIP, "end": "1:10"}, ["clip end is not after its start"]),
    ({**CLIP, "start": "1:00:00", "end": "59:59"}, ["clip end is not after its start"]),
    ({"kind": "code", "label": "x", "url": "u"}, ["code tab without path", "code tab without line", "code tab without anchor"]),
])
def test_a_tab_s_own_rules(bad: Json, said: list[str]) -> None:
    assert lint_entries(entry(tabs=[tab(), bad])) == [f"fade tab 2: {x}" for x in said]


CODE = """def first():
    return 1

def second():
    return first()
"""


@pytest.fixture
def source(tmp_path: Path) -> str:
    """A made-up code file. A code tab's path is joined to the repo root, and an absolute path stays as it is."""
    f = tmp_path / "graph.py"
    f.write_text(CODE, encoding="utf-8")
    return f.as_posix()


def code_tab(path: str, line: int = 4, anchor: str = "def second", **more: object) -> Json:
    return {"kind": "code", "label": "The graph", "path": path, "line": line, "anchor": anchor, "url": f"vscode://file/{path}:{line}", **more}


def test_a_code_tab_whose_lines_all_hold(source: str, tmp_path: Path) -> None:
    other = tmp_path / "other.py"
    other.write_text("import graph\n", encoding="utf-8")
    anchors = [{"line": 1, "text": "def first"}, {"line": 1, "text": "import graph", "path": other.as_posix()}]
    assert discussion.lint_code_tab(code_tab(source, end=5, anchors=anchors), "tab 3") == []
    assert discussion.lint_code_tab(code_tab(source, end=4), "tab 3") == []
    assert discussion.lint_code_tab(code_tab(source, line=1, anchor="def first"), "tab 3") == []
    assert discussion.lint_code_tab(code_tab(source, line=5, anchor="return first"), "tab 3") == []
    other.write_bytes(b"# caf\xe9\nimport graph\n")                       # a byte that isn't UTF-8 stops nothing
    assert discussion.lint_code_tab(code_tab(other.as_posix(), line=2, anchor="import graph"), "tab 3") == []


def test_a_code_tab_s_path_starts_at_the_repo_root() -> None:
    here = Path(__file__).resolve()
    rel = "video-creation/longform-discussion/scripts/test_discussion_lint.py"
    own = {**code_tab(rel, line=1, anchor="discussion.py's lints pinned"), "url": f"vscode://file/{here.as_posix()}:1"}
    assert discussion.lint_code_tab(own, "tab 1") == []
    assert discussion.lint_code_tab({**own, "url": "vscode://file/elsewhere:1"}, "tab 1") == [
        f"tab 1: url must be vscode://file/{here.as_posix()}:1"]


def test_a_code_tab_s_rules(source: str) -> None:
    def lint(**more: object) -> list[str]:
        return discussion.lint_code_tab({**code_tab(source), **more}, "tab 3")
    assert lint(path="", line=0) == ["tab 3: code tab without path", "tab 3: code tab without line"]
    assert lint(anchor=None, anchors=[{}]) == ["tab 3: code tab without anchor"]
    needs = "tab 3: an anchor needs line + text"
    assert lint(anchors=[{"line": 1}, {"text": "def first"}]) == [needs, needs]
    assert lint(anchors=[{"line": 1, "text": "def first", "path": "C:/no/such/file.py"}]) == ["tab 3: no file C:/no/such/file.py"]
    assert lint(line=5) == [f"tab 3: 'def second' is not on line 5 of {source} (it is on line 4 now)"]
    assert lint(line=99) == [f"tab 3: 'def second' is not on line 99 of {source} (it is on line 4 now)"]
    assert lint(line=-1) == [f"tab 3: 'def second' is not on line -1 of {source} (it is on line 4 now)"]
    assert lint(anchor="return", line=1) == [f"tab 3: 'return' is not on line 1 of {source} (it is on line 2 now)"]
    assert lint(anchor="def third") == [f"tab 3: 'def third' is not on line 4 of {source} (it is not in the file)"]
    assert lint(end=3) == ["tab 3: end is before line"]
    assert lint(url="https://example.com") == [f"tab 3: url must be vscode://file/{source}:4"]
    assert lint(end=3, url="https://example.com") == ["tab 3: end is before line"]      # the link is looked at last, on a clean tab


# ── a dataset entry ───────────────────────────────────────────────────────────────────────────────────────────────────
ENTRY_KINDS = "fade: kind must be one of ['claim-check', 'inspiration', 'pattern', 'precedent', 'recurring-chart']"
ENTRY_STATUS = "fade: status must be one of ['partly-verified', 'unverified', 'verified']"


@pytest.mark.parametrize("key", ["title", "when", "point_out", "tabs", "sources", "added"])
def test_an_entry_without_a_field(key: str) -> None:
    assert lint_entries(without(entry(), key)) == [f"fade: missing {key}"]


def test_an_entry_s_rules() -> None:
    assert lint_entries(without(entry(), "id")) == ["?: missing id"]
    assert lint_entries(without(entry(), "kind")) == ["fade: missing kind", ENTRY_KINDS]
    assert lint_entries(without(entry(), "status")) == ["fade: missing status", ENTRY_STATUS]
    assert lint_entries(entry(kind="rumor")) == [ENTRY_KINDS]
    assert lint_entries(entry(status="APPROVED")) == [ENTRY_STATUS]
    assert lint_entries(entry(), entry(id="other"), entry()) == ["fade: duplicate id"]
    when = {"checks": [{"type": "moon_phase"}, {"type": "manual"}, {}]}
    assert lint_entries(entry(when=when)) == ["fade: unknown check type moon_phase", "fade: unknown check type None"]
    numbers = [{"text": "n" * 60, "read": "2026-11-05"}, {"basis": "computed"}]
    assert lint_entries(entry(numbers=numbers)) == [
        f"fade: a number without basis + read date: {'n' * 50}", "fade: a number without basis + read date: "]
    assert lint_entries(without(entry(), "numbers")) == []


def test_the_lint_command_prints_each_problem_and_writes_nothing(
        monkeypatch: pytest.MonkeyPatch, tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    dataset, view = tmp_path / "circumstances.json", tmp_path / "CIRCUMSTANCES.md"
    dataset.write_text(json.dumps({"entries": [entry(kind="rumor", tabs=[tab(label="")])]}), encoding="utf-8")
    monkeypatch.setattr(discussion, "DATASET", dataset)
    monkeypatch.setattr(discussion, "DATASET_MD", view)
    assert discussion.cmd_lint(argparse.Namespace()) == 1
    assert capsys.readouterr().out == f"FAIL {ENTRY_KINDS}\nFAIL fade tab 1: no label\nDATASET-LINT FAIL 2 problem(s)\n"
    assert not view.exists()
