"""builder_brief.py: writes the prompt of an asset builder, one of the five agents that make a video's pictures and films.

A brief has three parts: about_the_video(), the same for every builder of a round; which assets the builder has to make; and the
builder's own part, a row of OWN_PART. A new builder is a new row there, never a branch.

Everything comes in as values. Only the image generator's part looks something up: where its tools are.
"""
import json
import sys
from collections.abc import Callable, Mapping, Sequence
from pathlib import Path
from typing import Any, Optional

import common as C
from asset_expectations import Expectation
from asset_verdicts import Verdict
from builder_jobs import Job
from qa_verdicts import qa_feedback

if str(C.REPO_ROOT / "scripts") not in sys.path:   # sibling_repos.py is in the repo's scripts/ folder, not in this one
    sys.path.append(str(C.REPO_ROOT / "scripts"))
from sibling_repos import chatgpt_image_dir  # noqa: E402  the toolkit's image generator


# ── what every builder is told ──────────────────────────────────────────────────────────────────────────────────────
def _themes_clause(themes: Mapping[str, Any]) -> str:
    if not themes:
        return ""
    return ("CHAPTER THEMES (Mike, 2026-10-10: every chapter has its own visual differential, mirroring its music bed; "
            "COVER-PLAN.json `chapter_themes`, printed at the top of the BROLL-PLAN): " + json.dumps(themes, ensure_ascii=False)
            + ". A chart / slide / container built for a chapter uses THAT chapter's accent as its lit colour (the locked stylesheet "
            "otherwise unchanged; receipts and real marks keep their real pixels); a ChatGPT image built for a chapter uses THAT "
            "chapter's image_style ('house' = the persona look). Read the row's beat (CHn@...) to know its chapter.\n")


def about_the_video(proj: Path, spine: Optional[Path], themes: Mapping[str, Any], look: str) -> str:
    """The project's documents, the plan's `chapter_themes`, and the look of its containers (container_look.py's clause)."""
    return (f"Project `{proj.name}`, folder `{proj}`. Worklists: `{C.doc(proj, 'broll_plan')}` (your table) and the source of truth "
            f"`{C.doc(proj, 'cover_plan')}` (per-slot notes, spoken lines, bench). Numbers + phrasing guards: `{C.doc(proj, 'data')}`. "
            f"As-built script with timecodes: `{C.doc(proj, 'as_recorded')}`. FINAL spine: `{spine}`.\n"
            + _themes_clause(themes) + look)


def _about_the_job(job: Job) -> str:
    return ("Build ONLY these ids (everything else on disk is done, leave it alone): "
            + ", ".join(f"{e['id']} -> assets/{e['folder']}/" for e in job.todo)
            + (f".\nAlready present, do NOT rebuild: {', '.join(job.done)}." if job.done else ".")
            + "\nName every output `<id>.<ext>` or `<id>-<slug>.<ext>` (state variants `<id>-<state>.png`) INSIDE the folder "
              "named for it; never another folder, never a separate render-assets/. No em dashes on screen. QA-open every "
              "file before returning, then return the per-id report your agent definition specifies. The graph verifies the "
              "files from disk and `visual-qa` opens every one.")


# ── what only one of them is told ───────────────────────────────────────────────────────────────────────────────────
CLIP_INSERTS = (
    "\nCLIP INSERTS (the CLIP-<n> ids above -> assets/clip-inserts/; rule video-creation/longform-edited/skills/clip-inserts/"
    "clip-inserts.md): a third-party clip that plays with its OWN VOICE while Mike's spine pauses. Capture each with the canonical tool, "
    "never by hand: `python video-creation/longform-edited/skills/clip-inserts/capture_clip_insert.py --url <source> --start <M:SS.s> "
    "--end <M:SS.s> --out <project>/assets/clip-inserts/<id>-<slug>.mp4 --caption \"<the plan's caption>\" --expect \"<the plan's expect "
    "phrase>\"`. The AUDIO IS KEPT (a muted clip insert is a FAIL; the strip-audio rule is for screen recordings only), the caption is "
    "burned on every frame, 1920x1080 at 30 fps, and Whisper must hear the expected words (the tool prints them: quote them in your "
    "report). FLAG a clip whose heard words differ from the plan or whose source is gone; never trim a clip into a different meaning.")


def _receipts(todo: Sequence[Expectation]) -> str:
    """With the rules of the clip inserts when there is one to capture."""
    return ("\nPlaywright Python, 1920 wide, device-scale 2, whole readable region (the comp does the push-in); "
            "open and LOOK at every capture; a bot wall / blank / paywall is a FLAG, never shipped. State the capture "
            "timestamp and every VERIFY answer." + (CLIP_INSERTS if any(e["kind"] == "clip-insert" for e in todo) else ""))


def _images(_todo: Sequence[Expectation]) -> str:
    # Only the image-gen brief names the generator, so only it needs the toolkit (a missing toolkit must not stop
    # the slide, chart, receipt or envato builders).
    gen_batch = (chatgpt_image_dir() / "gen_batch.py").as_posix()
    return ("\nBrowser pipeline only (from the social-media root: python \"" + gen_batch
            + "\" --fresh on the chatgpt-profile, sequential, one attempt). House "
            "style from persona.json image_generation, UNLESS COVER-PLAN.json carries an `image_style` (a per-video ruling by Mike, "
            "printed at the top of the BROLL-PLAN ChatGPT table): then that style replaces the house look for every row. "
            "A row with a Reference path is generated FROM that reference image "
            "(the real mark, e.g. the Kaspa backwards-K in greenish cyan, never gold); a row with 'none exists (generic "
            "approved)' is generic. Every image unique.")


# {a builder: its own part}, a text, or a function of what it has to build
OWN_PART: dict[str, str | Callable[[Sequence[Expectation]], str]] = {
    "slide-builder": "\nTITLE SLIDES (`title-card-*` ids) -> assets/title-slides/, CARD SLIDES -> assets/card-slides/; HTML source "
                     "for all frames in assets/slide-sources/containers.html; 1920x1080; the locked container-canonical.css.",
    "chart-builder": "\nType 1 ANIMATED charts -> assets/charts/<id>.html + <id>-<state>.png (start/mid/payoff states = the design "
                     "spec for the comp's real useCurrentFrame animation, plus the what-moves-when note); Type 2 SYSTEM-DESIGN "
                     "diagrams -> assets/diagrams/<id>.html + <id>-<state>.png (one PNG per state, shared elements pixel-identical). "
                     "Every number from DATA.md only.",
    "receipt-capturer": _receipts,
    "envato-sourcer": "\nOne clip per slot via the canonical envato-broll tooling on the envato-profile only (one download at a time); "
                      "trim to slot + ~1s handles, 1080p H.264, STRIP AUDIO (-an), no two slots alike, no watermark/text. A slot "
                      "with no clean match is FLAGGED, not filled off-tone.",
    "image-gen": _images,
}


def _own_part(builder: str, todo: Sequence[Expectation]) -> str:
    """Nothing for a builder without a row."""
    part = OWN_PART.get(builder, "")
    return part if isinstance(part, str) else part(todo)


# ── the brief ───────────────────────────────────────────────────────────────────────────────────────────────────────
def builder_brief(builder: str, video: str, job: Job, last: dict[str, Verdict]) -> str:
    """`video` is about_the_video(). Of the `last` verdicts it is told the ones that failed what it has to build."""
    return video + _about_the_job(job) + _own_part(builder, job.todo) + qa_feedback(last, job.todo)
