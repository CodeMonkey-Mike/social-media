#!/bin/sh
# evaa-ath clip 5: the EXACT caption build (run from the repo root).
set -e
python video-creation/shorts/evaa-ath/pengu-powerhouse-20-billion/_qa/whisper/make_verified.py
python video-creation/skills/captions/build_captions.py \
  --words video-creation/shorts/evaa-ath/pengu-powerhouse-20-billion/whisper-words-verified.json \
  --style montserrat --var CAPTIONS_EATH5 --max-short 4 --max-secs 1.3 \
  --colorize 'b=pengu o=toshi y=100x,20,billion,3,280,million,multipliers gr=powerhouse,ripping,pepe,alt,season r=meme' \
  --out video-creation/shorts/evaa-ath/pengu-powerhouse-20-billion/_qa/whisper/captions-body.ts
