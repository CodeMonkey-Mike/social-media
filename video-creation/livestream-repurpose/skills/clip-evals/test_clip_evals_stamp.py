"""Pins what clip_evals.py keeps when the clip-strategist's plan is in (order D3-1), whole files letter for letter: which
prompt and model made the plan, the stamp in clip-plan.json, and the transcripts the strategist read. A made-up agent
file, plan and transcripts in a temp folder (fake_evals.py).

Run: python -m pytest -q -p no:cacheprovider video-creation/livestream-repurpose/skills/clip-evals/test_clip_evals_stamp.py
"""
from __future__ import annotations

import json
import re
from collections.abc import Generator
from pathlib import Path

import pytest

import clip_evals as ce
from fake_evals import FakeEvals, fake_evals, set_prompt_files

AGENT = "---\nname: clip-strategist\nmodel: fable\neffort: max\n---\nPick clips. model: other\n"
PARTS = {       # what `git hash-object` gives for the three files, and the sha1 of the instruction "do\nit"
    "agent": "151a2a3be36383aee300f5cf1ddca4b555793664",
    "topic_finding": "9c8ade33856da7a95eed4fdffd7e105f70fef764",
    "clip_selection": "1a87b384f85885f6caa29be34b720f6464f70115",
    "template": "838105f502da8676ff62cd67f9f6aa979a4ce15c"}
# the first 12 of the sha1 of "agent=...|clip_selection=...|template=...|topic_finding=..."
VERSION, VERSION_WITH_NO_TOPIC = "c671e4a81df0", "00de7bed2b88"
WORDS = "[00:01.00]  hi\n[1:44:20.964]  latest\nnot a time [9:00.00]\n"


