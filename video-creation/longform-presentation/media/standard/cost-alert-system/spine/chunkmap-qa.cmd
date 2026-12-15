@echo off
cd /d C:\Users\mnede\Documents\Claude\social-media
python -u video-creation\skills\defumbler\scripts\chunk_map.py "video-creation\longform-presentation\media\standard\cost-alert-system\spine\ALL.a.defumbled.mp4" > "video-creation\longform-presentation\media\standard\cost-alert-system\spine\chunkmap-qa.log" 2>&1
echo EXIT %ERRORLEVEL% >> "video-creation\longform-presentation\media\standard\cost-alert-system\spine\chunkmap-qa.log"
