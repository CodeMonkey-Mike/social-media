"""Pins, letter for letter, the prompts of the six agents of the longform graph's assets node, while longform_graph.py is split
into one module per stage (Mike's order D3-1, roadmap D3): the five builders', and visual-qa's on all they made. Who is sent, and
when, is pinned in test_asset_dispatch.py, and what the node does with visual-qa's answer in test_assets_node.py.

The texts below are what longform_graph.py made before the split. A path inside the project is written «DATA.md», and a {name}
is filled by its test. A prompt that changes on purpose changes here in the same commit.

Nothing real runs, and the made-up project is in pytest's temp folder: asset_factory_samples.py has the stand-ins.

Run: python -m pytest -q -p no:cacheprovider video-creation/longform-edited/graph/test_asset_prompts.py
"""
from __future__ import annotations

import re
import sys
from collections.abc import Mapping
from pathlib import Path

import pytest

GRAPH = Path(__file__).resolve().parent
sys.path.insert(0, str(GRAPH))
import common as C  # noqa: E402
from asset_factory_samples import NAME, QA_LOG, Outside, Spec, ran, run_assets, stand_in  # noqa: E402
from asset_samples import FILES, Plan, full_plan  # noqa: E402
from whiteboard_samples import AgentCall  # noqa: E402

EVERY_BUILDER = """\
Project `factory-video`, folder `«.»`. Worklists: `«BROLL-PLAN.md»` (your table) and the source of truth `«COVER-PLAN.json»` (per-slot notes, spoken lines, bench). Numbers + phrasing guards: `«DATA.md»`. As-built script with timecodes: `«AS-RECORDED.md»`. FINAL spine: `{spine}`.
{themes}{look}Build ONLY these ids (everything else on disk is done, leave it alone): {ids}.{done}
Name every output `<id>.<ext>` or `<id>-<slug>.<ext>` (state variants `<id>-<state>.png`) INSIDE the folder named for it; never another folder, never a separate render-assets/. No em dashes on screen. QA-open every file before returning, then return the per-id report your agent definition specifies. The graph verifies the files from disk and `visual-qa` opens every one.
"""

ENVATO = """\
One clip per slot via the canonical envato-broll tooling on the envato-profile only (one download at a time); trim to slot + ~1s handles, 1080p H.264, STRIP AUDIO (-an), no two slots alike, no watermark/text. A slot with no clean match is FLAGGED, not filled off-tone."""

IMAGE_GEN = """\
Browser pipeline only (from the social-media root: python "{toolkit}/plugins/chatgpt-image/scripts/gen_batch.py" --fresh on the chatgpt-profile, sequential, one attempt). House style from persona.json image_generation, UNLESS COVER-PLAN.json carries an `image_style` (a per-video ruling by Mike, printed at the top of the BROLL-PLAN ChatGPT table): then that style replaces the house look for every row. A row with a Reference path is generated FROM that reference image (the real mark, e.g. the Kaspa backwards-K in greenish cyan, never gold); a row with 'none exists (generic approved)' is generic. Every image unique."""

RECEIPTS = """\
Playwright Python, 1920 wide, device-scale 2, whole readable region (the comp does the push-in); open and LOOK at every capture; a bot wall / blank / paywall is a FLAG, never shipped. State the capture timestamp and every VERIFY answer."""

CLIP_INSERTS = """
CLIP INSERTS (the CLIP-<n> ids above -> assets/clip-inserts/; rule video-creation/longform-edited/skills/clip-inserts/clip-inserts.md): a third-party clip that plays with its OWN VOICE while Mike's spine pauses. Capture each with the canonical tool, never by hand: `python video-creation/longform-edited/skills/clip-inserts/capture_clip_insert.py --url <source> --start <M:SS.s> --end <M:SS.s> --out <project>/assets/clip-inserts/<id>-<slug>.mp4 --caption "<the plan's caption>" --expect "<the plan's expect phrase>"`. The AUDIO IS KEPT (a muted clip insert is a FAIL; the strip-audio rule is for screen recordings only), the caption is burned on every frame, 1920x1080 at 30 fps, and Whisper must hear the expected words (the tool prints them: quote them in your report). FLAG a clip whose heard words differ from the plan or whose source is gone; never trim a clip into a different meaning."""

