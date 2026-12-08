#!/bin/sh
# evaa-ath clip 1: the EXACT caption build (run from the repo root).
set -e
python video-creation/shorts/evaa-ath/evaa-45-cents-to-18-59/_qa/whisper/make_verified.py
python video-creation/skills/captions/build_captions.py \
  --words video-creation/shorts/evaa-ath/evaa-45-cents-to-18-59/whisper-words-verified.json \
  --style montserrat --var CAPTIONS_EAT1 --max-short 4 --max-secs 1.3 \
  --colorize 'b=evaa y=400,460%,2.9,326,million,45,18,59,28,cents,dollars gr=ran,up,65x,keep,going,insane,crazy,guacamole r=unlocks,dilution,112x' \
  --out video-creation/shorts/evaa-ath/evaa-45-cents-to-18-59/_qa/whisper/captions-body.ts
