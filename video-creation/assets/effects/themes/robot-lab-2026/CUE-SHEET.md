# robot-lab-2026 · CUE-SHEET: where the robot lab and the circle play

_Theme `robot-lab-2026` ("Robot lab") of the effects library (`../../library.json`). Times are the finished videos' own
clocks. How it is made: `video-creation/longform-edited/skills/comp-build/face-bg-swap.reference.md`, "The wall route"._

| Video | Time | Light | What is on screen | Device |
|---|---|---|---|---|
| kitchen | 0:00-0:03, 0:07-0:12, 0:14-0:20, 0:25-0:31 | amber | full-screen face, the hook | `rl-lab-behind-him` |
| quantum | 0:00-0:13.9, 1:01.7-1:05.7 | bluish | full-screen face, the hook | `rl-lab-behind-him` |
| quantum | 21:15-21:25 | bluish | the circle, lower right, over the "When does the machine arrive?" chart | `rl-face-circle` |
| chatgpt-recommends | 0:08.3-0:15.8 | bluish | slide on the left, his webcam panel lower right | `rl-lab-in-the-panel` |

A full-screen scene from a blurry camera was tried on chatgpt-recommends and rejected by Mike (2026-12-27): the repaired eyes
looked wrong. It was covered instead.

kitchen and quantum have more face scenes later on; these are the ones kept as examples.

## The three lights

| File in `graphics/` | Look | Used in |
|---|---|---|
| `lab-amber-blue.png` | **bluish**: blue from the left, one white strip, one amber | quantum, chatgpt-recommends |
| `lab-blue-white.png` | all cool, white and blue | not used yet |
| `lab-amber.png` | warm amber | kitchen |

## What to keep in `_source/` (git-ignored)

The example cuts, `circle-face-office.mp4` (the finished circle clip) and `recipe/robot-lab-recipe.zip`: the scripts of
quantum (`quantum/`) and chatgpt-recommends (`chatgpt-recommends/`). They carry each video's own times and outlines, so a new
video copies them into its own work folder and changes those.
