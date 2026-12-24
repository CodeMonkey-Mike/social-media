"""Pins, letter for letter, the prompt the longform graph's coverage node gives the coverage-strategist, while
longform_graph.py is split into one module per stage (Mike's order D3-1, roadmap D3): the b-roll budget by runtime and by
Mike's own number, the whiteboard target, and the three face modes. What the node does around its agent is pinned in
test_coverage_node.py and test_coverage_verdict.py.

The texts below are what longform_graph.py made before the split. A path inside the project is written «DATA.md», and a
{name} is filled by its test. A prompt that changes on purpose changes here in the same commit.

Nothing real runs, and the made-up project is in pytest's temp folder. Three things are replaced:
- `C.spawn_agent`, so no `claude` agent starts. It writes no plan, so the node fails right after it;
- `subprocess.run`, which the node uses for ffprobe only: the spine is an empty file with a made-up length;
- `subprocess.Popen`, which nothing may reach here.

Run: python -m pytest -q -p no:cacheprovider video-creation/longform-edited/graph/test_coverage_prompt.py
"""
from __future__ import annotations

import re
import subprocess
import sys
from collections.abc import Sequence
from pathlib import Path
from typing import NamedTuple

import pytest

GRAPH = Path(__file__).resolve().parent
sys.path.insert(0, str(GRAPH))
import common as C  # noqa: E402
import longform_graph as G  # noqa: E402

PROMPT = """\
Propose the COVER plan for the longform-edited project `{name}` (folder `«.»`).
FINAL spine: `«spine/{scope}.d.desilenced.mp4»` ({length}s, 30 fps). Word-level transcript (cue source): `«spine/{scope}.d.desilenced.medium-words.json»`. AS-RECORDED (the as-built script; build to THIS): `«AS-RECORDED.md»`. DATA.md (every number + the CHART-SOURCE INDEX): `«DATA.md»`. SCREENPLAY (the visual plan + SHOW cues): `«SCREENPLAY.md»`. Rulings: `«PROJECT-LOG.md»`.
FACE windows (measured from the picture; do NOT cover them): {faces}. Everything else is black video and MUST be covered: consecutive cover_beats over every non-FACE second, no gap over 0.5 s, nothing past {length}s.
Budget: {budget}
CLIP INSERTS (considered on EVERY video, Mike 2026-10-09; rule video-creation/longform-edited/skills/clip-inserts/clip-inserts.md): for every screenplay `[INSERT]` beat that AS-RECORDED marks `KEPT · INSERT CLIP-n`, emit a `clip_inserts[]` row (id CLIP-<n>, who, says, source URL, start/end in the source as M:SS.s, seconds, `splice_at` = the END of the set-up line's LAST WORD on the final spine from the word JSON, after_words, caption, expect, verify, beats) AND a zero-length cover_beats row at that point (tIn == tOut == splice_at, cover_type 'clip-insert'); the clip plays with its OWN voice at a spine pause, never as a muted cover. The key is REQUIRED: `[]` plus a one-line `clip_inserts_note` when the video has none. The graph dry-runs every splice_at against the silence-trough snapper and halts the plan on a boundary with no trough.
WHITEBOARD BEATS (contract video-creation/skills/whiteboard-beat/whiteboard-beat.md; your agent definition, section 'Whiteboard beats'): every screenplay `WHITEBOARD WBn` [SHOW] line Mike recorded becomes a `whiteboards[]` row (id WB<n>, chapter, tIn/tOut on the FINAL spine from the word JSON, 15 to 30 s, a MECHANISM or FLOW, self-contained; words = the verbatim words in the window; scene = what is drawn, in what order, the payoff; cues = the draw-on events hung on his words; numbers = every number drawn + its DATA.md row; do_not_draw; pen (the screenplay's, e.g. paper-pastel); canvas '1920x1080'; comp '{comp}WB<n>'; out 'assets/whiteboard/WB<n>.mp4') AND cover_beats rows of cover_type 'whiteboard' with `asset` = the id over that window (split ONLY around a FACE window inside it). Whiteboard seconds are budget-exempt (not Envato, not ChatGPT); no other cover overlaps a whiteboard window; no title or clip-insert pause inside one. {target}
{face_body}cover_type must be one of: receipt | real-chart | animated-chart | container | diagram | timeline | envato-video | chatgpt-image | whiteboard | clip-insert (a chapter title card is a zero-length beat tIn == tOut with cover_type 'title', a clip insert a zero-length beat with cover_type 'clip-insert'; both pauses are edit-time inserts). EVERY chatgpt_list row carries a `reference` key: a path under schedule-tweets/images/reference/ when the image shows a real thing (token, logo, company, person, product), else the exact string 'none exists (generic approved)'. An envato_list / chatgpt_list row that REUSES a file already in assets/vid/ or assets/img/ keeps that file's number as `n` (reuse BR-4-... = n 4; never renumber 1..N, the id is BR-{{n}} / IMG-{{n}}). Chart IDs (C1, C2, C3 ...) and receipt IDs come from DATA.md's CHART-SOURCE INDEX. No em dashes in any text.
Return the JSON per your definition AND also save it to EXACTLY `«COVER-PLAN.json»` with Bash (a quoted heredoc). The graph verifies the file from disk (schema, coverage of every second, budget) and halts otherwise."""