CHARTS = """\
Type 1 ANIMATED charts -> assets/charts/<id>.html + <id>-<state>.png (start/mid/payoff states = the design spec for the comp's real useCurrentFrame animation, plus the what-moves-when note); Type 2 SYSTEM-DESIGN diagrams -> assets/diagrams/<id>.html + <id>-<state>.png (one PNG per state, shared elements pixel-identical). Every number from DATA.md only."""

SLIDES = """\
TITLE SLIDES (`title-card-*` ids) -> assets/title-slides/, CARD SLIDES -> assets/card-slides/; HTML source for all frames in assets/slide-sources/containers.html; 1920x1080; the locked container-canonical.css."""

OWN = {"envato-sourcer": ENVATO, "image-gen": IMAGE_GEN, "receipt-capturer": RECEIPTS, "chart-builder": CHARTS,
       "slide-builder": SLIDES}
FULL_IDS = {   # what a project with nothing on its disk has each of them build, for full_plan()
    "envato-sourcer": "BR-1 -> assets/vid/, BR-10 -> assets/vid/", "image-gen": "IMG-1 -> assets/img/",
    "receipt-capturer": "R1 -> assets/receipts/, R2 -> assets/receipts/, CLIP-1 -> assets/clip-inserts/",
    "chart-builder": "A1 -> assets/charts/, D1 -> assets/diagrams/",
    "slide-builder": "title-ch2 -> assets/title-slides/, C1 -> assets/card-slides/, title-card-ch3 -> assets/title-slides/"}

THEMES = """\
CHAPTER THEMES (Mike, 2026-10-10: every chapter has its own visual differential, mirroring its music bed; COVER-PLAN.json `chapter_themes`, printed at the top of the BROLL-PLAN): {"CH1": {"accent": "#ffd700", "image_style": "house, café"}, "CH2": 7}. A chart / slide / container built for a chapter uses THAT chapter's accent as its lit colour (the locked stylesheet otherwise unchanged; receipts and real marks keep their real pixels); a ChatGPT image built for a chapter uses THAT chapter's image_style ('house' = the persona look). Read the row's beat (CHn@...) to know its chapter.
"""

LIGHT = """\
CONTAINER THEME = LIGHT (Mike's per-video ruling, GRAPH-PROGRESS.json settings.container_theme; README section 'LIGHT THEME'): every CSS container, system-design diagram and animated-chart state is built on the locked stylesheet PLUS `video-creation/longform-edited/skills/container-reference/container-canonical-light.css` loaded right after it (warm off-white page, white cards with a hairline border, near-black text, the darkened accents, glows become tinted rings, SVG glow filters dropped, grid/axis/wire tokens from that file). Same anatomy, type, sizes and rules; only the palette. A white / off-white frame is the INTENDED look for this video, not a failed capture; palette drift is judged against the LIGHT tokens. Receipts and real marks keep their real pixels.
"""

ACCENT = """\
CONTAINER ACCENT = `quant` (Mike's per-video ruling, GRAPH-PROGRESS.json settings.container_accent): load `{css}` right after {after}. It re-maps ONLY the page / card / text / accent tokens (read the file: the page and the accent colours, the --acc-rgb ring tint, the chart accent); every other rule, the anatomy, the type and the sizes stay the locked stylesheet's. Palette drift is judged against THAT file's tokens.
"""

