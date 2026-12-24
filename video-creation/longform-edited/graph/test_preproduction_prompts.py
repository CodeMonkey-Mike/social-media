"""Pins, letter for letter, the two prompts the longform graph's first stage gives its agents, while longform_graph.py is
split into one module per stage (Mike's order D3-1, roadmap D3): the data-researcher's, and the screenplay-strategist's
with and without Mike's constraints, for each face mode.

The texts below are what longform_graph.py made before the split, with «markers» where the project's own values go. A
prompt that changes on purpose changes here in the same commit. No agent starts: `C.spawn_agent` is replaced, and the
made-up project is in pytest's temp folder.

Run: python -m pytest -q -p no:cacheprovider video-creation/longform-edited/graph/test_preproduction_prompts.py
"""
from __future__ import annotations

import sys
from pathlib import Path
from typing import NamedTuple

import pytest

GRAPH = Path(__file__).resolve().parent
sys.path.insert(0, str(GRAPH))
import common as C  # noqa: E402
import longform_graph as G  # noqa: E402

RESEARCH = """\
Project: «project»
Project folder: «folder»
Concept brief + hard constraints: read `«log»` ("Concept brief" and "Hard constraints" sections). The brief is LOCKED for this run; research it, do not change its angle.

Write the research dump for this longform-edited video to EXACTLY this file: `«dest»`
SHAPE: copy video-creation/longform-edited/skills/doc-reference/DATA.reference.md exactly (sections, columns). Format owner: video-creation/longform-edited/skills/charts/charts.md section 1 (DATA.md + the CHART-SOURCE INDEX). Read both first, plus persona/persona.json (verified_claims_only; no em dashes anywhere) and the brief.

Requirements (the graph verifies these FROM DISK and halts otherwise):
- every number, date, name and claim carries a source URL and the date you read it
- a `## Do-not-air numbers` section: claims that are wrong, unverifiable, or too stale to air, each with why
- a `## CHART-SOURCE INDEX` table: ID | chart / graphic | seen in / source | build mode (code | screencap | restyle)
- a `## Market snapshot` block, timestamped, for every live-drift number ([VERIFY] items)
- a `## 6. Clip candidates` table (clip inserts are CONSIDERED on every video, Mike 2026-10-09; rule video-creation/longform-edited/skills/clip-inserts/clip-inserts.md): every real VIDEO clip of someone saying a thing this video could splice in with their own voice, words quoted VERBATIM from the audio, URL + exact window, length, the full-context check; or "none found" + what was searched
- primary sources first (official docs, GitHub, KIPs, the founders' and core devs' own posts and talks, reputable coverage second); anything you could not confirm from a primary source is tagged [VERIFY]
When the file is written, print exactly one line: DATA-OK path=«dest»
"""