# ── the budget: the two maximums, then what Mike's own number does to them ──────────────────────────────────────────
MAXIMUMS = "Envato video max {}, ChatGPT images max {} for this {}-minute video (no asset used twice; each b-roll item is short punctuation, 4 s or less; receipts + code charts are budget-exempt and still come first wherever the script needs a receipt or a chart). "
BY_RUNTIME = "The budget is sized to the runtime (3 Envato + 1 ChatGPT a minute): use it wherever a beat suits a clip or an image; containers still carry the explainer beats. "
RAISED = "Mike RAISED the b-roll budget for this video above the runtime default (24 + 8): he wants MORE b-roll than usual, so place close to the max wherever a beat suits a clip or an image, and break long container holds with b-roll cutaways. "
LOWERED = "Mike LOWERED the b-roll budget for this video below the runtime default (24 + 8): b-roll is sparse punctuation here, so containers, receipts, real charts and the FACE carry the video; a clip or an image only where it earns its seconds, and the caps above are ceilings, not targets. "
BOTH_ZERO = "Mike set BOTH b-roll budgets to ZERO for this video: NO envato-video and NO chatgpt-image rows at all (envato_list and chatgpt_list are []); the cover layer is whiteboard beats, containers, diagrams, real / animated charts and receipts. A receipt may be a SITE CAPTURE that the project log names for Seedance image-to-video motion (a `motion` note on the row; 480p, 16:9, the still is the fallback); that is still a receipt, not a chatgpt-image. "

# ── the whiteboard target ───────────────────────────────────────────────────────────────────────────────────────────
NO_TARGET = "No whiteboard target is set for this video: use a beat only where the screenplay names one."
TARGET = "Mike's WHITEBOARD TARGET for this video: {} of the delivered runtime (runtime = this 470.5 s spine + every clip insert's length + {} s per title card; on the spine alone that is {} s, more once the pauses are counted): the graph holds the whiteboard ON-SCREEN seconds (the cover rows) to it in code. Put `whiteboard_check` (total seconds, share of the runtime, the target) next to budget_check."

# ── the face modes ──────────────────────────────────────────────────────────────────────────────────────────────────
SCREENSHARE = """\
FACE MODE = SCREEN SHARE (Mike's per-video ruling; longform-edited.md house rule #1b; your definition, section 'Screen-share face mode'): every FACE window above is Mike SHARING HIS SCREEN (webcam bottom-right, CTA box top-right, as recorded) and the comp PAINTS the deck area (x 0 to 1464 of 1920) with content WE choose, cued to his words. So the plan carries `face_body[]`: one row (or more, consecutive, never overlapping) per FACE window: id FB<n>, face (the window's ordinal), tIn / tOut INSIDE that window (final-spine seconds from the word JSON), cover_type one of container | card | diagram | timeline | animated-chart | real-chart | receipt | whiteboard (never envato-video, never chatgpt-image), `asset` = the id of a receipts[] / containers[] / whiteboards[] row (declare it there like any other asset; a whiteboard row also carries `from` = tIn minus the beat's tIn), `state` where a container state applies, canvas '1464x1080' (the comp scales the normal 1920x1080 stage into the deck area; no second canvas is built), spoken, what, notes. The screenplay's `BODY:` line on each [FACE] beat says what Mike planned there (AS-RECORDED tells you which beat each window is); keep it unless he dropped the line. A FACE window is never a cover_beats row and never a gap problem; every FACE window MUST have a face_body row (the graph checks). The FACE windows are {}.
"""
MIXED = """\
FACE MODE = MIXED (Mike's per-video ruling 2026-11-09; longform-edited.md house rule #1c): the visible windows above are of TWO kinds. FACE windows (kind face, the normal gated full-screen face: nothing covers them, no face_body) = {}. SCREENSHARE windows (kind screenshare: Mike SHARING HIS SCREEN, webcam bottom-right + CTA box top-right as recorded; the comp PAINTS the deck area x 0 to 1464 of 1920 with content WE choose, cued to his words) = {}. So the plan carries `face_body[]` for the SCREENSHARE windows ONLY (your definition, section 'Screen-share face mode', applied to those windows): one row (or more, consecutive, never overlapping) per SCREENSHARE window: id FB<n>, face (the window's F number above), tIn / tOut INSIDE that window (final-spine seconds from the word JSON), cover_type one of container | card | diagram | timeline | animated-chart | real-chart | receipt | whiteboard (never envato-video, never chatgpt-image), `asset` = the id of a receipts[] / containers[] / whiteboards[] row (declare it there like any other asset; a whiteboard row also carries `from` = tIn minus the beat's tIn), `state` where a container state applies, canvas '1464x1080' (the comp scales the normal 1920x1080 stage into the deck area), spoken, what, notes. The screenplay's `BODY:` line beside each 🖥️ [SCREENSHARE] beat says what Mike planned there (AS-RECORDED tells you which beat each window is); keep it unless he dropped the line. A face_body row on a FACE window FAILS the graph's check; every SCREENSHARE window MUST have one. Neither kind is ever a cover_beats row or a gap problem. The graph stamps `visible_windows` (each window's kind) into the file after you save it; do not write that key yourself.
"""


