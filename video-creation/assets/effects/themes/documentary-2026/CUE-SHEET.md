# documentary-2026 · CUE-SHEET: the test scene, second by second

_Theme `documentary-2026` ("Documentary") of the effects library (`../../library.json`). Times are the clip's own seconds
(`_source/robinhood-511/robinhood-511.mp4`, 27 s). The words were never recorded: they only set the timing._

| Time | The narrator's words | On screen | Sound | Device |
|---|---|---|---|---|
| 0:00-0:06.2 | January 28th, 2021. It's 5:11 in the morning, and most of America is still asleep. | out of black, close on an alarm clock; the camera backs off and the time stands huge between the clock and the window | the music starts, almost silent | `dc-depth-stage`, `dc-type-in-the-scene` |
| 0:05.8-0:07.2 | | down through the table into an office at night | whoosh, peak 6.45 | `dc-sink-through-the-floor` |
| 0:07.2-0:09.2 | Then, at Robinhood, an automated notice comes in. | a screen flickers on in front of a man; the notice rises | flicker 7.2, ding 7.64 | `dc-screen-wakes-up` |
| 0:08.9-0:10.1 | It's from the clearinghouse: | into the screen until all is white, out onto a building | whoosh, peak 9.5; impact 9.95 | `dc-into-the-light` |
| 0:09.9-0:13.6 | the company that makes sure nearly every stock trade in the country gets paid for. | the building between a buyer and a seller, notes crossing | two soft impacts, 11.0 and 11.3 | `dc-who-stands-between` |
| 0:13.5-0:14.7 | | blue turns red; the camera dives at the building | whoosh, peak 14.45 | `dc-colour-turn` |
| 0:14.9-0:18.3 | And Robinhood is short, by three billion dollars. | a man from behind, the number climbing; the hit at 16.9; notes fall | riser to 16.7, 0.2 s of near silence, the music's hit + impact + braam at 16.9 | `dc-number-hit` |
| 0:18.4-0:19.3 | | through the hole of a 0 | whoosh, peak 19.15 | `dc-through-the-zero` |
| 0:19.3-0:26.4 | The stock market opens in 4 hours and 19 minutes. | a huge clock over the street runs from 5:11 to 9:30; the countdown | ticks, impact 21.05, stamp 23.12 | `dc-clock-runs` |
| 0:26.4-0:27 | | black | one last tick | |

## The music

`tesseract` (Cody Martin, YouTube code in the music catalog), played from 6.82 s of the file so that its one big hit
(23.72 s) lands at 16.9. Everything before the number is timed backwards from there.

## Make the clip again

`_source/robinhood-511/recipe.zip` holds the 15 picture prompts, the pictures as made, the script that cuts them into
layers, the sound script, and `SCENE.md` (the words and where the facts come from). The picture:
`src/effects/documentary/demo.tsx` in the Remotion repo, with `_source/robinhood-511/pub/` as its public folder:
`npx remotion bundle src/effects/documentary/demoEntry.tsx --public-dir <that folder>`.
