# solana: Envato picks (envato-sourcer, 2026-12-13)

**Status: all 8 slots PICKED and preview-QA'd; NONE downloaded.** The envato-profile session is logged out: the Download click opens Envato's 'Subscribe to download / Already have an account? Sign in' dialog (tool debug shot: `video-creation/cache/envato-broll/shots/envato-license-debug.png`). Nothing was licensed.

**Re-check 2026-12-13 15:45 (envato-sourcer, second dispatch):** still logged out, checked without launching a browser: no
Chrome is running on envato-profile, and its cookie store was last written 15:11:55 (this sheet's own searches, after the
15:05 sign-in wall), with Google One Tap's `g_state` set (logged-out visitors only). No second download attempt was made.
The 8 picks were re-reviewed against COVER-PLAN's spoken lines and the candidate sheets, and they stand. The trim commands
below were checked on this machine's ffmpeg 8.1 (input-side `-ss 1.5 -to 6.2` = 4.72 s, as intended).

**Unblock (Mike):** `python video-creation/skills/envato-broll/setup_envato.py` -> sign in -> close the window. Then run the 8 downloads below ONE AT A TIME (one attempt each; on a failure read the log, never relaunch blind).

Contact sheet of the 8 picks across their trim windows: `picks-sheet.jpg` (previews carry Envato's preview watermark; the licensed file does not). Per-slot candidate sheets: `BR-n-sheet.jpg`; search dumps `BR-n*.json`.

| id | pick (author) | item | trim window (source s) | slot | why |
|---|---|---|---|---|---|
| BR-1 | WALL STREET Spelled & Written Street Sign in the Middle of Manhattan, New York, with a Large Buildin BlackBoxGuild | https://app.envato.com/search/stock-video/86b1d569-50e9-4f2e-85ad-3e386d704122?itemType=stock-video | 1.5-6.2 (4.7 s) | 2.7 s CH1@5.00-7.70 | Literal noun: the WALL ST street sign, low angle, cool dark grade, smooth slow camera drift; sign sits upper-middle so the bottom-left LINE-CAPTION 'DTCC IS THE COMPANY THAT HOLDS' has clean space. Not the exchange facade. |
| BR-2 | Computer Monitors Showing Financial Data in Office DC_Studio | https://app.envato.com/search/stock-video/b011fb41-9083-4a99-a4ea-a188a36e37d5?itemType=stock-video | 2.0-6.0 (4.0 s) | 2.0 s CH2@56.20-58.20 | Six-monitor trading desk in a dark office, slow push-in; the data is unreadable texture (no figure competes with the 4.7 quadrillion count-up), no exchange or broker logo. |
| BR-3 | Modern Smartphone Payment Notification Pop-Up moovstock | https://app.envato.com/search/stock-video/c28feeb4-71eb-4a1d-b6d8-6ae2c93663c1?itemType=stock-video | 0.0-5.0 (5.0 s) | 3.27 s CH3@112.03-115.30 | Literal for 'the payment network': a phone on a dark navy ground receives a 'Payment sent' notification; generic OS lock screen, no third-party payment brand. |
| BR-4 | Night Aerial Shot Of London’s Skyscrapers And Bridges Over The Thames capturingadventure | https://app.envato.com/search/stock-video/2b0bb976-1e42-41aa-8115-c3945bc1dbf8?itemType=stock-video | 2.0-7.4 (5.4 s) | 3.38 s CH3@136.10-139.48 | Establishing shot for 'main stage in London': night aerial down the Thames, Tower Bridge lit, the Shard and the City towers under a red dusk band; darkest, most clearly London of the set. |
| BR-5 | Close Up Of Hands Pushing Stacks of Poker Chips Cinematic_Vision | https://app.envato.com/search/stock-video/a6678ae3-fe62-4d52-b2cf-1657da334bea?itemType=stock-video | 1.4-7.35 (5.95 s) | 3.95 s CH4@173.70-177.65 | 'Four more chips already on the table', made literal: stacks of chips in a spotlight on dark felt, then two hands push them all in toward the lens. No printed felt text. |
| BR-6 | Data Center Dolly Shot with Rows of Servers HeroImages | https://app.envato.com/search/stock-video/d48454b8-a892-4729-b775-e4c4d575f71e?itemType=stock-video | 2.0-6.7 (4.7 s) | 2.7 s CH4@215.30-218.00 | 'And the network itself just got an upgrade': a dark teal server corridor whose lights power on, then a steady forward dolly (continuous camera travel). |
| BR-7 | Construction Cranes Lifting Materials at Night AlinStock | https://app.envato.com/search/stock-video/eb8ed449-f4a1-4f3f-ac51-0c32d3b0779a?itemType=stock-video | 2.0-7.85 (5.85 s) | 3.85 s CH5@250.45-254.30 | Building while nobody is paying attention: floodlit tower cranes slewing over a concrete skeleton at night, timelapse, dark purple-brown sky, no people, no text. |
| BR-8 | Energetic Crowd Clapping at Concert in Dark Venue Grey_Coast_Media | https://app.envato.com/search/stock-video/e4819a51-fb52-4000-81c0-e72f8b25699e?itemType=stock-video | 5.0-10.35 (5.35 s) | 3.35 s CH5@276.15-279.50 | Community energy: silhouetted hands clapping overhead into warm hazy stage light (the plan's 'hands up, warm stage light'); dark lower half takes the LINK IN THE DESCRIPTION lower-third. |

## Timing notes for the comp

- **BR-1**: any 2.7 s inside the window; motion is continuous throughout
- **BR-2**: any 2.0 s; push-in is continuous
- **BR-3**: whole 5.0 s clip kept (shorter than slot+2 s handles); notification drops in ~1.0-2.3 s, readable from ~2.3 s: an in-point near 0.6 s lands it on 'payment network'
- **BR-4**: any 3.38 s; slow forward drone travel throughout
- **BR-5**: the clip fades to black after ~7.5 s, so the window stops at 7.35; hands enter ~5.3 s, push ~6.0-7.3 s
- **BR-6**: lights flicker on ~1.9-2.5 s (window starts at 2.0 so the file never leads black); an in-point at file 0.0 keeps the power-on on 'the network itself'
- **BR-7**: continuous timelapse, no scene cuts
- **BR-8**: one continuous 21 s shot, no cuts

## Bench (second choice per slot, already previewed)

- **BR-1**: Road sign with the Wall Street inscription. Low angle view. Grey building with columns at backdrop. megafilm https://app.envato.com/search/stock-video/9efdf17b-a154-443c-96ec-9f171e347894?itemType=stock-video: WALL ST sign over a colonnade, darker; sign sits where the caption goes
- **BR-2**: Man Working on Multiple Computer Screens at Night mshmeljov https://app.envato.com/search/stock-video/68bdf064-94a6-4334-8098-6bda11b73f44?itemType=stock-video: man at multiple screens at night, over-shoulder
- **BR-3**: Hands Using Smartphone With Laptop Computer in Dark Motortion https://app.envato.com/search/stock-video/cdb83ad8-59b9-4c2d-af84-adc17c5b5c53?itemType=stock-video: dark close hands on a phone over a laptop, no screen visible (tone match, not literal)
- **BR-4**: Aerial shot of illuminated bridges in London spanning Thames and blue hour cityscape view BlackBoxGuild https://app.envato.com/search/stock-video/1fab060e-ae78-41c4-8912-5cd0dc3f6aa4?itemType=stock-video: blue-hour Tower Bridge aerial, pink sky, brighter
- **BR-5**: Hand Moves Poker Chips on Table volv52 https://app.envato.com/search/stock-video/49fc1896-2cba-4ca3-b52f-b43290b96bbc?itemType=stock-video: dark felt, chip stacks then a hand sweeping chips over the betting box
- **BR-6**: Futuristic Data Center Corridor With Glowing Digital Lights AfterEffectsCreations https://app.envato.com/search/stock-video/8a1c2373-66d9-4f6a-a233-b310761b6d42?itemType=stock-video: purple neon speed-tunnel flythrough, motion-blurred, more abstract
- **BR-7**: Nighttime Construction Site with Cranes Working on Building RoStVision https://app.envato.com/search/stock-video/33be5ba8-ffa9-4a16-b4a9-6a34a2677c4a?itemType=stock-video: dusk-to-night timelapse of cranes over a tower block, starts brighter
- **BR-8**: Silhouetted Concert Crowd Cheering in Colorful Stage Lights BlackBoxGuild https://app.envato.com/search/stock-video/22d883e2-21ab-421b-8b9d-ed6f14d4f042?itemType=stock-video: wide silhouetted crowd, hands up, stage washes purple to teal, darker

## Commands (from the repo root; S=video-creation/longform-edited/media/solana)

Per slot, in order, one at a time:

```bash
S="video-creation/longform-edited/media/solana"
# BR-1
python -u video-creation/skills/envato-broll/download_envato.py "https://app.envato.com/search/stock-video/86b1d569-50e9-4f2e-85ad-3e386d704122?itemType=stock-video" --dir "$S/assets/vid" --name BR-1-wall-street-sign-src > "$S/_previews/envato/dl-BR-1.log" 2>&1
ffmpeg -y -ss 1.5 -to 6.2 -i "$S/assets/vid/BR-1-wall-street-sign-src.<ext>" -vf "scale=-2:1080:flags=lanczos" -c:v libx264 -preset slow -crf 18 -pix_fmt yuv420p -an -movflags +faststart "$S/assets/vid/BR-1-wall-street-sign.mp4"
# then QA-open assets/vid/BR-1-wall-street-sign.mp4 (first/mid/last frames + motion + no audio stream) and send BR-1-wall-street-sign-src.<ext> to the Recycle Bin

# BR-2
python -u video-creation/skills/envato-broll/download_envato.py "https://app.envato.com/search/stock-video/b011fb41-9083-4a99-a4ea-a188a36e37d5?itemType=stock-video" --dir "$S/assets/vid" --name BR-2-trading-screens-src > "$S/_previews/envato/dl-BR-2.log" 2>&1
ffmpeg -y -ss 2.0 -to 6.0 -i "$S/assets/vid/BR-2-trading-screens-src.<ext>" -vf "scale=-2:1080:flags=lanczos" -c:v libx264 -preset slow -crf 18 -pix_fmt yuv420p -an -movflags +faststart "$S/assets/vid/BR-2-trading-screens.mp4"
# then QA-open assets/vid/BR-2-trading-screens.mp4 (first/mid/last frames + motion + no audio stream) and send BR-2-trading-screens-src.<ext> to the Recycle Bin

# BR-3
python -u video-creation/skills/envato-broll/download_envato.py "https://app.envato.com/search/stock-video/c28feeb4-71eb-4a1d-b6d8-6ae2c93663c1?itemType=stock-video" --dir "$S/assets/vid" --name BR-3-payment-sent-phone-src > "$S/_previews/envato/dl-BR-3.log" 2>&1
ffmpeg -y -ss 0.0 -to 5.0 -i "$S/assets/vid/BR-3-payment-sent-phone-src.<ext>" -vf "scale=-2:1080:flags=lanczos" -c:v libx264 -preset slow -crf 18 -pix_fmt yuv420p -an -movflags +faststart "$S/assets/vid/BR-3-payment-sent-phone.mp4"
# then QA-open assets/vid/BR-3-payment-sent-phone.mp4 (first/mid/last frames + motion + no audio stream) and send BR-3-payment-sent-phone-src.<ext> to the Recycle Bin

# BR-4
python -u video-creation/skills/envato-broll/download_envato.py "https://app.envato.com/search/stock-video/2b0bb976-1e42-41aa-8115-c3945bc1dbf8?itemType=stock-video" --dir "$S/assets/vid" --name BR-4-london-thames-night-src > "$S/_previews/envato/dl-BR-4.log" 2>&1
ffmpeg -y -ss 2.0 -to 7.4 -i "$S/assets/vid/BR-4-london-thames-night-src.<ext>" -vf "scale=-2:1080:flags=lanczos" -c:v libx264 -preset slow -crf 18 -pix_fmt yuv420p -an -movflags +faststart "$S/assets/vid/BR-4-london-thames-night.mp4"
# then QA-open assets/vid/BR-4-london-thames-night.mp4 (first/mid/last frames + motion + no audio stream) and send BR-4-london-thames-night-src.<ext> to the Recycle Bin

# BR-5
python -u video-creation/skills/envato-broll/download_envato.py "https://app.envato.com/search/stock-video/a6678ae3-fe62-4d52-b2cf-1657da334bea?itemType=stock-video" --dir "$S/assets/vid" --name BR-5-poker-chips-push-src > "$S/_previews/envato/dl-BR-5.log" 2>&1
ffmpeg -y -ss 1.4 -to 7.35 -i "$S/assets/vid/BR-5-poker-chips-push-src.<ext>" -vf "scale=-2:1080:flags=lanczos" -c:v libx264 -preset slow -crf 18 -pix_fmt yuv420p -an -movflags +faststart "$S/assets/vid/BR-5-poker-chips-push.mp4"
# then QA-open assets/vid/BR-5-poker-chips-push.mp4 (first/mid/last frames + motion + no audio stream) and send BR-5-poker-chips-push-src.<ext> to the Recycle Bin

# BR-6
python -u video-creation/skills/envato-broll/download_envato.py "https://app.envato.com/search/stock-video/d48454b8-a892-4729-b775-e4c4d575f71e?itemType=stock-video" --dir "$S/assets/vid" --name BR-6-server-corridor-dolly-src > "$S/_previews/envato/dl-BR-6.log" 2>&1
ffmpeg -y -ss 2.0 -to 6.7 -i "$S/assets/vid/BR-6-server-corridor-dolly-src.<ext>" -vf "scale=-2:1080:flags=lanczos" -c:v libx264 -preset slow -crf 18 -pix_fmt yuv420p -an -movflags +faststart "$S/assets/vid/BR-6-server-corridor-dolly.mp4"
# then QA-open assets/vid/BR-6-server-corridor-dolly.mp4 (first/mid/last frames + motion + no audio stream) and send BR-6-server-corridor-dolly-src.<ext> to the Recycle Bin

# BR-7
python -u video-creation/skills/envato-broll/download_envato.py "https://app.envato.com/search/stock-video/eb8ed449-f4a1-4f3f-ac51-0c32d3b0779a?itemType=stock-video" --dir "$S/assets/vid" --name BR-7-cranes-night-timelapse-src > "$S/_previews/envato/dl-BR-7.log" 2>&1
ffmpeg -y -ss 2.0 -to 7.85 -i "$S/assets/vid/BR-7-cranes-night-timelapse-src.<ext>" -vf "scale=-2:1080:flags=lanczos" -c:v libx264 -preset slow -crf 18 -pix_fmt yuv420p -an -movflags +faststart "$S/assets/vid/BR-7-cranes-night-timelapse.mp4"
# then QA-open assets/vid/BR-7-cranes-night-timelapse.mp4 (first/mid/last frames + motion + no audio stream) and send BR-7-cranes-night-timelapse-src.<ext> to the Recycle Bin

# BR-8
python -u video-creation/skills/envato-broll/download_envato.py "https://app.envato.com/search/stock-video/e4819a51-fb52-4000-81c0-e72f8b25699e?itemType=stock-video" --dir "$S/assets/vid" --name BR-8-crowd-clapping-src > "$S/_previews/envato/dl-BR-8.log" 2>&1
ffmpeg -y -ss 5.0 -to 10.35 -i "$S/assets/vid/BR-8-crowd-clapping-src.<ext>" -vf "scale=-2:1080:flags=lanczos" -c:v libx264 -preset slow -crf 18 -pix_fmt yuv420p -an -movflags +faststart "$S/assets/vid/BR-8-crowd-clapping.mp4"
# then QA-open assets/vid/BR-8-crowd-clapping.mp4 (first/mid/last frames + motion + no audio stream) and send BR-8-crowd-clapping-src.<ext> to the Recycle Bin

```

If a download arrives as `.zip`, extract it to a per-clip subfolder first and trim the `Main files` RGB mp4. The trim window is on the preview timeline; confirm the licensed file has the same length before trimming (previews matched the listed durations).