class AgentCall(NamedTuple):
    """What a node hands to C.spawn_agent, but for the state."""
    node: str
    agent: str
    prompt: str
    log_name: str


class Strategist:
    """C.spawn_agent, and the ffprobe that knows the spine's length: keeps each call, and answers without a plan."""

    def __init__(self) -> None:
        self.calls: list[AgentCall] = []
        self.length = "470.500000\n"   # 7.8 minutes: 24 Envato and 8 ChatGPT by the runtime

    def spawn_agent(self, _state: object, node: str, agent: str, prompt: str, log_name: str) -> tuple[int, str]:
        self.calls.append(AgentCall(node, agent, prompt, log_name))
        return 1, ""

    def run(self, cmd: list[str], **_options: object) -> subprocess.CompletedProcess[str]:
        assert cmd[0] == "ffprobe" and cmd[4] == "format=duration"
        return subprocess.CompletedProcess(cmd, 0, self.length, "")


@pytest.fixture
def project(tmp_path: Path) -> Path:
    return make_project(tmp_path / "covered-video")


@pytest.fixture(autouse=True)
def strategist(monkeypatch: pytest.MonkeyPatch) -> Strategist:
    def no_program(cmd: list[str], **_options: object) -> None:
        pytest.fail(f"the node started a program: {cmd}")

    fake = Strategist()
    monkeypatch.setattr(C, "spawn_agent", fake.spawn_agent)
    monkeypatch.setattr(subprocess, "run", fake.run)
    monkeypatch.setattr(subprocess, "Popen", no_program)
    return fake


def make_project(folder: Path, scope: str = "ALL") -> Path:
    """A project with a final spine and its words."""
    (folder / "spine").mkdir(parents=True)
    for end in ("mp4", "medium-words.json"):
        (folder / "spine" / f"{scope}.d.desilenced.{end}").write_text("", encoding="utf-8")
    return folder


def write_windows(project: Path, rows: Sequence[str]) -> None:
    """AS-RECORDED.md with these rows in its FACE-windows table: "58.00 - 62.25 | [FACE]" is one."""
    table = "".join(f"| {n} | {row} |\n" for n, row in enumerate(rows, 1))
    (project / "AS-RECORDED.md").write_text(f"## FACE windows\n| # | window | beat |\n|---|---|---|\n{table}", encoding="utf-8")


def run_state(project: Path) -> G.LongformState:
    return {"project": project.name, "project_dir": str(project), "stub": "", "until": ""}


def by_runtime(envato: int = 24, chatgpt: int = 8, minutes: str = "7.8") -> str:
    return MAXIMUMS.format(envato, chatgpt, minutes) + BY_RUNTIME


def expected(project: Path, scope: str = "ALL", length: str = "470.50", faces: str = "[]", budget: str | None = None,
             target: str = NO_TARGET, face_body: str = "", comp: str = "CoveredVideo") -> AgentCall:
    """The one call of the agent, each «path» of PROMPT made a path of the project."""
    text = re.sub("«(.+?)»", lambda path: str(project / path[1]), PROMPT)
    prompt = text.format(name=project.name, scope=scope, length=length, faces=faces, budget=budget or by_runtime(),
                         target=target, face_body=face_body, comp=comp)
    return AgentCall("coverage", "coverage-strategist", prompt, f"agent-coverage-{project.name}.log")


