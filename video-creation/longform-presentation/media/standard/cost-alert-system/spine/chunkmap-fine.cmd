@echo off
cd /d C:\Users\mnede\Documents\Claude\social-media
python -u video-creation\skills\defumbler\scripts\chunk_map.py "video-creation\longform-presentation\media\standard\cost-alert-system\raw\2026-12-08 14-02-33.mkv" --sil-d 0.15 > "video-creation\longform-presentation\media\standard\cost-alert-system\spine\chunkmap-fine.log" 2>&1
echo EXIT %ERRORLEVEL% >> "video-creation\longform-presentation\media\standard\cost-alert-system\spine\chunkmap-fine.log"
