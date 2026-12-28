"""Pins of _build-bearmarkets-rows.py's five library rows: each row, whole, as the text library.json gets, for fixed
made-up measurements (order D3-2). A row's texts are what a picker reads to choose a transition, so every word and every
rounded number counts.

Run: python -m pytest -q -p no:cacheprovider video-creation/assets/transitions/test_bearmarkets_rows.py
"""
from typing import Any

import pytest

from fake_bearmarkets import B

SHAKES: dict[str, dict[str, Any]] = {
    "2x": {"n": "2x", "keys": 1500, "dur": 59.96, "lensK": 2.0, "kb": 71.0, "tx": 123.6, "ty": 56.4, "rot": 3.14,
           "scale": 1.0723, "edge_margin": 17.6, "edge_t": 12.0},
    "3x": {"n": "3x", "keys": 1500, "dur": 59.5, "lensK": 3.25, "kb": 72.0, "tx": 201.4, "ty": 98.7, "rot": 4.86,
           "scale": 1.1468, "edge_margin": 8.2, "edge_t": 40.0},
}
PUMPKIN: dict[str, Any] = {"cut": 0.9038, "cov_19": 0.4567, "cov_swap": 0.9912, "flash_vs_cut_s": 4.07,
                           "start_vs_cut_s": -5.1}
SCARY_6: dict[str, Any] = {
    "id": "scary-6", "engine": "StingerPlate", "durationSeconds": 1.24,
    "params": {"plate": "transitions/lib/scary/scary-6.mp4", "plateFps": 25, "cut": 0.4583, "blend": "screen",
               "visible": [2, 24]},
    "sfx": "transitions/lib/sfx-scary-6.mp3",
}

SHAKE_2X = """\
{
  "id": "motion-shake-optics-2x-long",
  "category": "MOTION",
  "variant": "Shake Optics",
  "intensity": "2x long",
  "label": "Motion · Shake Optics · 2x long",
  "engine": "MotionShake",
  "kind": "geometric",
  "fidelity": "approximate",
  "durationSeconds": 6,
  "params": {
    "mode": "corner",
    "track": "transitions/lib/shake/motion-shake-optics-2x-60s.json",
    "trackStart": 0,
    "trackSeconds": 59.96,
    "lensK": 2
  },
  "sfx": null,
  "demoSameScene": true,
  "used_in": [],
  "meta": {
    "aspectRatios": [
      "16:9"
    ],
    "resolution": "1920x1080",
    "family": "Motion Shake Optics",
    "engineFile": "remotion/src/transitions/engines/MotionShake.tsx",
    "description": "Projective camera shake through a slight barrel lens (curvature 2) over ONE scene, intensity 2x, running the WHOLE baked 60 s handheld master (the 2 s row motion-shake-optics-2x stops at 2.08 s and freezes): a slow floaty sway with perspective breathing, never a jitter, up to 124 px side to side, 56 px up and down and 3.1 deg of roll over the full master. The corner pin's 7.2 % overscan plus the lens bulge keep every edge covered for all 60 s (checked key by key, tightest 18 px). It starts dead on the shot's first frame and stops dead on its last, no ease. Bear Markets held it on Mike's seated face 5.4 s at 0:23.8 and 2.7 s at 0:47.8, right after a montage / photo cut-away.",
    "energy": "medium",
    "durationSeconds": 6,
    "hasSound": false,
    "fidelity": "approximate",
    "tags": [
      "motion",
      "shake",
      "handheld",
      "shake-optics",
      "2x",
      "long",
      "face",
      "sway",
      "unsettling",
      "horror",
      "bear-markets"
    ],
    "useWhen": "A FACE hold that should feel unsettled (tension / horror register, the Bear Markets look): the shake wraps the whole face shot, typically 2.5 to 6 s, any hold up to 59.96 s (params.trackSeconds). Not a cut: no A/B swap, no SFX. Mount the engine for the shot (<Sequence from={shotStart} durationInFrames={hold}>; its clock IS the master time, so no ping-pong) with the face as outClip: hard on at the shot's first frame (Bear Markets hid that start under a Glass Blocks split), hard off at its last. durationSeconds (6 s) is only the demo / default hold. Copy lib/shake/motion-shake-optics-2x-60s.json into the project's public dir (lint_transition_assets.py checks it). params.trackStart offsets into the master (default 0, as the source) to vary repeated holds."
  }
}"""