VISUAL_QA = """\
Visual QA for the longform-edited project `factory-video` (folder `«.»`): open EVERY asset below and judge it against its spec and the house style per your checklist (containers/diagrams -> container-reference + container-canonical.css; charts -> charts.md; receipts -> the intended content, no blank/bot-wall/cookie banner; b-roll frames -> no watermark/text, dark grade; ChatGPT images -> the named asset with the real mark and colors, house style, no text). A `.mid.png` is the middle frame of the video slot it is named after. Check ONLY the files listed here (the others already carry a verdict); do not re-open the rest of the folder.
{look}{lines}
Return your JSON verdict AND save it to EXACTLY `«assets/VISUAL-QA.new.json»` with Bash (a quoted heredoc). Every asset listed must appear in `assets` with PASS or FAIL."""

FULL_LINES = """\
- `«_previews/qa/assets/BR-1.mid.png»`  [envato BR-1] spec: Envato video, query: a slow clock; beat CH1@10.0; target 4.5s; LEADING continuous camera
- `«_previews/qa/assets/BR-10.mid.png»`  [envato BR-10] spec: Envato video, query: fog on a street; beat CH2@44.0; target 5s
- `«assets/img/IMG-1.png»`  [chatgpt IMG-1] spec: ChatGPT image: an empty desk; reference: none exists (generic approved); beat CH1@16.0
- `«assets/receipts/R1.png»`  [receipt R1] spec: Receipt proving: the supply is capped; capture: the docs page; VERIFY the claim at capture
- `«assets/receipts/R2.png»`  [receipt R2] spec: Receipt proving: fees fell; capture: the fee chart
- `«_previews/qa/assets/CLIP-1.mid.png»`  [clip-insert CLIP-1] spec: CLIP INSERT (own voice, audio KEPT, caption burned): a judge says it is not a security; source https://example.com/talk 1:02.0-1:10.5 (8.5s); caption: A judge, 2024; expect: not a security
- `«assets/charts/A1.png»`  [chart A1] spec: animated-chart container: the price; beats CH1@20.0, CH1@24.0
- `«assets/diagrams/D1.png»`  [diagram D1] spec: diagram container: two layers; beats CH2@50.0
- `«assets/title-slides/title-ch2.png»`  [title title-ch2] spec: title container: THE DUMP; beats CH2@40.0
- `«assets/card-slides/C1.png»`  [card C1] spec: card container: three rules; beats 
- `«_previews/qa/assets/WB1.mid.png»`  [whiteboard WB1] spec: WHITEBOARD beat WB1 (paper-pastel pen, 1920x1080, 20.0s): a box, then an arrow. A video slot's .mid.png of a whiteboard beat is MID-DRAW: a partly drawn hand-drawn scene on paper is expected; judge legibility, the pen, nothing clipped or overlapping, numbers as planned
- `«assets/title-slides/title-card-ch3.png»`  [title title-card-ch3] spec: THE END (chapter title slide, the locked title-slide style, the chapter accent per chapter_themes when present); beat CH3@70.0"""

EARLIER_BUILD = """
Your EARLIER build of these ids FAILED visual-qa. The failing files were moved aside; rebuild them with these defects fixed (this is the whole point of the rebuild):
"""