# ── the project ─────────────────────────────────────────────────────────────────────────────────────────────────────
def test_a_video_without_a_visible_window(project: Path, strategist: Strategist) -> None:
    """There is no AS-RECORDED.md either: the prompt names it all the same."""
    G.coverage(run_state(project))
    assert strategist.calls == [expected(project)]


@pytest.mark.parametrize(("name", "comp"), [
    ("quant", "Quant"), ("plan-to-make-millions", "PlanToMakeMillions"), ("4e_the BIG kcc20.v2", "4eTheBIGKcc20V2"), ("--", "")])
def test_the_name_of_the_whiteboard_comps_comes_from_the_project(tmp_path: Path, strategist: Strategist, name: str,
                                                                 comp: str) -> None:
    project = make_project(tmp_path / name)
    G.coverage(run_state(project))
    assert strategist.calls == [expected(project, comp=comp)]
    assert G.pascal(name) == comp   # the vertical and the short lane take it here


def test_the_scope_names_the_spine(tmp_path: Path, strategist: Strategist) -> None:
    project = make_project(tmp_path / "covered-video", "CH1-CH3")
    G.coverage({**run_state(project), "scope": "CH1-CH3"})
    assert strategist.calls == [expected(project, scope="CH1-CH3")]


# ── the budget ──────────────────────────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize(("seconds", "length", "budget"), [
    ("", "0.00", (10, 5, "0.0")), ("0", "0.00", (10, 5, "0.0")), ("42.5", "42.50", (10, 5, "0.7")),   # the floors
    ("200", "200.00", (10, 5, "3.3")), ("200.01", "200.01", (11, 5, "3.3")),                          # Envato leaves its floor
    ("300", "300.00", (15, 5, "5.0")), ("300.01", "300.01", (16, 6, "5.0")),                          # and ChatGPT its own
    ("1200", "1200.00", (60, 20, "20.0")), ("1200.004", "1200.00", (61, 21, "20.0"))])
def test_the_budget_by_runtime(project: Path, strategist: Strategist, seconds: str, length: str,
                               budget: tuple[int, int, str]) -> None:
    """Rounded up to whole clips and images. A spine ffprobe can't measure counts as 0 seconds."""
    strategist.length = seconds
    G.coverage(run_state(project))
    assert strategist.calls == [expected(project, length=length, budget=by_runtime(*budget))]


@pytest.mark.parametrize(("envato_max", "chatgpt_max", "maximums", "said"), [
    (24, 8, (24, 8), BY_RUNTIME),
    (30, None, (30, 8), RAISED), (None, 9, (24, 9), RAISED), (25, 9, (25, 9), RAISED),
    (30, 2, (30, 2), RAISED), (3, 9, (3, 9), RAISED), (0, 9, (0, 9), RAISED),    # one up and one down counts as raised
    (23, None, (23, 8), LOWERED), (None, 7, (24, 7), LOWERED), (10, 4, (10, 4), LOWERED),
    (0, None, (0, 8), LOWERED), (None, 0, (24, 0), LOWERED),                      # an explicit 0 is a real value
    (0, 0, (0, 0), BOTH_ZERO + LOWERED)])
def test_the_budget_mike_gave(project: Path, strategist: Strategist, envato_max: int | None, chatgpt_max: int | None,
                              maximums: tuple[int, int], said: str) -> None:
    G.coverage({**run_state(project), "envato_max": envato_max, "chatgpt_max": chatgpt_max})
    assert strategist.calls == [expected(project, budget=MAXIMUMS.format(*maximums, "7.8") + said)]


# ── the whiteboard target ───────────────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize(("share", "card_pause", "said"), [
    ("0.25", None, ("22% to 28%", "1.5", "104 to 132")),
    ("0.1-0.155", 0.0, ("10% to 16%", "1.5", "47 to 73")),       # a pause of 0 falls back to the 1.5
    ("40%", 2.0, ("37% to 43%", "2", "174 to 202")), ("20-30%", 1.25, ("20% to 30%", "1.25", "94 to 141"))])
def test_the_whiteboard_target(project: Path, strategist: Strategist, share: str, card_pause: float | None,
                               said: tuple[str, str, str]) -> None:
    C.set_setting(project, "whiteboard_share", share)
    G.coverage({**run_state(project), "card_pause": card_pause})
    assert strategist.calls == [expected(project, target=TARGET.format(*said))]


