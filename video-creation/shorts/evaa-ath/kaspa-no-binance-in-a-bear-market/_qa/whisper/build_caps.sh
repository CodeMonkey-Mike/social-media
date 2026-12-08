#!/bin/sh
# evaa-ath clip 4: the EXACT caption build (run from the repo root).
set -e
python video-creation/shorts/evaa-ath/kaspa-no-binance-in-a-bear-market/_qa/whisper/make_verified.py
python video-creation/skills/captions/build_captions.py \
  --words video-creation/shorts/evaa-ath/kaspa-no-binance-in-a-bear-market/whisper-words-verified.json \
  --style montserrat --var CAPTIONS_EATH4 --max-short 4 --max-secs 1.3 \
  --colorize 'g=kaspa y=binance,fomo,tops r=bear,strange gr=pumping,money,rich,rally,blast,ripping,push' \
  --out video-creation/shorts/evaa-ath/kaspa-no-binance-in-a-bear-market/_qa/whisper/captions-body.ts
