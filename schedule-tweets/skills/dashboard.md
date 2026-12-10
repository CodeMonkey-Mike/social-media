---
name: dashboard
description: Start the local dashboard server that shows pending/posted content across all queues.
---

## What it is

A browser-based dashboard at `http://localhost:8766`. A **left nav** splits it into three
pages:

| Nav item | Page | What it shows |
|---|---|---|
| **Social** | `index.html` (home) | All pending/posted content across every queue (X tweets, threads, polls, IG, YT, shorts, reply-guy). This is the original "Pending Posts" page, renamed. |
| **LangGraph** | `langgraph.html` | Live state of the LinkedIn LangGraph lanes — which node is running right now, the lane diagram, today's profile-view total against the restriction threshold, and the run history. |
| **Evals** | `evals.html` | The clip-strategist's score layer (added 2026-11-14): selection precision, every batch with its clips kept or killed at the 4b and 2nd gates, the strategist's reasoning per clip, recorded misses, replays pick by pick, and the run-to-run noise. Read-only: verdicts are made at the gates. Detail: `video-creation/livestream-repurpose/skills/clip-evals/clip-evals.md` |

## How to start

```powershell
Start-Process python -ArgumentList "C:\Users\mnede\Documents\Claude\social-media\schedule-tweets\scripts\serve_dashboard.py" -WindowStyle Hidden
Start-Process "http://localhost:8766"
```

**Use the detached `Start-Process` form above — never launch the server as a harness background
task.** The background-task reaper kills it within a couple of minutes and the dashboard silently
goes dead mid-session (hit 2026-08-08). `Start-Process` spawns an independent process the reaper
does not own. Same reason posting scripts run in the foreground.

If you capture the server's output to a log, it goes in `schedule-tweets/tmp/` (git ignores it), never in `data/`
or `scripts/`: three stray server logs were found there and deleted on 2026-12-10.

Or run in the foreground (shows request logs):

```powershell
python C:\Users\mnede\Documents\Claude\social-media\schedule-tweets\scripts\serve_dashboard.py
```

**Port:** 8766
**Server file:** `schedule-tweets/scripts/serve_dashboard.py`
**Dashboard HTML:** `schedule-tweets/index.html`

## What the server does

- Serves `index.html`, `langgraph.html`, `evals.html` and all static files from `schedule-tweets/` at `/`
- `/evals/data.json` is **computed**, not a file mount: it calls `dashboard_data()` in
  `video-creation/livestream-repurpose/skills/clip-evals/clip_evals.py`, so the scoring lives in one place and
  the page only draws it. Served `Cache-Control: no-store`; the page checks every 30 s and redraws only when
  the data changed. The module is imported once, so **restart the server after editing `clip_evals.py`**.
- Routes `/x-reply-guy/...` GET requests to `../x-reply-guy/` on disk
- Routes `/linkedin/<file>` to `private/data/<file>` in the `linkedin-automation` repo (its own repo since
  2026-12-05: the server looks for it beside the `social-media` folder, or where `LINKEDIN_AUTOMATION_DIR`
  points) — an **allowlist**
  (`lane_runs.json`, `lane_progress.json`) rather than a directory mount, because that
  folder also holds `members.json`, the project log and the restriction history. Served
  `Cache-Control: no-store`; the page polls them while a run is writing them.
- Handles POST `/x-reply-guy/queue` — appends an entry to `replies_to_post.json` and removes it from `reply_opportunities.json`
- CORS headers on all responses
- Images (`.png/.jpg/.jpeg/.gif/.webp`) are served `Cache-Control: no-cache` (added 2026-08-08).

