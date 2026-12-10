# video-creation skills — setup (READ on a fresh machine)

The shared skills under `video-creation/skills/` are committed to the repo, so they travel with a
checkout. But they call **external tooling that is NOT in the repo** and must be installed once per
machine. This file is that install list.

## The shared toolkit (`/watch`, `excalidraw-diagram`, `chatgpt-image`, `higgsfield`, the agent launcher)

Skills that several projects use are NOT in this repo. They live in the toolkit repo beside it,
`C:\Users\mnede\Documents\Claude\claude-toolkit` (one small plugin per tool, each off by default).

1. Clone it beside this repo, with that folder name.
2. `claude plugin marketplace add "C:\Users\mnede\Documents\Claude\claude-toolkit"`
3. `claude plugin install <name>@mike-tools` for `watch`, `excalidraw-diagram`, `chatgpt-image`, `harness-check` and
   `higgsfield`
4. `watch` is switched on for every project in `~/.claude/settings.json`
   (`"enabledPlugins": {"watch@mike-tools": true}`). `excalidraw-diagram`, `chatgpt-image`, `harness-check` and
   `higgsfield` are switched on for this repo by `.claude/settings.json`, which is committed.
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
7. **The agent launcher.** Both graphs (longform and the livestream batch) start every headless agent through the
   toolkit's `headless-agent` code (`plugins/headless-agent/scripts/headless_agent.py`: the claude program, the 529
   retry, the Opus rerun when the Fable allowance is out). Nothing to install or switch on, but without the toolkit
   beside this repo (or `CLAUDE_TOOLKIT_DIR`) the graphs stop at their start and say why.

## The Remotion repo (renders every video)

Remotion is its own repo beside this one since 2026-12-09, `C:\Users\mnede\Documents\Claude\remotion`
(`REMOTION_DIR` names another place). On a new machine:

1. Clone it beside this repo, with that folder name.
2. `npm ci` in it (installs exactly the lockfile). Later installs are always `npm install <pkg> --save`: an
   install without `--save` once pruned `@remotion/transitions`.
3. It reads the shared JSON catalogs from `../social-media/video-creation/assets` (`VIDEO_ASSETS_DIR` names another
   place). That folder is never its public dir; see its README.

## Higgsfield (the toolkit's `higgsfield` plugin)

The three Higgsfield skills (`higgsfield-generate`, `higgsfield-soul-id`, `higgsfield-voice`) are the toolkit's
`higgsfield` plugin since 2026-12-09 (they were `video-creation/skills/higgsfield-*/` here). Install the plugin as in
step 3 above; `.claude/settings.json` switches it on for this repo. The skills wrap the **Higgsfield CLI**, and the
voice skill drives a logged-in Chrome: both are per machine.

1. **Install the CLI** (global npm package):
   ```bash
   npm install -g @higgsfield/cli
   ```
   (Verify: `higgsfield --version`. Validated on `0.1.40`; `1.1.26` on 2026-12-09.)

2. **Log in** (interactive, opens a browser):
   ```bash
   higgsfield auth login
   ```
   Confirm with `higgsfield account status` (should print your email + plan + credits).

3. **For the voice skill:** Python with `playwright`, and the `hfbot-profile` Chrome
   (`%LOCALAPPDATA%\Google\Chrome\hfbot-profile`) logged in to Higgsfield once (the skill's "Launching" section).

### Notes / gotchas
- **No voice/TTS API.** Higgsfield has no API for the Audio/voice tab; the `higgsfield-voice` skill drives the web UI
  (Playwright over CDP). Its scripts are in the toolkit:
  `C:/Users/mnede/Documents/Claude/claude-toolkit/plugins/higgsfield/skills/higgsfield-voice/`.
- **Credits cost real money.** Honor the project hard rules: **Seedance = 480p ONLY** (root `CLAUDE.md`, and the top
  of the `higgsfield-generate` skill); Remotion upscales 480p for free.
- **Single source of truth.** The toolkit's copy is the ONLY copy: never a second one here or in `~/.claude/skills/`
  (the diverged-skill lost-work trap of 2026-05-25). Edit the skills in the toolkit.

## Why skills live in `video-creation/skills/`
These are general-purpose video-creation tools (used by vertical-ai-persona, longform-edited, and
longform-presentation alike — not specific to any one subfolder), so they sit at the `video-creation`
level. Per-track skills stay in their own track folder.
