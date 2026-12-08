#!/bin/sh
# evaa-again clip 5: the EXACT caption build (run from the repo root).
set -e
python video-creation/shorts/evaa-again/insider-plays-kols-exit-liquidity/_qa/whisper/make_verified.py
python video-creation/skills/captions/build_captions.py \
  --words video-creation/shorts/evaa-again/insider-plays-kols-exit-liquidity/whisper-words-verified.json \
  --style montserrat --var CAPTIONS_EAG5 --max-short 4 --max-secs 1.1 \
  --colorize 'gr=10,20,60,million,billions,pump,100x,did y=insider,stable r=kols,rug,exit,liquidity,degen' \
  --out video-creation/shorts/evaa-again/insider-plays-kols-exit-liquidity/_qa/whisper/captions-body.ts
