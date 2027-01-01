"""Tests for lint_screenplay.py: rule 1, TAG FORM, and rule 14's 'in the back', each seen failing once and passing once.

The rule, in the grader's own words: "A bare `[TAG]` on a tagged line, or a tag without its backticks, is a FAIL."
Why it exists (Mike, 2026-09-17, kaspa-vprogs GATE 1): the first screenplay through the longform graph came back
with bare `[FACE]` / `[COVER]` tags instead of the backticked chips he reads by, because the graph's check only
COUNTED tags and never checked their FORM. Rule 14's 'in the back' (Mike, 2026-12-13, solana GATE 1): the
screenplay said "DTCC is the company in the back"; he reads it as a back room and picked "behind the scenes".

Each pair of screenplays is built in tmp_path by one builder and differs only in one spoken line (its tag, or its words); the good one
passes every other rule, so the green proves the grader is not failing everything. The grader is run the way its
docstring says (no flags, never --fix). No network, no real project.
Run: python -m pytest -q -p no:cacheprovider video-creation/longform-edited/skills/doc-reference/test_lint_screenplay.py"""

import subprocess
import sys
from pathlib import Path

import lint_screenplay

GRADER = Path(__file__).resolve().parent / "lint_screenplay.py"
SPOKEN = "Kaspa blocks land fast."


def screenplay(backticked: bool, spoken: str = SPOKEN) -> str:
    tag = "`[COVER]`" if backticked else "[COVER]"
    return "\n".join([
        "# test - SCREENPLAY",
        "",
        "## CHAPTER MAP",
        "",
        "| CH | Production name | Job |",
        "|---|---|---|",
        "| CH1 | THE HOOK | Opens the video |",
        "",
        "## PRODUCTION CONVENTIONS",
        "",
        "| Tag | Means |",
        "|---|---|",
        "| 👤 `[FACE]` | spoken, Mike full-screen to camera |",
        "| 🗣️ `[COVER]` | spoken, VO over a container |",
        "",
        "## CH1 - THE HOOK",
        "",
        "**Beat 1 - the hook**",
        "",
        f"🗣️ {tag} {spoken}",
        "",
        "## MUSIC-MOOD-PLAN",
        "",
        "One bed under the whole video.",
        "",
        "## VISUAL-PLAN",
        "",
        "One container per talking point.",
        "",
        "## CLIP-INSERTS",
        "",
        "NONE: no third-party clip fits this video.",
        "",
        "## OPEN QUESTIONS",
        "",
        "None.",
        "",
    ])


def run_grader(tmp_path: Path, backticked: bool, spoken: str = SPOKEN) -> subprocess.CompletedProcess[str]:
    path = tmp_path / "SCREENPLAY.md"
    path.write_text(screenplay(backticked, spoken), encoding="utf-8")
    return subprocess.run([sys.executable, str(GRADER), str(path)], capture_output=True, text=True,
                          encoding="utf-8", errors="replace")


def test_bare_cover_tag_fails_tag_form(tmp_path: Path):
    p = run_grader(tmp_path, backticked=False)
    out = p.stdout + p.stderr
    assert p.returncode == 1, out
    assert "tag not in canonical form" in out
    assert SPOKEN in out
    assert "SCREENPLAY-LINT FAIL" in out


def test_backticked_cover_tag_passes(tmp_path: Path):
    p = run_grader(tmp_path, backticked=True)
    out = p.stdout + p.stderr
    assert p.returncode == 0, out
    assert "SCREENPLAY-LINT PASS" in out


def test_in_the_back_fails_on_a_spoken_line(tmp_path: Path):
    p = run_grader(tmp_path, backticked=True, spoken="DTCC is the company in the back, that settles the trade.")
    out = p.stdout + p.stderr
    assert p.returncode == 1, out
    assert "say 'behind the scenes'" in out
    assert "SCREENPLAY-LINT FAIL" in out


def test_behind_the_scenes_and_in_the_back_of_pass(tmp_path: Path):
    p = run_grader(tmp_path, backticked=True,
                   spoken="DTCC is the company behind the scenes. It sits in the back of every trade.")
    out = p.stdout + p.stderr
    assert p.returncode == 0, out
    assert "SCREENPLAY-LINT PASS" in out


def test_face_circle_is_a_spoken_tag_and_no_face_beat():
    text = screenplay(True).replace("🗣️ `[COVER]`", "🔵 `[FACE CIRCLE]`")
    assert "🔵 `[FACE CIRCLE]`" in text
    fails, _, faces, _ = lint_screenplay.lint(text, face_max=0)
    assert (fails, faces) == ([], 0)


def test_fix_writes_a_bare_face_circle_tag_out():
    assert lint_screenplay.fix_text("[FACE CIRCLE] The chef plans the work.\n") == "🔵 `[FACE CIRCLE]` The chef plans the work.\n"


def test_a_locked_line_can_be_a_face_circle():
    text = screenplay(True).replace("🗣️ `[COVER]`", "🔒 `[SAY-EXACT]` 🔵 `[FACE CIRCLE]`")
    assert lint_screenplay.lint(text)[0] == []
