#!/bin/sh
# evaa-ath clip 3: the EXACT caption build (run from the repo root).
set -e
python video-creation/shorts/evaa-ath/small-bets-compound-into-the-millions/_qa/whisper/make_verified.py
python video-creation/skills/captions/build_captions.py \
  --words video-creation/shorts/evaa-ath/small-bets-compound-into-the-millions/whisper-words-verified.json \
  --style montserrat --var CAPTIONS_EATH3 --max-short 4 --max-secs 1.3 \
  --colorize 'b=evaa y=$80,350x,thousand,five,three,four,millions gr=lab,tons,loads,powder,rotated,build' \
  --out video-creation/shorts/evaa-ath/small-bets-compound-into-the-millions/_qa/whisper/captions-body.ts
