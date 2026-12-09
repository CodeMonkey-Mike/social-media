"""Where the repos BESIDE this one are (the toolkit split, 2026-12-09).

social-media runs some tools from a sibling repo, never from a copy kept here ("a skill lives in ONE place",
video-creation/CLAUDE.md):

    claude-toolkit   C:\\Users\\mnede\\Documents\\Claude\\claude-toolkit (or wherever CLAUDE_TOOLKIT_DIR says)
                     the shared Claude Code plugins. The ChatGPT image tools are its chatgpt-image plugin:
                     plugins/chatgpt-image/scripts/ (gen_images.py, gen_batch.py, delete_chats.py, ...)

By default a sibling is the folder beside this repo. From a git worktree (.claude/worktrees/<name>/) that is
still the folder beside the main checkout.

    sys.path.append(str(REPO_ROOT / "scripts"))
    from sibling_repos import chatgpt_image_dir
    cmd = [sys.executable, "-u", str(chatgpt_image_dir() / "gen_batch.py"), ...]
"""

import os
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
# This repo's folders, as the chatgpt-image tools read them (images_base, batch_render_assets, ...).
CHATGPT_IMAGE_SETTINGS = REPO_ROOT / ".claude" / "chatgpt-image.json"


def _beside(name: str, env: str) -> Path:
    if os.environ.get(env):
        return Path(os.environ[env])
    for d in (REPO_ROOT, *REPO_ROOT.parents):
        if (d.parent / name).is_dir():
            return d.parent / name
    return REPO_ROOT.parent / name


class MissingToolkit(RuntimeError):
    """The claude-toolkit repo (or one of its plugins) is not where this repo looks for it. A RuntimeError, so a
    graph node's `except Exception` fails that one step cleanly instead of the whole run."""


def toolkit_dir() -> Path:
    """The claude-toolkit repo."""
    return _beside("claude-toolkit", "CLAUDE_TOOLKIT_DIR")


def chatgpt_image_dir() -> Path:
    """The chatgpt-image plugin's scripts folder.

    It also points the tools at THIS repo's folders (CHATGPT_IMAGE_SETTINGS), for this process and every process
    it starts, so a tool started from another working folder still saves where social-media expects. When the
    toolkit is missing it raises MissingToolkit, so an image step fails at its start, never half way through."""
    d = toolkit_dir() / "plugins" / "chatgpt-image" / "scripts"
    if not d.is_dir():
        raise MissingToolkit(f"the chatgpt-image tools are not at {d}. Clone the claude-toolkit repo beside "
                             "social-media, or set CLAUDE_TOOLKIT_DIR (see video-creation/SKILLS-SETUP.md).")
    os.environ.setdefault("CHATGPT_IMAGE_SETTINGS", str(CHATGPT_IMAGE_SETTINGS))
    return d
