"""short_build_prompts.py: what the agents are told that build one short (cut from batch_graph.py, order D3-1).

One text per agent: the builder's plan, the fix of the failed images' prompts, the image check and the build, and the
note the builder gets when the images didn't all pass. Each gets the values it prints and only makes text. The wording
is pinned letter for letter by test_clip_build_prompts.py.
"""
from __future__ import annotations

from pathlib import Path

BUILD_SKILL = "video-creation/livestream-repurpose/skills/remotion-shorts-build/SKILL.md"


def plan_prompt(batch: str, n: int, slug: str, *, plan: Path, worklist: Path, assets: Path) -> str:
    """Step 1, the builder's first call: the b-roll plan and the image worklist, nothing else."""
    return (
        f"STAGE 1 of 2 (PLAN ONLY) for vertical short clip {n} `{slug}` of batch `{batch}`. "
        f"Read the FINALIZED-SHORT contract (`{BUILD_SKILL}`) and its canon, read this clip's scoped "
        f"directives (`clip_directives.py --batch {batch} --clip {n}`), then author TWO files and STOP:\n"
        f"1. `{plan}`: the BROLL-PLAN (one row per beat, with the explicit "
        f"BASE-SHOWING beats, to the coverage budget, the reference-image gate run live).\n"
        f"2. `{worklist}`: the image worklist, a JSON array with one object per "
        f"image to generate: `file` (ABSOLUTE path `{assets}\\broll-<batch code><clip n>-<beat>.png`, "
        f"a name no other clip uses), `prompt` (the full house-style prompt, well-known brands named explicitly), "
        f"`beat` (the plan row it serves), and `ref` (absolute path of the reference image) ONLY when the plan's "
        f"reference gate calls for one. Screenshots, code-drawn cards and base-showing beats are NOT in the list. "
        f"An empty array is correct only when a scoped directive exempts this clip from coverage.\n"
        f"Do NOT generate images, do NOT touch the ChatGPT browser or the stage locks, do NOT write the "
        f"composition, do NOT render. A separate image agent generates the list, visual-qa checks it, and you "
        f"are called again to build. Your final message is one JSON object: "
        f'{{"broll_plan": "<path>", "broll_list": "<path>", "images": <count>}}.'
    )


def fix_prompts_prompt(batch: str, n: int, slug: str, moved: list[str], *, plan: Path, worklist: Path, report: Path,
                       rejected: Path) -> str:
    """The fix round's ONE judgment step: rewrite the failed items' prompts. The agent never runs
    the generator (the graph does, in code, right after) and never moves files (done in code)."""
    names = ", ".join(Path(f).name for f in moved)
    return (
        f"FIX ROUND for the ChatGPT b-roll of vertical SHORT clip {n} `{slug}` of livestream batch "
        f"`{batch}`. visual-qa failed these images: {names}. Its report is `{report}`; the plan is "
        f"`{plan}`. The failed files are ALREADY moved aside into "
        f"`{rejected}` (open them there to see the defect).\n"
        f"Your ONLY job: in the worklist `{worklist}`, rewrite the `prompt` of each of those items so the reported "
        f"defect cannot recur (say plainly what the image must and must not show, keep the house style, keep "
        f"`file`, `beat` and `ref` as they are). Touch no other item, no other field, no other file.\n"
        f"Do NOT run any generator or browser and do NOT touch the ChatGPT profile or any lock: the batch graph "
        f"generates the missing files itself as soon as you finish.\n"
        f"Your final message is one JSON object: per rewritten item its `file` name and a one-line `change`."
    )


def image_check_prompt(batch: str, n: int, slug: str, images: list[str], *, plan: Path, worklist: Path) -> str:
    """Step 3, visual-qa: every image that was made, against its own prompt and its beat."""
    files = "\n".join(images)
    return (
        f"Visual-QA every ChatGPT b-roll image of vertical short clip {n} `{slug}` (batch `{batch}`) "
        f"against ITS prompt in `{worklist}`, its beat in "
        f"`{plan}`, and the b-roll rules of `{BUILD_SKILL}` (step 2a brand buckets, "
        f"step 5 persona inspection: a real logo or real face the prompt did NOT ask for is a FAIL, a named "
        f"well-known brand the prompt DID ask for is correct; invented numbers or chart figures are a FAIL; "
        f"wrong subject, wrong coin colour, stray text, artifacts, two near-identical images are FAILs). Files:\n"
        f"{files}\n\n"
        f"Report only; change nothing. Give one line per file, exactly `PASS: <file name>` or "
        f"`FAIL: <file name> | <the defect> | <the prompt fix>`, and make the LAST line exactly "
        f"`VERDICT: PASS` (every file passed) or `VERDICT: FAIL`."
    )


def build_prompt(batch: str, n: int, slug: str, notes: str, *, plan: Path, worklist: Path, report: Path,
                 project: Path, progress: Path) -> str:
    """Step 4, the builder's second call. `notes`: "" or images_note's text."""
    return (
        f"STAGE 2 of 2 (BUILD) for vertical short clip {n} `{slug}` of batch `{batch}`: build it to "
        f"the FINALIZED-SHORT contract (`{BUILD_SKILL}`). The b-roll is ALREADY DONE: the plan is "
        f"`{plan}`, the generated images are the `file` paths in "
        f"`{worklist}`, and the independent image check is "
        f"`{report}`. Do NOT generate or regenerate images and do NOT touch the "
        f"ChatGPT browser or the `chatgpt` lock. Build from what is on disk: the Remotion composition, SFX, "
        f"captions (captions skill), frame-0 thumbnail, ONE full-quality render via `render_short.py full` (NO "
        f"low-bitrate draft; fix any defect with `render_short.py splice` / `audio`, never a second full "
        f"render unless it is clip-wide), then run the mechanical gate "
        f"(`finalized_short_gate.py --clip {n}`) and self-QA. A beat whose image is missing or still "
        f"FAILED in the image check is remapped to another clean image of this clip, a code-drawn card or a "
        f"base-showing beat (update the BROLL-PLAN to match, zero orphans) and named in your report.{notes} "
        f"WHISPER QA BUDGET (Mike, 2026-11-23): about 15 minutes in all, per the skill's \"Whisper QA budget\" "
        f"section: medium.en only (no large-v3 on this machine), every decode batched through `whisper_jobs.py` "
        f"with `--device cpu`, job ids of letters, digits, dot, dash and underscore only. One SFX-masking batch "
        f"and one caption verify on the final render; a word still in doubt after that goes into `needs_review` "
        f"for Mike instead of another sweep. "
        f"Project folder: `{project}`; progress: `{progress}`. Respect the `render` stage lock "
        f"(render_short.py takes it itself). Done means progress.json shows this clip phase 7-built with a PASS gate."
    )


def images_note(verdict: str | None, missing: list[str], rounds: int) -> str:
    return (f" NOTE FROM THE GRAPH: after {rounds} image round(s) the image check ended "
            f"{verdict or 'with no verdict'}" + (f" and these images are missing: {missing}" if missing else "")
            + ". Read the image check first and remap those beats.")
