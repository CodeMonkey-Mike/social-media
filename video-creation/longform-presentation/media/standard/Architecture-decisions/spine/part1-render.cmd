@echo off
cd /d "C:\Users\mnede\Documents\Claude\social-media\video-creation\longform-presentation\media\standard\Architecture-decisions"
python -u "C:\Users\mnede\Documents\Claude\social-media\video-creation\skills\defumbler\scripts\remove_spans.py" "raw\2026-12-04 13-19-15.mkv" --out "spine\Architecture-decisions part1 DEFUMBLED.mp4" --cuts-file "spine\part1-defumble-cuts.txt" --crf 18 > "spine\part1-render.log" 2>&1
echo EXIT %ERRORLEVEL% >> "spine\part1-render.log"
