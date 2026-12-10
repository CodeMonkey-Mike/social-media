# ai-engineering — routing (auto-loaded when working in this folder)

_Thin pointer for the **AI Engineering Simplified** YouTube channel
([@aiEngineeringSimplified](https://www.youtube.com/@aiEngineeringSimplified)). This channel **inherits the
`longform-edited` track wholesale** and overrides only a few things. **Do not duplicate rules here** — the
canonical skills own them and win on conflict. Repo-root `CLAUDE.md` philosophy: "this file points, it does
not duplicate."_

## What this folder is for: the AI VOICE-OVER track (Mike, 2026-11-27)

`video-creation/ai-engineering/` was set up to be the track where the voice is an **AI voice-over, not Mike's own
recording**: his cloned voice (MIKE-CLONE) reads the script over full-frame deck containers, with no camera and
nothing for him to record. That is the intention of this track, and the reason the build below is Remotion
containers + generated VO.

- **It has been used little so far:** the channel's first three videos (python AI libraries, "need lang-graph" and
  "Save tokens by using sub agents"; the last two in July 2026, and their voiced scripts are in `covered-topics/`).
- **A video Mike records himself is NOT this track**, even when it is for the AI Engineering Simplified channel: it
  goes through `../longform-presentation/` or `../longform-edited/` and lives in that track's `media/` folder.
- The channel-level files here (`ai_channel_plan.md`, `TITLE-BANK.md`, `python_series.md`, the LinkedIn rule below)
  apply to every video on the channel, whichever track makes it.

## What this channel is (the brief owns the detail)

- **Canonical brief:** `ai_channel_plan.md` (this folder) — identity, the four-arc backbone, topic clusters,
  and the "explain, then build" format. **Python-for-JS backlog:** `python_series.md` (this folder).
- **Audience/register:** clear, authoritative explanations for engineers who want to build. Peer-EXPERT,
  conversational, confident.
- ⛔ **ON-SCREEN AUTHORITY (hard rule, Mike, 2026-07-01, full text in `ai_channel_plan.md`):** never frame
  yourself on camera as a co-beginner ("I'm learning this too"). Empathy for what's confusing is fine;
  confessing your own confusion is not.
- ⛔ **Accuracy gate (mandatory, pre-VO):** every script passes `video-creation/skills/accuracy-pass/accuracy-pass.md`
  BEFORE any voice generation. This ecosystem moves in months; authority is only earned if the facts are
  current. Anthropic/Claude specifics defer to the `claude-api` skill.

## Every FINAL also gets a LinkedIn version (standard, Mike 2026-11-09)

Any video for this channel, from ANY track (longform-presentation incl. the VS Code coding series, longform-edited,
this folder): when the FINAL is over 10 minutes, deliver `<FINAL stem>-LINKEDIN.mp4` too, cut in a pause at a real
ending + the 10 s "Watch the full video on YouTube" / `@aiEngineeringSimplified` end card. Canonical:
`../skills/linkedin-cut/linkedin-cut.md`. Not for the crypto channel.

## Production = longform-edited, but lighter (inherit, don't fork)

This channel runs on the **`longform-edited` track** (`../longform-edited/`) as its base pipeline — same
`compress → transcribe → defumble → desilence` spine, same container/chart/QA discipline — but skips the
heavy per-video structural build-out (mandatory EDIT-PLAN/CUE-SHEET/system-design manifest) the main channel
requires. These are explainer/tutorial videos, not heavily-art-directed hype pieces. Full rationale +
what-carries-over / what's-dialed-back is in `ai_channel_plan.md` § "Production approach".

**Read the canonical longform-edited skills directly — they are the source of truth:**

| You are… | Read first (canonical, in `../longform-edited/`) |
|---|---|
| Building the CSS containers / slides / charts (the deck) | **`skills/deck-and-containers.md`** (this folder — thin inherit) → `../longform-edited/skills/broll-and-containers/broll-and-containers.md` + `../longform-edited/skills/container-reference/` |
| Assembling the explainer VIDEO (Remotion: containers + VO → mp4) | **`skills/remotion-explainer-build.md`** (this folder — SELF-CONTAINED; comp + timeline/stitch + segmented render + music mux; copyable templates in `skills/remotion-explainer-build/`). ⛔ Do NOT copy the method from another `media/<project>/`. |
| Styling a data chart / graph | `../longform-edited/skills/charts/charts.md` (+ `presentation.md` for the HTML look) |
| Writing/outlining a video's script | `../longform-edited/screenplay.md` |
| Capturing the MIKE-CLONE voice | the `higgsfield-voice` skill (toolkit `higgsfield` plugin) — see the **Voice capture flow** below (batch driver already exists; don't hand-roll it) |
| Rendering QA | `../longform-edited/skills/video-qa/video-qa.md` |

## Voice capture flow (MIKE-CLONE, Seed Speech) — the batch driver ALREADY EXISTS

These videos are pure MIKE-CLONE VO. Higgsfield has **no TTS API** — the Audio tab is UI-only, driven with
Playwright over CDP. **The batch generator is already built — use it, do not hand-roll per-chunk clicking.**
Canonical skill: `higgsfield-voice`, in the toolkit's `higgsfield` plugin; its scripts are in
`C:/Users/mnede/Documents/Claude/claude-toolkit/plugins/higgsfield/skills/higgsfield-voice/`
(`<voice>` below). Steps:

1. **Build `media/<video>/tts-chunks.json` STRICTLY from the final `SCRIPT.md`.** ⛔ **Never hand-author or
   copy chunk text from memory / an earlier draft** — extract each chunk's spoken lines verbatim from the
   current `SCRIPT.md` (the `> ` blockquote lines under each `**Chunk N**`), then apply ONLY pronunciation
   spellings + the caps rule (short-word ALL-CAPS clips; see the skill's pronunciation map). Format: a JSON
   array of `{ "file": "chunk-NN.mp3", "text": "..." }`. **(2026-07-16: authoring from a stale draft voiced
   10 chunks with wrong text and burned credits — the gate in step 4 now blocks that.)**
1b. **GATE — prove it matches before generating:** `python <voice>/verify_tts.py
   media/<video>/SCRIPT.md media/<video>/tts-chunks.json` must print `ALL N chunks MATCH` (exit 0). This is
   also run automatically inside the batch driver when you pass `SCRIPT.md` (step 4) — do that; it aborts
   before spending any credits on a mismatch.
2. **Launch the logged-in `hfbot-profile` Chrome with the debug port** (the batch driver attaches over CDP,
   it does not launch): `chrome.exe --user-data-dir="C:\Users\mnede\AppData\Local\Google\Chrome\hfbot-profile"
   --remote-debugging-port=9333 https://higgsfield.ai/`. The profile stays logged in; only re-auth once if it
   shows logged out.
3. **In the Audio UI: model = Seed Speech, voice preset = MIKE-CLONE** (helper:
   `python <voice>/_pick_voice.py "MIKE-CLONE"`; `<voice>/_open_preset.py` lists the voices). The batch driver **aborts if the selected voice isn't MIKE-CLONE**.
4. **Run the batch WITH the SCRIPT.md gate arg:** `python <voice>/_batch_generate.py
   <tts-chunks.json> <audioDir> <SCRIPT.md>` — the 3rd arg makes the driver re-run the verify gate and
   **abort before touching the browser if any chunk drifts from the script** (no wasted credits). It then
   fills + GENERATEs each chunk, writes `<audioDir>/_manifest.json` incrementally (`[{file, ok, url}]`), and
   captures the `hf_*.mp3` cloudfront URLs (does NOT download). Omitting the 3rd arg prints a WARNING and
   skips the gate — don't.
5. **Download + QA against `SCRIPT.md` (NOT tts-chunks.json):** `curl` each manifest URL into `<audioDir>/`,
   then whisper-QA every take **against the canonical `SCRIPT.md`** — comparing to `tts-chunks.json` only
   proves the audio matches the thing that was already gated; the reference of record is `SCRIPT.md`. A
   clipped/garbled word shows up as a wrong transcription; re-roll only the failed chunk.
   ⚠️ Generation **spends Higgsfield credits** — get Mike's OK before a batch (root `CLAUDE.md` cost rule).

## Channel-local skills (`skills/`) — overrides only, thin pointers

Anything that is **identical** to longform-edited is used **by reference, not copied** (copies drift). A
channel-local skill exists only to record the small deltas for this channel and then point at the canonical
file. Today:
- **`skills/deck-and-containers.md`** — inherits `longform-edited/skills/broll-and-containers/broll-and-containers.md` +
  `container-reference/` + `charts.md`; records the ai-engineering deltas (full-frame code-card containers,
  no face spine, one `#cNN` container per script chunk, render via the shared
  `skills/deck-and-containers/render_containers.py`). The decks of the two earlier videos are kept in
  `skills/deck-and-containers/reference-decks/` as the stylesheet + component library to start from.

If a future need is genuinely channel-specific, add a thin `skills/<name>.md` that states the delta and points
at its canonical parent. Never re-derive a rule that already lives in longform-edited.

## Per-video folder structure (follow the longform-edited convention)

Each video is `media/<Video Title>/` and carries:
- **Script docs:** `OUTLINE.md` · `SCRIPT.md` (+ any long-cut) · `tts-chunks.json` (built after script approval)
- **`deck/`** — `containers.html` (one full-frame `#cNN` container per chunk; the 16:9 deck) and later
  `containers-vertical.html` for a 9:16 repurpose.
- **`render-assets/`** — the rendered `container-NN.png` PNGs (@2x = 3840×2160), plus `music/`, `vertical/`.
- **`scripts/`** — the video's own copy of the render driver (`skills/remotion-explainer-build/render.template.sh`).
  Nothing else is copied per video any more. The deck screenshotter is the shared
  `python skills/deck-and-containers/render_containers.py "media/<Video Title>"` (`#cNN` →
  `render-assets/container-NN.png`; `--vertical` for the 9:16 deck). The narration and timeline tools are the
  shared `python skills/remotion-explainer-build/stitch_narration.py "media/<Video Title>"` and
  `build_timeline.py "media/<Video Title>" --module <module> --prefix <PREFIX>` (Python since 2026-12-05).
- **`PROJECT-LOG.md`** — the resume/status log for the video.
- The master / `LOW BPS` / draft / final mp4s + thumbnail as they're produced.

The two worked projects (`need lang-graph`, `Save tokens by using sub agents`) were deleted 2026-11-27, once
finished. What a new video needs from them was kept: their decks in `skills/deck-and-containers/reference-decks/`,
the screenshotter in `skills/deck-and-containers/`, their voiced scripts in `covered-topics/`. When the next video
is finished, move its final `SCRIPT.md` into `covered-topics/` before its folder goes.

## Non-negotiables (canonical copies cited above — do not violate)

- **No em dashes** anywhere on-screen or in titles/captions (persona rule).
- **Accuracy pass before VO**, every script (see above).
- **Containers built standalone full-frame** (`container-reference/` locked CSS), never cropped from a deck;
  QA every rendered PNG with the `visual-qa` agent before it's used.
- **Defumble / desilence only via the canonical shared skills** (`../skills/defumbler/`, `../skills/desilencer/`).
- **Higgsfield MIKE-CLONE voice:** ALL-CAPS emphasis only on 5+ letter content words (short-word caps clip —
  see the `higgsfield-voice` skill).

- **Title bank:** unused open-loop titles Mike liked, by topic, in `TITLE-BANK.md` (check it before titling a video on a covered topic).
