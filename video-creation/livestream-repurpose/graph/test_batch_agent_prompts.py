"""Pins the two prompts batch_graph.py sends to the Lane 2 strategists, letter for letter, and how the JSON an agent
returned as text is saved (Mike's order D3-1, roadmap D3): the same before and after that code is cut into modules.

The expected prompts are written out here, taken from the code as it was on 2026-12-24, so one changed letter fails. The
clip-strategist's text is part of the prompt version the evals record stores: a change in it is a new version there.

Every call goes through batch_graph's own names. The `world` fixture runs before each test: it points every path the
prompts print into pytest's temp folder and puts it all back afterwards. Nothing live runs.

Run: python -m pytest -q -p no:cacheprovider video-creation/livestream-repurpose/graph/test_batch_agent_prompts.py
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, cast

import pytest

import batch_graph as bg

CLIP_PROMPT = (
    "Select the vertical-shorts clip plan for livestream batch `{batch}` (Lane 2, Phase 3-4).\n"
    "\n"
    "SOURCE ARTIFACTS (glossary-adjudicated by the intake graph):\n"
    "- 90s chunk transcript (primary input): `{chunks}`\n"
    "- Plain transcript: `{plain}`\n"
    "- Word timings: `{words}`\n"
    "- Vertical master the timecodes index: `{vertical}`\n"
    "\n"
    "OUTPUT: write `{clip_plan}` in the canonical clip-plan schema consumed by `run.py cut --batch {batch}` (see "
    "`video-creation/livestream-repurpose/scripts/cut_topics.py` validate_plan; it MUST pass). Create the folder if "
    "needed.\n"
    "\n"
    "CONSTRAINTS: best 5 topics, no more than 8 clips total; a long clip AND a shorter impact clip of a very "
    "impactful section within it are allowed; scatter-gather (stitching the same topic from several points of the "
    "stream into one short) is allowed.\n"
    "MIKE'S PER-RUN BRIEF FOR CLIPS: {brief}\n"
    "\n"
    "SELECTION DOCTRINE: `video-creation/livestream-repurpose/skills/topic-finding/SKILL.md` and "
    "`persona/persona.json` (avoid_in_drafts). Lead with hype and conviction, not market narration; skip "
    "political/personal tangents, membership pitches, ElizaOS. Return the plan with timecodes, durations and "
    "rationale per clip."
)
TIGHTEN_PROMPT = (
    "Author the Phase 5 tighten removal spans for batch `{batch}`, ONLY these clips:\n"
    "{rows}\n"
    "\n"
    "INPUTS: clip plan `{clip_plan}`; word timings `{words}`; words JSON `{words_json}`; master (all timecodes are "
    "MASTER timecodes) `{vertical}`; cut clips in `{clips_dir}`.\n"
    "\n"
    "TARGET ~10% voiced-content removal per clip, HARD CEILING 15% (measured vs Whisper words by "
    "`video-creation/livestream-repurpose/scripts/tighten_clips.py` clip_measures). Remove false starts, "
    "restatements, self-corrections, rambling, filler tics; never substance, numbers, named opponents or the "
    "hard-out. Impact/short clips may need NO removals (an empty list is correct; never manufacture cuts).\n"
    "\n"
    "OUTPUT: WRITE the file `{part}` containing a JSON LIST, one object per clip:\n"
    '[{"id":"<slug>","n":<clip_id int>,"removals":[{"start":<master sec>,"end":<master '
    'sec>,"why":"<reason>"}],"boundary_relock":[{"segment_index":<int>,"new_start":<sec>,"new_end":<sec>}]}]\n'
    "In boundary_relock OMIT any key you are not changing; never write null (the tightener does float(value) on "
    "every present key). RULES: every removal inside one of that clip's segments; end > start; cut only in silence "
    "between words (use the word timings), never mid-word; omit boundary_relock when unneeded; no em dashes. Report "
    "the measured removal % per clip."
)


@pytest.fixture(autouse=True)
def world(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """The made-up repo: an empty folder that batch_graph takes for the real one until the test is over."""
    swaps: dict[str, object] = {
        "REPO_ROOT": tmp_path, "BATCHES": tmp_path / "batches.json", "SHORTS": tmp_path / "shorts",
        "MEDIA": tmp_path / "media", "TRANSCRIPTS": tmp_path / "transcripts"}
    for name, value in swaps.items():
        monkeypatch.setattr(bg, name, value)
    return tmp_path


def filled(prompt: str, **values: object) -> str:
    """`prompt` with each {name} replaced by its value. Not str.format: the tighten prompt shows JSON with braces."""
    for name, value in values.items():
        prompt = prompt.replace("{" + name + "}", str(value))
    return prompt


def state(**extras: object) -> bg.BatchState:
    return cast(bg.BatchState, {"batch": "kaspa", "source": None, **extras})


def transcripts(folder: Path, name: str) -> dict[str, Path]:
    return {"chunks": folder / f"{name}_chunks_90s.txt", "plain": folder / f"{name}_plain.txt",
            "words": folder / f"{name}_words.txt"}


# ── the clip-strategist's prompt ────────────────────────────────────────────────────────────────────────────────────
def test_the_versioned_template_is_this_text() -> None:
    assert bg.clip_prompt_template() == CLIP_PROMPT


def test_the_prompt_text_fills_in_what_differs_per_batch() -> None:
    values = {"batch": "kaspa", "chunks": Path("t") / "chunks.txt", "plain": Path("t") / "plain.txt", "words": "w.txt",
              "vertical": "NOT ON DISK (evaluation replay)", "clip_plan": Path("shorts") / "clip-plan.json",
              "brief": "only do 4 clips"}
    text = bg.clip_prompt_text(str(values["batch"]), values["chunks"], values["plain"], values["words"],
                               values["vertical"], values["clip_plan"], str(values["brief"]))
    assert text == filled(CLIP_PROMPT, **values)
    by_name = bg.clip_prompt_text(batch="kaspa", chunks="c", plain="p", words="w", vertical="v", out_path="o",
                                  brief="b")
    assert by_name == filled(CLIP_PROMPT, batch="kaspa", chunks="c", plain="p", words="w", vertical="v", clip_plan="o",
                             brief="b")


@pytest.mark.parametrize(("entry", "brief"), [
    (None, "none"),
    ({}, "none"),
    ({"briefs": None}, "none"),
    ({"briefs": {"lane3": "no polls"}}, "none"),
    ({"briefs": {"clips": ""}}, "none"),
    ({"briefs": {"clips": "only do 4 clips, ¡rápido!"}}, "only do 4 clips, ¡rápido!"),
])
def test_a_batchs_clip_prompt_carries_its_own_paths_and_brief(world: Path, entry: dict[str, Any] | None,
                                                              brief: str) -> None:
    if entry is not None:
        (world / "batches.json").write_text(json.dumps({"batches": [{"batch": "kaspa", **entry}]}), encoding="utf-8")
    name = "kaspa LOW BPS VERTICAL"
    assert getattr(bg, "_clip_prompt")(state()) == filled(
        CLIP_PROMPT, batch="kaspa", brief=brief, vertical=world / "media" / "kaspa" / f"{name}.mp4",
        clip_plan=world / "shorts" / "kaspa" / "clip-plan.json", **transcripts(world / "transcripts" / name, name))


def test_the_clip_prompt_takes_the_paths_its_registry_entry_names(world: Path) -> None:
    entry = {"batch": "kaspa", "source_media": "recordings/night/vertical.mp4", "transcripts_dir": "texts/night"}
    (world / "batches.json").write_text(json.dumps({"batches": [entry]}), encoding="utf-8")
    assert getattr(bg, "_clip_prompt")(state(media_dir=str(world / "recordings" / "Kaspa Night"))) == filled(
        CLIP_PROMPT, batch="kaspa", brief="none", vertical=world / "recordings/night/vertical.mp4",
        clip_plan=world / "shorts" / "kaspa" / "clip-plan.json",
        **transcripts(world / "texts" / "night", "Kaspa Night LOW BPS VERTICAL"))


# ── the tighten-strategist's prompt ─────────────────────────────────────────────────────────────────────────────────
def test_the_tighten_prompt_names_only_its_groups_clips(world: Path) -> None:
    group = [{"clip_id": 2, "slug": "to-the-moon"}, {"clip_id": 5, "slug": "one-call", "variant": "impact"}]
    part = world / "shorts" / "kaspa" / "tighten-plan.part2.json"
    name = "kaspa LOW BPS VERTICAL"
    folder = world / "transcripts" / name
    assert getattr(bg, "_tighten_prompt")(state(), group, part) == filled(
        TIGHTEN_PROMPT, batch="kaspa", rows="2. `to-the-moon` (full)\n5. `one-call` (impact)", part=part,
        clip_plan=world / "shorts" / "kaspa" / "clip-plan.json", words=folder / f"{name}_words.txt",
        words_json=folder / f"{name}.json", vertical=world / "media" / "kaspa" / f"{name}.mp4",
        clips_dir=world / "shorts" / "kaspa")


# ── the JSON an agent returned as text ──────────────────────────────────────────────────────────────────────────────
PLAN = {"clips": [{"slug": "más-🚀"}]}
FENCED = f"Here is the plan.\n```json\n{json.dumps(PLAN)}\n```\nDone."


def in_fence(data: object) -> str:
    return f"```json\n{json.dumps(data)}\n```\n"


@pytest.mark.parametrize(("out", "want_key", "saved"), [
    (FENCED, "clips", PLAN),
    (FENCED.replace("```json", "```"), "clips", PLAN),
    ("draft " + in_fence({"clips": [1]}) + "final " + in_fence({"clips": [2]}), "clips", {"clips": [2]}),
    (in_fence({"clips": [1]}) + "```json\n{cut off}\n```\n", "clips", {"clips": [1]}),
    (in_fence({"clips": [1]}) + in_fence({"report": "x"}), "clips", {"clips": [1]}),
    (in_fence({"clips": [1]}) + in_fence({"report": "x"}), None, {"report": "x"}),
    (f"The plan: {json.dumps(PLAN)} and that is all.", "clips", PLAN),
    ('The list: [{"id": "a"}, {"id": "b"}] and that is all.', None, [{"id": "a"}, {"id": "b"}]),
    ("Nothing to cut: []", None, []),
])
def test_the_last_usable_json_in_the_agents_text_is_saved(world: Path, capsys: pytest.CaptureFixture[str], out: str,
                                                          want_key: str | None, saved: object) -> None:
    dest = world / "not-made-yet" / "plan.json"
    assert bg.persist_agent_json(out, dest, want_key=want_key) is True
    assert dest.read_text(encoding="utf-8") == json.dumps(saved, indent=2, ensure_ascii=False)
    assert capsys.readouterr().out == f"[batch] persisted agent-returned JSON -> {dest}\n"


@pytest.mark.parametrize(("out", "want_key"), [
    ("", None),
    ("I could not write the plan.", None),
    ("```json\n{cut off}\n```", None),
    ("a brace { and never the other one", None),
    (in_fence({"report": "x"}), "clips"),
    (in_fence({"clips": []}), "clips"),
    (in_fence([{"id": "a"}]), "clips"),
    # quirk, pinned as it is: with a fence in the text, a bare object beside it is never looked at
    ('{"clips": [1]}\n```json\n{cut off}\n```', "clips"),
])
def test_text_with_nothing_usable_saves_nothing(world: Path, capsys: pytest.CaptureFixture[str], out: str,
                                                want_key: str | None) -> None:
    dest = world / "not-made-yet" / "plan.json"
    assert bg.persist_agent_json(out, dest, want_key) is False
    assert (dest.parent.exists(), capsys.readouterr().out) == (False, "")


@pytest.mark.parametrize(("on_disk", "want_key"), [('{"clips": [1]}', "clips"), ("[]", None), ('{"a":1}', None)])
def test_a_file_the_agent_wrote_itself_is_left_alone(world: Path, capsys: pytest.CaptureFixture[str], on_disk: str,
                                                     want_key: str | None) -> None:
    dest = world / "plan.json"
    dest.write_text(on_disk, encoding="utf-8")
    assert bg.persist_agent_json(FENCED, dest, want_key) is True
    assert (dest.read_text(encoding="utf-8"), capsys.readouterr().out) == (on_disk, "")


@pytest.mark.parametrize("on_disk", ['{"clips": [', '{"clips": []}', '{"report": "x"}', '"words"'])
def test_a_file_on_disk_that_is_not_usable_is_replaced(world: Path, on_disk: str) -> None:
    dest = world / "plan.json"
    dest.write_text(on_disk, encoding="utf-8")
    assert bg.persist_agent_json("nothing", dest, want_key="clips") is False
    assert dest.read_text(encoding="utf-8") == on_disk
    assert bg.persist_agent_json(FENCED, dest, want_key="clips") is True
    assert json.loads(dest.read_text(encoding="utf-8")) == PLAN
