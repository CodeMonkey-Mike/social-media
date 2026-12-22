---
name: ig-post-vertical
description: Post the next pending Instagram vertical video (Reel) from data/shorts.json via Playwright script.
---

> **2026-12-21: Instagram removed the sidebar's Create button.** In its place a "Post" item (`svg[aria-label="Post"]`) opens the "Create new post" composer straight away, with no Create menu. Every IG poster then timed out at `waiting for locator("text=\"Create\"")` right after a clean login and duplicate check (it looks like a sign-out, but it was not one). All three posters and `_diag_ig_create.py` now open the composer through one helper, `scripts/lib/ig_composer.py`, which knows both sidebars. When Instagram moves it again, fix it there, once.

> ✅ **FIXED 2026-05-25:** the file-input timeout after Create → "Post" was caused by a **"Turn on Notifications" modal** trapping focus and blocking the Create flow — not a selector change. FIX: `dismissBlockingDialogs()` clicks **"Not Now"** after home-load and before Create (applied to single/reel/carousel). If it breaks at file-input again, check for a new blocking modal first (`scripts/_diag_ig_create.py`).

## Invocation

```powershell
cd C:\Users\mnede\Documents\Claude\social-media\schedule-tweets
python -u scripts/post_ig_reel.py
```

> ✅ **`post_ig_reel.py` is the only IG Reel poster (LIVE-BLESSED 2026-09-24).** The JS twin
> (`post-ig-reel.js`), which had the defects fixed below, was deleted 2026-11-22.

## Share outcome is decided by a Reels-grid baseline diff (2026-09-24)

**Why:** on 2026-09-24 the JS twin failed `p-20260922-110x-in-8-days-community-wins` with
`error after Share: Something went wrong` (91s into an 80 MB upload). File specs matched sibling
shorts that posted fine, the reel was NOT on the grid, and the script had left no screenshot, so
the cause could not be proven (most likely a transient IG upload error; 236/241 reels had posted
clean). The same row posted first try through the fixed port. The investigation exposed four defects:

1. Outcome regexes ran on `document.body.innerText`, i.e. the whole page INCLUDING the home feed
   behind the composer. Now: composer dialog + `[role=alert]`/`[role=status]` text only, with the
   typed caption stripped out.
2. No evidence on error. Now: screenshot + dialog text → `tmp/ig-reel-debug/` (gitignored).
3. The "pre-share" reel snapshot was taken on the HOME page (0 reel links) and never used, and the URL
   was the top grid tile (can be an older reel). Now: a real baseline from `/reels/` BEFORE upload,
   and the new reel is the one absent from it (cannot return a pre-existing reel by construction;
   an empty baseline skips the diff rather than guess).
4. The grid diff is the authority on every path:

| Share outcome | New reel on grid? | Row written | Machine line |
|---|---|---|---|
| success / modal-closed / timeout | yes | `posted` + url | `POST OK ... status=posted` |
| success / modal-closed / timeout | no (10-min window) | `posted_unverified`, url null. **Never re-post** | `POST OK url=none status=posted_unverified` |
| error | yes (3-min window) | `posted` + url + `url_note` (lost response) | `POST OK ... status=posted` |
| error | no | `failed`, error says *verified NOT on the Reels grid* | `POST FAIL` |

A `failed` row whose error says **"verified NOT on the Reels grid"** is safe to reset to `pending` and
run once (the grid check already happened). One that says **"grid diff skipped"** is not: check the
grid by hand first. Env knobs: `IG_GRID_POLL_TIMEOUT_MS` (default 600000), `IG_GRID_POLL_INTERVAL_MS` (60000).

Picks up the first short where `platforms.ig_reels.status === "pending"`, posts it via Instagram's Post flow (IG routes vertical videos to Reels automatically based on aspect ratio), and writes `platforms.ig_reels.status: "posted"`, `posted_at`, and `url` back to `data/shorts.json`.

## Queue file

`C:\Users\mnede\Documents\Claude\social-media\schedule-tweets\data\shorts.json` → `platforms.ig_reels`

## Chrome profile