@pytest.mark.parametrize("share", ["off", "most of it"])
def test_no_whiteboard_target(project: Path, strategist: Strategist, share: str) -> None:
    """The card pause is in the target only."""
    C.set_setting(project, "whiteboard_share", share)
    G.coverage({**run_state(project), "card_pause": 2.0})
    assert strategist.calls == [expected(project)]


# ── the face windows, in the three face modes ───────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize("face_mode", [None, "gated", "a mode nobody knows"])
def test_a_gated_video(project: Path, strategist: Strategist, face_mode: str | None) -> None:
    if face_mode is not None:
        C.set_setting(project, "face_mode", face_mode)
    write_windows(project, ["0.00 - 10.00 | CH1 Beat 1 [FACE]", "58 - 62.256 | CH1 Beat 4"])
    G.coverage(run_state(project))
    assert strategist.calls == [expected(project, faces="[(0.0, 10.0), (58.0, 62.256)]")]


@pytest.mark.parametrize(("document", "faces"), [
    ("", "[]"), ("## FACE windows\nnone\n", "[]"), ("| 1 | 0:58 - 1:02 | [FACE] |\n", "[]"),   # minutes are no seconds
    ("|1|0-10|\n|2|  58.5  -  62  | [FACE] |\n", "[(0.0, 10.0), (58.5, 62.0)]"),
    ("## FACE windows\n| 1 | 0.00 - 10.00 |\n\n## Beats\n| 7 | 30 - 40 | x |\n", "[(0.0, 10.0), (30.0, 40.0)]")])   # any table
def test_the_windows_are_the_rows_that_name_two_seconds(project: Path, strategist: Strategist, document: str,
                                                        faces: str) -> None:
    (project / "AS-RECORDED.md").write_text(document, encoding="utf-8")
    G.coverage(run_state(project))
    assert strategist.calls == [expected(project, faces=faces)]


@pytest.mark.parametrize(("rows", "faces", "in_clause"), [
    ([], "[]", "[]"),
    (["0.004 - 10.00 | [FACE]"], "[(0.004, 10.0)]", "[(0.0, 10.0)]"),
    (["0.00 - 10.00 | [FACE]", "58.00-62.256 |"], "[(0.0, 10.0), (58.0, 62.256)]", "[(0.0, 10.0), (58.0, 62.26)]")])
def test_a_screen_share_video(project: Path, strategist: Strategist, rows: list[str], faces: str, in_clause: str) -> None:
    C.set_setting(project, "face_mode", "screenshare")
    write_windows(project, rows)
    G.coverage(run_state(project))
    assert strategist.calls == [expected(project, faces=faces, face_body=SCREENSHARE.format(in_clause))]


@pytest.mark.parametrize(("rows", "faces", "in_clause"), [
    ([], "[]", ("none", "none")),
    (["0.00 - 10.00 | [FACE]"], "[(0.0, 10.0)]", ("F1 0.00-10.00", "none")),
    (["0.00 - 10.004 | [SCREENSHARE]"], "[(0.0, 10.004)]", ("none", "F1 0.00-10.00")),
    (["0.00 - 10.00 | [FACE]", "58.00 - 62.256 | [SCREENSHARE]", "70 - 80 | 👤", "100.00 - 120.00 | 🖥️"],
     "[(0.0, 10.0), (58.0, 62.256), (70.0, 80.0), (100.0, 120.0)]",
     ("F1 0.00-10.00, F3 70.00-80.00", "F2 58.00-62.26, F4 100.00-120.00"))])
def test_a_mixed_video(project: Path, strategist: Strategist, rows: list[str], faces: str, in_clause: tuple[str, str]) -> None:
    C.set_setting(project, "face_mode", "mixed")
    write_windows(project, rows)
    G.coverage(run_state(project))
    assert strategist.calls == [expected(project, faces=faces, face_body=MIXED.format(*in_clause))]


def test_everything_at_once(project: Path, strategist: Strategist) -> None:
    C.set_setting(project, "face_mode", "mixed")
    C.set_setting(project, "whiteboard_share", "0.25")
    write_windows(project, ["0.00 - 10.00 | [FACE]", "58.00 - 62.25 | [SCREENSHARE]"])
    G.coverage({**run_state(project), "envato_max": 0, "chatgpt_max": 0, "card_pause": 2.0})
    assert strategist.calls == [expected(
        project, faces="[(0.0, 10.0), (58.0, 62.25)]", budget=MAXIMUMS.format(0, 0, "7.8") + BOTH_ZERO + LOWERED,
        target=TARGET.format("22% to 28%", "2", "104 to 132"), face_body=MIXED.format("F1 0.00-10.00", "F2 58.00-62.25"))]
