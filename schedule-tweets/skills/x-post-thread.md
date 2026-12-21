---
name: x-post-thread
description: Post the next pending thread atomically from data/x-threads.json via the Python Playwright script.
---

## Invocation

```powershell
cd C:\Users\mnede\Documents\Claude\social-media\schedule-tweets
python -u scripts/post_thread.py
```

`post_thread.py` is the ONLY thread poster. The JavaScript twin (`post-thread.js`) was deleted
2026-10-21 (Python-only repo rule, `CLAUDE.md` "Python-first"): the port was live-blessed
2026-08-12 and carried every fix since (the `tweetTextarea_5` typeahead fix, 2026-10-10), so the
JS had been dead rollback code for two months. Historical notes below that name `post-thread.js`
describe behavior the port reproduces 1:1.

Picks up the first thread with `status === "pending"`, posts the entire chain atomically using X's native thread composer, and writes `status: "posted"`, `posted_at`, `thread_root_url`, and per-tweet `posted_url` back to `data/x-threads.json`.

## Queue file

`C:\Users\mnede\Documents\Claude\social-media\schedule-tweets\data\x-threads.json`

## Chrome profile

Uses `xbot-profile`. Chrome must be fully closed before running.

## Timing constants

| Constant | Default | Purpose |
|---|---|---|
| `PRE_COMPOSE_MIN/MAX` | 60–180s | Wait before opening composer |
| `PRE_POST_MIN/MAX` | 60–180s | Wait before clicking "Post all" |
| `ACTION_MIN/MAX` | 4–7s | Pause between UI actions |
| `CHAR_DELAY_MIN/MAX` | 60–150ms | Per-keystroke delay |

## Posting flow

### Step 1 — Read and validate
Find the first thread where `status === "pending"`. Verify every tweet is ≤ 25,000 chars (X Premium limit). If any tweet overflows, set `status: "failed"`, write a `validation_error` field, save, and stop. Half-posted threads are worse than unposted threads.

### Step 2 — Mark mid-flight
Set `status: "posting"` and write the file before opening Chrome. If the run dies mid-chain, the next run won't try to repost from scratch.

### Step 3 — Compose ALL tweets at once, then post atomically

**CRITICAL: Never post thread tweets one at a time as individual replies. Always use X's native thread composer to queue all tweets together and post atomically.**

1. Open X (see Rule 1 — `navigate` only if no x.com tab is open).
2. Wait 60–180s, then click **Post** in the left sidebar.
3. Paste `tweets[0].text` into the first composer box using clipboard paste (Rule 2).
4. Click the **"+"** (Add tweet) button. Paste `tweets[1].text`. Repeat for each subsequent tweet.
5. After all boxes are filled, take a screenshot to verify all text is correct.
6. Click **"Post all"** and wait for confirmation.

### Step 4 — Capture root URL
Click the confirmation toast to navigate to the root tweet within the same session. Do NOT navigate to a fresh profile URL — that triggers a full page reload and can cause rate limits.

Update JSON: `thread_root_url`, `tweets[0].posted_url`. Save.

### Step 5 — Capture reply URLs for tweets 2–N
Navigate to the thread root URL. For each `tweets[i]` (i ≥ 1), click the tweet's timestamp to open its individual page, capture the URL, write to `tweets[i].posted_url`. Go back and repeat.

### Step 6 — Mark done
Once every tweet has a `posted_url`:
- `status` → `"posted"`
- `posted_at` → current ISO 8601 datetime

### Step 7 — Post-publish verification
The script navigates to `thread_root_url` after publish and confirms every tweet is live:
- Snapshots every `article[data-testid="tweet"]` → `{ text, href }` pairs
- Matches each `thread.tweets[i].text.slice(0, 40)` (whitespace-normalized) against on-page articles
- If `matched === tweets.length` AND HTTP 2xx/3xx → `status: "posted"`, captures `tweets[i].posted_url`
- Otherwise → `status: "failed"`, writes `error: "Root captured but verification failed — possible partial thread: <rootUrl>"`

## Key implementation details

**Resetting a stuck thread** (`status: "posting"` after a crash):
```
python -X utf8 -c "
import json, pathlib
p = pathlib.Path('data/x-threads.json')
d = json.loads(p.read_text(encoding='utf-8'))
q = next((x for x in d['threads'] if x.get('status') in ('posting', 'failed')), None)
if q:
    q['status'] = 'pending'
    q.pop('error', None)
    p.write_text(json.dumps(d, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
    print('reset', q.get('id'))
"
```

**Verification false-negative pattern (observed 2026-05-22):** Thread posted as `status: "failed"` with "verification failed" but the chain was actually live. Two bugs:
1. Toast-click URL capture occasionally grabs an internal endpoint URL (not `/status/\d+`). Needs a guard: reject URLs not matching `/status\/\d+\/?$/`.
2. Snippet matcher is over-strict — em-dashes, ellipsis variants, or curly quotes in the JSON text don't match the normalized on-page text.