Uses `igbot-profile`. Shared with `ig-post-single.md` and `ig-post-carousel.md` scripts — don't run two at once. **Chrome must be fully closed before running.**

**Logged out? The poster stops at once (2026-12-10).** It waits up to 15 s for Instagram to draw, and when it sees the login form or the "Continue as <account>" screen it fails with "Not logged in" before any wait or click, so nothing is posted. (Before, only the login form counted: the "Continue as" screen passed as logged in and the run timed out at Create.) Sign in by hand with the launch line in `ig-post-single.md`, then reset the row's `ig_reels.status` to `pending`.

```powershell
Stop-Process -Name chrome -Force -ErrorAction SilentlyContinue
```

## Timing constants

| Constant | Default | Purpose |
|---|---|---|
| `PRE_COMPOSE_MIN/MAX` | 15–45s | Wait before opening composer (also reused before Share) |
| `ACTION_MIN/MAX` | 3–6s | Pause between UI actions |
| `CHAR_DELAY_MIN/MAX` | 40–120ms | Per-keystroke delay for caption typing |

## Posted from the Post flow — there is no separate "Reel" menu

Same `igbot-profile` machinery as `ig-post-single.md` but with a video file. Instagram automatically routes vertical 9:16 videos to Reels based on aspect ratio.

## CRITICAL — 9:16 crop must be selected explicitly before Next

IG defaults to 1:1 for video uploads. If left at default, IG center-crops the 9:16 video and processes it as a non-Reel or fails silently. The "Select crop" button (`SVG aria-label="Select crop"`) opens a menu — **hover-driven, NOT click-driven** (opposite of single-image flow). Working pattern:

```js
await cropTrigger.scrollIntoViewIfNeeded();
await cropTrigger.hover();                  // opens menu via mouseenter
await page.waitForTimeout(600);
const coords = await page.evaluate(() => {
  for (const el of document.querySelectorAll('[role="button"]')) {
    const span = el.querySelector('span');
    if (span?.textContent.trim() === '9:16') {
      const r = el.getBoundingClientRect();
      if (r.width > 0) return { x: r.x + r.width/2, y: r.y + r.height/2 };
    }
  }
  return null;
});
await page.mouse.move(coords.x, coords.y, { steps: 10 });
await page.mouse.click(coords.x, coords.y);
```

`steps: 10` keeps the cursor inside the menu region so it doesn't close before the click lands.

**Crop selection across the IG family (same DOM element, different React handlers):**
- Single image (`ig-post-single.md`): **click** opens menu, pick **4:5**.
- Carousel (`ig-post-carousel.md`): **no** crop interaction (1:1 default).
- Reel (this file): **hover** opens menu, pick **9:16**.

## CRITICAL — DO NOT close Chrome until IG finishes uploading server-side

After clicking Share, IG shows a "posting" spinner while the video processes on their servers. Closing early **silently drops the upload** — no error, nothing on the profile. The script holds an additional **5 minutes** after the Share confirmation before closing. Do not shorten this wait.

**Retry policy when post doesn't appear:**
1. First attempt: 5-min post-Share hold before closing Chrome.
2. If profile-grid check shows the new Reel didn't appear: retry with a **10-minute** post-Share hold.
3. If second attempt also fails: stop and report. Manual intervention needed.

## Post-publish verification

URL captured by navigating to the profile and reading the most recent post link. No HTTP-level verification.

## Resetting a stuck IG Reel

```
python -X utf8 -c "
import json, pathlib
p = pathlib.Path('data/shorts.json')
d = json.loads(p.read_text(encoding='utf-8'))
for s in d['shorts']:
    b = s['platforms'].get('ig_reels') or {}
    if b.get('status') in ('posting', 'failed'):
        b['status'] = 'pending'
        b.pop('error', None)
        print('Reset', s.get('id'))
p.write_text(json.dumps(d, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
"
```

## Hashtag policy (added 2026-05-29)

