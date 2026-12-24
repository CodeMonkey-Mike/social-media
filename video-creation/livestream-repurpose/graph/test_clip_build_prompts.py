"""Pins the four prompts of the per-short build step of batch_graph.py, letter for letter, as the agents receive them
(Mike's order D3-1, roadmap D3): the same before and after that code is cut into modules.

The expected prompts are written out here, taken from the code as it was on 2026-12-24, so one changed letter fails.
Each test runs a node and compares what the stand-in for spawn_agent was given: the prompt, the agent, its log and the
file that holds its pid. Nothing live runs (fake_clip_build.py).

Run: python -m pytest -q -p no:cacheprovider video-creation/livestream-repurpose/graph/test_clip_build_prompts.py
"""
from __future__ import annotations

import json
from collections.abc import Generator
from pathlib import Path

import pytest

import batch_graph as bg
from fake_clip_build import NOTE, Asked, FakeShort, fake_short, report_text

PLAN_PROMPT = (
    "STAGE 1 of 2 (PLAN ONLY) for vertical short clip {n} `{slug}` of batch `{batch}`. Read the FINALIZED-SHORT "
    "contract (`video-creation/livestream-repurpose/skills/remotion-shorts-build/SKILL.md`) and its canon, read this "
    "clip's scoped directives (`clip_directives.py --batch {batch} --clip {n}`), then author TWO files and STOP:\n"
    "1. `{plan}`: the BROLL-PLAN (one row per beat, with the explicit BASE-SHOWING beats, to the coverage budget, "
    "the reference-image gate run live).\n"
    "2. `{worklist}`: the image worklist, a JSON array with one object per image to generate: `file` (ABSOLUTE path "
    "`{assets}\\broll-<batch code><clip n>-<beat>.png`, a name no other clip uses), `prompt` (the full house-style "
    "prompt, well-known brands named explicitly), `beat` (the plan row it serves), and `ref` (absolute path of the "
    "reference image) ONLY when the plan's reference gate calls for one. Screenshots, code-drawn cards and "
    "base-showing beats are NOT in the list. An empty array is correct only when a scoped directive exempts this "
    "clip from coverage.\n"
    "Do NOT generate images, do NOT touch the ChatGPT browser or the stage locks, do NOT write the composition, do "
    "NOT render. A separate image agent generates the list, visual-qa checks it, and you are called again to build. "
    'Your final message is one JSON object: {"broll_plan": "<path>", "broll_list": "<path>", "images": <count>}.'
)
FIX_PROMPT = (
    "FIX ROUND for the ChatGPT b-roll of vertical SHORT clip {n} `{slug}` of livestream batch `{batch}`. visual-qa "
    "failed these images: {names}. Its report is `{report}`; the plan is `{plan}`. The failed files are ALREADY "
    "moved aside into `{rejected}` (open them there to see the defect).\n"
    "Your ONLY job: in the worklist `{worklist}`, rewrite the `prompt` of each of those items so the reported defect "
    "cannot recur (say plainly what the image must and must not show, keep the house style, keep `file`, `beat` and "
    "`ref` as they are). Touch no other item, no other field, no other file.\n"
    "Do NOT run any generator or browser and do NOT touch the ChatGPT profile or any lock: the batch graph generates "
    "the missing files itself as soon as you finish.\n"
    "Your final message is one JSON object: per rewritten item its `file` name and a one-line `change`."
)
CHECK_PROMPT = (
    "Visual-QA every ChatGPT b-roll image of vertical short clip {n} `{slug}` (batch `{batch}`) against ITS prompt "
    "in `{worklist}`, its beat in `{plan}`, and the b-roll rules of "
    "`video-creation/livestream-repurpose/skills/remotion-shorts-build/SKILL.md` (step 2a brand buckets, step 5 "
    "persona inspection: a real logo or real face the prompt did NOT ask for is a FAIL, a named well-known brand the "
    "prompt DID ask for is correct; invented numbers or chart figures are a FAIL; wrong subject, wrong coin colour, "
    "stray text, artifacts, two near-identical images are FAILs). Files:\n"
    "{files}\n"
    "\n"
    "Report only; change nothing. Give one line per file, exactly `PASS: <file name>` or `FAIL: <file name> | <the "
    "defect> | <the prompt fix>`, and make the LAST line exactly `VERDICT: PASS` (every file passed) or `VERDICT: "
    "FAIL`."
)
BUILD_PROMPT = (
    "STAGE 2 of 2 (BUILD) for vertical short clip {n} `{slug}` of batch `{batch}`: build it to the FINALIZED-SHORT "
    "contract (`video-creation/livestream-repurpose/skills/remotion-shorts-build/SKILL.md`). The b-roll is ALREADY "
    "DONE: the plan is `{plan}`, the generated images are the `file` paths in `{worklist}`, and the independent "
    "image check is `{report}`. Do NOT generate or regenerate images and do NOT touch the ChatGPT browser or the "
    "`chatgpt` lock. Build from what is on disk: the Remotion composition, SFX, captions (captions skill), frame-0 "
    "thumbnail, ONE full-quality render via `render_short.py full` (NO low-bitrate draft; fix any defect with "
    "`render_short.py splice` / `audio`, never a second full render unless it is clip-wide), then run the mechanical "
    "gate (`finalized_short_gate.py --clip {n}`) and self-QA. A beat whose image is missing or still FAILED in the "
    "image check is remapped to another clean image of this clip, a code-drawn card or a base-showing beat (update "
    "the BROLL-PLAN to match, zero orphans) and named in your report.{notes} WHISPER QA BUDGET (Mike, 2026-11-23): "
    "about 15 minutes in all, per the skill's \"Whisper QA budget\" section: medium.en only (no large-v3 on this "
    "machine), every decode batched through `whisper_jobs.py` with `--device cpu`, job ids of letters, digits, dot, "
    "dash and underscore only. One SFX-masking batch and one caption verify on the final render; a word still in "
    "doubt after that goes into `needs_review` for Mike instead of another sweep. Project folder: `{project}`; "
    "progress: `{progress}`. Respect the `render` stage lock (render_short.py takes it itself). Done means "
    "progress.json shows this clip phase 7-built with a PASS gate."
)

