# Slim the root CLAUDE.md

_TODO from the 2026-12-08 chat. Mike: "I can focus on that another time." Moved here the same day from
`C:\Users\mnede\Documents\Claude\workflow-enhancements\trim-the-harness.md`, because it is a job in this repo only._

## What the problem is

The root `CLAUDE.md` of this repo is loaded into every session that starts here, and into any session that touches a
file here. It is then re-read on every turn. Measured 2026-12-08:

| File | Lines | Size |
|---|---|---|
| `CLAUDE.md` (root) | 200 | **37.7 KB**, about 9,000 to 10,000 tokens |
| The same file, measured 2026-12-09 | 208 | 38.8 KB, **about 16,000 tokens** (measured with and without the file in a test folder; the estimate above was low) |
| `video-creation/CLAUDE.md` | 69 | 4.9 KB, loads on top when work goes into `video-creation/` |

- The Claude Code docs say "target under 200 lines per CLAUDE.md file". The root file is exactly 200 lines, but
  single lines run up to 1,686 characters, because many table rows carry a whole procedure.
- A CLAUDE.md that loads part-way through a session is cut off at 40,000 characters on a 200K-context model: Claude
  then sees only the start. The file is at 37,727. One more big row and its end stops being read in that case.
- The file says of itself: "this file points, it does not duplicate". Today it duplicates.

## What does not help

- `@path` imports. An imported file loads together with the file that imports it.

## What to do

- [ ] **Sort every line into three bins.** (1) Can be a check: a lint, a test, a hook. (2) Can be made impossible by
      how the code is laid out. (3) Truly needs judgment. Only bin 3 stays as text. The repo already has Python
      lints used as graders, so most of bin 1 extends those.
- [ ] **Make the root file a pure routing table:** intent, then the one file to read. Move each procedure into the
      playbook or skill doc the row already points to.
- [ ] **Move area rules into `.claude/rules/` files with a `paths:` line.** Such a rule loads only when Claude reads
      or edits a matching file. Examples: the Seedance 480p rule only under `video-creation/vertical-ai-persona/`,
      the posting rules only under `schedule-tweets/`.
- [ ] **Move mechanical steps out of skill docs into scripts.** What stays in a skill is the workflow.
- [ ] **Check the headless agents.** An agent that gets a full brief can start without CLAUDE.md
      (`omitClaudeMd: true` in its agent file, Claude Code 2.1.271 or later).
- [ ] **After the change,** start a fresh session here, ask for three routine tasks from the routing table, and
      confirm each still finds its doc.

## Why bin 1 is worth the effort

From the videos noted in `workflow-enhancements/video-notes/`: a written rule has to be loaded and remembered, and
the agent can still skip it. A check costs no context and runs every time. Lauren Tan puts prose (rules, skills,
the instruction file) fourth of five layers of trust, "a little bit" of it, after the codebase, the static checks and
verification (video 12, C7 and C8; video 10, C34).

## Related

- The cross-project plan this came from: `workflow-enhancements/trim-the-harness.md`
- The same review is due for `linkedin-automation/CLAUDE.md` (14.8 KB), in that repo.
