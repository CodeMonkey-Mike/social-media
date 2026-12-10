# video-creation skills — setup (READ on a fresh machine)

The shared skills under `video-creation/skills/` are committed to the repo, so they travel with a
checkout. But they call **external tooling that is NOT in the repo** and must be installed once per
machine. This file is that install list.

## The shared toolkit (`/watch`, `excalidraw-diagram`, `chatgpt-image`)

Skills that several projects use are NOT in this repo. They live in the toolkit repo beside it,
`C:\Users\mnede\Documents\Claude\claude-toolkit` (one small plugin per tool, each off by default).

1. Clone it beside this repo, with that folder name.
2. `claude plugin marketplace add "C:\Users\mnede\Documents\Claude\claude-toolkit"`
3. `claude plugin install <name>@mike-tools` for `watch`, `excalidraw-diagram`, `chatgpt-image` and `harness-check`
4. `watch` is switched on for every project in `~/.claude/settings.json`
   (`"enabledPlugins": {"watch@mike-tools": true}`). `excalidraw-diagram`, `chatgpt-image` and `harness-check` are
   switched on for this repo by `.claude/settings.json`, which is committed.
   `harness-check` has no skill: it is a hook plus the check that `.githooks/pre-commit` runs through
   `scripts/check-harness.py` (agent descriptions of 200 characters at most, CLAUDE.md size; this repo's limits are
   in `.claude/harness-check.json`).
5. `/watch` needs `ffmpeg`, `yt-dlp` and a local `whisper`. The toolkit's `README.md` has the rest.
6. **`chatgpt-image` is this repo's image path** (every livestream batch, every longform video, the reply-guy
   images). The code finds it beside this repo (`scripts/sibling_repos.py`; `CLAUDE_TOOLKIT_DIR` names another
   place), and this repo's folders for it are in `.claude/chatgpt-image.json`. Once per machine: Python with
   `playwright`, Chrome, and the ChatGPT login,
   `python C:/Users/mnede/Documents/Claude/claude-toolkit/plugins/chatgpt-image/scripts/setup_chatgpt.py` (sign in, close the window). The
   chat registry is created beside the profile on the first run
   (`%LOCALAPPDATA%\Google\Chrome\chatgpt-image-chats.json`); to move machines, copy it along with the profile.

## The Remotion repo (renders every video)

Remotion is its own repo beside this one since 2026-12-09, `C:\Users\mnede\Documents\Claude\remotion`
(`REMOTION_DIR` names another place). On a new machine:

1. Clone it beside this repo, with that folder name.
2. `npm ci` in it (installs exactly the lockfile). Later installs are always `npm install <pkg> --save`: an
   install without `--save` once pruned `@remotion/transitions`.
3. It reads the shared JSON catalogs from `../social-media/video-creation/assets` (`VIDEO_ASSETS_DIR` names another
   place). That folder is never its public dir; see its README.

## Higgsfield (`/higgsfield-generate`, `/higgsfield-soul-id`)

The skills wrap the **Higgsfield CLI**. The skill *content* is in the repo
(`video-creation/skills/higgsfield-*/`), but the CLI binary + your login are per-machine.

1. **Install the CLI** (global npm package):
   ```bash
   npm install -g @higgsfield/cli
   ```
   (Verify: `higgsfield --version` — this repo was validated on `0.1.40`.)

2. **Log in** (interactive, opens a browser):
   ```bash
   higgsfield auth login
   ```
   Confirm with `higgsfield account status` (should print your email + plan + credits).

3. That's it — the vendored skills under `skills/` then work. If `/higgsfield-generate` isn't offered
   as a command, the repo pointers at `video-creation/.claude/skills/higgsfield-*/SKILL.md` make it
   discoverable; otherwise read `skills/higgsfield-generate/SKILL.md` directly.

### Notes / gotchas
- **No voice/TTS API.** Higgsfield has no API for the Audio/voice tab; voice work is driven through
  the web UI (see the per-project Playwright scaffolding, e.g. `higgsfield-voice/`).
- **Credits cost real money.** Honor the project hard rules — e.g. **Seedance = 480p ONLY** (root
  `CLAUDE.md`); Remotion upscales 480p for free.
- **Single source of truth.** The repo copy under `skills/` is the ONLY copy — there is no global
  duplicate (the old `~/.agents/skills/` / `~/.claude/skills/` copies were removed 2026-06-19 to avoid
  the diverged-skill lost-work trap of 2026-05-25). `/higgsfield-*` is enabled by the committed pointer
  at `.claude/skills/<name>/SKILL.md` and works automatically whenever you're inside this repo. Edit the
  skill only under `skills/`. (If you ever want the command available OUTSIDE this repo, add a symlink
  `~/.claude/skills/<name>` → this repo's `skills/<name>` — a pointer, never a second copy.)

## Why skills live in `video-creation/skills/`
These are general-purpose video-creation tools (used by vertical-ai-persona, longform-edited, and
longform-presentation alike — not specific to any one subfolder), so they sit at the `video-creation`
level. Per-track skills stay in their own track folder.