**Until fixed:** when a thread reports verification failure but the root URL loads correctly with N articles, assume it's live and manually set `status: "posted"`.

---

## ⛔ Absolute Rules (X posting)

### Rule 0 — ONE STRIKE: stop and diagnose before retrying
If any action produces unexpected output, **STOP. Do not retry.** Diagnose first. Retrying a broken approach on X accumulates in bot-detection and can trigger a block.

### Rule 1 — NEVER reload or navigate away if already on X
Stay within the SPA. Never call `navigate` or trigger a full page reload on a loaded X session.

### Rule 2 — ALWAYS use clipboard paste to enter text into X
Write full text to system clipboard, verify composer is empty, focus, `Ctrl+V`, screenshot to verify. Character-by-character typing and `execCommand` approaches are banned.

---

## ✅ FIXED 2026-08-12 — the `tweetTextarea_5` timeout below is CLOSED (fix #1 landed in `post_thread.py`)

Applied the canonical fix in the Python port (the JS twin was deleted 2026-10-21): wait on
`state="attached"` with a 30s timeout, then `scroll_into_view_if_needed()`, then click with a
native-JS-click fallback. **Validated live on a 7-tweet thread** (`thread-2026-08-12-200-week-line`,
7/7 articles + 7/7 snippets verified) — tweets 6 and 7 composed with no hesitation, so the defect was
exactly the diagnosed visibility-vs-attachment issue, not an X-side 5-tweet cap.
**This run also LIVE-BLESSES `post_thread.py`** — it is now the production thread poster.
Historical writeup retained below.

## ⛔ 2026-07-30 (RESOLVED, see above) — `tweetTextarea_5` visibility timeout: the composer cannot grow past 5 tweets in-viewport

`post-thread.js` failed **deterministically, twice in a row** on a 6-tweet thread
(`thread-2026-07-29-three-out-of-ten`), at exactly the same point both times:

```
Typing tweet 5/6 ... Tweet 5 verified ✓
  ~ pause (before addButton)
Posting failed: page.waitForSelector: Timeout 10000ms exceeded.
  - waiting for locator('[data-testid="tweetTextarea_5"]') to be visible
```

Tweets 1-5 typed and verified fine; the failure is always on the SIXTH textarea.

**Both attempts died BEFORE the Post click, so nothing went live** (verified: `thread_root_url`
empty, no partial thread on the profile). Zero duplicate risk. This is the one thread-failure
class where nothing needs reconciling.

**Diagnosis (unconfirmed but strongly indicated):** the wait is a *visibility* check, not an
existence check. With 5 tweets composed the thread modal has grown taller than the viewport, so
the newly-added 6th textarea is created but scrolled out of view and never satisfies
`toBeVisible()`. The 10s timeout is also short relative to the 4-7s action pauses around it.

**Do NOT keep retrying** — it reproduced identically on attempt 2, so it is a code defect, not a
transient click miss. Retrying just burns 7 minutes per attempt.

**Fix to apply next time the script is touched** (in order of likelihood):
1. `scrollIntoViewIfNeeded()` on the new textarea (or `page.mouse.wheel`) before the visibility
   wait, and/or wait on `state: 'attached'` then focus via `robustClick`/`fill` rather than
   requiring visibility.
2. Raise the per-textarea timeout from 10s to ~30s.
3. Same overlay caveat as `post_x_poll.py` applies inside the composer — prefer
   `fill()` / native JS click over coordinate clicks.

**Threshold to watch:** 5-tweet-and-under threads have posted fine for months (6/6 and 7/7
threads succeeded through 2026-07-25), so the break is recent and may be an X composer change
rather than a hard 5-tweet cap. Confirm the tweet count at which it starts failing before
assuming the cause.

## ✅ ROOT CAUSE of the recurring `tweetTextarea_5` timeout (fixed 2026-10-10, `post_thread.py`)

Not a viewport/scroll problem. A tweet that ENDS in an `@handle` or `$cashtag`, typed keystroke by
keystroke, leaves X's suggestion dropdown (`div[id^=typeaheadDropdown][role=listbox]`) open, and it
covers the composer toolbar where `addButton` lives, so the next textarea is never created. Proven by
the read-only `scripts/_diag_x_thread_addbutton.py` (dropdown with 11 suggestions after typing
"Follow: @TurboToadToken"; Control+Home closed it). Fix: `close_typeahead()` runs after every verified
tweet (Control+Home, never Escape, which can open the discard-draft prompt), and `addButton` is now
scrolled into view and locator-clicked with a JS-click fallback. Verified live: thread
`thread-2026-10-09-meme-dominance-fell-off-a-cliff-cult-memes-only`, 7/7 matched.
