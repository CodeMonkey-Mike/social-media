---
name: yt-post-vertical
description: Post the next pending YouTube vertical video (Short) from data/shorts.json. API ONLY (YouTube Data API v3). No browser fallback — if the API fails, report it at the end of the run.
---

## Invocation

```powershell
cd C:\Users\mnede\Documents\Claude\social-media\schedule-tweets
python -u scripts/post_yt_short_api.py          # the ONLY way to post a YT short
```

Picks up the first short where `platforms.yt_shorts.status === "pending"`, uploads to YouTube as a Short, and writes `platforms.yt_shorts.status: "posted"`, `posted_at`, and `url` back to `data/shorts.json`.

> ⛔ **HARD RULE — YouTube Shorts are posted via the API ONLY. There is NO fallback.**
> There is no browser uploader any more: the legacy Playwright one (`post-yt-short.js`) was deleted 2026-11-22. Do **not** write a new one, do **not** re-encode/compress a short to dodge a size limit, do **not** improvise any browser path. The browser route pops up YouTube Studio, is UI-brittle, can't transfer files >50 MB, and silently mis-sets visibility / made-for-kids (a short went live with unverified visibility on 2026-06-20 doing exactly this — Mike's standing correction). If `post_yt_short_api.py` fails for ANY reason (most commonly `invalid_grant` = the test-mode OAuth token expired, which needs Mike to re-auth — see OAuth setup below), **mark it failed and report it at the end of the run.** A failed step is reported, never worked around.

> ⚠ **Never pipe this script through `findstr`/`grep`** (e.g. to hide the verbose "uploaded X MB" progress). findstr exits immediately, the script hits a broken pipe on its first progress write and dies mid-upload, leaving the `shorts.json` row stuck `posting` with nothing on YouTube. Run it plain or `run_in_background`, then `Grep` the output FILE for `Posted ✓`. Reset the stuck `posting` row before re-running. (Hit 2026-05-25.)

## Queue file

`C:\Users\mnede\Documents\Claude\social-media\schedule-tweets\data\shorts.json` → `platforms.yt_shorts`

## Auth / Profile

**`post_yt_short_api.py`:** YouTube Data API v3. OAuth refresh token at `config/yt-api-token.json`. No Chrome profile needed.

## Timing constants

API upload only. No human-pacing delays — script is silent and fast.

## post_yt_short_api.py (the only YT Shorts poster)

> ⚠ **First live post pending.** This is the Python port of `post-yt-short-api.js`, which did every
> upload until it was deleted on 2026-11-22. The port carries the same upload, duplicate check and
> `--check-only`, but has not completed a real upload yet: run `--check-only` first, then read the
> log of its first real run closely. One attempt, and a failure is reported, never worked around.

