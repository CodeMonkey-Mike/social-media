# screenplay.md — how to write a longform-edited SCREENPLAY

_Canonical scripting skill for the **longform-edited** track. Sibling to `longform-edited.md` (which
covers EDITING / Phase-4 production); this file covers writing the **SCREENPLAY.md** that lives in each
`media/<project>/` folder. When a rule here conflicts with a project's own PROJECT-LOG decision, the
project decision wins for that video; promote anything durable back here._

The screenplay is the pre-production script: the chapter map + per-chapter outline that the recording and
the Phase-4 edit are both built from. It is NOT a transcript and NOT the final word-for-word VO (Mike
records in his own words off the outline). Its job is to lock structure, beats, receipts, and the visual
plan, and to be unambiguous about **what Mike says vs what the editor does**, and **when his face is on
screen**.

---

## ⛔ RULE — there is NO "cold open." The opening IS Chapter 1. (Mike, hard rule, 2026-06-24)

The hook and the opening **always live inside Chapter 1**. There is NEVER a separate "cold open" (or
"intro" / "teaser") segment before Chapter 1 — **Chapter 1 is the first thing on screen, and nothing comes
before it.** Never label the opening anything other than Chapter 1. Lock CH1's opening lines verbatim if the
exact words matter, but it is still Chapter 1.

_Why this rule exists: on smartmoney-backing-kaspa a screenplay "Cold open" section was read as a real
pre-CH1 segment, so the reconciliation reported CH1's own hook as a MISSING/orphaned "cold open." There was
never anything before CH1._

---

## File skeleton (each `media/<project>/SCREENPLAY.md`)

```
# <project> — SCREENPLAY
Working title / track / spine architecture / register
The hook / thesis  (+ any VERIFIED-FALSE boxes so a debunked claim never sneaks back on screen)
Chapter map  (one line per chapter) <- the spine; CH1 carries the hook + opening (NO separate "cold open")
  (lock CH1's opening lines verbatim if the exact words matter — see the No-Cold-Open rule above)
Production conventions  (line-tag legend + title-card flags table + FACE/COVER rules; see below)
Per-chapter sections: register · Title card flag · tagged beats (Convention 5) · a `[!IMPORTANT]` verify box
Clip inserts  (## CLIP-INSERTS: every candidate as a CLIP-<n> row with a status, or NONE + why; Convention 6) <- CONSIDERED on every video
Facts + receipts (sources)
Open items / next session
```

Keep a companion **PROJECT-LOG.md** (decision trail + resume pointer) and, once locked, a **BROLL-PLAN.md**.

---

## Convention 1 — the bullet IS what he says; (parens) is the note

> **LAYOUT UPDATE (Mike, 2026-06-29): the preferred on-page layout is now the TAGGED-LINE format in
> Convention 5 below** (one job per line, an emoji+bracket tag at the START of every line, heavy notes/verify
> in colored callout boxes). Convention 1 still defines the SEMANTICS (what counts as spoken vs direction vs
> verbatim); Convention 5 is how those semantics are LAID OUT on the page so the classes have real visual
> contrast. New screenplays use Convention 5; this section stays for the reasoning + the older prose format.

The #1 confusion to prevent: a reader cannot tell a line Mike SAYS from a note ABOUT the video. Fix it by
flipping the default — **an Outline bullet IS what Mike says** (in his own words, not verbatim), and
anything that is NOT for his mouth is wrapped so it reads as a direction. No separate "convert the outline
into spoken lines" pass — the outline already is the loose script.

Three states, each unambiguous:

- **Plain bullet = SAY IT, loosely.** It's a talking-point in his own words; the wording is his to
  improvise. This is the default and the bulk of every chapter. A **bold label** at the front is just a
  signpost/beat name, still part of the same spoken bullet.
