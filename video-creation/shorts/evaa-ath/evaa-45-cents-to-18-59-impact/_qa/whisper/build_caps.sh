#!/bin/sh
# evaa-ath clip 6: the EXACT caption build (run from the repo root).
set -e
python video-creation/shorts/evaa-ath/evaa-45-cents-to-18-59-impact/_qa/whisper/make_verified.py
python video-creation/skills/captions/build_captions.py \
  --words video-creation/shorts/evaa-ath/evaa-45-cents-to-18-59-impact/whisper-words-verified.json \
  --style montserrat --var CAPTIONS_EATH6 --max-short 4 --max-secs 1.3 \
  --colorize 'b=evaa y=400,460%,8,18,59,dollars,cents gr=up,double,amazing,godly,guacamole,holy,ooh' \
  --out video-creation/shorts/evaa-ath/evaa-45-cents-to-18-59-impact/_qa/whisper/captions-body.ts
