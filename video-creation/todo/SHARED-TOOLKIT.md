# Shared toolkit: reusable skills out of social-media, into one plugin

_TODO from the 2026-12-08 chat (Mike: "not right now, maybe tomorrow or another day"). Goal: tools that more than one
project in `C:\Users\mnede\Documents\Claude\` could use (cryptorich-web, coin-research, mikeneder-be, ...) live in ONE
place every project can reach, instead of being buried in this repo. Same direction as the LinkedIn move (2026-12-05)
and the planned Remotion move._

## Status (2026-12-09): all three phases done (the toolkit repo with three tools, and Remotion's own repo)

_The full record of what was done, phase by phase, is in
`C:\Users\mnede\Documents\Claude\workflow-enhancements\toolkit-split.md`. This file keeps the social-media side._

- **Built:** `C:\Users\mnede\Documents\Claude\claude-toolkit`, a local plugin marketplace named `mike-tools`. On
  GitHub since 2026-12-09, public (Mike's call): https://github.com/CodeMonkey-Mike/claude-toolkit
- **One change from the plan below:** not ONE plugin but one small plugin PER TOOL in the one repo, each off by default
  (`"defaultEnabled": false`). A project switches on only what it uses, in its `.claude/settings.json`. That is the
  "default off, opt in per project" rule of `workflow-enhancements/trim-the-harness.md`.
- **In it:** `watch` (on in every project) and `excalidraw-diagram` (on in `system-design` and here). Each was a
  clone in `~/.claude/skills/` holding edits of Mike's that were never committed; those edits are commits in the
  toolkit now, and the old folders went to the Recycle Bin. (Since 2026-12-29 `excalidraw-diagram` is no longer in the
  toolkit or on here: only `system-design` uses it, so it lives in that folder's `.claude/skills/`.)
- **Checked:** Claude Code loads a plugin straight from the toolkit folder (no copy), so pipelines and Claude run the
  same file. A fresh session in the `Claude` folder lists 25 skills, down from 40.
- **Phase 2, done the same day:** the ChatGPT image tools (the 13 Python files that were in `repurpose/`, and
  `scripts/chatgpt-open-lint.py`) are the toolkit's `chatgpt-image` plugin, on here only. This repo finds it with
  `scripts/sibling_repos.py` and names its own folders for it in `.claude/chatgpt-image.json`. The chat registry
  `chatgpt-image-chats.json` left the repo root: it sits beside the chatgpt-profile
  (`%LOCALAPPDATA%\Google\Chrome\`), because every project drives the same ChatGPT account. The writing side of
  `repurpose/` and the `chatgpt` stage lock stay here.
- **Phase 3, done the same day:** Remotion is its own repo beside this one, `C:/Users/mnede/Documents/Claude/remotion`
  (not in the toolkit: a 1.7 GB project the pipelines run, not a skill), with its 63 commits. Code reaches it with
  `scripts/sibling_repos.py` `remotion_dir()`; `batches.json`'s old render paths are translated, not rewritten. The
  shared assets folder can never be its public folder (Mike's hard rule, root CLAUDE.md). On GitHub since 2026-12-09,
  public (Mike's call): https://github.com/CodeMonkey-Mike/remotion
- **The audit is done (2026-12-09)**, and so are **Mike's calls on it, the same day**: the agent launcher (A1) and
  everything Higgsfield moved to the toolkit, `remotion-building` was deleted, `chunked-render` stays here for now,
  and nothing from coin research moves. "What Mike decided" under the table has the detail.
- **Still open from the list below:** section 2, and the B rows, each when a second project needs it.

## The audit result (2026-12-09): what should move, what could, what stays

_Section 0 below asked for this table. Mike's calls on it are in "What Mike decided" after it. A fourth plugin,
`harness-check`, joined the toolkit the same day (not from this list; see `workflow-enhancements/trim-the-harness.md`)._

**How it was judged.** The toolkit's rule is "a tool that more than one project uses". So every project under
`C:/Users/mnede/Documents/Claude/` was searched for each tool (Whisper, Higgsfield, ElevenLabs, Envato, Soundstripe,
Playwright, ffmpeg, ChatGPT, the agent launcher), and the recorded skill use in `~/.claude.json` was read.
**Result: only three things here have a second user today.** Everything else in the first guess below is general
enough to share but is used by social-media alone.

### A. Move now: a second project already uses it or keeps its own copy (3)

| # | What | Where it is now | The second user | Work |
|---|---|---|---|---|
| A1 | **The headless agent launcher**: `claude_cmd()`, `headless_env()`, the Fable-limit respawn and the 529 retry | Three copies: `video-creation/livestream-repurpose/graph/batch_graph.py`, `video-creation/longform-edited/graph/common.py`, and `find_jobs.py` in linkedin-automation. The code itself says "keep this pattern IDENTICAL in every headless spawner" | linkedin-automation | **DONE 2026-12-09:** the toolkit's `headless-agent` plugin |
| A2 | **The coin research standard**: `video-creation/skills/coin-research/coin-research.md` (one 15 KB doc, no scripts) | Here | The coin-research project has its own `detailed-research` skill and `checklists/due-diligence.md`. Two standards for the same job in two repos | **Not moving** (Mike, 2026-12-09): nothing is shared, see below |
| A3 | **The presentation design system**: `video-creation/longform-edited/skills/presentation/presentation.md` (dark scroll-snap HTML decks) | Here | coin-research carries the same stylesheet inside its own dashboard code | **Not moving** (Mike, 2026-12-09): a one-time copy, see below |

### B. Could move, but only social-media uses it today (move when a second project needs it)

Ordered from the cleanest move to the hardest.

| # | What | Size | Tied to this repo? | Work |
|---|---|---|---|---|
| B1 | `higgsfield-generate`, `higgsfield-soul-id` | 15 docs, no scripts | No | **DONE 2026-12-09** (Mike: everything Higgsfield): the toolkit's `higgsfield` plugin, with `higgsfield-voice` from B7 |
| B2 | `accuracy-pass`, `gaze` | 1 doc each | No | Small |
| B3 | `receipt-capture` (`capture.py`, real-site screenshots) | 1 script | Barely | Small. The likeliest next mover: coin-research dossiers want screenshots |
| B4 | Recording clean-up: `defumbler`, `desilencer`, `burst-removal`, `filler-removal`, `cover-blackout` | 7 scripts | Barely (a few path mentions in the docs) | Medium. One "spine-prep" plugin. Five agents and two graphs call these by path |
| B5 | Transcription (speech to word-timed text with Whisper) | 3 scripts in 3 folders: two copies of `transcribe.py` (`longform-edited/scripts/` and `longform-presentation/scripts/`, only the usage line differs) and `shorts/_tooling/transcribe_clips.py` (the batch tool; the three one-off transcription scripts beside it were deleted 2026-12-10, Phase G of the file clean-up) | Yes | Medium. They should become ONE tool before anything is shared |
| B6 | `captions` (`build_captions.py`) | 370 KB | Yes: the brand mishear list comes from the persona, and the output is a Remotion file | Medium to large |
| B7 | Logged-in browser tools: `envato-broll`, `music-sourcing`, `elevenlabs-lipsync` (`higgsfield-voice` moved with B1 on 2026-12-09) | 21 scripts | Yes: `cache_path.py`, the music catalog in `assets/`, Chrome profiles | Large. Each needs what `chatgpt-image` got: its folders read from a project file, its login state kept machine-wide |
| B8 | `run-queue` (with `notify.py`) | 3 scripts | Somewhat | Medium. Only matters if another project renders video on this machine |

### C. Belongs in the Remotion repo, not the toolkit (2)

- `chunked-render` (3 scripts): it renders Remotion compositions. This is the "one clean entry point" of section 3.
  **Stays here for now (2026-12-09).** A closer look showed it is part of this repo's run queue as much as of
  Remotion: it waits for the queue's pause between chunks, takes the queue's turn when run by hand, sends the queue's
  desktop notifications (`run-queue/notify.py`), and its tests test the queue too. Moved as it is, the Remotion repo
  would import social-media while social-media imports the Remotion repo. Moving it means splitting it first: the
  chunk, watchdog and resume engine into the Remotion repo, the queue parts staying here. A job of its own.
- `remotion-building` (a 1 KB pointer skill). **Deleted 2026-12-09, not moved:** it pointed at this repo's own
  `livestream-repurpose/skills/remotion-shorts-build/`, and its note said to delete it once one July rebuild
  (pump-season-is-back clip 1) finished. That batch is long gone and no code used its gate shim.

### D. Stays here (it only makes sense in social-media)

- From `video-creation/skills/`: `cache-cleanup`, `usage-ledger`, `sfx-library`, `effects-library`,
  `whiteboard-beat`, `linkedin-cut`, and `cache_path.py`. They read this repo's catalogs, queue and folders.
- Every track skill: longform-edited (15), longform-presentation (8), livestream-repurpose (7), ai-engineering (2),
  and `vertical-ai-persona`.
- Posting (`schedule-tweets/skills/`, 24 docs), `repurpose/`, `x-reply-guy/`, the persona, `cleanup/`.
- The 30 agents, the 5 slash commands, `publish-shorts`, and this repo's own checks in `scripts/`.

### The duplicates question (section 0)

Checked: the five files under `video-creation/.claude/skills/` (`defumbler`, `higgsfield-generate`,
`higgsfield-soul-id`, `publish-shorts`, `video-creation`) are 19 to 21 line pointers, not second copies. Nothing has
diverged. (The two Higgsfield pointers are gone since 2026-12-09: the plugin replaced them.)

### What Mike decided (2026-12-09), and what was done

| Item | Mike's call | Done |
|---|---|---|
| A1, the agent launcher | Move it | The toolkit's `headless-agent` plugin: `plugins/headless-agent/scripts/headless_agent.py` holds the claude program, its environment and the two retries (`run_with_fallbacks`), with 28 tests. `common.py`, `batch_graph.py` and linkedin-automation's `find_jobs.py` import it (this repo through `scripts/sibling_repos.py` `headless_agent_dir()`). `scripts/check-fable-fallback.py` stays here: it proves this repo's spawners, and now fails any spawner that skips the launcher |
| A2 and A3, coin research | "Not sure why anything from coin research needs to go into the toolkit" | Not moving. Checked: nothing is shared. Neither repo reads the other's file; the two research standards were written separately for two jobs (facts for a video here, an investor's due diligence there), and coin-research's `gems/details/_deck_base.py` is a one-time copy of the presentation stylesheet, not a link |
| B1 and `higgsfield-voice` (B7) | "Anything Higgsfield related should go into the toolkit" | The toolkit's `higgsfield` plugin (three skills), switched on here in `.claude/settings.json`. Removed here: `video-creation/skills/higgsfield-*` and the two pointer skills under `video-creation/.claude/skills/`. The voice scripts no longer use `cache_path.py` (screenshots go to `%TEMP%\higgsfield-voice\shots\`) |
| C, `chunked-render` | Move it to the Remotion repo | **Not moved: it stays here for now** (the reason is under C) |
| C, `remotion-building` | Move it to the Remotion repo | **Deleted instead** (the reason is under C) |
| B5, transcription | Asked what it meant | Explained under B5; nothing changed |

Checked before each commit: the launcher's tests, `scripts/check-fable-fallback.py` (a fake claude refused on Fable,
then rerun on Opus, through the real spawn functions of both graphs), `run.py status` of both graphs, `clip_evals.py
list`, the voice gates run from the toolkit folder, and a fresh session here listing the three
`higgsfield:higgsfield-*` skills from the toolkit folder.

## The decision: a Claude Code PLUGIN, not an MCP server

Mike's first idea was one MCP server holding all the shared tools (Remotion, the ChatGPT image tool, ...). Decided
against it for most tools, for these reasons:

- **What we have are skills**, not functions: a SKILL.md (instructions + judgment) plus scripts Claude runs. A plugin
  is the format made for sharing exactly that: skills, agents, slash commands and hooks in one git repo, installed
  at user level, visible in every project, namespaced (e.g. `mike-tools:higgsfield-generate`). The `/watch` skill
  already works this way (`~/.claude/skills/watch`, a clone of `bradautomates/claude-video`, shows up as `watch:watch`).
- **Long jobs fit MCP badly.** A Remotion render or a Higgsfield generation takes minutes; an MCP tool call can time out
  and gives little progress. Claude running a script through Bash handles that better.
- **Skills carry judgment an MCP tool can't.** The SKILL.md files hold workflow knowledge (full-face use, character-art
  checks, 480p-only Seedance, ...). An MCP tool is a bare function; the skill text would still be needed beside it.
- **More moving parts.** A server process to keep running and configure per project.

**When an MCP IS the right call:** a tool that needs persistent state or a live session (a logged-in ChatGPT browser
session for images, an auth token kept alive). Then a small, focused server sits BEHIND a skill: the skill holds the
how-to, the MCP holds the session. One server per job, never one big toolbox server.

## TODO

### 0. The audit (do first)
- [x] Go through every SKILL.md / skill doc in this repo (~24 SKILL.md files on 2026-12-08, plus the skill docs in
      `video-creation/skills/` that are not named SKILL.md, see `video-creation/skills/README.md`) and sort each into
      **shared toolkit** or **stays in social-media**.
- [x] The test for each one: "Would cryptorich-web, coin-research or another project ever use this?" Yes = toolkit.
      No = stays. **Done 2026-12-09**, with one change: judged by who uses it TODAY (every project was searched),
      because "could ever" is true of almost everything here.
- [x] Also check tools that are scripts, not skills: the ChatGPT image stack (`generate_image.py`,
      `generate_asset.py`, `setup_chatgpt.py`, `diag_chatgpt.py`, the `chatgpt-profile`) is the prime example Mike
      named; it would need a skill wrapper to be shared. **Done 2026-12-09:** the `chatgpt-image` plugin (phase 2).
- [x] Fix the duplicates found along the way (**checked 2026-12-09: pointers only, nothing to fix**): `higgsfield-generate` and `higgsfield-soul-id` each exist twice
      (`video-creation/skills/` and `video-creation/.claude/skills/`). Check whether the second copies are only the
      3-line pointers `video-creation/CLAUDE.md` describes, or real diverged copies.
- [x] Write the result as a table in this file (skill, where it is now, toolkit or stays, why) for Mike to approve
      before anything moves. **Written 2026-12-09** ("The audit result" above). Not approved yet.

**First guess, to be confirmed by the audit:**
- Likely **toolkit**: image generation (ChatGPT), `higgsfield-generate`, `higgsfield-soul-id`, `higgsfield-voice`,
  `elevenlabs-lipsync`, `envato-broll`, `music-sourcing`, `sfx-library`, transcription / captions, `gaze`,
  `receipt-capture`, `coin-research` (coin-research the PROJECT could use it), `/watch` (fork it in, so our edits are ours).
- Likely **stays**: `publish-shorts`, the livestream-repurpose pipeline skills, `x-reply-guy`, `schedule-tweets`
  posting, the persona, the track pipelines (longform-edited / -presentation / -discussion), `usage-ledger`.

### 1. Make the toolkit repo
- [x] A new git repo beside this one (name TBD, e.g. `claude-toolkit`) set up as a Claude Code plugin, added from a
      local marketplace, installed at user scope. **Done 2026-12-09** (phase 1).
- [x] Move the approved toolkit skills into it (with their scripts). **Done 2026-12-09** for everything Mike
      approved ("What Mike decided" above). Their docs must not assume the social-media
      folder layout (paths, `cache_path.py`, the "Where files go" rule): each tool takes its output folder as an input.
- [x] Decide its GitHub remote (public like social-media, or private like linkedin-automation). Watch for secrets and
      profile names in the moved files. **Done 2026-12-09:** public, like social-media (Mike's call). No secrets in its
      history, and every commit uses the GitHub no-reply email.

### 2. Domain workflows stay here
- [ ] Publish-shorts, the livestream-repurpose lanes, reply-guy, posting and the persona stay in social-media; they
      only make sense here. They call the toolkit skills by their new namespaced names.

### 3. Remotion becomes its own repo with a clean CLI
- [x] Already planned (see "Repo housekeeping" in `PROJECT-LOG.md`: 371 tracked files, 100 files outside it name its
      path, 15 of them Python). **Done 2026-12-09** (phase 3): its own repo beside this one, public on GitHub.
- [ ] Give it ONE clean entry point, e.g. `render <composition> --props file.json`, so social-media and cryptorich-web
      call it the same way. That is the `chunked-render` split under C above. (`remotion-building` was deleted
      2026-12-09.)
- [ ] Keep the existing rules working through the move: chunked + watched renders (`chunked-render`), the run queue,
      GPU rendering (`remotion.config.ts`).

### 4. Update the rules that would block this
- [ ] `video-creation/CLAUDE.md` says **"Do not rely on any skill outside this repo"** (a home-dir copy once diverged
      and lost work, deleted 2026-05-25). The toolkit reverses that on purpose: rewrite the rule as "shared skills live
      ONLY in the toolkit, never a second copy here", so the old divergence problem can't come back.
- [ ] Update `video-creation/skills/README.md`, `video-creation/SKILLS-SETUP.md` (install the plugin on a fresh
      machine), the root `CLAUDE.md` routing table, and `scripts/check-file-placement.py` if it names moved paths.

### 5. Small cleanups found on 2026-12-08 (watch skill)
- [x] `~/.config/watch/.env` is 644, should be 600 (its startup hook warns every session). **Done 2026-12-09, another
      way:** on Windows `chmod 600` does nothing (Git Bash reports 644 for every NTFS file), so the toolkit's hook
      skips that check on Windows and prints nothing unless ffmpeg or yt-dlp is missing.
- [ ] No `GROQ_API_KEY` / `OPENAI_API_KEY` in it, so videos without captions get no Whisper fallback.
- [x] Empty leftover folder `~/.claude/plugins/data/watch-skills-dir`; the skill loads twice (`watch` and `watch:watch`).
      **Done 2026-12-09:** the folder is removed, and `watch` is one entry (`watch:watch`, still typed `/watch`). It
      loaded twice because the clone in `~/.claude/skills/` was both a skill and a plugin, with a command file on top.
