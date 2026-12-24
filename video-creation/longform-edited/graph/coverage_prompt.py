"""coverage_prompt.py: writes the prompt of the coverage-strategist, the agent that says what is on the screen whenever Mike
isn't.

The prompt is made of values: paths, seconds, windows, the budget, the whiteboard target. Nothing is read or judged here.
"""
from collections.abc import Callable, Sequence
from pathlib import Path
from typing import Optional

import common as C
from broll_budget import CHATGPT_PER_MIN, ENVATO_PER_MIN, BrollBudget
from comp_name import pascal
from deck_area_check import FB_DECK_AREA, FB_TYPES
from face_windows import FaceWindows
from script_types import WindowRow
from whiteboard_beat import WB_CANVAS


# ── the video ───────────────────────────────────────────────────────────────────────────────────────────────────────
def _video(proj: Path, spine: Path, words: Path, duration: float) -> str:
    return (f"Propose the COVER plan for the longform-edited project `{proj.name}` (folder `{proj}`).\n"
            f"FINAL spine: `{spine}` ({duration:.2f}s, 30 fps). Word-level transcript (cue source): `{words}`. "
            f"AS-RECORDED (the as-built script; build to THIS): `{C.doc(proj, 'as_recorded')}`. DATA.md (every number + the CHART-SOURCE INDEX): "
            f"`{C.doc(proj, 'data')}`. SCREENPLAY (the visual plan + SHOW cues): `{C.doc(proj, 'screenplay')}`. "
            f"Rulings: `{C.doc(proj, 'project_log')}`.\n")


def _face_windows(windows: FaceWindows, duration: float) -> str:
    return (f"FACE windows (measured from the picture; do NOT cover them): {windows.spans}. Everything else is black video and MUST "
            f"be covered: consecutive cover_beats over every non-FACE second, no gap over 0.5 s, nothing past {duration:.2f}s.\n")


# ── the b-roll budget ───────────────────────────────────────────────────────────────────────────────────────────────
def _no_broll(budget: BrollBudget) -> str:
    if budget.envato_max != 0 or budget.chatgpt_max != 0:
        return ""
    return ("Mike set BOTH b-roll budgets to ZERO for this video: NO envato-video and NO chatgpt-image rows at all "
            "(envato_list and chatgpt_list are []); the cover layer is whiteboard beats, containers, diagrams, real / animated "
            "charts and receipts. A receipt may be a SITE CAPTURE that the project log names for Seedance image-to-video motion "
            "(a `motion` note on the row; 480p, 16:9, the still is the fallback); that is still a receipt, not a chatgpt-image. ")


def _against_the_runtime(budget: BrollBudget) -> str:
    """What a number of Mike's own means for the b-roll, or how to use the budget the runtime gives. One up and one down
    counts as raised."""
    default = f"({budget.envato_default} + {budget.chatgpt_default})"
    if budget.envato_max > budget.envato_default or budget.chatgpt_max > budget.chatgpt_default:
        return (f"Mike RAISED the b-roll budget for this video above the runtime default {default}: he wants "
                "MORE b-roll than usual, so place close to the max wherever a beat suits a clip or an image, and break long "
                "container holds with b-roll cutaways. ")
    if budget.envato_max < budget.envato_default or budget.chatgpt_max < budget.chatgpt_default:
        return (f"Mike LOWERED the b-roll budget for this video below the runtime default {default}: "
                "b-roll is sparse punctuation here, so containers, receipts, real charts and the FACE carry the video; a clip or "
                "an image only where it earns its seconds, and the caps above are ceilings, not targets. ")
    return (f"The budget is sized to the runtime ({ENVATO_PER_MIN:g} Envato + {CHATGPT_PER_MIN:g} ChatGPT a minute): use it "
            "wherever a beat suits a clip or an image; containers still carry the explainer beats. ")


def _budget(budget: BrollBudget, duration: float) -> str:
    return (f"Budget: Envato video max {budget.envato_max}, ChatGPT images max {budget.chatgpt_max} for this {duration / 60:.1f}-minute video "
            "(no asset used twice; each b-roll item is short punctuation, 4 s or less; receipts + code charts are budget-exempt and "
            "still come first wherever the script needs a receipt or a chart). "
            + _no_broll(budget) + _against_the_runtime(budget) + "\n")


