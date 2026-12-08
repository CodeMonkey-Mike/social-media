# Shared toolkit: reusable skills out of social-media, into one plugin

_TODO from the 2026-12-08 chat (Mike: "not right now, maybe tomorrow or another day"). Goal: tools that more than one
project in `C:\Users\mnede\Documents\Claude\` could use (cryptorich-web, coin-research, mikeneder-be, ...) live in ONE
place every project can reach, instead of being buried in this repo. Same direction as the LinkedIn move (2026-12-05)
and the planned Remotion move._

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
- [ ] Go through every SKILL.md / skill doc in this repo (~24 SKILL.md files on 2026-12-08, plus the skill docs in
      `video-creation/skills/` that are not named SKILL.md, see `video-creation/skills/README.md`) and sort each into
      **shared toolkit** or **stays in social-media**.
- [ ] The test for each one: "Would cryptorich-web, coin-research or another project ever use this?" Yes = toolkit.
      No = stays.
- [ ] Also check tools that are scripts, not skills: the ChatGPT image stack (`repurpose/generate_image.py`,
      `generate_asset.py`, `setup_chatgpt.py`, `diag_chatgpt.py`, the `chatgpt-profile`) is the prime example Mike
      named; it would need a skill wrapper to be shared.
- [ ] Fix the duplicates found along the way: `higgsfield-generate` and `higgsfield-soul-id` each exist twice
      (`video-creation/skills/` and `video-creation/.claude/skills/`). Check whether the second copies are only the
      3-line pointers `video-creation/CLAUDE.md` describes, or real diverged copies.
- [ ] Write the result as a table in this file (skill, where it is now, toolkit or stays, why) for Mike to approve
      before anything moves.

**First guess, to be confirmed by the audit:**
- Likely **toolkit**: image generation (ChatGPT), `higgsfield-generate`, `higgsfield-soul-id`, `higgsfield-voice`,
  `elevenlabs-lipsync`, `envato-broll`, `music-sourcing`, `sfx-library`, transcription / captions, `gaze`,
  `receipt-capture`, `coin-research` (coin-research the PROJECT could use it), `/watch` (fork it in, so our edits are ours).
- Likely **stays**: `publish-shorts`, the livestream-repurpose pipeline skills, `x-reply-guy`, `schedule-tweets`
  posting, the persona, the track pipelines (longform-edited / -presentation / -discussion), `usage-ledger`.

### 1. Make the toolkit repo
- [ ] A new git repo beside this one (name TBD, e.g. `claude-toolkit`) set up as a Claude Code plugin, added from a
      local marketplace, installed at user scope.
- [ ] Move the approved toolkit skills into it (with their scripts). Their docs must not assume the social-media
      folder layout (paths, `cache_path.py`, the "Where files go" rule): each tool takes its output folder as an input.
- [ ] Decide its GitHub remote (public like social-media, or private like linkedin-automation). Watch for secrets and
      profile names in the moved files.

### 2. Domain workflows stay here
- [ ] Publish-shorts, the livestream-repurpose lanes, reply-guy, posting and the persona stay in social-media; they
      only make sense here. They call the toolkit skills by their new namespaced names.

### 3. Remotion becomes its own repo with a clean CLI
- [ ] Already planned (see "Repo housekeeping" in `PROJECT-LOG.md`: 371 tracked files, 100 files outside it name its
      path, 15 of them Python).
- [ ] Give it ONE clean entry point, e.g. `render <composition> --props file.json`, so social-media and cryptorich-web
      call it the same way. The toolkit's `remotion-building` skill points at that repo.
- [ ] Keep the existing rules working through the move: chunked + watched renders (`chunked-render`), the run queue,
      GPU rendering (`remotion.config.ts`).

### 4. Update the rules that would block this
- [ ] `video-creation/CLAUDE.md` says **"Do not rely on any skill outside this repo"** (a home-dir copy once diverged
      and lost work, deleted 2026-05-25). The toolkit reverses that on purpose: rewrite the rule as "shared skills live
      ONLY in the toolkit, never a second copy here", so the old divergence problem can't come back.
- [ ] Update `video-creation/skills/README.md`, `video-creation/SKILLS-SETUP.md` (install the plugin on a fresh
      machine), the root `CLAUDE.md` routing table, and `scripts/check-file-placement.py` if it names moved paths.

### 5. Small cleanups found on 2026-12-08 (watch skill)
- [ ] `~/.config/watch/.env` is 644, should be 600 (its startup hook warns every session).
- [ ] No `GROQ_API_KEY` / `OPENAI_API_KEY` in it, so videos without captions get no Whisper fallback.
- [ ] Empty leftover folder `~/.claude/plugins/data/watch-skills-dir`; the skill loads twice (`watch` and `watch:watch`).