@pytest.fixture(autouse=True)
def outside(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> Outside:
    return stand_in(monkeypatch, tmp_path)


def filled(outside: Outside, text: str, **values: str) -> str:
    """A prompt of this file with its values and its paths."""
    toolkit = (outside.project.parent / "toolkit").as_posix()
    for name, value in {"toolkit": toolkit, "spine": "None", "themes": "", "look": "", "done": "", **values}.items():
        text = text.replace(f"{{{name}}}", value)
    return re.sub("«(.+?)»", lambda path: str(outside.project / path[1]), text)


def to_a_builder(outside: Outside, builder: str, ids: str, more: str = "", **values: str) -> Spec:
    """What the node sends one builder. `more` stands after the builder's own part."""
    return Spec(builder, filled(outside, EVERY_BUILDER + OWN[builder] + more, ids=ids, **values),
                f"agent-assets-{builder}-{NAME}.log")


def to_visual_qa(outside: Outside, lines: str, **values: str) -> AgentCall:
    return AgentCall("assets", "visual-qa", filled(outside, VISUAL_QA, lines=lines, **values), QA_LOG)


def accent(after: str) -> str:
    return ACCENT.replace("{css}", str(C.ACCENTS_DIR / "quant.css")).replace("{after}", after)


def one_receipt() -> Plan:
    """The barest plan with a builder in it."""
    return {"receipts": [{"id": "R1"}]}


# ── a whole plan, and a bare one ────────────────────────────────────────────────────────────────────────────────────
def test_the_five_builders_of_a_whole_plan(outside: Outside) -> None:
    outside.make(full_plan())
    spine = outside.spine()
    run_assets(outside)
    assert outside.specs == [
        to_a_builder(outside, builder, ids, CLIP_INSERTS if builder == "receipt-capturer" else "", spine=str(spine))
        for builder, ids in FULL_IDS.items()]


def test_visual_qa_of_a_whole_plan(outside: Outside) -> None:
    outside.make(full_plan())
    run_assets(outside)
    assert outside.judged == [to_visual_qa(outside, FULL_LINES)]


def test_a_bare_plan(outside: Outside) -> None:
    """Without a spine too: there is one, of another scope."""
    outside.make(one_receipt())
    outside.spine()
    run_assets(outside, scope="CH1")
    assert outside.specs == [to_a_builder(outside, "receipt-capturer", "R1 -> assets/receipts/")]
    assert outside.judged == [to_visual_qa(
        outside, "- `«assets/receipts/R1.png»`  [receipt R1] spec: Receipt proving: None; capture: None")]


# ── what is said of the video ───────────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize(("settings", "look"), [
    ({"container_theme": "dark"}, ""), ({"container_theme": "Light"}, ""), ({"container_accent": "no-such-file"}, ""),
    ({"container_theme": "light"}, LIGHT), ({"container_accent": " quant "}, accent("container-canonical.css (dark)")),
    ({"container_theme": "light", "container_accent": "quant"}, LIGHT + accent("the light file"))])
def test_the_look_of_the_containers(outside: Outside, settings: Mapping[str, object], look: str) -> None:
    """Every builder is told it, and visual-qa."""
    outside.make(full_plan(), settings=settings)
    run_assets(outside)
    assert outside.specs == [to_a_builder(outside, builder, ids, CLIP_INSERTS if builder == "receipt-capturer" else "", look=look)
                             for builder, ids in FULL_IDS.items()]
    assert outside.judged == [to_visual_qa(outside, FULL_LINES, look=look)]


def test_the_themes_of_the_chapters(outside: Outside) -> None:
    """They stand before the look, in every builder's prompt. visual-qa isn't told them."""
    themes = {"CH1": {"accent": "#ffd700", "image_style": "house, café"}, "CH2": 7}
    outside.make({**one_receipt(), "envato_list": [{"n": 1}], "chapter_themes": themes}, settings={"container_theme": "light"})
    run_assets(outside)
    assert outside.specs == [
        to_a_builder(outside, "envato-sourcer", "BR-1 -> assets/vid/", themes=THEMES, look=LIGHT),
        to_a_builder(outside, "receipt-capturer", "R1 -> assets/receipts/", themes=THEMES, look=LIGHT)]
    assert "CHAPTER THEMES" not in outside.judged[0].prompt


@pytest.mark.parametrize("themes", [None, {}, [], ""])
def test_a_plan_without_themes(outside: Outside, themes: object) -> None:
    outside.make({**one_receipt(), "chapter_themes": themes})
    run_assets(outside)
    assert outside.specs == [to_a_builder(outside, "receipt-capturer", "R1 -> assets/receipts/")]


# ── what is there already, and what failed ──────────────────────────────────────────────────────────────────────────
def test_what_is_present_is_named(outside: Outside) -> None:
    """In the plan's order, each builder only its own."""
    outside.make(full_plan(), [name for name in FILES if not name.startswith(("vid/BR-10", "card-slides"))])
    run_assets(outside)
    assert outside.specs == [
        to_a_builder(outside, "envato-sourcer", "BR-10 -> assets/vid/", done="\nAlready present, do NOT rebuild: BR-1."),
        to_a_builder(outside, "slide-builder", "C1 -> assets/card-slides/",
                     done="\nAlready present, do NOT rebuild: title-ch2, title-card-ch3.")]


