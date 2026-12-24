# topic-radar — the Topic Radar dashboard

_Auto-loaded when working in this folder. This is the **operating manual** for the tool._
_The **doctrine** it implements (how a topic is found and judged: the lanes, the case studies, the
selection filter, the watchlists) lives in **`PLAYBOOK.md`** in this folder — **read it before any
curation pass**, it is what the curation step actually applies._

**Open the dashboard:** `dashboard.html` — fully static, no server, just open the file.

## The 4 tabs and where each gets its data

| Tab | Lane | Source | Config |
|---|---|---|---|
| Creator Watch List | Lane 3 | YouTube RSS per creator (precise dates + views) | `creators.json` |
| News Clips | Lane 2 | yt-dlp pages ~400 uploads per outlet channel, titles filtered by crypto keywords | `outlets.json` + `CRYPTO_RE` regex in `news_clips.py` |
| Crypto Sites | article radar | Site RSS feeds | `sites.json` |
| Policy Radar | regulation | Polymarket search API (odds cards) + cached X posts from policy reporters | `polymarket.json`, `x-accounts.json` |

Adding a source = add one entry to the matching json, rebuild. Yellow **"🎬 Video idea"** cards under
stories come from `video-ideas.json` (news entries match by videoId, article entries by link URL);
they survive rebuilds, so curation is never lost. Title register for ideas: watchlist style — one or
two CAPS power words, an active verb with teeth, a parenthetical second hook, **no em dashes**.

## Refresh procedure

**Triggers** — run this whole procedure when Mike says any of: **"find new topics"** ·
"refresh the dashboard" · "refresh the tabs" · "run the topic radar". All the same request.

1. *(Optional, only if Chrome is free — NEVER while any posting script runs; uses the shared
   xbot-profile)* `python video-creation/topic-radar/fetch-x-policy.py` → recaches X policy posts.
2. `python video-creation/topic-radar/build_dashboard.py` (~2-3 min; `--days N` to widen the window).
   Polymarket odds refresh automatically on every build.
3. **Curation pass** (the human-value step, do not skip): read the new News Clips + Crypto Sites
   items, pick stories that clear the topic-selection filter in `PLAYBOOK.md`, cross-reference
   against the Creator Watch List tab (peer coverage = validation; zero coverage on a big contested
   story = first-mover window), then update `video-ideas.json`: prune idea blocks whose stories aged
   out, add new blocks with 4-5 hype-register titles each. Rebuild once more to render them.

## Known limits (so nobody "fixes" the wrong thing)

- YouTube RSS caps at 15 videos/channel → ultra-prolific creators (Wendy, Heresy) may be undercounted.
- Site RSS feeds cap at ~20-40 items → the Crypto Sites tab really reaches back only ~1.5-3.5 days,
  not the full window. Fast-moving legislative drama can roll out of feeds before a build catches it
  — that's exactly what the Policy Radar tab (X reporters + Polymarket odds) is for.
- News Clips: YouTube sometimes omits upload dates from channel listings; the builder resolves missing
  dates per-video automatically (that's why the news pull is the slow part).
- Yahoo Finance often shows 0 crypto clips — usually genuine, verify before assuming breakage.
- Blockworks (RSS frozen Jan 2026, pivoted to research) and DL News (shut down May 2026) were removed
  from `sites.json` on 2026-07-05 — don't re-add without checking they publish again.

## Files in this folder

| File | What it is |
|---|---|
| `PLAYBOOK.md` | The doctrine: lanes, case studies, selection filter, watchlists |
| `build_dashboard.py` | The builder → writes `dashboard.html` (Python since 2026-11-23; its page was checked byte for byte against the JS builder it replaced, on that day's live data and on stress inputs). It runs one build: reads the config, has everything fetched, writes the two files, prints a line per source. The work is in the modules below (since 2026-12-24) |
| `fetch_sources.py` | Asks every source, all at the same time: the feeds, the outlets' uploads, Polymarket |
| `outside_text.py` | The only two functions that reach outside: one web request, one yt-dlp command |
| `feed_reader.py` · `feed_window.py` | Reads a feed's text into its entries · keeps the ones inside the window |
| `news_clips.py` | Which of an outlet's uploads are crypto clips inside the window (`CRYPTO_RE`) |
| `polymarket_odds.py` | The events and odds picked out of a Polymarket search answer |
| `newest_first.py` | All outlets' clips, or all sites' articles, in one list |
| `radar_page.py` | Builds the whole page: `render` |
| `feed_tabs.py` · `policy_tab.py` | The three feed tabs · the Policy Radar tab |
| `page_rows.py` · `page_frame.py` | The rows and idea blocks the tabs share · the fixed HTML and CSS |
| `value_text.py` | Views, ages, volumes and days as short text |
| `js_compat.py` | Numbers, text and dates by JavaScript's rules, on purpose: never "simplify" them |
| `fetch-x-policy.py` | Recaches X policy-reporter posts → `x-policy.json` (shared xbot-profile) |
| `radar_types.py` | The type shapes the builder's modules and `fetch-x-policy.py` build and read (types only: importing it runs nothing) |
| `test_*.py` · `radar_testbed.py` · `test_dashboard_page.html` | The tests, what they run a build in, and the page one of them must make (never a real dashboard) |
| `dashboard.html` | **Generated.** Never hand-edit; rebuild instead |
| `creators.json` · `outlets.json` · `sites.json` · `polymarket.json` · `x-accounts.json` | Source config (hand-edited) |
| `video-ideas.json` | **Curated by hand.** Survives rebuilds; the real output of the curation pass |
| `articles.json` · `x-policy.json` | Build caches |
| `TOPIC.html` | Frozen one-off curation snapshot, generated by hand 2026-06-18. Superseded by the `video-ideas.json` cards in `dashboard.html`; kept as an example of the method's output |

*Idea for later: cron the refresh (schedule-tweets-style) so the dashboard is already fresh each
morning, and auto-drop 3-5 filter-passing candidates into a daily note. Ask Claude when ready.*
