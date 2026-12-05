@echo off
cd /d "C:\Users\mnede\Documents\Claude\social-media\video-creation\longform-presentation\media\standard\Architecture-decisions\spine"
python -u "C:\Users\mnede\Documents\Claude\social-media\video-creation\skills\defumbler\scripts\chunk_map.py" "Architecture-decisions part1 DEFUMBLED.mp4" > "part1-qa-chunkmap.log" 2>&1
echo EXIT %ERRORLEVEL% >> "part1-qa-chunkmap.log"