- **`(parentheses) = direction / note to Mike**, NOT spoken** — register, camera, b-roll, a "tighten
  this", a lightweight word-swap ("(say 'a tech CEO', don't name Amazon)"). Inline parens are for
  LIGHTWEIGHT directions only. **In a tagged screenplay (Convention 5, every screenplay the graph writes) a
  parenthesis never rides on a spoken line (Mike, 2026-10-15):** a 👤 `[FACE]` / 🗣️ `[COVER]` / 🔒 `[SAY-EXACT]`
  line is only the words he says, so the direction, word-swap or pronunciation goes on its own 💬 `[NOTE]` or
  🎬 `[SHOW]` line (Convention 5, "A spoken line holds ONLY what Mike says").
- **No unglossed jargon in spoken bullets (Mike, 2026-07-06).** Mike reads bullets near-verbatim — never
  hand him a term of art he hasn't been given a plain-language handle for ("pips", "basis points", "OI",
  "contango"…). Either replace it with plain language in the bullet, or gloss it INSIDE the same bullet
  ("500 to 1,000 pips, that's a 5 to 10 yen move"), and plan an on-screen gloss for the viewer if the term
  survives to the take. (Origin: carry-trade CH5 — "500 to 1000 pips" was scripted and recorded with
  neither Mike nor the viewer given the meaning; needed a post-hoc on-screen gloss.)
- **Comma liberally for read-aloud pacing (Mike, 2026-07-06).** He reads bullets close to word-for-word, not
  as a loose paraphrase prompt, so a long comma-less sentence forces him to guess where the pauses/emphasis
  land on the fly. Favor MORE commas than normal prose style would use, breaking a long sentence into the
  breath-groups he'd actually speak, rather than one unbroken clause. When in doubt, add the comma.
- **`>` blockquote = SAY THIS EXACTLY (verbatim).** The rare locked line where the words matter (e.g. CH1's
  opening hook). Everything else stays loose; reserve `>` for lines that must come out word-for-word.

Reserved-for-the-editor brackets stay distinct from parens: **`[FACE]` / `[COVER]` / `[VERIFY]`** are
structured tags (Conventions 2-3 + verify), a different job from a parenthetical note. Parens = prose
direction to Mike; brackets = the gated-face / verify spine. They never collide.

Rule of thumb: **not in parens = say it; in parens = my note; in a `>` quote = say it exactly.**

- **HARD guardrails stay out-of-line.** A load-bearing "do NOT say X on screen" goes in the facts/verify
  block, never as an inline paren — a single paren mid-bullet is easy to read straight past while
  recording. State it plainly, no internal shorthand ("VERIFIED FALSE", "the boxed note") without a
  one-line restatement. (Inline parens are fine for soft directions; the load-bearing ones live in notes.)

## Convention 2 — Title-card flag (show the chapter title on screen?)

Each chapter header carries a **`Title card:`** line; keep a canonical at-a-glance table in the
production-conventions block.

- **ON** = show the chapter's on-screen title card at the chapter open (cube transition). The on-screen
  text is a short VIEWER-FACING title, NOT the long production name in the `## CHx` heading.
- **OFF** = no on-screen card AND not spoken; flow straight in. Default for **framing / connective beats**:
  any mid-roll plug and usually the close (and CH1 if it opens on a pure hook). Content/teaching chapters default ON.