@pytest.mark.parametrize(("there", "ids", "done", "more"), [
    ("receipts/R1.png", "R2 -> assets/receipts/, CLIP-1 -> assets/clip-inserts/", "R1", CLIP_INSERTS),
    ("clip-inserts/CLIP-1.mp4", "R1 -> assets/receipts/, R2 -> assets/receipts/", "CLIP-1", "")])
def test_the_rules_of_the_clip_inserts(outside: Outside, there: str, ids: str, done: str, more: str) -> None:
    """Only a capturer with a clip insert to capture is told them."""
    plan = full_plan()
    outside.make({key: plan[key] for key in ("receipts", "clip_inserts")}, [there])
    run_assets(outside)
    assert outside.specs == [to_a_builder(outside, "receipt-capturer", ids, more,
                                          done=f"\nAlready present, do NOT rebuild: {done}.")]


def test_what_failed_is_told_its_own_builder(outside: Outside) -> None:
    """Each entry in one line, the long ones cut. A file that is there is not built again for its FAIL: visual-qa looks again."""
    outside.make(full_plan(), [name for name in FILES if not name.startswith(("vid/BR-1.", "receipts/R2", "charts/A1-start"))], [
        {"path": "qa/BR-1.mid.png", "verdict": "FAIL", "defects": ["a watermark", "too light"], "fix": "pick another"},
        {"path": "qa/BR-10-fog.mid.png", "verdict": "FAIL", "defects": ["a face"], "fix": "crop it"},
        {"path": "R2_fees.webp", "verdict": "fail", "defects": ["x" * 499, "yy"], "fix": "z" * 401},
        {"path": "A1-start.png", "verdict": "FAIL"}, {"path": "A1-mid.png", "verdict": "PASS", "defects": ["none"]}])
    run_assets(outside)
    there = "\nAlready present, do NOT rebuild: "
    assert outside.specs == [
        to_a_builder(outside, "envato-sourcer", "BR-1 -> assets/vid/",
                     EARLIER_BUILD + "- BR-1: a watermark; too light -> FIX: pick another", done=there + "BR-10."),
        to_a_builder(outside, "receipt-capturer", "R2 -> assets/receipts/",
                     EARLIER_BUILD + f"- R2_fees: {'x' * 499}; -> FIX: {'z' * 400}", done=there + "R1, CLIP-1."),
        to_a_builder(outside, "chart-builder", "A1 -> assets/charts/", EARLIER_BUILD + "- A1-start:  -> FIX: ", done=there + "D1.")]


# ── the image generator's tools ─────────────────────────────────────────────────────────────────────────────────────
def test_only_the_image_generator_needs_the_toolkit(outside: Outside, tmp_path: Path) -> None:
    (tmp_path / "toolkit" / "plugins" / "chatgpt-image" / "scripts").rmdir()
    outside.make({key: value for key, value in full_plan().items() if key != "chatgpt_list"})
    assert ran(run_assets(outside)) == "11 asset id(s) built (5 builder(s) dispatched), visual-qa PASS on 11 file(s)"


def test_without_the_toolkit_a_run_with_an_image_stops_first(outside: Outside, tmp_path: Path,
                                                             capsys: pytest.CaptureFixture[str]) -> None:
    """Before any agent starts, and before a word of it is printed."""
    (tmp_path / "toolkit" / "plugins" / "chatgpt-image" / "scripts").rmdir()
    outside.make(full_plan())
    with pytest.raises(RuntimeError, match="the chatgpt-image tools are not at"):
        run_assets(outside)
    assert outside.specs == [] and outside.lanes == [] and capsys.readouterr().out == ""
