"""check-file-placement.py: run the shared file-placement check on this repo (Mike, 2026-12-10, Phase H).

The check itself is not here any more. It is the file-placement plugin in the claude-toolkit repo beside this one
(plugins/file-placement/scripts/check_file_placement.py), because every repo runs the same one ("a skill lives in ONE
place"). This file only finds it and points it at this repo. This repo's rules, and its own wording of the fixes
("fix", "fix_footer"), are in .claude/file-placement.json.

Usage (everything after the script name goes to the check; the check's docstring says what each mode does):
  python scripts/check-file-placement.py                the full check: every rule (exit 1 if anything is out of place)
  python scripts/check-file-placement.py --staged       what .githooks/pre-commit runs at every commit
  python scripts/check-file-placement.py --paths a b    check these repo-relative paths as if they were being added

The end-of-turn check is the plugin's own Stop hook, switched on in .claude/settings.json. The check's tests are in
the toolkit (python -m pytest -p no:cacheprovider plugins/file-placement/tests, from its root); this repo's rules file
is tested by scripts/test_check_file_placement.py.

When the toolkit is not on this machine it prints FILE-PLACEMENT SKIPPED and exits 0: a missing sibling repo must not
block a commit.
"""

import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "scripts"))
from sibling_repos import toolkit_dir  # noqa: E402


def main() -> int:
    script = toolkit_dir() / "plugins" / "file-placement" / "scripts" / "check_file_placement.py"
    if not script.is_file():
        print(f"FILE-PLACEMENT SKIPPED: {script} is not there. Clone the claude-toolkit repo beside this one, or set "
              "CLAUDE_TOOLKIT_DIR (video-creation/SKILLS-SETUP.md).")
        return 0
    return subprocess.run([sys.executable, str(script), "--root", str(REPO_ROOT), *sys.argv[1:]]).returncode


if __name__ == "__main__":
    sys.exit(main())
