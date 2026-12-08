#!/bin/sh
# Rebuilds remotion/src/captionsSeventyXEvaaLambo.ts (run from the repo root). Canonical captions skill, montserrat preset.
# $1 = the CLIMAX mode for make_verified.py (asis | talking), decided from the masking batch's control decodes.
python video-creation/shorts/70x/evaa-70x-major-lambo-territory/_qa/whisper/make_verified.py "${1:-asis}"
python video-creation/skills/captions/build_captions.py \
  --words video-creation/shorts/70x/evaa-70x-major-lambo-territory/whisper-words-verified.json \
  --style montserrat --var CAPTIONS_SX1 --max-short 4 --max-secs 1.4 \
  --colorize 'b=evaa y=$100|$1,000 gr=70x,10x,lambo,accumulating r=degen,rug,terrified' \
  --out video-creation/remotion/src/captionsSeventyXEvaaLambo.ts
# NOTE: the header comment at the top of captionsSeventyXEvaaLambo.ts is re-added by hand after a rebuild (the builder
# writes the array only); its text is kept in this clip's BROLL-PLAN.md "Captions (as built)".