SHAKE_3X = """\
{
  "id": "motion-shake-optics-3x-long",
  "category": "MOTION",
  "variant": "Shake Optics",
  "intensity": "3x long",
  "label": "Motion · Shake Optics · 3x long",
  "engine": "MotionShake",
  "kind": "geometric",
  "fidelity": "approximate",
  "durationSeconds": 6,
  "params": {
    "mode": "corner",
    "track": "transitions/lib/shake/motion-shake-optics-3x-60s.json",
    "trackStart": 0,
    "trackSeconds": 59.5,
    "lensK": 3.25
  },
  "sfx": null,
  "demoSameScene": true,
  "used_in": [],
  "meta": {
    "aspectRatios": [
      "16:9"
    ],
    "resolution": "1920x1080",
    "family": "Motion Shake Optics",
    "engineFile": "remotion/src/transitions/engines/MotionShake.tsx",
    "description": "Projective camera shake through a slight barrel lens (curvature 3.25) over ONE scene, intensity 3x, running the WHOLE baked 60 s handheld master (the 2 s row motion-shake-optics-3x stops at 2.08 s and freezes): a slow floaty sway with perspective breathing, never a jitter, up to 201 px side to side, 99 px up and down and 4.9 deg of roll over the full master. The corner pin's 14.7 % overscan plus the lens bulge keep every edge covered for all 60 s (checked key by key, tightest 8 px). It starts dead on the shot's first frame and stops dead on its last, no ease. Bear Markets held it on Mike's seated face 3.3 s at 1:01.4, right after a montage / photo cut-away.",
    "energy": "medium",
    "durationSeconds": 6,
    "hasSound": false,
    "fidelity": "approximate",
    "tags": [
      "motion",
      "shake",
      "handheld",
      "shake-optics",
      "3x",
      "long",
      "face",
      "sway",
      "unsettling",
      "horror",
      "bear-markets"
    ],
    "useWhen": "A FACE hold that should feel unsettled (tension / horror register, the Bear Markets look): the shake wraps the whole face shot, typically 2.5 to 6 s, any hold up to 59.5 s (params.trackSeconds). Not a cut: no A/B swap, no SFX. Mount the engine for the shot (<Sequence from={shotStart} durationInFrames={hold}>; its clock IS the master time, so no ping-pong) with the face as outClip: hard on at the shot's first frame (Bear Markets hid that start under a Glass Blocks split), hard off at its last. durationSeconds (6 s) is only the demo / default hold. Copy lib/shake/motion-shake-optics-3x-60s.json into the project's public dir (lint_transition_assets.py checks it). params.trackStart offsets into the master (default 0, as the source) to vary repeated holds."
  }
}"""

PUNCH = """\
{
  "id": "zoom-mirror-punch-in",
  "category": "ZOOM",
  "variant": "Mirror Punch",
  "intensity": "In",
  "label": "Zoom · Mirror Punch · In",
  "engine": "MirrorZoomPunch",
  "kind": "geometric",
  "fidelity": "near-1:1",
  "durationSeconds": 0.8667,
  "params": {
    "cut": 0.5,
    "innerScale": 33.333333,
    "scale": [
      {
        "t": 0,
        "v": 100,
        "ov": -227.272727,
        "oi": 0.0001
      },
      {
        "t": 0.333333,
        "v": 300,
        "iv": 5.827505,
        "ii": 1
      }
    ],
    "skew": [
      {
        "t": 0,
        "v": 10,
        "ov": -53.702493,
        "oi": 0.0001
      },
      {
        "t": 0.333333,
        "v": 0,
        "iv": -1.568856,
        "ii": 1
      }
    ],
    "skewAxis": 135,
    "posY": [
      {
        "t": 0,
        "v": 0.481481,
        "ov": 0,
        "oi": 0.769326
      },
      {
        "t": 0.083333,
        "v": 0.574074,
        "iv": 0,
        "ii": 0.488475,
        "ov": 0,
        "oi": 0.541135
      },
      {
        "t": 0.15,
        "v": 0.462963,
        "iv": 0,
        "ii": 0.634752,
        "ov": 0,
        "oi": 0.509929
      },
      {
        "t": 0.233333,
        "v": 0.485566,
        "iv": 0,
        "ii": 0.489362,
        "ov": 0,
        "oi": 0.335562
      },
      {
        "t": 0.416667,
        "v": 0.5,
        "iv": 0,
        "ii": 1
      }
    ],
    "shutter": 360,
    "shutterPhase": 0,
    "samples": 16
  },
  "sfx": null,
  "used_in": [],
  "meta": {
    "aspectRatios": [
      "16:9"
    ],
    "resolution": "1920x1080",
    "family": "Zoom Mirror Punch",
    "engineFile": "remotion/src/transitions/engines/MirrorZoomPunch.tsx",
    "description": "Mirror zoom punch on a cut TO the face (Finzar 'Nice Camera Shake' preset): the incoming shot lands as a 3x3 mirror-tiled kaleidoscope grid (a 1/3-size copy in the centre, true mirror copies around it), skewed 10 deg on the 135 deg diagonal and lifted 20 px, then slams to full frame (100 -> 300 %, a launch-fast long-landing ease, 0.333 s) while the skew settles to 0 and a vertical bounce (+80 / -40 / -16 px) settles by 0.417 s, all under a 360 deg motion-blur smear. The outgoing shot is untouched: a hard cut into the punch.",
    "energy": "high",
    "durationSeconds": 0.8667,
    "hasSound": false,
    "fidelity": "near-1:1",
    "tags": [
      "zoom",
      "punch",
      "mirror",
      "kaleidoscope",
      "tile",
      "skew",
      "bounce",
      "face",
      "cut-in",
      "motion-blur",
      "finzar",
      "bear-markets"
    ],
    "useWhen": "A cover (b-roll / still) -> FACE cut-in with impact, as Bear Markets did at 0:54.3 (masked-man b-roll -> Mike): role face-cut. The window is centred on the cut: the outgoing shot plays untouched for 0.43 s, the face appears EXACTLY on the TransitionClip cut frame and punches for 0.42 s. A deliberate accent: a few per video, never on every face cut, never on a text container, chart or card. No SFX (none in the source); pair a catalog impact only if the plan wants one. Over live video the engine draws the face 9 times per motion-blur sample (16) for the 13 punch frames: heavier than a still, fine for one beat."
  }
}"""

