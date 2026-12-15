@echo off
cd /d C:\Users\mnede\Documents\Claude\social-media
set D=video-creation\longform-presentation\media\standard\cost-alert-system
echo CMD: python -u video-creation\skills\defumbler\scripts\remove_spans.py "%D%\raw\2026-12-08 14-02-33.mkv" --out "%D%\spine\ALL.a.defumbled.mp4" --crf 18 --cuts-file "%D%\spine\defumble-cuts.txt" > "%D%\spine\render-defumble.log"
echo START %DATE% %TIME% >> "%D%\spine\render-defumble.log"
python -u video-creation\skills\defumbler\scripts\remove_spans.py "%D%\raw\2026-12-08 14-02-33.mkv" --out "%D%\spine\ALL.a.defumbled.mp4" --crf 18 --cuts-file "%D%\spine\defumble-cuts.txt" >> "%D%\spine\render-defumble.log" 2>&1
echo EXIT %ERRORLEVEL% >> "%D%\spine\render-defumble.log"
echo END %DATE% %TIME% >> "%D%\spine\render-defumble.log"