# ── the clip inserts ────────────────────────────────────────────────────────────────────────────────────────────────
CLIP_INSERTS = (
    "CLIP INSERTS (considered on EVERY video, Mike 2026-10-09; rule video-creation/longform-edited/skills/clip-inserts/clip-inserts.md): "
    "for every screenplay `[INSERT]` beat that AS-RECORDED marks `KEPT · INSERT CLIP-n`, emit a `clip_inserts[]` row (id CLIP-<n>, who, "
    "says, source URL, start/end in the source as M:SS.s, seconds, `splice_at` = the END of the set-up line's LAST WORD on the final spine "
    "from the word JSON, after_words, caption, expect, verify, beats) AND a zero-length cover_beats row at that point (tIn == tOut == "
    "splice_at, cover_type 'clip-insert'); the clip plays with its OWN voice at a spine pause, never as a muted cover. The key is REQUIRED: "
    "`[]` plus a one-line `clip_inserts_note` when the video has none. The graph dry-runs every splice_at against the silence-trough "
    "snapper and halts the plan on a boundary with no trough.\n")


# ── the whiteboard beats ────────────────────────────────────────────────────────────────────────────────────────────
def _whiteboard_beats(comp: str) -> str:
    """`comp` is the project's name as a Remotion composition has it."""
    return ("WHITEBOARD BEATS (contract video-creation/skills/whiteboard-beat/whiteboard-beat.md; your agent definition, section "
            "'Whiteboard beats'): every screenplay `WHITEBOARD WBn` [SHOW] line Mike recorded becomes a `whiteboards[]` row (id WB<n>, "
            "chapter, tIn/tOut on the FINAL spine from the word JSON, 15 to 30 s, a MECHANISM or FLOW, self-contained; words = the "
            "verbatim words in the window; scene = what is drawn, in what order, the payoff; cues = the draw-on events hung on his "
            "words; numbers = every number drawn + its DATA.md row; do_not_draw; pen (the screenplay's, e.g. paper-pastel); canvas "
            f"'{WB_CANVAS}'; comp '{comp}WB<n>'; out 'assets/whiteboard/WB<n>.mp4') AND cover_beats rows of cover_type "
            "'whiteboard' with `asset` = the id over that window (split ONLY around a FACE window inside it). Whiteboard seconds are "
            "budget-exempt (not Envato, not ChatGPT); no other cover overlaps a whiteboard window; no title or clip-insert pause "
            "inside one. ")


def _whiteboard_target(share: Optional[tuple[float, float]], duration: float, card_pause: float) -> str:
    if not share:
        return "No whiteboard target is set for this video: use a beat only where the screenplay names one.\n"
    return (f"Mike's WHITEBOARD TARGET for this video: {share[0]:.0%} to {share[1]:.0%} of the delivered runtime "
            f"(runtime = this {duration:.1f} s spine + every clip insert's length + {card_pause:g} s per title card; on the "
            f"spine alone that is {share[0] * duration:.0f} to {share[1] * duration:.0f} s, more once the pauses are "
            "counted): the graph holds the whiteboard ON-SCREEN seconds (the cover rows) to it in code. Put "
            "`whiteboard_check` (total seconds, share of the runtime, the target) next to budget_check.\n")


# ── the deck areas of a screen share ────────────────────────────────────────────────────────────────────────────────
def _listed(windows: Sequence[WindowRow], kind: str) -> str:
    """The windows of one kind: `F1 0.00-10.00, F3 70.00-80.00`."""
    return ", ".join(f"F{w['n']} {w['a']:.2f}-{w['z']:.2f}" for w in windows if w["kind"] == kind) or "none"


def _mixed_clause(windows: FaceWindows) -> str:
    kinds = windows.kinds or []
    return ("FACE MODE = MIXED (Mike's per-video ruling 2026-11-09; longform-edited.md house rule #1c): the visible windows above "
            "are of TWO kinds. FACE windows (kind face, the normal gated full-screen face: nothing covers them, no face_body) = "
            + _listed(kinds, "face")
            + ". SCREENSHARE windows (kind screenshare: Mike SHARING HIS SCREEN, webcam bottom-right + CTA box top-right as "
            "recorded; the comp PAINTS the deck area x 0 to 1464 of 1920 with content WE choose, cued to his words) = "
            + _listed(kinds, "screenshare")
            + ". So the plan carries `face_body[]` for the SCREENSHARE windows ONLY (your definition, section 'Screen-share face "
            "mode', applied to those windows): one row (or more, consecutive, never overlapping) per SCREENSHARE window: id FB<n>, "
            "face (the window's F number above), tIn / tOut INSIDE that window (final-spine seconds from the word JSON), cover_type "
            "one of " + " | ".join(FB_TYPES) + " (never envato-video, never chatgpt-image), `asset` = the id of a receipts[] / "
            "containers[] / whiteboards[] row (declare it there like any other asset; a whiteboard row also carries `from` = tIn "
            f"minus the beat's tIn), `state` where a container state applies, canvas '{FB_DECK_AREA}' (the comp scales the normal "
            "1920x1080 stage into the deck area), spoken, what, notes. The screenplay's `BODY:` line beside each 🖥️ [SCREENSHARE] "
            "beat says what Mike planned there (AS-RECORDED tells you which beat each window is); keep it unless he dropped the "
            "line. A face_body row on a FACE window FAILS the graph's check; every SCREENSHARE window MUST have one. Neither "
            "kind is ever a cover_beats row or a gap problem. The graph stamps `visible_windows` (each window's kind) into the "
            "file after you save it; do not write that key yourself.\n")