PUMPKIN_FIRE = """\
{
  "id": "scary-pumpkin-fire",
  "category": "SCARY",
  "variant": "Fire Plate",
  "intensity": "pumpkin",
  "label": "Scary · Fire Plate · Pumpkin",
  "engine": "AlphaPlate",
  "kind": "footage",
  "fidelity": "near-1:1",
  "durationSeconds": 10.1667,
  "params": {
    "plate": "transitions/lib/scary/scary-pumpkin-fire.webm",
    "plateFps": 30,
    "cut": 0.9038,
    "fadeIn": 1,
    "fadeOut": 1,
    "opacity": 1,
    "scale": 1.13,
    "offsetX": 0,
    "offsetY": 15
  },
  "sfx": null,
  "used_in": [],
  "meta": {
    "aspectRatios": [
      "16:9"
    ],
    "resolution": "1920x1080",
    "family": "Scary Fire Plate",
    "engineFile": "remotion/src/transitions/engines/AlphaPlate.tsx",
    "description": "Horror act-break plate (pumpkin): real transparent footage of a carved jack-o-lantern whose face glows, then bursts into fire (from +0.7 s) that spreads over the frame (46 % opaque at +1.9 s, 99 % at the swap), laid over the cut at 113 % (y +15 px) after a 1.0 s dissolve in from nothing. The scene underneath keeps playing around the pumpkin until the fire takes the frame; the A->B swap hides in the fire at +9.1667 s, then the plate dissolves away over the incoming scene in 1.0 s. The source has NO sound.",
    "energy": "high",
    "durationSeconds": 10.1667,
    "hasSound": false,
    "fidelity": "near-1:1",
    "tags": [
      "scary",
      "halloween",
      "horror",
      "pumpkin",
      "fire-orange",
      "fire",
      "alpha",
      "plate",
      "act-break",
      "chapter-break",
      "bear-markets"
    ],
    "useWhen": "Halloween / horror register ONLY: the ACT BREAK into a new chapter, once per video (Bear Markets ran it into its 1929-crash chapter at 1:16.4 while Mike kept talking under it). It is LONG (10.1667 s): it fades in over the end of the outgoing chapter (the VO keeps running) and the chapter change happens at its fade-out, +4.07 s from the TransitionClip cut frame (the plate starts -5.10 s from it): pass cutFrame = chapter change -4.07 s, or mount it in its own Sequence starting 9.1667 s before the change. Role scene-cut, bucket = the cut's own (face when it starts over Mike); never a card, container, chart or clip insert. Subject pumpkin (one subject per video: it pairs with scary-6 / scary-6-normal75). No sound in the source (sfx null): pair a catalog fire whoosh or impact in the plan if wanted."
  }
}"""

