#!/bin/sh
# evaa-ath clip 7: the EXACT caption build (run from the repo root).
set -e
python video-creation/shorts/evaa-ath/evaa-run-two-weeks-old-keep-a-moon-bag-impact/_qa/whisper/make_verified.py
python video-creation/skills/captions/build_captions.py \
  --words video-creation/shorts/evaa-ath/evaa-run-two-weeks-old-keep-a-moon-bag-impact/whisper-words-verified.json \
  --style montserrat --var CAPTIONS_EAT7 --max-short 4 --max-secs 1.3 \
  --colorize 'y=353x,85x,moon,bag gr=lab,$lab,bull,beginning r=sold,bear' \
  --out video-creation/shorts/evaa-ath/evaa-run-two-weeks-old-keep-a-moon-bag-impact/_qa/whisper/captions-body.ts
python video-creation/shorts/evaa-ath/evaa-run-two-weeks-old-keep-a-moon-bag-impact/_qa/whisper/write_caps_ts.py