**Why images need a cache header — a regenerated image looked unchanged in the dashboard.** An image
regen deliberately reuses the same `image_id` and filename (so the queue's `image_path` stays valid),
so the URL never changes. Without a cache policy the browser heuristically cached the old bytes and
kept showing them. **`Ctrl+Shift+R` does NOT fix this**: `index.html` injects the `<img>` tags from JS
*after* the page loads (`imgUrl()` at ~:446), and a hard reload only bypasses cache for the document's
own load, not for later JS-driven requests — which is why a private window showed the new image and the
normal window would not. `no-cache` (revalidate every time), not `no-store` (never cache): an unchanged
image returns 304 with no re-download, so the gallery stays cheap. If a stale image predates this fix,
clear it once via DevTools → Network → **Disable cache** → reload, or clear cached images for the site.

## The LangGraph page

**One tab per automation.** LinkedIn is the first of what will be several, so nothing on
the page is LinkedIn-specific any more — every section renders from the active entry in
the `AUTOMATIONS` registry at the top of `langgraph.html`.

**Tabs carry live status**, because the page's main job is catching a graph that needs a
human, and that fails the moment the interesting automation is the one you are *not*
looking at. Every automation is polled, not just the visible one:

| Tab shows | Meaning |
|---|---|
| pulsing blue dot | running now |
| red **needs you** + ⏸ | `awaiting_input` — a graph is BLOCKED until you answer |
| amber **stale** | running, but the heartbeat stopped (probably reaped) |
| red **halted** / **failed** | last run ended unresolved |
| grey dot + count | idle; the number is today's runs |

The active tab is remembered across reloads and is addressable as `langgraph.html#linkedin`.

### Several projects in flight (the In-flight strip, 2026-10-16)

The longform graph runs ONE video per invocation, and two videos are routinely in flight at once
(tao-detailed parked at its plan gate while evals starts). The single-slot heartbeat
`lane_progress.json` only ever names the LAST writer, so the page would silently switch to whichever
video ran last and lose the other's gate. Fix, three parts:

- **Per-project heartbeat.** `longform-edited/graph/common.py` `write_progress` ALSO writes
  `graph/data/lane_progress/<project>.json` (gitignored), and `finish_progress` flips THAT file first,
  so one graph ending can never mark another project's heartbeat. `run.py` sets `CURRENT_PROJECT`
  for the longform, vertical and short lanes alike.
- **`/<automation>/inflight.json`** (`serve_dashboard.py`, computed, no-store): every per-project
  heartbeat, newest update first; a heartbeat whose `media/<project>/` folder was recycled is
  dropped. Still an allowlist, the folder is read, never mounted.
- **The strip.** An automation with `feed.inflight` renders one chip per project above the live card
  (amber border + `needs you` = a `waiting` heartbeat parked on a `gate_*` node). Clicking a chip
  FOCUSES that project: the live card, every pipeline card and the gates lookup then describe it. The
  focus is remembered per automation (`localStorage lgFocus:<id>`); with no pick it follows the running
  project, else the freshest heartbeat. `done` heartbeats drop off the strip after a day.

The livestream and LinkedIn automations have no `inflight` feed and behave exactly as before.

### Adding an automation

Two places, both one entry:

1. **`langgraph.html`** — push onto `AUTOMATIONS`: `id`, `label`, `sub`, `feed`
   (progress + runs URLs), `lanes` (each `{n, name, work, verify, retired?, views?}`),
   an optional `budget` (omit it and the meter section hides itself), and a `headline(run)`
   that turns a run's `summary` into one line.
2. **`scripts/serve_dashboard.py`** — one entry in `GRAPH_FEED_DIRS` mapping the `id` to
   its `data/` folder. The filename allowlist (`GRAPH_FEED_ALLOWED`) is shared. **Keep it
   an allowlist** — these folders hold private state, so a new automation gets a folder
   entry, never a wildcard.

The automation must write the same two files (`lane_runs.json`, `lane_progress.json`) in
the shape `graph/lane_graph.py` in the `linkedin-automation` repo writes them.

Polls every 3 s. Sections, top to bottom:

1. **Now running** — the live heartbeat: lane, node, member *i* of *N*, elapsed, ok/error
   counts, pid, and the last meaningful output line. Idle shows the last real run instead.
2. **Lanes** — five cards, one per lane graph, each drawing its real inner pipeline
   (`work → verify`) with the running node lit. Lane 1 is greyed (out of daily rotation).
   Below them, the focused lane's full graph: `START → work → verify → END` plus the halt edge.

   **Only ONE lane is ever present-tense.** The running lane gets colour, a lit node and
   live counters; every other lane dims to 55 % with a neutral pill and `last run 22m ago`.
   Recency is not currency — a run that finished ten minutes ago is as much history as one
   from last week, so "same calendar day" is not the axis. **Exception: an unresolved
   outcome (failed / halted / killed) keeps its warning colour** until that lane is run
   again; greying out a restriction halt would bury the most important thing on the page.
3. **Profile views today** — a meter against the ~120/24 h level that restricted the
   account twice, with a per-lane breakdown and a warning past two thirds.
4. **Run history** — every recorded run; structural (`--stub`) runs are hidden behind a
   checkbox.

**Staleness matters here.** A run killed mid-flight (the background-task reaper has done
this repeatedly) leaves a `running` heartbeat that stops updating. Anything with no update
for 90 s is flagged **stale** with an explicit warning — do not relaunch without checking
whether the process is still alive, since a second run collides on the shared
`li-bot-profile` Chrome.

**Where the data comes from — and what it deliberately is not.** Both files are written by
`graph/lane_graph.py` in the `linkedin-automation` repo, NOT read from the LangGraph checkpoint SQLite.
That DB is gitignored, documented as disposable, keyed by LangGraph's internal
serialization, and mostly full of stub-test threads — a UI on it would break the first time
someone deleted it. `lane_runs.json` is committed history; `lane_progress.json` is
transient and gitignored.

Human-in-the-loop is **display-only for now**: the page has a `needs you` status, but no
graph in the repo currently calls `interrupt()` (the LinkedIn lanes deliberately have none).
Resuming an interrupted graph means executing it, which a static file server cannot do.

## Tabs in the dashboard

| Tab | Source file |
|---|---|
| Tweets | `data/x-tweets.json` |
| Threads | `data/x-threads.json` |
| X Polls | `data/x-polls.json` |
| YT Posts | `data/yt-posts.json` |
| AI YouTube Posts | `data/ai-yt-posts.json`: the AI Engineering Simplified channel's community posts (2026-11-17), filled by the ytpost lane (`video-creation/longform-edited/skills/yt-post/yt-post.md`, "Which queue"); posted with `python scripts/post_yt_community.py --channel ai` |
| YT Polls | `data/yt-text-polls.json` |
| IG Single | `data/ig-single-image.json` |
| IG Carousel | `data/ig-carousel.json` |
| X Replies | `x-reply-guy/data/replies_to_post.json` |
| Reply Opps | `x-reply-guy/data/reply_opportunities.json` |
| Shorts | `data/shorts.json` |

## Stopping the server

```powershell
Stop-Process -Name python -ErrorAction SilentlyContinue
```
