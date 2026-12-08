#!/bin/sh
# evaa-again clip 3: the EXACT caption build (run from the repo root).
set -e
python video-creation/shorts/evaa-again/evaa-8-dollars-lab-kept-going/_qa/whisper/make_verified.py --oh 0.30 0.96
python video-creation/skills/captions/build_captions.py \
  --words video-creation/shorts/evaa-again/evaa-8-dollars-lab-kept-going/whisper-words-verified.json \
  --style montserrat --var CAPTIONS_EAG3 --max-short 4 --max-secs 1.4 \
  --colorize 'b=evaa y=$8,one,two,three,four,billion,hundreds,millions gr=lab,going,growing,up,run,grew r=dump' \
  --out video-creation/shorts/evaa-again/evaa-8-dollars-lab-kept-going/_qa/whisper/captions-body.ts
