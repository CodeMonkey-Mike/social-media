#!/bin/sh
# evaa-ath clip 2: the EXACT caption build (run from the repo root).
set -e
python video-creation/shorts/evaa-ath/evaa-run-two-weeks-old-keep-a-moon-bag/_qa/whisper/make_verified.py
python video-creation/skills/captions/build_captions.py \
  --words video-creation/shorts/evaa-ath/evaa-run-two-weeks-old-keep-a-moon-bag/whisper-words-verified.json \
  --style montserrat --var CAPTIONS_EAT2 --max-short 4 --max-secs 1.3 \
  --colorize 'b=evaa y=lambo,lambos,seven,billion,billions,353x,85x,two,weeks,14th,november,moon,bag gr=lab,$lab,exploded,boom,explosion,bull,beginning r=sold,bear,crazy' \
  --out video-creation/shorts/evaa-ath/evaa-run-two-weeks-old-keep-a-moon-bag/_qa/whisper/captions-body.ts