- Uses YouTube Data API v3 `videos.insert`. Drop-in queue contract — reads same `shorts.json`, writes back `status: posted` + `url` (format `https://www.youtube.com/shorts/<id>`).
- **URL capture is reliable** — the API returns the canonical video ID.
- Vertical 9:16 videos ≤60s auto-become Shorts. Script appends `#Shorts` to description for additional surfacing.
- **Quota:** video upload costs 1600 units; daily quota is 10,000 → ~6 uploads/day.
- **Pre-upload duplicate check = three independent sources, first one that ANSWERS wins** (rewritten 2026-09-11 after the public RSS feed 404/500'd for ~3 hours overnight and blocked three shorts that had already reached the other six platforms). Order:
  1. **Authenticated Data API** — `playlistItems.list` on the channel's uploads playlist (`UU` + channel id, 1 quota unit). Needs the `youtube.readonly` scope on the token. **Until Mike re-consents once via `python -u scripts/yt_reauth.py` this source reports `token lacks youtube.readonly` and is skipped**; after that it is the primary source and the public feed is never load-bearing.
  2. **Public RSS feed** (`feeds/videos.xml?channel_id=...` from `config/yt-channel.json`), browser user-agent, **5 attempts with 3/6/12/24 s backoff** (~45 s worst case). The feed transient-404s and can stay down for a stretch; that is what the retries and the next source are for.
  3. **Public channel page** (`/channel/<id>/shorts`, then `/videos`), parsing the embedded `ytInitialData` JSON. A page that parses but lists zero videos counts as unavailable, never as "no match".
  - A match on any source = row marked `posted` with the discovered URL, upload skipped. "No match" on any source = upload proceeds. The script refuses to upload ONLY when all three are unavailable (`Duplicate check failed: every duplicate-check source failed`), and the row stays clean `pending`; then defer the step, leave it pending, move on. Do not go editing `yt-channel.json` over it.
  - **`--check-only`** runs the duplicate check for the next pending short and exits without writing or uploading (`python -u scripts/post_yt_short_api.py --check-only`). Use it to confirm the check is healthy before a posting run.
  - RSS titles are XML-unescaped before matching (`&amp;`, `&#39;`, ...), so titles with ampersands/quotes match.
  - Historical notes (pre-2026-09-11, kept for diagnosis): the feed had a channel-specific 404 flap on 2026-06-03 while a known-good channel returned 200, and a 20-minute global 404/500 outage on 2026-06-02. Test with a browser UA, not bare `curl` (curl's default UA gets a blanket 404).

### OAuth setup (one-time)

1. Google Cloud Console → APIs & Services → Library → YouTube Data API v3 → Enable.
2. OAuth consent screen → Publishing status: **Testing**, add Mike's Google account as Test user.
3. Credentials → Create OAuth client ID → Desktop app → download JSON to `config/yt-oauth.json`.
4. First run: script opens browser for consent flow (scopes: `youtube.upload` + `youtube.readonly`), saves refresh token to `config/yt-api-token.json`.
5. All subsequent runs: silent, token auto-refreshes.

Note: Test-mode tokens expire after 7 days. Re-auth weekly until moved to Production mode.

**Reset the refresh token:** delete `config/yt-api-token.json` to force a fresh OAuth consent on next run.

### Re-auth + validate (when uploads fail with `invalid_grant`)

```powershell
cd C:\Users\mnede\Documents\Claude\social-media\schedule-tweets
python -u scripts/yt_reauth.py
```

`yt_reauth.py` does ONLY the OAuth re-consent + validation — it never uploads. It backs up the old token, opens the Google consent URL (auto-opens in the browser; Mike must pick the channel's account and approve the "upload" scope — click through the "Google hasn't verified this app" → Advanced → Go to… screen), captures the localhost redirect, saves the fresh refresh token to `config/yt-api-token.json`, then **validates by minting an access token** (a refresh — the exact call that throws `invalid_grant` when the token is dead) and **checks the read scope** with a `playlistItems.list` call (prints `Read scope ✓` when the authenticated duplicate check is enabled). Use this instead of deleting the token + running `post_yt_short_api.py`, because the latter would upload a pending short as a side effect of re-auth. After it prints `Validation ✓`, the next `post_yt_short_api.py` run works. (Validated 2026-06-20 — token had expired ~weekly as expected.)

## The legacy browser uploader is gone (`post-yt-short.js`, deleted 2026-11-22)

**There is no browser path for YouTube Shorts and none may be rebuilt.** Why the old one was banned before it was deleted:
- Pops up YouTube Studio and is UI-brittle (visibility / made-for-kids radios silently not found → wrong settings; URL often not captured).
- ⚠️ **50 MB hard cap** — attaches the file via Playwright `setInputFiles` over CDP, which refuses files >50 MB (`Cannot transfer files larger than 50Mb to a browser not co-located with the server`). Most shorts are 60–80 MB.
- Re-encoding a short smaller to get under that cap is **also forbidden** — it changes Mike's content and is not an approved workaround.

If `post_yt_short_api.py` is blocked (e.g. `invalid_grant`), the ONLY correct action is: leave the row, **report the failure at the end of the run**, and have Mike re-auth the API token (`python -u scripts/yt_reauth.py`, above).

## Resetting a stuck YT short

```
python -X utf8 -c "
import json, pathlib
p = pathlib.Path('data/shorts.json')
d = json.loads(p.read_text(encoding='utf-8'))
for s in d['shorts']:
    b = s['platforms'].get('yt_shorts') or {}
    if b.get('status') in ('posting', 'failed'):
        b['status'] = 'pending'
        b.pop('error', None)
        print('Reset', s.get('id'))
p.write_text(json.dumps(d, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
"
```

## Hashtag policy (added 2026-05-29)

Short captions must NOT contain visible `#hashtags`. The poster script strips inline `#word` tokens from the caption body via `scripts/lib/strip_hashtags.py` before posting. Cashtags (`$KAS`, `$BTC`) are preserved. The dedicated platform keyword/tags field (where one exists) is left intact — that is invisible metadata, not a visible hashtag. This is automatic; no manual step needed.
YouTube keeps a single functional `#Shorts` appended in code (classifier, not a content hashtag).
