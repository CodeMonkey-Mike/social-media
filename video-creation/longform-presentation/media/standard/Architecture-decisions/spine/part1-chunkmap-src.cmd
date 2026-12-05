@echo off
cd /d "C:\Users\mnede\Documents\Claude\social-media"
python -u video-creation\skills\defumbler\scripts\chunk_map.py "video-creation\longform-presentation\media\standard\Architecture-decisions\raw\2026-12-04 13-19-15.mkv" > "video-creation\longform-presentation\media\standard\Architecture-decisions\spine\part1-chunkmap-src.log" 2>&1
echo EXIT %ERRORLEVEL% >> "video-creation\longform-presentation\media\standard\Architecture-decisions\spine\part1-chunkmap-src.log"