SCREENPLAY = """\
Author the pre-production SCREENPLAY.md for the longform-edited project `«project»` (folder `«folder»`).
Read first, all of them: video-creation/longform-edited/skills/doc-reference/SCREENPLAY.reference.md (the canonical SHAPE: copy it exactly), `«log»` (the LOCKED concept brief + Mike's hard constraints), `«data»` (the fact source: every on-screen number, date and name comes from here, never invented), video-creation/longform-edited/screenplay.md (the canonical format, Convention 5 tagged lines), persona/persona.json.
Mike's hard constraints for THIS video, obey them exactly: «constraints»
«face mode»VARIETY (the MUSIC-MOOD-PLAN track shortlist): before you shortlist, run `python video-creation/skills/usage-ledger/usage_ledger.py report --what music --exclude-project "«project»"`. Never shortlist a track it marks BLOCKED (the previous video used it); avoid the last three videos' tracks; among tracks that fit the mood prefer `fresh`, then the least recently used.
CLIP INSERTS are CONSIDERED on every video (Mike, 2026-10-09; rule video-creation/longform-edited/skills/clip-inserts/clip-inserts.md, screenplay.md Convention 6): read DATA.md's `## 6. Clip candidates`; a clip that earns its seconds becomes a 🎞️ `[INSERT]` line (CLIP-<n>, who, seconds, the burned context caption) between a SET-UP line that names the speaker and ENDS THE SENTENCE and a RESUME line with Mike's own answer (he never reads the words the clip says); write the `## CLIP-INSERTS` table (one CLIP-<n> row per candidate with a status: PROPOSED / REJECTED / HELD) or the single line `NONE: <why none earns its seconds>`. A clip insert plays with its OWN voice while the spine pauses, never as a muted cover.
Output: return the COMPLETE SCREENPLAY.md per your definition AND save it to EXACTLY `«dest»` using Bash with a quoted heredoc (cat > "«dest»" <<'EOF' ... EOF). FORMAT: Convention 5 exactly as the exemplars write it. Every tagged line starts with its emoji and a BACKTICKED tag (the gray chip in the VS Code preview): 👤 `[FACE]` · 🗣️ `[COVER]` · 🔒 `[SAY-EXACT]` · 🎬 `[SHOW]` · 💬 `[NOTE]` · 🔍 `[VERIFY]` · 🎞️ `[INSERT]`; a locked line is 🔒 `[SAY-EXACT]` 👤 `[FACE]` (or 🗣️ `[COVER]`); the legend table cells are backticked too; one job per line; a spoken line (👤 `[FACE]` / 🗣️ `[COVER]` / 🔒 `[SAY-EXACT]`) is ONLY the words Mike says, never a parenthesis and never a placeholder line: a direction, aside or pronunciation goes on its own 💬 `[NOTE]` / 🎬 `[SHOW]` line (Mike, 2026-10-15); no em dashes. The graph runs video-creation/longform-edited/skills/doc-reference/lint_screenplay.py on the file and HALTS on a format failure.
The graph also verifies the file from disk and halts if it is missing its sections (the chapter map, the tagged beats, per-chapter sections, ## CLIP-INSERTS, ## MUSIC-MOOD-PLAN, ## VISUAL-PLAN, ## OPEN QUESTIONS).
"""

SCREENSHARE = """\
FACE MODE = SCREEN SHARE (Mike's per-video ruling, GRAPH-PROGRESS.json settings.face_mode; longform-edited.md house rule #1b): in this video a 👤 `[FACE]` beat is NOT a full-screen face. It is Mike SHARING HIS SCREEN with his webcam in the bottom-right corner, and the BODY of the shared screen (the deck area, left of the webcam column) shows content WE put there: a deck card, a system-design chart, an animated chart or a whiteboard beat, cued to his words. So EVERY `[FACE]` beat MUST carry a 🎬 `[SHOW]` line that names what fills the deck area for that beat (start it with `BODY:` + the content, e.g. `BODY: card ...`, `BODY: chart C2 ...`, `BODY: whiteboard WBn ...`). The LENGTH of a FACE beat does NOT change: Convention 3 holds, ONE sentence (a tight pair allowed) per screen-share beat, the body content landing on that sentence, and the next spoken line is an explicit [COVER] (typically the same card or chart full-frame, continuing under the read). Only a locked [SAY-EXACT] line in Mike's own words may run longer. The face cap in the constraints still holds. 🗣️ `[COVER]` beats are unchanged: full-frame visuals, no face. No captions on a screen-share beat.
"""

