"""check-agent-descriptions.py: keep every agent's description short (Mike, 2026-12-09).

Why: the `description:` of every agent in `.claude/agents/` is loaded into EVERY normal session in this repo, on
every turn, so the main session can decide which agent to hand work to. The 30 descriptions had grown to an average
of 628 characters (about 4,700 tokens a turn). They were cut to 200 or fewer on 2026-12-09.

The rule: a description is at most MAX_CHARS characters, and says two things only:
  1. what the agent produces, and
  2. when to use it (the step, node or request that calls for it).
Everything else (how it works, what it must never touch, the full list of what it returns) belongs in the agent's
BODY, below the frontmatter. The body is the agent's own instructions and loads only when that agent runs. An agent
never reads its own description (tested 2026-12-09), so nothing the agent must obey may live only there.

Usage:
  python scripts/check-agent-descriptions.py            check every agent file in the repo, exit 1 on a failure
  python scripts/check-agent-descriptions.py a.md b.md  check these files (testing)

Runs in .githooks/pre-commit. Prints one machine line: AGENT-DESCRIPTION-LINT PASS|FAIL.
"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

MAX_CHARS = 200
REPO = Path(__file__).resolve().parent.parent


def agent_files() -> list[Path]:
    """Every agent definition git knows about or would add: any .md under a `.claude/agents/` folder."""
    out = subprocess.run(["git", "ls-files", "-co", "--exclude-standard", "--", "*.md"], cwd=REPO,
                         capture_output=True, text=True, encoding="utf-8", errors="replace", check=True).stdout
    return [REPO / line for line in out.splitlines() if "/.claude/agents/" in "/" + line]


def description_of(path: Path) -> str | None:
    """The description as the session sees it: one line, folded. None when the file has no frontmatter or no
    description (Claude Code will not load such a file as an agent, so that is a failure too)."""
    text = path.read_text(encoding="utf-8", errors="replace").replace("\r\n", "\n")
    fm = re.match(r"---\n(.*?)\n---(\n|$)", text, re.S)
    if not fm:
        return None
    block = re.search(r"^description:(.*?)(?=^[A-Za-z_][\w-]*:|\Z)", fm.group(1), re.S | re.M)
    if not block:
        return None
    value = block.group(1).strip()
    value = re.sub(r"^[>|][+-]?\s*", "", value)          # a folded (>) or literal (|) block marker
    value = " ".join(part.strip() for part in value.splitlines() if part.strip())
    if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
        value = value[1:-1]
    return value


def main(argv: list[str]) -> int:
    files = [Path(a).resolve() for a in argv] if argv else agent_files()
    problems = []
    for f in sorted(files):
        try:
            shown = f.relative_to(REPO).as_posix()
        except ValueError:
            shown = str(f)
        desc = description_of(f)
        if desc is None:
            problems.append(f"{shown}: no `description:` in the frontmatter. Add one, at most {MAX_CHARS} characters.")
        elif len(desc) > MAX_CHARS:
            problems.append(
                f"{shown}: description is {len(desc)} characters, the limit is {MAX_CHARS}. Keep what the agent "
                f"produces and when to use it; move the rest into the agent's body (below the frontmatter).")
    if problems:
        for p in problems:
            print(p)
        print(f"AGENT-DESCRIPTION-LINT FAIL {len(problems)} of {len(files)} agent files")
        return 1
    print(f"AGENT-DESCRIPTION-LINT PASS {len(files)} agent files, each description <= {MAX_CHARS} characters")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
