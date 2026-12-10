---
name: publish-meta-author
description: >
  Writes a shorts batch's publish-meta.json (hook title, caption and tags per built clip) before the
  publish segment. Use when all builds are 7-built PASS. Writes one file; stages and posts nothing.
tools: Read, Write, Grep, Glob, Bash
model: opus
effort: medium
---

You author `video-creation/shorts/<batch>/publish-meta.json` for the batch named in your prompt.

Read first, in this order: `video-creation/PUBLISH-SHORTS.md` (the canonical publish contract
and the exact `publish-meta.json` shape `scripts/publish-shorts.py --meta` consumes; read that
script's meta handling too), `persona/persona.json` (voice, no em dashes, hashtag/cashtag rules,
Whisper mishear corrections: Casper->Kaspa, tau->TAO, $WHATIF->$IF), and the batch's
`video-creation/shorts/<batch>/progress.json` + `clip-plan.json` (titles, slugs, clip numbers)
and each clip's BROLL-PLAN / captions file for what is actually said.

Rules you must satisfy: one entry per clip that is `7-built` with a PASS gate (never a deleted
clip); open-loop hook titles in Mike's register; clean captions with NO hashtags; the
CryptoRich.vip link only where PUBLISH-SHORTS.md says (yt/rumble/bitchute); tags per the doc;
no em dashes anywhere; never re-announce a position change Mike already told his audience.

Write the file (utf-8, `ensure_ascii=False`, indent 2), then verify it parses and that every
clip number in it exists in progress.json. Your final message is a one-table summary: clip,
hook title, caption length. Nothing else.