Short captions must NOT contain visible `#hashtags`. The poster script strips inline `#word` tokens from the caption body via `scripts/lib/strip_hashtags.py` before posting. Cashtags (`$KAS`, `$BTC`) are preserved. The dedicated platform keyword/tags field (where one exists) is left intact — that is invisible metadata, not a visible hashtag. This is automatic; no manual step needed.

## ⚠ Dying at `input[type="file"]` is NOT always the blocking-modal bug — grep the log for `Clicked Post ✓` first (2026-07-22)

`locator.waitFor: Timeout 15000ms exceeded — waiting for locator('input[type="file"]')` is the same error the 2026-05-25 "Turn on Notifications" blocking-modal bug produced, so it is easy to misdiagnose. On 2026-07-22 it was instead a **transient miss on the Create → Post sub-link click**: `_diag_ig_create.py` showed the flow completely healthy (no dialogs, Post sub-link present and clickable, `input[type=file] count: 1`).

**The tell is in the script's own log:**
- healthy: `Opening Create → Post...` → **`Clicked Post ✓`** → `Uploading video...`
- healthy on the 2026-12-21 sidebar, which has no Create menu (so this tell does not apply there): `Opening Create → Post...` → `Found via: a:has(svg[aria-label="Post"])` → `Uploading video...`
- transient miss: `Opening Create → Post...` → *(no `Clicked Post ✓`)* → `Uploading video...` → timeout

The script advances past the un-registered click and then waits for a file input that was never going to be injected.

**Triage order:**
1. Grep the failed log for `Clicked Post ✓`. **Absent → transient click miss.**
2. Only if the flow genuinely looks broken, run `scripts/_diag_ig_create.py` to check for a new blocking modal (notifications / save-login / consent).

**A single retry IS allowed here and does not violate the one-attempt rule.** The failure is strictly *pre-upload*: no bytes sent, no composer filled, nothing published, zero duplicate risk. This is categorically different from a kill after a point-of-no-return signal. Recovery: reset the platform row `failed` → `pending`, delete its `error`, per-profile kill igbot Chrome, run once. Worked first try on 2026-07-22.

---

## ⚠ NEW 2026-07-30 — `IG returned an error after Share: try again` is a THIRD, distinct IG Reel failure class (post-Share, do NOT auto-retry)

The JS poster (`post-ig-reel.js`, deleted 2026-11-22) failed on `pm-20260729-housecoin-still-holding` with:

```
Clicking Share...
Waiting up to 9 minutes for upload to finish ...
  upload wait result: error (after 4s)
Failed: IG returned an error after Share: try again.
```

This is **not** either documented failure mode, and the triage order must now distinguish three:

| Signature | Stage | Cause | Retry? |
|---|---|---|---|
| Timeout on `input[type="file"]`, log has **no** `Clicked Post ✓` | pre-upload | transient Post sub-link click miss (2026-07-22) | ✅ safe — no bytes sent |
| Timeout on `input[type="file"]`, create flow genuinely broken | pre-upload | new blocking modal (2026-05-25); dump with `_diag_ig_create.py` | ✅ safe after fixing |
| **`error after Share` toast, seconds after Share** | **post-Share** | **IG server-side rejection of the share itself** | ❌ **do not auto-retry** |

**Why the third one is not auto-retryable:** the video bytes were already uploaded and the Share
button was already clicked, so the run is past the point of no return in the same sense a clicked
Post is. IG's generic "try again" does not distinguish "we rejected it, nothing published" from
"we published it and the client lost the response." A blind re-run risks a duplicate reel.

**Superseded 2026-09-24:** `post_ig_reel.py` now runs this grid check itself (see "Share outcome is decided by a Reels-grid baseline diff" above); the manual procedure below applied only to the JS twin, deleted 2026-11-22.

**Correct handling:** leave the row `failed`, report it at the end of the run, and let Mike
eyeball the IG profile grid. If the reel is genuinely absent, reset `ig_reels.status` to
`pending` and run once; if it is there, mark it `posted` and fill in the URL by hand.

Note the fast fail time (4s) is weak evidence of a genuine rejection rather than a lost response,
but it is not strong enough to override the never-blind-retry-after-a-submit rule.
