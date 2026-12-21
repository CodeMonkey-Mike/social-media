"""Where the repos BESIDE this one are (the toolkit split, 2026-12-09).

social-media runs some tools from a sibling repo, never from a copy kept here ("a skill lives in ONE place",
video-creation/CLAUDE.md):

    claude-toolkit   C:\\Users\\mnede\\Documents\\Claude\\claude-toolkit (or wherever CLAUDE_TOOLKIT_DIR says)
                     the shared Claude Code plugins. The ChatGPT image tools are its chatgpt-image plugin:
                     plugins/chatgpt-image/scripts/ (gen_images.py, gen_batch.py, delete_chats.py, ...). Every
                     headless agent the graphs start goes through its headless-agent plugin:
                     plugins/headless-agent/scripts/headless_agent.py (since 2026-12-09)
    remotion         C:\\Users\\mnede\\Documents\\Claude\\remotion (or wherever REMOTION_DIR says)
                     the TypeScript project that renders every video: src/ (the compositions, Root.tsx), out/
                     (livestream-short renders), node_modules/. It was video-creation/remotion/ in this repo until
                     2026-12-09.

By default a sibling is the folder beside this repo. From a git worktree (.claude/worktrees/<name>/) that is
still the folder beside the main checkout.

    sys.path.append(str(REPO_ROOT / "scripts"))
    from sibling_repos import chatgpt_image_dir, remotion_dir
    cmd = [sys.executable, "-u", str(chatgpt_image_dir() / "gen_batch.py"), ...]
    REMOTION = remotion_dir()

THE SHARED ASSETS FOLDER IS NEVER A REMOTION PUBLIC FOLDER (Mike, 2026-12-09). video-creation/assets is 18 GB, and
Remotion copies its whole public folder into every bundle and render (it filled C: on 2026-10-30).
check_public_dir() refuses it, or any folder that contains it, before Remotion starts. The Remotion repo's own
remotion.config.ts refuses the same for every `npx remotion` command. Never remove or bypass either guard.
"""

import os
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
# This repo's folders, as the chatgpt-image tools read them (images_base, batch_render_assets, ...).
CHATGPT_IMAGE_SETTINGS = REPO_ROOT / ".claude" / "chatgpt-image.json"
# Where batches.json (and every other record written before 2026-12-09) says the Remotion project is.
OLD_REMOTION = "video-creation/remotion"


def _beside(name: str, env: str) -> Path:
    if os.environ.get(env):
        # normalised: callers compare it with abspath'd paths (cleanup keeps active renders by an exact match)
        return Path(os.environ[env]).expanduser().resolve()
    for d in (REPO_ROOT, *REPO_ROOT.parents):
        if (d.parent / name).is_dir():
            return d.parent / name
    return REPO_ROOT.parent / name


class MissingToolkit(RuntimeError):
    """The claude-toolkit repo (or one of its plugins) is not where this repo looks for it. A RuntimeError, so a
    graph node's `except Exception` fails that one step cleanly instead of the whole run."""


class MissingRemotion(RuntimeError):
    """The Remotion repo is not where this repo looks for it. A RuntimeError, for the same reason."""


class SharedAssetsAsPublicDir(RuntimeError):
    """A Remotion run was about to use the shared assets folder (or a folder containing it) as its public folder."""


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


def headless_agent_dir() -> Path:
    """The headless-agent plugin's scripts folder (headless_agent.py): the ONE way this repo starts `claude -p
    --agent` (the claude program, its environment, the 529 retry, the Opus rerun when the Fable allowance is out).
    The longform graph's common.py and the livestream batch_graph.py import it; linkedin-automation's find_jobs.py
    does too. Raises MissingToolkit when the toolkit is missing, so a graph stops at its start with the reason."""
    d = toolkit_dir() / "plugins" / "headless-agent" / "scripts"
    if not (d / "headless_agent.py").is_file():
        raise MissingToolkit(f"the headless-agent launcher is not at {d}. Clone the claude-toolkit repo beside "
                             "social-media, or set CLAUDE_TOOLKIT_DIR (see video-creation/SKILLS-SETUP.md).")
    return d


def remotion_dir() -> Path:
    """The Remotion repo. Never raises, so a module can set its constant at import (a `status` command must not
    fail because Remotion is missing). Code that RUNS Remotion calls require_remotion_dir()."""
    return _beside("remotion", "REMOTION_DIR")


def require_remotion_dir() -> Path:
    """The Remotion repo, or MissingRemotion with what to do: the render step fails at its start, with a reason."""
    d = remotion_dir()
    if not (d / "package.json").is_file():
        raise MissingRemotion(f"the Remotion repo is not at {d}. Clone it beside social-media, or set REMOTION_DIR "
                              "(see video-creation/SKILLS-SETUP.md).")
    return d


def repo_path(rel: str | Path, root: str | Path | None = None) -> Path:
    """A path as batches.json stores it (relative to this repo, or to `root`) -> where it is on disk.

    The Remotion project's old place, 'video-creation/remotion/...', maps into remotion_dir(). Mike's call
    (2026-12-09): translate, never rewrite. The 67 entries written before the move keep working, and
    register_batch.py keeps writing the same form. An absolute path is returned as it is."""
    s = str(rel).replace("\\", "/")
    low = s.lower()
    if low == OLD_REMOTION or low.startswith(OLD_REMOTION + "/"):
        return remotion_dir().joinpath(*[p for p in s[len(OLD_REMOTION):].split("/") if p])
    return Path(root or REPO_ROOT) / s


def video_assets_dir() -> Path:
    """The shared assets folder (music, SFX, transitions, effects, logos, the JSON catalogs): 18 GB."""
    return REPO_ROOT / "video-creation" / "assets"


def _protected_assets() -> list[Path]:
    """Every shared assets folder a render from here could reach: this checkout's, the main checkout's when this is
    a worktree (a parent folder holding video-creation/assets), the one the Remotion repo uses by default (beside
    it), and VIDEO_ASSETS_DIR when set."""
    cands = [video_assets_dir(), *(d / "video-creation" / "assets" for d in REPO_ROOT.parents),
             remotion_dir().parent / "social-media" / "video-creation" / "assets"]
    if os.environ.get("VIDEO_ASSETS_DIR"):
        cands.append(Path(os.environ["VIDEO_ASSETS_DIR"]))
    out = []
    for c in cands:
        if c == video_assets_dir() or c.is_dir():
            r = c.resolve()
            if r not in out:
                out.append(r)
    return out


def check_public_dir(public_dir: str | Path) -> Path:
    """The resolved public folder, or SharedAssetsAsPublicDir when it is a shared assets folder or a folder that
    contains one (video-creation/, a repo root, a drive root). A folder INSIDE the assets tree is allowed: the effects
    demo renders with assets/effects/_demo/pub. Call it before any `remotion bundle`, `render` or `still`."""
    p = Path(public_dir).resolve()
    for assets in _protected_assets():
        if p == assets or p in assets.parents:
            raise SharedAssetsAsPublicDir(
                f"refusing --public-dir {p}: it is the shared assets folder or contains it ({assets}, 18 GB). Remotion "
                "copies the whole public folder into every bundle and render, and that fills C:. Name the video's own "
                "small folder (its assets/ or render-assets/). Hard rule, root CLAUDE.md.")
    return p