@pytest.fixture(name="short")
def made_up_short(tmp_path: Path) -> Generator[FakeShort]:
    with fake_short(tmp_path) as short:
        yield short


def filled(prompt: str, short: FakeShort, **values: str) -> str:
    """`prompt` with each {name} replaced by its value. Not str.format: a prompt shows JSON with braces."""
    paths = {"plan": short.plan, "worklist": short.worklist, "report": short.report, "rejected": short.rejected,
             "assets": short.assets, "progress": short.project / "progress.json", "project": short.project}
    for name, value in {**values, **paths, "batch": short.batch, "slug": short.slug, "n": short.n}.items():
        prompt = prompt.replace("{" + name + "}", str(value))
    return prompt


def assert_asked(short: FakeShort, agent: str, prompt: str, log_name: str, state: bg.ClipBuildState) -> None:
    """One agent was started, with exactly this prompt."""
    (asked,) = short.asked
    assert asked.prompt == prompt
    assert asked == Asked(state, "lane2_build", agent, prompt, log_name, short.marker)


def test_the_plan_prompt(short: FakeShort) -> None:
    state = short.state()
    bg.clip_plan(state)
    assert_asked(short, "remotion-builder", filled(PLAN_PROMPT, short), f"agent-remotion-builder-{short.batch}-1.log",
                 state)


@pytest.mark.parametrize(("bad", "names"), [("b", "broll-b.png"), ("ab", "broll-a.png, broll-b.png")])
def test_the_fix_prompt_names_the_failed_images(short: FakeShort, bad: str, names: str) -> None:
    short.put(short.items(), images="ab", report=report_text("FAIL", bad=bad))
    state = short.state(round=1, remake=True, verdict="FAIL", items=short.items())
    bg.clip_images(state)
    assert_asked(short, "image-gen", filled(FIX_PROMPT, short, names=names), f"agent-image-gen-{short.batch}-1.log",
                 state)


@pytest.mark.parametrize("images", ["abc", "ac", "b"])
def test_the_check_prompt_lists_the_images_that_are_there(short: FakeShort, images: str) -> None:
    short.put(short.items("abc"), images=images)
    state = short.state(round=1)
    bg.clip_image_check(state)
    files = "\n".join(str(short.image(x)) for x in images)
    assert_asked(short, "visual-qa", filled(CHECK_PROMPT, short, files=files),
                 f"agent-visual-qa-{short.batch}-clip1.log", state)


@pytest.mark.parametrize("extras", [{}, {"notes": ""}, {"notes": " Remap beat 2, más rápido."}])
def test_the_build_prompt_carries_the_notes_on_the_images(short: FakeShort, extras: dict[str, str]) -> None:
    state = short.state(**extras)
    bg.clip_build_short(state)
    assert_asked(short, "remotion-builder", filled(BUILD_PROMPT, short, notes=extras.get("notes", "")),
                 f"agent-remotion-builder-{short.batch}-1.log", state)


@pytest.mark.parametrize(("answer", "images", "ending"), [
    ("VERDICT: PASS", "ab", None),
    ("VERDICT: FAIL", "ab", "FAIL"),
    ("I opened every image.", "ab", "with no verdict"),
    ("VERDICT: FAIL", "a", "FAIL and these images are missing: ['broll-b.png']"),
    ("VERDICT: PASS", "b", "PASS and these images are missing: ['broll-a.png']"),
    ("", "b", "with no verdict and these images are missing: ['broll-a.png']"),
])
def test_the_build_prompt_says_how_the_last_image_round_ended(short: FakeShort, answer: str, images: str,
                                                              ending: str | None) -> None:
    short.put(short.items(), images=images)
    short.agent = lambda: (0, answer)
    checked = bg.clip_image_check(short.state(round=2))
    short.asked.clear()
    bg.clip_build_short(short.state(notes=checked.get("notes")))
    notes = "" if ending is None else NOTE.format(rounds=2, verdict=ending)
    assert short.asked[0].prompt == filled(BUILD_PROMPT, short, notes=notes)


def test_the_agents_get_the_paths_as_they_are_written_on_disk(short: FakeShort) -> None:
    """The prompts name files the agent must write or read: the ones the nodes look at."""
    def write_both() -> tuple[int, str]:
        prompt = short.asked[-1].prompt
        for number, text in ((1, "| beat | image |"), (2, json.dumps(short.items()))):
            Path(prompt.split(f"\n{number}. `")[1].split("`")[0]).write_text(text, encoding="utf-8")
        return 0, "written"
    short.agent = write_both
    assert bg.clip_plan(short.state()) == {}