- **⛔ MUSIC-CONTINUITY RULE (Mike, 2026-06-29) — a title card lands on a music-bed CHANGE, never mid-bed.**
  A card goes **ON only at a chapter that STARTS A NEW music bed**. A chapter that **CONTINUES** the previous
  chapter's bed is **OFF** (flow straight in), **even if it's a content/teaching chapter** (this OVERRIDES the
  "content/teaching default ON" above). A hard title card over a continuous bed reads as a section break the
  music never makes; cards and bed changes land together. So when you write the Music plan, the set of cards
  falls out of it: one card per new bed. (Worked example: a video on 3 beds where CH2 and CH4 start new beds
  shows cards only at CH2 + CH4; CH3/CH5/CH6 continue a bed and flow in cardless.)
  **A new BED is a new TRACK (Mike, 2026-10-28).** One track CARVED into its sections (its verse plateau under an
  explainer chapter, its chorus right-aligned to a chapter's close, a drop on a word) is still ONE bed: no card at
  the section change. Different music per chapter is for a chapter with its own theme (look, colouring, b-roll
  family). The MUSIC-MOOD-PLAN table names each chapter in its first column (`CH1 THE HOOK`) and says in its
  `Bed / carve` column which section plays and how (never a bare "continues"); canonical method
  `skills/music/music.md` section ONE TRACK, CARVED; gate `skills/doc-reference/lint_screenplay.py` rule 16.

## Convention 3 — [FACE] / [COVER] (when is Mike's face on screen?)

The spine is a **gated face** (longform-edited house rule #6): face is NOT on screen by default.

- **`[FACE]`** = viewer sees Mike, full-screen, direct to camera. Punctuation on the beats/lines that
  carry conviction or connect.
- **`[COVER]`** = VO continues over a container / diagram / b-roll / image. This is the DEFAULT; an
  untagged beat is a cover.
- **`[FACE] HOLD`** = deliberately stay on the face, no cutaway.
- **Tag at the BEAT level** (on the bold label) — you do NOT need exact scripted words; gating is a
  per-beat call (this is how silverscript / banks-own-chain were tagged). For `SAY:` beats you may tag per
  sentence for finer control.
- **KEEP FACE SPARSE (Mike's hard rule):** face moments are individual sentences **here and there**, used
  as PUNCTUATION. NOT entire blocks of sentences, and NOT every-other-sentence. The vast majority of the
  runtime is `[COVER]`; `[FACE]` is the rare cut back to his eyes that lands one line. When a beat runs
  several sentences, put `[FACE]` on the ONE that hits and cover the rest. Every chapter still gets at
  least one face beat (usually its opener and its payoff). A mid-roll plug is `[FACE]` throughout,
  EXCEPT the OFF-TOPIC plug (a crypto-channel video that is not about crypto), which is `[COVER]` only (section
  "The OFF-TOPIC plug" below); mechanics chapters are almost entirely `[COVER]`.
- **A `[FACE]` cut = ONE sentence (Mike's hard rule):** show the face for a single sentence; more than one
  ONLY if they're very small/tight ("Gone. For everyone."). **Tag the very next line `[COVER]` explicitly**
  after a face sentence so the cut can't visually carry across the lines that follow. Untagged still
  defaults to COVER, but inside a `>` verbatim block (e.g. CH1's opening, locked SAY: beats) write the `[COVER]`
  return out — gating there must be unambiguous, not inferred from the default. The "next line" is the next
  SPOKEN line: when the face sentence ends a beat or a chapter, the next beat's first spoken line already carries
  its `[COVER]`. Never write a placeholder spoken line (an empty or parenthetical 🗣️ `[COVER]` such as "(CH2
  follows)") to satisfy this rule (Mike, 2026-10-15, tao-detailed GATE 1).
- Rule of thumb: a beat that TEACHES → `[COVER]`; Mike making a point / connecting → `[FACE]`.
- **🖥️ `[SCREENSHARE]` (face mode `mixed`, Mike 2026-11-09, first video `canton`):** a SECOND kind of on-screen beat
  next to the normal `[FACE]`. Mike is screen sharing (webcam bottom-right, CTA top-right, as recorded) and the deck
  area shows content we paint there (card / chart / animated chart / whiteboard), so every `[SCREENSHARE]` line has
  a 🎬 `[SHOW]` `BODY: ...` line beside it (lint rule 17). Same length as a face beat (ONE sentence, a tight pair
  allowed), next spoken line `[COVER]`, counts toward `--face-max`. Use it where Mike reacts to what is on his
  screen; keep `[FACE]` for the personal, direct-to-camera lines. Mike switches OBS scenes between the two while
  recording. (In face mode `screenshare` every `[FACE]` beat is a screen share instead: longform-edited.md #1b.)

- **🔵 `[FACE CIRCLE]` (Mike, 2027-01-01: "It's for any videos: if we want a face circle scene, we have the tag"; first done on
  `quantum`):** a `[COVER]` line with his face in a circle at the bottom right while the cover keeps playing. Only on the
  lines Mike picks, and he says them to the camera. It is a cover everywhere else: it doesn't count toward `--face-max`, it is no
  FACE window in AS-RECORDED.md, and cover-blackout paints it black. So the circle's clip is cut from the spine BEFORE the blackout,
  on the final spine's timing, and it FOLLOWS his face (the standard since 2027-01-01), never a fixed crop:
  `video-creation/skills/face-circle/face-circle.md`. The full-frame cover under it keeps its bottom right
  quarter empty. The look (size, place, ring, pop): `rl-face-circle` in `video-creation/assets/effects/library.json`.

## Convention 4 — Explainer visuals = SYSTEM-DESIGN containers, one per talking point

For any mechanics/explainer chapter, build a **system-design diagram per bullet** (topology / flow /
engine with nodes + arrows), NOT a table/card-grid and NOT an AI image. They **spotlight-swap** one at a
time as Mike speaks each bullet (cued to Phase-2 word-timings; one-container-at-a-time house rule).

- Build as **code-rendered HTML/SVG containers** so every label/number is pixel-accurate (the silverscript
  "text accuracy" lesson). AI image-gen is reserved for the text-free atmosphere/b-roll layer only.
- Render proofs via headless Chrome: `chrome --headless=new --screenshot=... <file>` — write to `$TEMP`
  then copy out (the Documents folder blocks direct headless writes). **SVG `<text>` does NOT honor
  `<b>`** — use `<tspan fill=...>` for emphasis or the rest of the line silently drops.
- Role color-coding helps readability (e.g. miners=cyan, validators=indigo, money/TAO=amber, rogue=red).
- Full doctrine + rationale: the `feedback_diagrams_system_design_not_tables` memory.

---

### Convention 4b — Chapter themes: the visual differential per chapter (Mike, 2026-10-10)
When a video gives chapters their own music beds, give them their own LOOK too, so the viewer sees the chapter change
as well as hears it. The screenplay's `## VISUAL-PLAN` carries a **Chapter themes** table: per chapter, ONE accent
colour (from `container-canonical.css`'s palette unless a brand colour is the point: gold, cyan, purple, green, red,
teal, or the token's own brand hex) that lights that chapter's charts, slides, containers and title card, and ONE
image style for its ChatGPT b-roll ("house" = the persona Pixar look, or a different look per chapter: photoreal
cinematic, clean 3D render, neon neural illustration, flat vector ...). Envato video is NOT themed (too costly to
control); receipts and real marks always keep their real pixels. The coverage-strategist copies the table into
COVER-PLAN.json `chapter_themes`, the BROLL-PLAN prints it per row, and the image / chart / slide / comp builders
honour it. Mike rules the table with the screenplay (or at GATE 3 when it is added after GATE 1).

```
### Chapter themes
| CH | Accent | Image style | Note |
|---|---|---|---|
| CH1 | #ffd700 (gold) | photoreal cinematic, warm amber rim, deep charcoal | the intro: assets and paychecks, not a token |
| CH2 | #12aaff (Arbitrum blue) | clean 3D glass-and-chrome render, cool blue light | the token's own colour |
```

## Convention 5 — the line-tag layout (one job per line, tagged at the front)

The PREFERRED page layout (Mike, 2026-06-29, validated on `media/Kaspa founder genius or over-rated/`). It
operationalizes Convention 1: same semantics, but every line does **exactly one job** and carries an
**emoji + bracket tag at the very start**, so a reader sorts spoken-vs-direction-vs-note-vs-verify in one
pass. This replaces the older "plain bullet + inline `(parens)` + inline `[VERIFY]`" prose, which welds
several jobs into one sentence and reads as a wall. _Why it exists: Mike used colored Word docs with his
editors; markdown gets the same contrast from leading tags + emoji + VS Code callout boxes._

**The tag legend (tags sit at the START of every line):**

| Tag | Means |
|---|---|
| 👤 `[FACE]` | spoken, Mike's face on screen (gated, sparse, ONE sentence — Convention 3) |
| 🖥️ `[SCREENSHARE]` | spoken, Mike screen sharing, webcam bottom-right, deck area painted per its `BODY:` line (face mode `mixed` only, Convention 3) |
| 🗣️ `[COVER]` | spoken, voice over visuals (face off, the default) |
| 🔵 `[FACE CIRCLE]` | spoken, a cover with Mike's face in a circle at the bottom right (only where he asks, Convention 3) |
| 🔒 `[SAY-EXACT]` | spoken, the exact locked words (the `>` verbatim case, Convention 1) |
| 🎬 `[SHOW]` | on-screen direction: b-roll, container, image, receipt, transition, lower-third |
| 💬 `[NOTE]` | a note / recommendation to Mike, NOT in the video |
| 🔍 `[VERIFY]` | confirm before it goes on screen |
| 🎞️ `[INSERT]` | a third-party clip plays with its OWN voice while the spine pauses (Convention 6); names its CLIP-<n> |

**Rules:**
- **One job per line.** Never weld a spoken line to a direction or a verify in the same line. If a beat needs
  a visual and a caution, that's a `🗣️ [COVER]` line, then a `🎬 [SHOW]` line, then a `🔍 [VERIFY]` line.
- **Beats keep a bold signpost.** Each beat is `**Beat N — signpost**` with its tagged lines under it. The
  signpost is a label, not spoken.
- **Heavy `[NOTE]` and `[VERIFY]` go in GitHub-style callout boxes**, which render colored in the VS Code
  preview Mike reads in: `> [!NOTE]` (chapter style/intent note), `> [!IMPORTANT]` (the chapter's verify
  list), `> [!WARNING]` (a HARD GATE — a do-not-air-until-confirmed claim). This keeps load-bearing
  guardrails OUT of the spoken flow (the Convention 1 "HARD guardrails stay out-of-line" rule).
- **`[SHOW]` is the single umbrella for non-spoken visual direction** (it replaces bare `(parens)` directions
  and the cryptic `DIR`). Transitions/SFX get their detailed treatment later in the EDIT-PLAN; the screenplay
  only needs the umbrella cue.
- **`[INSERT]` is the only tag for a clip that plays with its own voice** (Convention 6): a direction line, never
  spoken, one per clip, naming its `CLIP-<n>` row of `## CLIP-INSERTS`, placed between the set-up line and the resume
  line. A muted clip under narration is a `[SHOW]` receipt, not an `[INSERT]`.
- **`[VERIFY]` replaces the cryptic `CHK`/inline `[VERIFY]`** sprawl; a one-line check stays inline as a
  `🔍 [VERIFY]` line, anything load-bearing moves to the `> [!IMPORTANT]`/`> [!WARNING]` box.
- Tags are plain text, so they survive raw view + every renderer; the emoji is the color anchor. Renaming a
  tag is a clean find/replace if a project wants different words.
- **The tag token is ALWAYS written in backticks: 👤 `[FACE]`, never a bare `[FACE]` (Mike, 2026-09-17).** The
  backticks are what render the gray chip in the VS Code preview he reads by; a screenplay without them reads as
  a different document. A locked line is 🔒 `[SAY-EXACT]` followed by its gate, 👤 `[FACE]` or 🗣️ `[COVER]`
  (the exemplar order); `[FACE] HOLD` stays inside the backticks. **The canonical SHAPE is
  `skills/doc-reference/SCREENPLAY.reference.md` (copy it, do not re-derive), and the rule is enforced in code:
  `python video-creation/longform-edited/skills/doc-reference/lint_screenplay.py <SCREENPLAY.md> [--face-max N] [--fix]`** (the
  longform graph runs it in its `screenplay` node on every video: tag form, one job per line, beat signposts,
  required sections, no cold open, no em dashes, the FACE budget, the `## CLIP-INSERTS` section with its id cross-check,
  no parentheses on a spoken line; `--fix` repairs the mechanical class only).
- **A spoken line holds ONLY what Mike says: no parentheses, no placeholders (Mike, 2026-10-15).** 👤 `[FACE]`,
  🗣️ `[COVER]` and 🔒 `[SAY-EXACT]` all mean "Mike says this": word for word when locked, in his own words
  otherwise. A direction, an aside, a word-swap, a pronunciation ("arXiv is said 'archive'") or a "the next
  chapter follows" goes on its own 💬 `[NOTE]` / 🎬 `[SHOW]` line, never in parentheses on the spoken line.
  `lint_screenplay.py` FAILS a spoken line that carries a parenthesis (its rule 15), so the graph halts before
  the screenplay reaches Mike's gate. Origin: tao-detailed GATE 1, where four 🗣️ `[COVER]` lines held nothing
  but a parenthetical stage note.

---

## Convention 6 — 🎞️ `[INSERT]` clip inserts: a THIRD voice, the spine pauses (Mike, 2026-10-09)

Canonical rule, pipeline, capture tool and gates: **`skills/clip-inserts/clip-inserts.md`**. What the SCRIPT owes it:

- **Consider it on every video.** Read DATA.md's "Clip candidates" (the researcher lists every real clip of someone
  saying the thing: a CEO, a founder, a politician, a demo, with verbatim words, URL + timecodes and the in-context
  check). Propose the ones that earn their seconds; write the rest off. Many videos carry none; one may carry three
  or four. The decision is WRITTEN either way, in `## CLIP-INSERTS` (a `CLIP-<n>` row per candidate with a status,
  or `NONE: <why>`), and Mike rules at GATE 1. `lint_screenplay.py` FAILS a screenplay without the section.
- **A spliced clip is NOT a muted cover.** It plays FULL-FRAME WITH ITS OWN VOICE while Mike's spine PAUSES (exactly
  like a title-card pause, longer, with the clip's audio in the gap), transition in and out, bed ducked. A muted clip
  under his narration is a receipt cover (R(other)), a different device. "Splice it in" / "don't put his voice on
  mine" always means the pause (every-job, 2026-10-08: read as a muted cover once, never again).
- **Write the beat around the clip:** a 🗣️ `[COVER]` (or 👤 `[FACE]`) SET-UP line that names the speaker and ENDS THE
  SENTENCE, then the 🎞️ `[INSERT]` line (`CLIP-<n>`, who, the seconds, the burned context caption), then the RESUME
  line with Mike's answer. Mike never reads the words the clip is about to say; the set-up names it, the clip says it.
  The set-up line's last word is the splice point (the baker snaps it into the silence trough), so it must be a real
  sentence end with a breath, never a mid-clause comma.
- **Honesty:** the burned caption names who / where / when; the clip is never trimmed to change the speaker's
  meaning; DATA.md's do-not-air list applies to clips. Any claim ABOUT the clip is Mike's, said as his, in the resume
  line (every-job: "It hasn't happened yet.").
- **Length:** the quoted seconds, typically 4 to 15 s; more only on Mike's ruling.

The `## CLIP-INSERTS` table (copy the shape from `skills/doc-reference/SCREENPLAY.reference.md`):
`| id | Who / what plays (verbatim words) | Source + timecodes | Length | Lands (chapter / beat, after which set-up line) | Burned caption | Status |`
Status is `PROPOSED` (Mike rules at GATE 1), `APPROVED`, `REJECTED` or `HELD`. A REJECTED / HELD row needs no
`[INSERT]` line; a PROPOSED / APPROVED row must land in a chapter (the lint checks both ways). When nothing fits, the
section is one line: `NONE: <what DATA.md's Clip candidates found and why none earns its seconds>`.

---

## The OFF-TOPIC plug: the default mid-roll on a crypto-channel video that is NOT about crypto (Mike, 2026-11-10)

A video for Mike's CRYPTO channel (CryptoRich) whose subject is not crypto (AI and jobs, the economy, careers: anything
a viewer finds with no interest in crypto) carries this plug BY DEFAULT. Its job: tell a new viewer this is a crypto
channel, and why Mike makes a video like this one on it. A video whose subject IS crypto does not get it by default (a
plug there is the screenplay's own call, `[FACE]` per Convention 3). AI Engineering channel videos never get it.

- **Where:** ONE spoken line between 40 and 50 percent of the runtime, at a natural seam between two beats (never
  mid-argument, never inside a run of clip inserts). Title card OFF (Convention 2); the music bed continues under it.
- **Tag:** 🔒 `[SAY-EXACT]` 🗣️ `[COVER]`. A COVER scene only, never his face (Mike, 2026-11-10); it does not count
  toward the face budget.
- **Cover:** the proof on screen: a real-site capture of the community's calls page (cryptorich.vip/showcase) with
  the named call in view, or that token's real price chart across the call window; the community link lower-third on
  "click the link". Never an AI image, never a how-the-video-is-made visual.
- **Shape** (Mike's own wording, first used in `AI destroying lives`, 2026-11-10; keep the order, refresh the facts):
  1. Who: "By the way, if you're new here, I'm CodeMonkey Mike."
  2. What he does: "I run a crypto community, build software for my members, create courses."
  3. Why this channel, tied to the video's subject: "The goal of my channel is to get people invested into assets,
     before the paychecks run out." (that is the AI-jobs bridge; a video on another subject bridges from ITS subject
     to the same goal in one sentence)
  4. The proof, ONE recent call: "And my calls more than make up for the memberships. For example, 3 weeks ago I
     called a new AI crypto called Janction, and it shot up 6x a few days ago. Just a simple 300 dollar investment would
     have more than paid for my community's lifetime membership." (amounts in words or plain numbers, never a "$":
     persona `money_format`, the screenplay lint fails a dollar sign)
  5. The ask: "Click the link in the description, if you're interested."
  6. The return: "Now back to the data." (or the chapter's own word)
- **The proof is live:** the call, how long ago it was made and its multiplier are the CURRENT ones at record time
  (persona `verified_claims_only`; the persona's call spellings), and the dollar example must hold at that multiplier
  against the current lifetime-membership price. The line carries a 🔍 `[VERIFY]` for both. Never reuse the Janction
  numbers on a later video without re-checking them.
- **Never** explain how Mike makes his videos with AI on the crypto channel, here or anywhere.

---

## Register (how it's spoken) — defer to persona

All voice rules live in `persona/persona.json` (`spoken_voice`). Three gears: (1) off-the-cuff,
(2) polished explainer, (3) EPIC/DECLARATIVE hype (the longform-edited default for intros + conviction
beats; drop toward gear 2 for mechanics). No "right?" tags / no conviction-then-hedge in gear 3. No em
dashes anywhere.

**Write every spoken line the way Mike talks (Mike, 2026-11-10, persona `word_choice_rules`).** A
`[FACE]` / `[COVER]` line is what he reads out loud, so it is already in his words: he should never have to
translate it into his own phrasing while recording ("if it's already in my own words when I read it, it's
perfect"). The mechanical half, gated in code by `lint_screenplay.py` (rules 18 and 19) on every FACE / COVER line:

- **Contractions by default:** "we don't", "it doesn't", "that isn't", "they aren't", "you won't", "it's",
  "that's", "there's", "here's", "I'm", "we're", "you're", "they're". Never "we do not", "it is not", "it is a".
- **"cannot" only as emphasis, and then with "just":** "we just cannot", "you just cannot compete with that".
  Everywhere else it is "can't".
- **"around", never "about", in front of a number:** "around 1.6 million people", "around 23 percent",
  "around half". "About" keeps only its topic sense ("a video about why").

`--fix` (the graph runs it) rewrites these in place; a verbatim quote of someone else in double quotes keeps its
own words, and a 🔒 `[SAY-EXACT]` line is Mike's locked wording, so it only WARNs. A screenplay that is already
recorded (a master in `raw/`) only WARNs too and is never rewritten: the take is what gets built.

**Written for the ear (rule 20, 2026-12-04, opt-in here).** `lint_screenplay.py --ear` WARNs on the sentence shapes that
read on a page and lose a listener (a sentence over 30 words, a card label said as speech, "I didn't, because ...", a
pile of figures); the rule itself is persona `spoken_voice.written_for_the_ear`. The scripted presentation track FAILS
them and adds a cold read (`video-creation/longform-presentation/skills/script/cold-read.md`); this track's graph does
not pass `--ear` yet, so its gate is unchanged.

**Numbers on the page (persona `whole_number_format` + `year_and_date_format`, Mike 2026-10-01).** In a
screenplay Mike reads himself, numbers are DIGITS, whole numbers included: "369 billion dollars", "250 percent",
"2,200 holders", "15x", "24/7", "28.4 million". The scale word (thousand, million, billion) and "dollars" /
"percent" stay words. One through nine may stay words in plain speech with no unit ("two things"). Years and
dates are digits ("in December of 2015", "July 1st, 2026"). Spelled-out numbers make him fumble the read.
`lint_screenplay.py` fails a spelled-out year or a spelled-out number of ten or more on a spoken line.
**Voice-clone scripts are the exception:** numbers, dates and symbols are spelled out as words so the model
reads them right (persona `tts_note`); lint those with `--voice-clone`.
**No dollar signs in a screenplay (persona `money_format`, Mike 2026-10-01).** Written money is a number with
K / M / B, the way Mike types it ("4.2M market cap", "1.04B TVL"), in notes, verify lines and on-screen text
alike; tickers carry no cashtag sign ("GOLDEN"). Spoken lines stay words ("around a 4.2 million dollar market
cap"). A pair of dollar signs also breaks the VS Code Markdown preview (it renders the text between them as
math). `lint_screenplay.py` fails any dollar sign outside a code span; exact figures live in DATA.md.

**The hook-to-body handoff line is ROTATED (Mike, 2026-10-01).** The line that closes CH1 ("So, let's dive
into all this.") must not be the same wording every video. The variant list and the rotation rule live in
`persona/persona.json` -> `spoken_voice.signature_devices.dive_in_variants`: script ONE `approved` line that
is NOT among the last 3 entries of `recent_use` (prefer the one used longest ago, or a `proposed` line never used),
and list 2-3 alternates (at least one `proposed`) in the screenplay's OPEN QUESTIONS so Mike picks at GATE 1.
**In code since 2026-11-01** (Mike, left-behind GATE 1: "why do you always use 'let's dive into all this'?"; the
hand-kept `recent_use` had gone stale after 2026-10-16, so the first `approved` line never looked recent):
`lint_screenplay.py` rule 17 FAILS a CH1 handoff that repeats any of the last 3 `recent_use` lines, and the graph
records the scripted line at the top of `recent_use` when GATE 1 is approved (`skills/doc-reference/handoff_rotation.py`).
If Mike says a different line on the recording, add that one to `recent_use` too.

**The "go back and rewatch" line, a watch-time device (Mike, 2026-10-24).** Right AFTER a genuinely complex
beat (a dense mechanism, a system-design diagram or chart that took real explaining), Mike may invite the viewer
to replay it. Three device-specific wordings, pick ONE per use and rotate across uses / videos:
- "If that was a bit complex, feel free to push the J key on your computer to go back and watch that again."
- "If that was a bit complex, feel free to double tap the left side of the video if you are on your phone to go back and watch that again."
- "If that was a bit complex, feel free to push the back button on your remote if you are watching this on your TV."
Rules: ZERO to TWO uses per video, never more; HARD CAP of one per 5 minutes of runtime; only after a beat that
is actually complex (never after a plain claim, a hype beat, or the hook); never two in a row on the same
device wording. Script it as its own 🗣️ `[COVER]` line (the diagram stays on screen while he says it), with a
💬 `[NOTE]` naming the beat it refers back to. It goes in the screenplay at authoring time so the edit plan sees
it; if no beat earns it, write none. The screenplay-strategist decides this in its method step 6b.

## Honesty / verified-claims rules (persona `verified_claims_only`)

- Fact-check every named entity, date, stat, and call before it goes on screen; mark unverified ones
  `[VERIFY]` and confirm live at render time (numbers drift).
- Keep speculative upside CONDITIONAL ("could be") — opportunity/asymmetry framing, never a promised
  target.
- Never frame Mike's own calls as a timing mistake (`avoid_in_drafts`: no self-undermining). Conviction
  reads vindicated and forward-looking.
- Put any debunked-claim warning in a VERIFIED-FALSE box near the thesis so it can't creep back on screen.
- **Caveats are LINES, never a SECTION (Mike, 2026-10-15, tao-detailed GATE 1).** In a video that is bullish on a
  coin, an honest caveat rides as one line here and there, inside the beat it belongs to ("Just remember,
  emissions still pay Lium about twice what customers do. But back in May, it was 4 to 5 times"; the lead-in
  rotates and is often left out: persona `caveat_lead_ins`). Never a
  dedicated caveats / risks / bear-case beat or chapter, never a numbered list of negatives, never a summary line
  that stacks them up: a whole section of downside reads as Mike talking his own coin down. His words: "I'm okay
  with a few lines here and there that have brutal honesty, but not an entire section dedicated to it." (persona
  `avoid_in_drafts`). The same goes for the concept brief: no "caveats" pillar.

---

## AS-RECORDED.md — the as-BUILT variant (self-contained skeleton)

After the spine is FINAL and transcribed, every project carries an **`AS-RECORDED.md`** beside its
SCREENPLAY. The screenplay is pre-production INTENT; AS-RECORDED is what Mike actually said, timecoded on
the final spine. **The edit is built to AS-RECORDED, never to the screenplay, wherever they differ**
(`longform-edited.md` #6: build to the transcript, the recorded take diverges).

Its job: make every divergence explicit so nobody rebuilds a beat he didn't say, or misses one he ad-libbed.

```
# <project> — AS-RECORDED (build the edit to THIS, not the plan)

_Authoritative as-built script, transcribed from the FINAL spine after the full spine-prep chain
(<the chain actually run, with each min-silence value, e.g. defumble -> cover-blackout -> two-zone
desilence 250ms CH1 / 600ms body @58.4s -> burst-removal x1). Per longform-edited house rule #6 the
edit is cued off THIS, not SCREENPLAY.md. Divergences are listed at the bottom._

- **Final spine:** `spine/<segment>.<letter>.<stage>.mp4` — <duration> (<m:ss>), 1080p30. LOCKED.
- **Transcript (cue source):** `spine/<...>.medium-words.json` (word-level, NOT hand-edited).
  Human-review breakdown: `spine/<...>.segments.txt`.
- **Timecode chain:** every remap file in order, WITH the shift each stage applied, e.g.
  `<...>.c.desilenced.map.json` (raw->c) -> `<...>.d.cleaned.cuts.json` (c->d: >=103.25s shifts -0.77s)
  -> `<...>.e.desilenced.map.json` (d->e). State plainly that the timecodes BELOW are already final-spine
  coords so the comp cues directly off them. (Skipping this is how cues silently land a stage early.)
- Spine-prep chain in `spine/`: `a.defumbled` -> `b.blackout` -> `c.desilenced` -> ...

## FACE windows        table: # | window (s) | content. From `blackdetect` on the blacked picture (non-black
                       = FACE); EVERYTHING ELSE IS BLACK VIDEO and must be covered in the comp. State the
                       face/cover % and confirm ZERO orphans (every window lands on a scripted [FACE] beat).
                       FACE MODE = mixed (longform-edited.md #1c): the table lists BOTH kinds and each row's
                       scripted-beat cell names exactly ONE, `[FACE]` or `[SCREENSHARE]`; a face beat and a screen
                       share back to back (no black between) are split into two rows at the OBS scene switch.
                       `scripts/window_kinds.py` reads the kinds (lint_as_recorded.py --face-mode mixed gates them).

## Whisper mishears to FIX in any captions / on-screen text        <- FIRST-CLASS SECTION, not a footnote
   The word-time JSON stays un-edited (it is the cue/timing source), so THIS list is what gets re-applied
   at caption build. One line per correction: wrong -> right, with the timecode and any "why" that matters.
   A mishear that only shows up in a title/description still belongs here.

## AS-RECORDED beats (timecodes = FINAL spine)
### CH<n> — <TITLE> (<start>-<end>) · card ON "<on-screen card text>" | card OFF · Bed <X>
   table: TC | as recorded (the actual words) | vs screenplay
   Mark every row KEPT / CHANGED / AD-LIB / DROPPED. Quote the real words, never the scripted ones.
   Flag on the row any line carrying a [!WARNING] guard, and whether that guard HELD on the take.
   A screenplay [INSERT] beat gets its OWN row: TC = where the set-up line ENDS as spoken, text "(clip insert CLIP-n)",
   verdict KEPT · INSERT CLIP-n after "<the last words said>", or DROPPED when the set-up line was not said (Mike
   re-places it or drops it). The coverage-strategist takes the splice point from this row.

## Divergences from SCREENPLAY.md    Dropped (scripted lines not said) · Added (ad-libs) · which guards HELD.
                       **Record Mike's ruling inline and mark it RESOLVED or OPEN** (e.g. "1 + 2 RESOLVED by
                       Mike 2026-07-24; 3 still open") so the ruling travels with the edit.
## Flags carried into the edit    ambiguous audio, fact-framing traps (a VO number the on-screen chart must
                       NOT copy verbatim), and [VERIFY] items.
```

Rules that keep it honest:
- **Quote what was SAID.** Only Whisper MISHEARS get corrected in the text; never "tidy" his phrasing.
- The word-time JSON stays un-edited (it is the cue source); text corrections live in this doc and get
  re-applied at caption build.
- **A long ad-lib is CONTENT, not overrun.** The defumbler already removed every retake, so whatever
  survived is what he chose to say. Record it and its timecodes; never author trim guidance unless Mike
  asks (Mike, 2026-07-31: "There's nothing that I want to cut out.").
- Record Mike's rulings IN this file (trim/no-trim, hard-out vs pickup) so the ruling travels with the edit.

---

## Build order (resume map)

1. Lock topic / title / spine architecture / register (PROJECT-LOG decision).
2. Lock the **chapter map** + **CH1's opening** (the hook lives in CH1 — no separate "cold open").
3. Draft each chapter as **Outline (beats)** with `[FACE]/[COVER]` + Title-card flag + facts/`[VERIFY]`.
3b. Decide the CLIP-INSERTS (Convention 6) from DATA.md's Clip candidates: a 🎞️ `[INSERT]` line per clip that
   earns its seconds, the set-up line written to END before it, the `## CLIP-INSERTS` table (or NONE + why).
4. Build the **system-design containers** for explainer chapters (Convention 4).
5. Resolve open decisions + run live `[VERIFY]` checks.
6. Pull music (LUFS + MUSIC_DB) + write **BROLL-PLAN.md** (cover every non-`[FACE]` beat). Music is
   PICKED from the analyzed catalog `video-creation/assets/music/library.json` (music-sourcing `SKILL.md`
   §2c; whole-video bed plan = the `music-placement-strategist` agent) — no listening/auditioning pass.
7. Record -> Phase 1-4 per `longform-edited.md`.
```
