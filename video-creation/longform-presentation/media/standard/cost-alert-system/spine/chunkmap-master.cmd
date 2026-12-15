@echo off
cd /d C:\Users\mnede\Documents\Claude\social-media
python -u video-creation\skills\defumbler\scripts\chunk_map.py "video-creation\longform-presentation\media\standard\cost-alert-system\raw\2026-12-08 14-02-33.mkv" > "video-creation\longform-presentation\media\standard\cost-alert-system\spine\chunkmap-master.log" 2>&1
echo EXIT %ERRORLEVEL% >> "video-creation\longform-presentation\media\standard\cost-alert-system\spine\chunkmap-master.log"
