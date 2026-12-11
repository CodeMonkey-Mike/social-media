"""Tests for lint_screenplay.py: rule 1, TAG FORM, seen failing once and passing once.

The rule, in the grader's own words: "A bare `[TAG]` on a tagged line, or a tag without its backticks, is a FAIL."
Why it exists (Mike, 2026-09-17, kaspa-vprogs GATE 1): the first screenplay through the longform graph came back
with bare `[FACE]` / `[COVER]` tags instead of the backticked chips he reads by, because the graph's check only
COUNTED tags and never checked their FORM.

Both screenplays are built in tmp_path by one builder and differ only in that one spoken line's tag; the good one
passes every other rule, so the green proves the grader is not failing everything. The grader is run the way its
docstring says (no flags, never --fix). No network, no real project.
Run: python -m pytest -q -p no:cacheprovider video-creation/longform-edited/skills/doc-reference/test_lint_screenplay.py"""

import subprocess
import sys
from pathlib import Path

GRADER = Path(__file__).resolve().parent / "lint_screenplay.py"
SPOKEN = "Kaspa blocks land fast."


def screenplay(backticked: bool) -> str:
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
        f"🗣️ {tag} {SPOKEN}",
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


def run_grader(tmp_path: Path, backticked: bool) -> subprocess.CompletedProcess:
    path = tmp_path / "SCREENPLAY.md"
    path.write_text(screenplay(backticked), encoding="utf-8")
    return subprocess.run([sys.executable, str(GRADER), str(path)], capture_output=True, text=True,
                          encoding="utf-8", errors="replace")


def test_bare_cover_tag_fails_tag_form(tmp_path):
    p = run_grader(tmp_path, backticked=False)
    out = p.stdout + p.stderr
    assert p.returncode == 1, out
    assert "tag not in canonical form" in out
    assert SPOKEN in out
    assert "SCREENPLAY-LINT FAIL" in out


def test_backticked_cover_tag_passes(tmp_path):
    p = run_grader(tmp_path, backticked=True)
    out = p.stdout + p.stderr
    assert p.returncode == 0, out
    assert "SCREENPLAY-LINT PASS" in out