NORMAL_75 = """\
{
  "id": "scary-6-normal75",
  "category": "SCARY",
  "variant": "Stinger",
  "intensity": "6 normal75",
  "label": "Scary · Stinger · 6 normal 75",
  "engine": "StingerPlate",
  "kind": "footage",
  "fidelity": "approximate",
  "durationSeconds": 1.24,
  "params": {
    "plate": "transitions/lib/scary/scary-6.mp4",
    "plateFps": 25,
    "cut": 0.4583,
    "blend": "normal",
    "opacity": 0.6,
    "visible": [
      2,
      24
    ]
  },
  "sfx": "transitions/lib/sfx-scary-6.mp3",
  "used_in": [],
  "meta": {
    "aspectRatios": [
      "16:9"
    ],
    "resolution": "1920x1080",
    "family": "Scary Stinger",
    "engineFile": "remotion/src/transitions/engines/StingerPlate.tsx",
    "description": "The Bear Markets look of scary-6 (pumpkin): the same carved jack-o-lantern stinger plate and baked sound, laid over the cut with a NORMAL blend at 60 % (the gamma-space stand-in for Premiere's linear-light Normal 75 %): the plate's black head and tail DIM the footage for the whole 1.24 s, the grey grin rushes in over it, the white flash blows the frame out with the scene still faintly showing through. The swap sits in the white-out at 0.57 s.",
    "energy": "high",
    "durationSeconds": 1.24,
    "hasSound": true,
    "fidelity": "approximate",
    "tags": [
      "scary",
      "halloween",
      "horror",
      "pumpkin",
      "fire-orange",
      "grey",
      "jump-scare",
      "stinger",
      "flash",
      "normal-blend",
      "dim",
      "bear-markets"
    ],
    "useWhen": "Halloween / horror register ONLY. Pick it over scary-6 (screen, the face haunts the footage) when the footage should DARKEN under the stinger: a FACE-TO-FACE cut (same speaker, new set) on a held punch-in, exactly Bear Markets 1:44.6 (Mike zoomed 100 -> 200 % first by the effects theme's hw-zoom-punch, then this over the cut). The scene stays about 40 % visible through the flash, so a cover cut whose change must vanish wants scary-6. Same timing as scary-6: the flash fires -0.07 s from the TransitionClip cut frame; the baked sound starts at the window start (the post-mix puts it at tc - duration_s / 2, so duration_s must equal durationSeconds). One subject per video (pumpkin)."
  }
}"""


@pytest.mark.parametrize(("n", "text"), [("2x", SHAKE_2X), ("3x", SHAKE_3X)])
def test_a_long_shake_row(n: str, text: str) -> None:
    assert B.js_dump(B.shake_row(SHAKES[n], n)) == text


def test_the_mirror_punch_row() -> None:
    assert B.js_dump(B.punch_row()) == PUNCH


def test_the_pumpkin_row() -> None:
    assert B.js_dump(B.pumpkin_row(PUMPKIN)) == PUMPKIN_FIRE


def test_the_normal_blend_scary_6_row() -> None:
    assert B.js_dump(B.normal75_row(SCARY_6)) == NORMAL_75


@pytest.mark.parametrize(("seconds", "cut", "flash_at", "from_cut"), [
    (1.24, 0.5, "0.60 s", "-0.03 s"),    # 37 frames: 18/36 is the cut itself, so frame 18 swaps
    (0.75, 0.5, "0.37 s", "-0.03 s"),    # 22.5 frames make 23, a half goes up, and frame 11 of 0..22 swaps
    (1.24, 0.9, "1.10 s", "+0.47 s"),
])
def test_scary_6_s_flash_is_timed_on_the_30_fps_grid(seconds: float, cut: float, flash_at: str, from_cut: str) -> None:
    """TransitionClip puts half the window, rounded up, before the cut frame: 18.5 of 37 frames make 19."""
    params = SCARY_6["params"] | {"cut": cut}
    meta = B.normal75_row(SCARY_6 | {"durationSeconds": seconds, "params": params})["meta"]
    assert f"The swap sits in the white-out at {flash_at}." in meta["description"]
    assert f"the flash fires {from_cut} from the TransitionClip cut frame" in meta["useWhen"]


def test_a_scary_6_with_no_visible_span_hands_on_none() -> None:
    params = {k: v for k, v in SCARY_6["params"].items() if k != "visible"}
    row = B.normal75_row(SCARY_6 | {"params": params})
    assert row["params"] == {"plate": "transitions/lib/scary/scary-6.mp4", "plateFps": 25, "cut": 0.4583,
                             "blend": "normal", "opacity": 0.6, "visible": None}