@pytest.fixture(autouse=True)
def evals(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Generator[FakeEvals]:
    with fake_evals(monkeypatch, tmp_path) as made_up:
        set_prompt_files(monkeypatch, made_up.put("repo/agent.md", AGENT), {
            "agent": tmp_path / "repo" / "agent.md", "topic_finding": made_up.put("repo/topic.md", "topic ü\r\n"),
            "clip_selection": made_up.put("repo/clips.md", "clips\n")})
        yield made_up


def transcripts(evals: FakeEvals, *names: str) -> dict[str, Path | None]:
    """The files the strategist read, as the batch graph names them."""
    return {name: evals.put(f"read/x_{name}.txt", WORDS if name == "words" else f"{name} ü\r\n") for name in names}


# ── which prompt and model ──────────────────────────────────────────────────────────────────────────────────────────
def test_the_prompt_version_is_made_of_the_three_files_and_the_instruction() -> None:
    info = ce.prompt_info("do\r\nit")
    assert info == {"prompt_version": VERSION, "prompt_parts": PARTS, "model": "fable/max"}
    assert list(info) == ["prompt_version", "prompt_parts", "model"]
    assert list(info["prompt_parts"]) == list(PARTS)


def test_a_file_of_the_prompt_that_is_gone_counts_as_none(evals: FakeEvals) -> None:
    (evals.root / "repo" / "topic.md").unlink()
    info = ce.prompt_info("do\nit")
    assert info["prompt_version"] == VERSION_WITH_NO_TOPIC
    assert info["prompt_parts"] == {**PARTS, "topic_finding": None}


@pytest.mark.parametrize(("agent", "model"), [
    (AGENT, "fable/max"), ("---\nmodel: opus\n---\n", "opus"), ("---\neffort:   high  \n---\n", "high"),
    ("---\nname: x\n---\nmodel: fable\n", None), ("model: fable\n", None), ("", None), (None, None)])
def test_the_model_is_read_from_the_frontmatter(agent: str | None, model: str | None, evals: FakeEvals) -> None:
    path = evals.put("repo/agent.md", agent or "")
    if agent is None:
        path.unlink()
    assert ce.agent_model() == model


def test_a_fallback_shows_in_the_log_from_the_offset_on(evals: FakeEvals) -> None:
    log, limit = evals.put("agent.log", "é Fable limit\nfine\n"), re.compile("Fable limit")
    assert [ce.fell_back(log, offset, limit) for offset in (0, 3, 4, 999)] == [True, True, False, False]
    assert ce.fell_back(evals.root / "gone.log", 0, limit) is False
    log.write_bytes(b"\xff\xfe Fable limit")
    assert ce.fell_back(log, 0, limit) is True


# ── the transcripts ─────────────────────────────────────────────────────────────────────────────────────────────────
def test_the_transcripts_are_kept_byte_for_byte_and_only_once(evals: FakeEvals) -> None:
    read = transcripts(evals, "chunks", "plain", "words")
    assert ce.save_transcripts("demo", read, 2700.456, "EXACTLY 3 clips ü") == 3
    assert evals.watch.files() == {f"evals/transcripts/demo/{name}" for name in (
        "chunks_90s.txt", "plain.txt", "words.txt", "meta.json.tmp", "meta.json")}
    assert evals.text("evals/transcripts/demo/chunks_90s.txt") == "chunks ü\r\n"
    assert evals.text("evals/transcripts/demo/plain.txt") == "plain ü\r\n"
    assert evals.text("evals/transcripts/demo/words.txt") == WORDS
    meta = ('{\n  "v": 1,\n  "batch": "demo",\n  "saved_at": "tick 1",\n  "master_seconds": 2700.46,\n'
            '  "last_word_seconds": 6260.96,\n  "brief": "EXACTLY 3 clips ü"\n}')
    assert evals.text("evals/transcripts/demo/meta.json") == meta
    assert not (evals.root / "evals/transcripts/demo/meta.json.tmp").exists()
    evals.put("read/x_plain.txt", "changed")
    (evals.root / "evals/transcripts/demo/chunks_90s.txt").unlink()
    assert ce.save_transcripts("demo", read, 1.0, "other") == 1       # only what is missing, and never a second meta
    assert evals.text("evals/transcripts/demo/plain.txt") == "plain ü\r\n"
    assert evals.text("evals/transcripts/demo/meta.json") == meta


@pytest.mark.parametrize("sources", [{}, {"chunks": None, "plain": None, "words": None}, {"chunks": Path("gone.txt")}])
def test_with_no_transcript_there_nothing_is_made(sources: dict[str, Path | None], evals: FakeEvals) -> None:
    assert ce.save_transcripts("demo", sources, 2700.0, "x") == 0
    assert not (evals.root / "evals").exists()


@pytest.mark.parametrize(("brief", "kept"), [(None, None), ("", None), ("none", None), ("None", "None"), ("b", "b")])
def test_a_folder_that_is_there_gets_its_meta(brief: str | None, kept: str | None, evals: FakeEvals) -> None:
    evals.put("evals/transcripts/demo/notes.txt", "x")
    assert ce.save_transcripts("demo", {"words": None}, None, brief) == 0
    assert json.loads(evals.text("evals/transcripts/demo/meta.json")) == {
        "v": 1, "batch": "demo", "saved_at": "tick 1", "master_seconds": None, "last_word_seconds": None, "brief": kept}


# ── the stamp in the clip plan ──────────────────────────────────────────────────────────────────────────────────────
def test_the_plan_is_stamped_and_the_transcripts_are_kept(evals: FakeEvals) -> None:
    plan = evals.put("shorts/demo/clip-plan.json", '{"clips":[{"clip_id":1,"slug":"ü"}],"topics":[]}')
    read = transcripts(evals, "chunks")
    assert ce.stamp_selection("demo", plan, "do\nit", "EXACTLY 3 clips", read, master_seconds=60) == VERSION
    parts = ",\n".join(f'      "{part}": "{digest}"' for part, digest in PARTS.items())
    assert evals.text("shorts/demo/clip-plan.json") == (
        '{\n  "clips": [\n    {\n      "clip_id": 1,\n      "slug": "ü"\n    }\n  ],\n  "topics": [],\n'
        f'  "eval": {{\n    "prompt_version": "{VERSION}",\n    "prompt_parts": {{\n{parts}\n    }},\n'
        '    "model": "fable/max",\n    "brief": "EXACTLY 3 clips",\n    "selected_at": "tick 1"\n  }\n}')
    assert evals.text("evals/transcripts/demo/meta.json") == (
        '{\n  "v": 1,\n  "batch": "demo",\n  "saved_at": "tick 2",\n  "master_seconds": 60.0,\n'
        '  "last_word_seconds": null,\n  "brief": "EXACTLY 3 clips"\n}')
    assert evals.watch.files() == {
        "shorts/demo/clip-plan.json.tmp", "shorts/demo/clip-plan.json", "evals/transcripts/demo/chunks_90s.txt",
        "evals/transcripts/demo/meta.json.tmp", "evals/transcripts/demo/meta.json"}


def test_a_plan_made_by_the_fallback_says_so_and_a_new_stamp_takes_the_old_ones_place(evals: FakeEvals) -> None:
    plan = evals.put("shorts/demo/clip-plan.json", '{"eval": {"prompt_version": "old", "extra": 1}, "clips": []}')
    ce.stamp_selection("demo", plan, "do\nit", "none", {}, fallback_model="opus")
    stamped = json.loads(evals.text("shorts/demo/clip-plan.json"))
    assert list(stamped) == ["eval", "clips"]
    assert list(stamped["eval"].items())[2:] == [("model", "opus (Fable fallback)"), ("brief", None),
                                                 ("selected_at", "tick 1")]
    assert not (evals.root / "evals").exists()


def test_the_plan_is_stamped_before_the_transcripts_are_kept(evals: FakeEvals) -> None:
    plan = evals.put("shorts/demo/clip-plan.json", '{"clips": []}')
    evals.put("evals/transcripts", "a file where the folder should be")
    with pytest.raises(OSError):
        ce.stamp_selection("demo", plan, "do\nit", None, transcripts(evals, "chunks"))
    assert json.loads(evals.text("shorts/demo/clip-plan.json"))["eval"]["selected_at"] == "tick 1"


@pytest.mark.parametrize("text", ["not json", "[1]"])
def test_a_plan_that_cannot_be_stamped_is_left_as_it_is(text: str, evals: FakeEvals) -> None:
    plan = evals.put("shorts/demo/clip-plan.json", text)
    with pytest.raises((ValueError, TypeError)):
        ce.stamp_selection("demo", plan, "do\nit", None, transcripts(evals, "chunks"))
    assert evals.text("shorts/demo/clip-plan.json") == text and not (evals.root / "evals").exists()