def _screenshare_clause(windows: FaceWindows) -> str:
    return ("FACE MODE = SCREEN SHARE (Mike's per-video ruling; longform-edited.md house rule #1b; your definition, section "
            "'Screen-share face mode'): every FACE window above is Mike SHARING HIS SCREEN (webcam bottom-right, CTA box top-right, "
            "as recorded) and the comp PAINTS the deck area (x 0 to 1464 of 1920) with content WE choose, cued to his words. So the plan "
            "carries `face_body[]`: one row (or more, consecutive, never overlapping) per FACE window: id FB<n>, face (the window's "
            "ordinal), tIn / tOut INSIDE that window (final-spine seconds from the word JSON), cover_type one of "
            + " | ".join(FB_TYPES) + " (never envato-video, never chatgpt-image), `asset` = the id of a receipts[] / containers[] / "
            "whiteboards[] row (declare it there like any other asset; a whiteboard row also carries `from` = tIn minus the beat's "
            f"tIn), `state` where a container state applies, canvas '{FB_DECK_AREA}' (the comp scales the normal 1920x1080 stage into the "
            "deck area; no second canvas is built), spoken, what, notes. The screenplay's `BODY:` line on each [FACE] beat says what "
            "Mike planned there (AS-RECORDED tells you which beat each window is); keep it unless he dropped the line. A FACE window "
            "is never a cover_beats row and never a gap problem; every FACE window MUST have a face_body row (the graph checks). "
            f"The FACE windows are {[(round(a, 2), round(z, 2)) for a, z in windows.spans]}.\n")


FACE_BODY_CLAUSES: dict[str, Callable[[FaceWindows], str]] = {   # by face mode; a gated video has no deck area
    "mixed": _mixed_clause, "screenshare": _screenshare_clause}


def _face_body(face_mode: str, windows: FaceWindows) -> str:
    """The FACE BODY clause of the coverage prompt (screen-share face mode, house rule #1b; mixed, #1c: `windows.kinds` = the
    visible windows with their kind from scripts/window_kinds.py)."""
    clause = FACE_BODY_CLAUSES.get(face_mode)
    return clause(windows) if clause else ""


# ── the rows, and the answer ────────────────────────────────────────────────────────────────────────────────────────
ROWS = (
    "cover_type must be one of: receipt | real-chart | animated-chart | container | diagram | timeline | envato-video | "
    "chatgpt-image | whiteboard | clip-insert (a chapter title card is a zero-length beat tIn == tOut with cover_type 'title', a clip insert a "
    "zero-length beat with cover_type 'clip-insert'; both pauses are edit-time inserts). EVERY chatgpt_list row carries a `reference` key: a path under "
    "schedule-tweets/images/reference/ when the image shows a real thing (token, logo, company, person, product), "
    "else the exact string 'none exists (generic approved)'. An envato_list / chatgpt_list row that REUSES a file "
    "already in assets/vid/ or assets/img/ keeps that file's number as `n` (reuse BR-4-... = n 4; never renumber "
    "1..N, the id is BR-{n} / IMG-{n}). Chart IDs (C1, C2, C3 ...) and "
    "receipt IDs come from DATA.md's CHART-SOURCE INDEX. No em dashes in any text.\n")


def _answer(dest: Path) -> str:
    return (f"Return the JSON per your definition AND also save it to EXACTLY `{dest}` with Bash (a quoted heredoc). "
            "The graph verifies the file from disk (schema, coverage of every second, budget) and halts otherwise.")


# ── the whole prompt ────────────────────────────────────────────────────────────────────────────────────────────────
def coverage_prompt(proj: Path, spine: Path, words: Path, duration: float, windows: FaceWindows, budget: BrollBudget,
                    wb_share: Optional[tuple[float, float]], card_pause: float, face_mode: str) -> str:
    """`wb_share` is the whiteboard target as two fractions of the runtime, or None; `card_pause` the seconds of a title card."""
    return (_video(proj, spine, words, duration)
            + _face_windows(windows, duration)
            + _budget(budget, duration)
            + CLIP_INSERTS
            + _whiteboard_beats(pascal(proj.name)) + _whiteboard_target(wb_share, duration, card_pause)
            + _face_body(face_mode, windows)
            + ROWS
            + _answer(C.doc(proj, "cover_plan")))
