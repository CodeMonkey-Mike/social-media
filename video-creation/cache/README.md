# video-creation/cache/

The ONE shared cache for video-creation tools (Mike, 2026-11-09). Everything in here except this README is ignored by git
and can be deleted at any time: every tool recreates its folder on its next run.

## What goes where

1. **A file that belongs to one video goes in that video's project folder**, never here: search results, pick sheets,
   contact sheets, preview frames, downloads, QA stills, logs, renders. They then disappear with the project.
2. **Only what several projects share, or a tool's own throwaway diagnostics, goes here**, under `cache/<tool>/`:
   debug screenshots, recon dumps, session cookies, audition boards, staging downloads.
3. **Never** the repo root, never inside a skill folder (skills hold code and docs only), never D: (a removable drive).

A temporary file that only lives while one command runs (render chunks, bundles) can use the OS temp folder (`%TEMP%`,
on C:) and be cleaned up by that command.

Cleanup's 30-day sweep of temp folders (`python cleanup/cleanup.py --target logs-and-temp`, 2026-12-10) leaves this
folder alone: some of it is kept on purpose (the saved Soundstripe sign-in, the face-tracking model, fonts that
thumbnail builders read).

## How tools find it

- Python: `from cache_path import cache_path, cache_dir` (in `video-creation/skills/`)

The rules themselves are `.claude/file-placement.json`, and `python scripts/check-file-placement.py` enforces them: the
repo root, skill folders, the top of each area, logs, temp folders, the shared library's working folders,
`Users...AppData...` folders (a Windows path whose backslashes were lost in a shell), and docs that name a script that
doesn't exist. It runs before every commit and at the end of every Claude Code turn.

## Current tools

| Folder | Holds |
|---|---|
| `music-sourcing/` | `candidates.json` + `board.html` (last search + audition board), `downloads/` (staging), `recon/` (playlist dumps, screenshots, **session cookies**) |
| `envato-broll/shots/` | debug screenshots from the search and download tools |
| `elevenlabs-lipsync/shots/` | screenshots from the lip-sync browser scripts |
| `higgsfield-voice/shots/` | old screenshots only: the voice scripts moved to the toolkit on 2026-12-09 and save them in `%TEMP%\higgsfield-voice\shots\` |
