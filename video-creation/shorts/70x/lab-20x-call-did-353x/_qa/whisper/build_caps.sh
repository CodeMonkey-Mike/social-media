#!/bin/sh
# Rebuilds remotion/src/captionsSeventyXLab353x.ts (run from the repo root). Canonical captions skill, montserrat preset.
python video-creation/skills/captions/build_captions.py \
  --words video-creation/shorts/70x/lab-20x-call-did-353x/whisper-words-verified.json \
  --style montserrat --var CAPTIONS_SX2 --max-short 4 --max-secs 1.4 \
  --colorize 'y=20x,353x,2026,2027,seven,months gr=lab,$lab,moon,boy,multipliers,happens r=lowball,lowballing,scared' \
  --out video-creation/remotion/src/captionsSeventyXLab353x.ts
# NOTE: the header comment at the top of captionsSeventyXLab353x.ts is re-added by hand after a rebuild (the builder
# writes the array only); its text is kept in this clip's BROLL-PLAN.md "Captions (as built)".