MIXED = """\
FACE MODE = MIXED (Mike's per-video ruling, 2026-11-09; GRAPH-PROGRESS.json settings.face_mode): this video has TWO kinds of on-screen beat and the screenplay tags them apart. (1) 👤 `[FACE]` = the NORMAL gated face scene, Mike full-screen on camera, exactly as in every longform-edited video (Convention 3: ONE sentence, a tight pair allowed; captions follow the caption scope). (2) 🖥️ `[SCREENSHARE]` = a SCREEN-SHARE face scene: Mike sharing his screen, his webcam bottom-right, the CTA box top-right, and the BODY of the shared screen (the deck area, left of the webcam column) shows content WE put there: a deck card, a system-design chart, an animated chart or a whiteboard beat, cued to his words. EVERY `[SCREENSHARE]` beat carries a 🎬 `[SHOW]` line right next to it starting `BODY:` + the content (e.g. `BODY: card ...`, `BODY: chart C2 ...`, `BODY: whiteboard WBn ...`); the lint FAILS one without it. A screen-share beat has the SAME length as a face beat (one sentence, a tight pair allowed; Mike 2026-11-04) and the next spoken line is an explicit [COVER]. A locked line is written 🔒 `[SAY-EXACT]` then its gate (`[FACE]`, `[SCREENSHARE]` or `[COVER]`). Use screen shares where Mike REACTS to something on his screen (a chart, the price, a card he walks through); use normal faces for the personal, direct-to-camera lines (the open's promise, the thesis, the close). Both kinds count toward the face cap and are spread through the video, never clustered. Add a `| 🖥️ `[SCREENSHARE]` | ... |` row to the tag legend, and write the RECORDING NOTE in the header: Mike switches OBS scenes, the camera scene for `[FACE]` beats, the screen-share layout (webcam bottom-right, CTA top-right; the deck area may show anything, it is painted over) for `[SCREENSHARE]` beats.
"""


class AgentCall(NamedTuple):
    """What a node hands to C.spawn_agent, but for the state."""
    node: str
    agent: str
    prompt: str
    log_name: str


@pytest.fixture
def project(tmp_path: Path) -> Path:
    folder = tmp_path / "prompt-video"
    folder.mkdir()
    return folder


@pytest.fixture(autouse=True)
def agent_calls(monkeypatch: pytest.MonkeyPatch) -> list[AgentCall]:
    """C.spawn_agent, replaced by one that keeps each call. It writes no document, so the node fails right after."""
    calls: list[AgentCall] = []

    def spawn_agent(_state: object, node: str, agent: str, prompt: str, log_name: str) -> tuple[int, str]:
        calls.append(AgentCall(node, agent, prompt, log_name))
        return 1, ""

    monkeypatch.setattr(C, "spawn_agent", spawn_agent)
    return calls


def run_state(project: Path, constraints: str | None = None) -> G.LongformState:
    return {"project": project.name, "project_dir": str(project), "stub": "", "until": "", "constraints": constraints}


def filled(template: str, project: Path, dest: str, **more: str) -> str:
    """The template with this project's values at its «markers»."""
    values = {"project": project.name, "folder": str(project), "log": str(project / "PROJECT-LOG.md"),
              "data": str(project / "DATA.md"), "dest": str(project / dest), **more}
    for marker, value in values.items():
        template = template.replace(f"«{marker}»", value)
    return template


def test_the_researchers_prompt(project: Path, agent_calls: list[AgentCall]) -> None:
    G.research(run_state(project))
    assert agent_calls == [AgentCall("research", "data-researcher", filled(RESEARCH, project, "DATA.md"),
                                     "agent-research-prompt-video.log")]


@pytest.mark.parametrize(("face_mode", "clause"), [
    (None, ""), ("gated", ""), ("no such mode", ""), ("screenshare", SCREENSHARE), ("mixed", MIXED)])
@pytest.mark.parametrize(("given", "written"), [
    (None, "(none beyond the brief)"), ("", "(none beyond the brief)"),
    ("At most 8 face beats.\nNo charts.", "At most 8 face beats.\nNo charts.")])
def test_the_screenplay_strategists_prompt(project: Path, agent_calls: list[AgentCall], face_mode: str | None, clause: str,
                                           given: str | None, written: str) -> None:
    if face_mode is not None:
        C.set_setting(project, "face_mode", face_mode)
    G.screenplay(run_state(project, given))
    prompt = filled(SCREENPLAY.replace("«face mode»", clause), project, "SCREENPLAY.md", constraints=written)
    assert agent_calls == [AgentCall("screenplay", "screenplay-strategist", prompt, "agent-screenplay-prompt-video.log")]
