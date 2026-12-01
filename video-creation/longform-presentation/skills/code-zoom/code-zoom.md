# code-zoom: a magnifier pill over the line being typed (VS Code coding format)

**Status: v1, reviewed by Mike 2026-12-01 (type-conversion, the first video with it).** Mike asked for it: "enlarge
the area where I'm typing ... like a bubble, a rectangular bubble, curved, like a pill ... my talking head and
everything else would just be normal". Format 3 (VS Code coding) option, used when Mike asks for it; offer it on the
next coding video rather than assuming it.

**Mike's review of the 2.0x prototype (2026-12-01):** zoom "a little bit bigger" -> **2.5x** (editor and terminal);
keep the line above the cursor line; the blue border is fine; the terminal pill stays up long enough. Everything else
below is as he saw it. He approved the 2.5x FINAL the same day ("the video is great").

## What it does

A pill-shaped lens opens over the line he is typing on (the cursor line + the line above it, line numbers included,
magnified 2.5x) and over the terminal output right after he runs the script. Only that spot changes; the explorer, the
rest of the code and the webcam PiP stay as recorded. The pill grows up and to the right out of the line it magnifies,
so the IntelliSense popups under the line stay visible and the webcam is never covered.

- Opens 0.35 s BEFORE the first keystroke (the plan is made offline), holds 1 s after the last, glides when he presses
  Enter, morphs straight into the terminal pill when he runs the script.
- Terminal pill: the rows printed by the last command only (not the long `PS C:\...` command echo), held 3.5 s, kept
  open while he moves the mouse or selects text over that output, ended by the next run or a `clear`.
- Look: pill radius h/2, a 3 px VS Code blue (#0078D4) border, a soft drop shadow, 10 px of editor background between
  the text and the edge.

## Commands

```
python code_zoom.py analyze "<master>"   # per-frame signals -> <project>/_zoom/signals.json (~1.5 min for 4 min)
python code_zoom.py plan "<master>"      # the episodes -> <project>/_zoom/plan.json (printed; hand-editable)
python code_zoom.py render "<master>" --out "<project>/_previews/<name>.mp4" [--from S --to S] [--audio <wav>]
```

Render is pixel compositing in Python (OpenCV) piped to ffmpeg libx264 crf 18, about 17 fps (a 4-minute master takes
~7 min). The picture is re-encoded, so a coding video that uses it no longer has a stream-copied picture.

**In the format 3 chain** (type-conversion): `render --out "<project>/<p> NOMUSIC.mp4" --audio <Mike's Enhance Speech
WAV>` (or the master's own audio when he skips Enhance Speech), then `music-bed/music_bed.py` on that NOMUSIC file ->
`<p> FINAL-v1.mp4`. The music bed stream-copies the zoomed picture. Every video frame is kept (no `-shortest`).

## How it finds the spots (pixels only, no OCR)

- Cursor line: the two faint grey rules VS Code draws around the current line (`find_hl`).
- Typing: frame-to-frame changes ON that line, wider than the 2 px cursor (blink filtered), shorter than a popup.
  The faint inline-blame text and the mouse I-beam elsewhere do not count.
- A run: several terminal rows changing at once. Output rows = between the command's row (the shell-integration dot
  at x~409, plus its wrapped continuation rows that reach the panel's right edge) and the new prompt (hollow dot).
  A change that leaves the same output rows (a mouse selection) extends the open pill instead of starting a new one.

Layout constants at the top of `code_zoom.py` are the Learning Python OBS scene (VS Code light theme, explorer left,
terminal bottom, webcam at x>=1366, y>=395). A different scene needs them re-measured.
