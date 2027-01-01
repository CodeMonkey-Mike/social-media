# The face circle: the clip inside it follows his face

Mike, 2027-01-01: "I would like to have the face circle effect do that going forward on a normal basis, just to follow my face
like in Quantum." So every `[FACE CIRCLE]`, on every channel and track, plays a clip where the picture moves with him: when he
leans, his face stays near the middle and the background slides behind him. A fixed crop of the webcam, where he drifts from
side to side inside the circle, is no longer used.

The look (440 px, bottom right, the ring, the pop) is `rl-face-circle` in `video-creation/assets/effects/library.json`.

## Use it
On the FINAL spine, after the cues are written and before the circle is drawn (in a longform-edited video: the spine from before
the blackout, which paints his face black on a cover line):

    # a scripted presentation: every [FACE CIRCLE] in the cues; --cam = where his webcam is in the recording
    python video-creation/skills/face-circle/face_circle.py "<final spine>.mp4" --cues "<project>/overlays/cues.json" --cam 1372,400,548,680
    # any other video: the stretches by hand; no --cam when he fills the frame
    python video-creation/skills/face-circle/face_circle.py "<spine>.mp4" --window 1241.73-1251.79 --out "<project>/assets/face-circles"

- It writes `face-circle-<n>.mp4` (740 x 740, 30 fps, no sound) and `face-circles.json` into `<project>/assets/face-circles/`.
- **In the composition:** frame N of a clip is the spine's frame `start_frame` + N. Draw it at the circle's full size, no crop and
  no offset: the following is in the clip. Lips stay on the voice only if that frame sum is kept.
- **Look at it** before it is drawn: his furthest lean, both edges, every clip.
- The spine or the cues changed? Run it again. `cover_runs.py` fails while a circle has no clip at its times.
- For the robot lab behind him, the lab is put in first and the circle is cut from that picture.

## How it follows
Google's face landmarker finds his face on every frame (it runs on this machine; its model is fetched once into
`video-creation/cache/mediapipe/`). The square follows a smoothed face (0.6 s, quantum's number), so a word or a nod still moves
him a little and the picture never shakes. His face is 46% of the circle's width.

**The edge of a webcam panel.** In a screen share his webcam is a narrow panel, so at a far lean the square runs out of picture.
It may go 3% past the edge (mirrored); at 12% his curls showed twice (feature-map, 2027-01-01). Past that it eases to a stop
and he drifts a little. Measured on feature-map's four circles: 23 to 39% of the circle with a fixed crop, 10 to 21% following.

## What it checks
`FACE-CIRCLE FAIL` when no face is found in over 10% of the frames (the wrong `--cam`, or he left), when the circle's edge would cut
his face, or when the video ends before his last word. Tests: `test_face_circle.py`.
