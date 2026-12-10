"""check-harness.py: run the shared harness check on this repo (Mike, 2026-12-09).

The check itself is NOT here. It is the harness-check plugin in the claude-toolkit repo beside this one
(plugins/harness-check/scripts/harness_check.py), because every project uses the same one ("a skill lives in ONE
place"). This file only finds it and points it at this repo.

What it enforces, with this repo's limits from .claude/harness-check.json:
  - every agent's `description:` is 200 characters or fewer (they load into every session, on every turn)
  - no CLAUDE.md is over 40,000 characters
  - a warning, never a failure, when the memory index grows

Usage:
  python scripts/check-harness.py              the whole repo (this is what .githooks/pre-commit runs)
  python scripts/check-harness.py a.md b.md    only these files

When the toolkit is not on this machine it prints HARNESS-CHECK SKIPPED and exits 0: a missing sibling repo must
not block a commit. The plugin's own hook checks the same files the moment a session writes one.
"""

import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "scripts"))
from sibling_repos import toolkit_dir  # noqa: E402


def main() -> int:
    script = toolkit_dir() / "plugins" / "harness-check" / "scripts" / "harness_check.py"
    if not script.is_file():
        print(f"HARNESS-CHECK SKIPPED: {script} is not there. Clone the claude-toolkit repo beside this one, or set "
              "CLAUDE_TOOLKIT_DIR (video-creation/SKILLS-SETUP.md).")
        return 0
    return subprocess.run([sys.executable, str(script), "--root", str(REPO_ROOT), *sys.argv[1:]]).returncode


if __name__ == "__main__":
    sys.exit(main())
