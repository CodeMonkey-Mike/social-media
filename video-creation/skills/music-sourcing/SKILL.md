# SKILL — Music sourcing (Soundstripe) for video-creation

> General music-bed sourcing for **all** video-creation work (not just kaspa-wise-man). Search Mike's
> paid Soundstripe library, audition candidates, and download tracks **with their YouTube/Content-ID
> license code** so finished videos don't get copyright claims. Envato Elements is a future second
> source (same pattern). Status: **2026-06-04 — search + download + license-code auto-capture all
> working end to end.**

## WHERE FILES GO (the tool/asset model — established 2026-06-13, folder renamed music/ -> music-sourcing/)
This folder is the **TOOL**. It is NOT where music is stored. Two homes, by intent:
- **Sourcing FOR a specific video** → download into **that project's media folder**
  (e.g. `longform-edited/media/<project>/`). Project-specific, cleaned up with the project.
- **A reusable go-to bed** (Mike's ~20-30 tracks reused across videos) → **`video-creation/assets/music/`**
  (the permanent reusable LIBRARY) + register it in **`assets/music/library.json`** (the canonical
  catalog: source, artist, soundstripe_id/url, yt_license_code, energy/genre/mood, `used_in[]`).
- `video-creation/cache/music-sourcing/downloads/` is **throwaway audition staging only** — promote keepers out of it. Every working file of
  this skill (search results, board, staging downloads, recon, session cookies) lives in `video-creation/cache/music-sourcing/`, never in this
  skill folder (file-placement rule, root `CLAUDE.md`).
- Flow: search → audition (candidates.json / board.html) → download (to project folder, or assets/music
  if you already know it's a keeper) → if reusable, **promote master into assets/music/ + register in the catalog**.
- LICENSING IS SOURCE-SPECIFIC: Soundstripe = a bare `yt_license_code` (into the **YouTube description ONLY**
  — not FB/IG; Soundstripe clearance is YouTube Content-ID); Envato Elements = the Elements license
  certificate (no per-video code) — record per-track in the catalog.

## 0. Why this exists
Background music for the AI-persona / repurpose videos must be **commercially licensed across all 7
platforms** (YouTube + FB/IG run Content ID). Mike has a Soundstripe subscription, which whitelists
his channels — but each download has a **Content-ID "YouTube code"** (16-char alphanumeric, e.g.
`JEUIQQLGUPZZL9EZ`) that must be pasted into the video **description** on YouTube/Facebook/Instagram
or the upload still gets claimed. So we capture the file **and** the code, store both, and propagate
the code to the posting step. (Per Mike: dry-voice clips + ONE chosen bed laid in Remotion — never
the platforms' in-app music, whose license is app-only and gets claimed on cross-post.)

## 1. Auth (same pattern as schedule-tweets posters)
Real Chrome + a dedicated persistent profile:
`C:\Users\mnede\AppData\Local\Google\Chrome\soundstripe-profile`. `launch_persistent_context(...,
channel="chrome")` (Python Playwright; `launch()` in `scripts/soundstripe.py`).
**Since 2026-10-14 the login cookie (`_soundstripe_session`) is SESSION-ONLY**, so Chrome drops it every
time the automated browser closes and the next run is logged out (that is how the 7-track elevator
batch failed first). Fix in the script: **`python scripts/soundstripe.py login [--wait 10]`** opens the
profile, waits for Mike to sign in, and saves the cookies to `video-creation/cache/music-sourcing/recon/session-cookies.json`; every
`download` / `download-alt` run re-injects + re-saves them. A logged-out run now fails fast with
`NOT SIGNED IN` (the page flag `data-download-handoff-signed-in-value`), never a selector timeout.
If you see it: run `login`, have Mike sign in, retry. Never open the profile in a hand-launched
Chrome while a script runs (profile lock = "Opening in existing browser session").
**Song-page markup (2026-10):** the download controls are `<a data-controller="download-handoff">`
anchors keyed by `data-download-handoff-media-id-value="<objectID>"` (row control
`data-song-detail-row-action="download"`); the old `button[data-testid="song-license-btn"]` is gone.
`download_control()` in the script owns the selector.

## 2. Commands
```
python scripts/soundstripe.py login [--wait 10]              # once per lost session (see §1)
python scripts/soundstripe.py search "<query>" [--limit 24] [--all-partners]
python scripts/soundstripe.py download <objectID> [--query "<title>"] [--dest <dir>]
python scripts/soundstripe.py download-alt <objectID> [--query "<title>"] [--dest <dir>] [--stems]
```
- **search** — calls Soundstripe's **Algolia** index directly over HTTP (public search key; NO
  browser, NO auth, no side effects). Writes `video-creation/cache/music-sourcing/candidates.json` + **`board.html`** — a self-contained
  audition board (cards with artwork, title/artist, duration, bpm, energy, mood/genre tags, and an
  `<audio>` **preview player** per track). Open `board.html`, audition, note the `objectID` you want.
  - **Algolia AND-matches every word**, so keep queries short/broad ("serene calm", not a 6-word
    phrase) or you get 0–2 hits. `--all-partners` drops the `content_partner.name:Soundstripe`
    facet (default keeps only Soundstripe's own catalog, safest for clearance).
- **download** — drives the logged-in profile: navigates to the track's OWN page
  (`/library/songs/<objectID>`, **objectID-exact** — the first `song-license-btn` there is the target
  track, "Similar Songs" follow below), opens the **Download Song** modal, clicks **MP3** (Full Track),
  saves the file to `video-creation/cache/music-sourcing/downloads/` (or `--dest`), and upserts `library.json`. Resolves the title from the `objectID`
  via Algolia `getObject`. Leaves diagnostic screenshots in `video-creation/cache/music-sourcing/recon/shots/d*.png`.
  - **Why song-page nav, not title search (fixed 2026-07-16):** the old flow searched `filter[q]=<title>`
    and clicked the first row, which grabbed the WRONG file on title collisions (Diamonds / Like Diamonds
    / Chocolate Diamonds all coexist). Navigating by objectID is exact. `download-alt` uses the same nav.
- **download-alt** — grabs the **Alternate Versions** bundle (the broken-up section cuts:
  intro/chorus/verse/bridge, instrumental + bg-vocal mixes) as one WAV zip
  (`<Title>_alternate_tracks_wav.zip`) — the same bundle the modal offers under "Alternate Versions".
  Flags: `--stems` ALSO grabs the per-instrument **Stems** zip (`<Title>_STEMS.zip`: DRUMS/BASS/
  STRINGS/SYNTHS/SVOX… each ~60MB, wrapped in an `<Artist>_<Title>/` subfolder + macOS `__MACOSX`/
  `.DS_Store` junk to strip on unzip); `--no-alt` skips the alternate-versions zip (use with `--stems`
  to fetch stems only when you already have the sections). Use `--dest "<the track's assets/music
  folder>"`. Workflow per track: download → **unzip into the folder** (sections flat; stems keep their
  `<Artist>_<Title>/` subfolder; exclude `__MACOSX`/`.DS_Store`) → **DELETE the zip** once every file
  is confirmed on disk (Mike: don't leave unpacked zips around) → register on that track's entry in
  **`assets/music/library.json`**: `sections[]` + `sections_note`, and `stems{folder,files[],note}`;
  same `yt_license_code` covers them all. Same modal/auth flow as `download`; it **awaits each download
  to finish** before closing (bg-vocal/stems zips run 130MB+ and used to outrun a fixed timer). It does
  NOT touch the tool's `library.json` log (the master already does).

## 2b. Bulk-download a whole playlist (added 2026-07-16)
To ingest an entire Soundstripe **private playlist** into the reusable library (full track + license
code + Alternate-Versions instrumentals, per track), use the three `_playlist*` helpers in `scripts/`
(they wrap the documented `download` / `download-alt` commands — not a substitute for them):
```
python scripts/_playlist_enum.py     <playlistId>              # 1. enumerate the playlist's songs
python scripts/_playlist_download.py <playlistId> [--limit N] [--skip a,b]  # 2. batch download (resumable)
python scripts/_register_playlist.py <playlistId> [--skip a,b] # 3. register all into assets/music/library.json
```
- **enum** — opens the playlist with the authed profile (re-injecting `video-creation/cache/music-sourcing/recon/session-cookies.json`, same as
  `download`), sniffs the app API (`/app/playlists/<id>/songs?page[offset]=&page[limit]=`, offset/limit paged),
  and writes the song list to `video-creation/cache/music-sourcing/recon/playlist-<id>.json`. **Since 2026-10 the playlist page is server-rendered
  and makes NO api.soundstripe.com call** (so no token, "auth token: MISSING" is normal): the script then falls
  back to reading the song ids off the rows (song links + `data-download-handoff-media-id-value` anchors, page
  order) and resolves title / artists / duration via Algolia getObject. If it prints `songs found: 0`, run
  `python scripts/soundstripe.py login` first (the saved session may be gone), then retry.
- **download** — for each not-yet-present track: `download` (full mp3 + license) THEN `download-alt`
  (instrumentals / section cuts), unzips into `assets/music/<Title>/`, deletes the zip. **Resumable** via
  `video-creation/cache/music-sourcing/recon/playlist-<id>-progress.json` — re-invoke to continue; SEQUENTIAL (shared Chrome profile), so
  run it in bounded chunks (`--limit`) rather than one giant call. `--skip` = objectIDs already in the
  library. First determine which playlist ids already exist by cross-referencing `soundstripe_id` in
  `assets/music/library.json`.
- **register** — upserts one full catalog entry per track (artist/bpm/energy/mood/genre/key from the
  stored Algolia meta, `yt_license_code`, `folder`, `primary_file`, `sections[]`), keyed by `soundstripe_id`.
- Precedent run: private playlist **430508** → 39 songs, 2 already present (9141, 11370) → **37 added**.
- 2026-10-26: private playlist **566873** ("explainer", Mike's explainer beds) → 8 songs, all new → **8 added**
  (grains-of-hope, kitsune, deliverance, divine-land, soft-focus, beyond-the-veil, what-we-must, tidal-light),
  each with its license code, section cuts and analysis; first run through the DOM fallback above.

## 2d. Pick categories: `tags[]` (added 2026-10-14)
Catalog entries can carry a human-set `tags[]` + `use_case`. First tag: **`elevator`** = lounge / jazz /
muzak elevator beds Mike wants on **programming / coding longform-presentation videos** (8 tracks: the
Envato `Elevator Music Gold-Tiger` + Soundstripe Lounge Lover, Yellow Letter, Duff And A Shot, Sidestep,
Tiki Time, Seaside Samba, Sophistikitty). Those entries also pin `roles_pinned: [elevator_bed,
explainer_bed]` because the measured `roles[]` call them hype (loud + steady). **For a programming video,
filter `tags` for `elevator` first**, then apply the usage-ledger variety rule within that pool.
**`explainer` / `chill` / `calm`** (2026-11-03) = beds Mike added by hand for that use; first track `oh-mega`
("Oh, Mega!", Suiteniss), pinned `roles_pinned: [explainer_bed]`. Its `use_case` names the calm cuts: read it, the
master's choruses are loud. The 8 tracks of playlist 566873 (§2b) are also explainer beds but do NOT carry the tag.
**`drone` / `calm`** (2026-11-03) = continuous-tone beds, the sound Mike described as "an organ, or white noise in a hall or church": solstice, constant-741-hz-meditation, emergence, sacral-i-feel-417-hz, tissue-healing-285-hz, theta-rest. To find more, search "drone" / "ambient drone" and look for the Droning characteristic or the Ambient Tones instrument.

**`mike_note`** = Mike's own verdict on a track after hearing it in a video, dated, in plain words (what it
feels like, what it is for, what it must never be used for). It BINDS every picker (screenplay shortlist,
music-placement-strategist): the measured meta can call a track `intro_hype`, the note wins. Current notes:
old-moon (2026-10-10, life-lesson underscore, never a token-chapter bed), lights-out (2026-10-16, a slow
"on a journey with determination" bed for a STORYTELLING chapter, never a hook opener). Add a note whenever Mike rules on
a track's feel.

## 2c. Waveform analysis — the catalog is the picker's eyes (added 2026-07-17)
> **Pick for VARIETY too (2026-10-01):** before choosing, read the usage ledger
> (`python video-creation/skills/usage-ledger/usage_ledger.py report --what music`). A track the previous video used is blocked, prefer never-used then least
> recently used within the pool (intro hype / subtle bed / hype body / epic close). Usage is recorded in
> `video-creation/assets/usage-ledger.json` by the graph; the `used_in[]` field in `library.json` is frozen
> legacy notes and is no longer written. Doc: `../usage-ledger/usage-ledger.md`.

Every library track gets a MACHINE-WRITTEN `analysis` block per audio file (full master + every
section cut; stems excluded) so music is **chosen from `assets/music/library.json` alone — no
audio scanning at selection time**. Schema + semantics live in the `$analysis_note` key at the top
of that file: `env` = the waveform as a 0-9 text sparkline (2s per char, absolute dBFS scale, so
char_index*2 = seconds and digits compare across files), `aggression` 0-100 (punchy vs smooth),
`segments` (ready [tIn,tOut] energy regions for slicing on the video timeline), `opening`/`ending`
classes (`ending: epic_hit` = "ends epically"), and derived `roles[]` (intro_hype / hype_peak /
explainer_bed / epic_outro). Loudness uses ffmpeg volumedetect semantics; calibrated 2026-07-17
against the hand-measured Common High Speeds numbers (exact match).
```
python scripts/analyze-music.py <track-id>        # (re)analyze one library track -> writes library.json
python scripts/analyze-music.py --all             # every track missing analysis_complete (backfill/ingest sweep)
python scripts/analyze-music.py --file "<path>"   # analyze ANY audio file, print JSON, write nothing
```
- **Ingest rule:** run the analyzer after EVERY download/promote into `assets/music/` — the §2b playlist
  flow is enum → download → register → **analyze**. An entry without `analysis_complete: true` is not done.
- **Picking rule (any track/agent):** query the catalog, never re-scan audio that has an `analysis` block.
  For music NOT in the library (project-local beds under `longform-edited/media/<project>/`), use
  `--file` so the numbers stay comparable — NEVER hand-roll a different ffmpeg/RMS pass.
- `analysis` blocks are machine-written: never hand-edit, re-run the script. Human judgment lives in
  `vibe` / `roles_pinned[]` / `used_in[]` / `*_note`.

## 3. Data model
- **`library.json`** (this folder) — canonical per-track store. One entry per downloaded track:
  `{ objectID, title, file, license_code, source, downloaded_at, meta{...} }`. The code belongs to
  the **track** (one track is reused across many videos), so it lives here, not in a video's entry.
- **Propagation (the plan):** when a video uses a track, its queue entry references the track and the
  `license_code` is appended to the **description** (`caption_override`) on **yt_shorts + facebook +
  instagram** at queue/post time — same mechanism as the existing CryptoRich disclaimer block in
  `schedule-tweets/data/shorts.json`. The raw code never needs to live in `batches.json`.

## 4. The Soundstripe API map (discovered 2026-06-04)
- **Search = Algolia.** App `W1S5J3A2XP`, public key in the gitignored `.algolia-key` (read by `scripts/algolia_key.py`), index
  `prod_songs_all_partners_most_recent`. `POST https://w1s5j3a2xp-dsn.algolia.net/1/indexes/*/queries`
  body `{requests:[{indexName,query,params}]}`. Hits carry `objectID` (=song id), `title`, `artists`,
  `bpm`, `energy`, `key`, `tags{mood,genre,instrument,characteristic}`, `keywords`,
  `primary_audio_file_duration`, and `audio_files[].playback_url` (tokened mp3 preview).
- **App API = `https://api.soundstripe.com/app/...`** (JSON:API; auth is a custom JWT header
  **`x-soundstripe-auth-token`**, NOT a Bearer/cookie — cookies/Bearer alone give 403 — plus
  `Content-Type: application/vnd.api+json`). The web app injects the token on every API call; the
  scripts sniff it off any observed request and replay it.
  - Download: `POST /app/songs/<id>/download`, body `{"description":"","tv_broadcast":false}` → returns
    a `sales` record; the actual file is a tokened `cdn.soundstripe.com/uploads/audio_file/...mp3`.
  - **YouTube/Content-ID code:** `POST /app/content_id_licenses`, body **`{"song_id":"<objectID>"}`**
    (the song_id is the same Algolia objectID used everywhere else) → `{"code":"<16 chars>"}`.
    **Each call mints a NEW code** (not idempotent) — so mint ONCE at download time, persist it in
    `library.json`, and reuse the stored code forever. Do not re-mint/overwrite.
  - In the UI: **Profile ▸ Downloads** (`/library/licenses/music`) ▸ the YouTube icon on a track's
    row opens an overlay with the code; that click is what fires `content_id_licenses`.

## 5. License-code auto-capture — SOLVED 2026-06-04
`download` now captures `license_code` automatically. After saving the file it sniffs the
`x-soundstripe-auth-token` off any observed API request, then replays
`POST /app/content_id_licenses` with `{"song_id":"<objectID>"}` and stores the returned `code` in
`library.json`. No navigation to the licenses page or supervised click needed — the song_id is the
objectID we already pass to `download`. (Mapped via the one-shot supervised capture
`scripts/_license_capture.py` → `video-creation/cache/music-sourcing/recon/license-capture.json`.) Because each POST mints a fresh code,
`download` only fetches it once per track; the persisted `library.json` value is the source of truth.

## 6. Files
```
video-creation/skills/music-sourcing/
  SKILL.md             <- this file
  scripts/
    soundstripe.py     <- the skill (search + download)
    analyze-music.py   <- waveform analyzer (env sparkline / aggression / segments -> library.json, §2c)
    music_segments.py  <- the env sparkline merged into segments (level + kind), for analyze-music.py
    music_sourcing_types.py <- the shapes of the data that five of these scripts build or read (types only)
    algolia_key.py     <- reads the public search key (env SOUNDSTRIPE_ALGOLIA_KEY, else ../.algolia-key)
    download_ss_sfx.py <- one Soundstripe SOUND EFFECT + its metadata sidecar
    _playlist_enum.py, _playlist_download.py, _register_playlist.py <- the playlist flow (§2b)
    _soundstripe_explore.py, _soundstripe_autodrive.py, _license_capture.py <- recon for when the site changes (§7)
  library.json         <- downloaded tracks + license codes (SOURCE OF TRUTH)
  (working files live in video-creation/cache/music-sourcing/: candidates.json = last search results, board.html = audition
   board, downloads/ = staging mp3s, recon/ = captured network/DOM/screenshots + session cookies; never here)
```

## 7. 2026-11-23: the skill is Python now (no JavaScript left in this folder)
- `soundstripe.js` -> `soundstripe.py`, and every helper likewise: same commands, flags and output files, `python`
  where it said `node`. Playwright comes from the Python package; nothing here loads `schedule-tweets/node_modules`
  any more.
- **Recon kept (ported), for the next time Soundstripe changes its site:** `_soundstripe_explore.py` (you drive,
  it records every JSON answer, audio URL and download), `_soundstripe_autodrive.py ["query"]` (drives a search
  itself and dumps the page), `_license_capture.py` (records the exact request that returns a YouTube code).
- **Recon deleted, not ported** (one-off probes from the 2026-06-04 mapping, each tied to something that is gone):
  `_auth-probe.js` (one hardcoded user id and song, and it POSTed a download), `_dlhist-inspect.js` and
  `_downloads-page-discover.js` (guessed at the downloads-page URL; the answer is in §4), `_modal-inspect.js` and
  `_soundstripe-grab.js` (clicked `button[data-testid="song-license-btn"]`, gone from the site since 2026-10).
- **Behavior changes, all small:** a download is saved after the click flow, waiting for the file to finish (the
  JS saved inside the event and could close Chrome mid-file); `_playlist_download.py` unzips with Python (no
  `unzip` program needed); `download_ss_sfx.py` defaults `--dest` to `cache/music-sourcing/downloads/` (the JS
  default was a `downloads/` folder inside this skill, against the file-placement rule) and re-injects the saved
  session like the other commands; `_register_playlist.py` leaves numbers as the analyzer wrote them (`-14.0`
  stays `-14.0`; the JS respelled it `-14`, the same value).
- **Checked on 2026-11-23:** `search` byte for byte against the JS on 7 queries (candidates.json, board.html, the
  printed lines); `_register_playlist.py` against the JS on all 14 saved playlists, add path and update path (same
  catalog data); `_playlist_download.py` against the JS with stand-in downloaders (same progress file, folders and
  log on full runs, resumes, skips and failures); on the real site, signed out, `download`, `download-alt`,
  `login`, `_playlist_enum.py` and `_soundstripe_autodrive.py` do what the JS does; `_soundstripe_explore.py` and
  `_license_capture.py` record and exit when their window is closed.
- **NOT checked on the real site, because the Soundstripe session was signed out that day:** an actual `download`,
  `download-alt` or `download_ss_sfx.py`. Their click flow, file saving, license-code capture (both routes), library
  entry, zips and SFX sidecar were run against a local stand-in for the site's pages instead, and passed. After
  `python scripts/soundstripe.py login`, treat the first real download as the live proof: read its output.
