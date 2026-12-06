---
name: x-post-vertical
description: Post the next pending X vertical video from data/shorts.json via Playwright script.
---

## Invocation

```powershell
cd C:\Users\mnede\Documents\Claude\social-media\schedule-tweets
python -u scripts/post_x_short.py
```

> ✅ **Python port is the production poster (LIVE-BLESSED 2026-11-18); the JS twin is retired.** The JS
> twin failed both passes of the 2026-11-18 run pre-Post: a `[data-testid="mask"]` overlay intercepted the
> caption-box click right after the video attached. The port scopes the composer to the compose dialog,
> falls back to a JS focus + click when the caption click is blocked, verifies the caption before Post, and
> saves evidence to `tmp/x-short-debug/` on failure. Full note: the bless ledger in `SKILL.md`.
> A run usually passes the 600 s foreground ceiling (two 60-180 s waits + the processing wait), so it is
> moved to the background: that is still the one attempt, never relaunch; `python -u` keeps the log live.

Picks up the first short where `platforms.x.status === "pending"`, posts it as a video tweet, and writes `platforms.x.status: "posted"`, `posted_at`, and `url` back to `data/shorts.json`.

## Queue file

`C:\Users\mnede\Documents\Claude\social-media\schedule-tweets\data\shorts.json` → `platforms.x`

## Chrome profile

Uses `xbot-profile`. Shared with `post_tweet.py`, `post_thread.py`, `post_x_poll.py` — don't run two at once. **Chrome must be fully closed before running.**

## Timing constants

| Constant | Default | Purpose |
|---|---|---|
| `PRE_COMPOSE_MIN/MAX` | 60–180s | Wait before opening composer |
| `PRE_POST_MIN/MAX` | 60–180s | Wait before clicking Post (script reuses `PRE_COMPOSE` range) |
| `ACTION_MIN/MAX` | 4–7s | Pause between major UI actions |
| `CHAR_DELAY_MIN/MAX` | 60–150ms | Per-keystroke delay |

## Key implementation details

- Uses the same React-controlled composer as `post_thread.py`. Caption is entered via `page.keyboard.type()` (real keystrokes — `fill()` breaks React state).
- Video is attached via the hidden `input[type="file"]` **inside the modal composer** (NOT the inline home-feed one — use `.first()` after the modal opens).
- **Caption length:** the script warns if caption > 280 chars but posts anyway. X likely truncates. Either auto-truncate to ~250 chars with an ellipsis, or maintain a separate `caption_x` field in `shorts.json`. Sharing one caption across all 7 platforms is wrong for X.

## Post-publish verification

URL is captured from the post confirmation toast. **No HTTP-level verification** of the live video URL — to upgrade, copy the verification block from `post_fb_short.py` (fetch URL, confirm 2xx/3xx + `<video>` element).

## Resetting a stuck X short

```
python -X utf8 -c "
import json, pathlib
p = pathlib.Path('data/shorts.json')
d = json.loads(p.read_text(encoding='utf-8'))
for s in d['shorts']:
    b = s['platforms'].get('x') or {}
    if b.get('status') in ('posting', 'failed'):
        b['status'] = 'pending'
        b.pop('error', None)
        print('Reset', s.get('id'))
p.write_text(json.dumps(d, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
"
```

## ⛔ Absolute Rules (X posting)

See `x-post-tweet.md` for Rules 0, 1, 2 — they apply identically here.

## Hashtag policy (added 2026-05-29)

Short captions must NOT contain visible `#hashtags`. The poster script strips inline `#word` tokens from the caption body via `scripts/lib/strip_hashtags.py` before posting. Cashtags (`$KAS`, `$BTC`) are preserved. The dedicated platform keyword/tags field (where one exists) is left intact — that is invisible metadata, not a visible hashtag. This is automatic; no manual step needed.
