"""bearmarkets_study.py: the numbers of the Bear Markets study, as the five rows use them: which shakes, the mirror punch's
keyframes, and the pumpkin plate's timing and placement. Where each was read is said in _build-bearmarkets-rows.py, which
these were cut from (order D3-2)."""
from transition_types import PunchParams

# ---------------------------------------------------------------- shakes
SHAKES = {   # n -> (Swiftly preset, Bear Markets holds on the face)
    "2x": ("Motion Shake Optics - 2x", "5.4 s at 0:23.8 and 2.7 s at 0:47.8"),
    "3x": ("Motion Shake Optics - 3x", "3.3 s at 1:01.4"),
}
SHAKE_DEMO_S = 6.0          # the rows' durationSeconds = the demo / default hold (>= Bear Markets' longest, 5.4 s)
LENS_PX_PER_K = 5.4         # MotionShake lens: displacement px = k * 5.4 * nx * r (lensMap.ts LENS_SCALE_PER_K * A/255)

# ---------------------------------------------------------------- mirror punch (Finzar "Nice Camera Shake")
# Keyframes as in the preset (.prfpset) and the Bear Markets instance (V2 54.300, fx dump), t = s after the cut,
# AE speed (iv/ov, units per second) + influence (ii/oi). Scale/Skew land at 0.3333 s, Position at 0.4167 s.
PUNCH_PARAMS: PunchParams = {
    "cut": 0.5,
    "innerScale": 33.333333,      # source 33.4 % (mirror lines at 1/3, 2/3); 1/3 so the 300 % rest pose is exact
    "scale": [
        {"t": 0, "v": 100, "ov": -227.272727, "oi": 0.0001},
        {"t": 0.333333, "v": 300, "iv": 5.827505, "ii": 1},
    ],
    "skew": [
        {"t": 0, "v": 10, "ov": -53.702493, "oi": 0.0001},
        {"t": 0.333333, "v": 0, "iv": -1.568856, "ii": 1},
    ],
    "skewAxis": 135,
    "posY": [
        {"t": 0, "v": 0.481481, "ov": 0, "oi": 0.769326},
        {"t": 0.083333, "v": 0.574074, "iv": 0, "ii": 0.488475, "ov": 0, "oi": 0.541135},
        {"t": 0.15, "v": 0.462963, "iv": 0, "ii": 0.634752, "ov": 0, "oi": 0.509929},
        {"t": 0.233333, "v": 0.485566, "iv": 0, "ii": 0.489362, "ov": 0, "oi": 0.335562},
        {"t": 0.416667, "v": 0.5, "iv": 0, "ii": 1},
    ],
    "shutter": 360,
    "shutterPhase": 0,
    "samples": 16,
}
PUNCH_WIN_S = 0.8667        # 26 frames @30: 13 untouched outgoing + 13 punch frames (>= the 0.417 s punch)

# ---------------------------------------------------------------- pumpkin (Bear Markets V3 76.433-85.600 + 1 s handle)
PUMPKIN_FRAMES = 306                     # 0..305 at 30 fps = the Bear Markets span (0-10.167 s) + 1 frame
PUMPKIN_FADE_IN = 1.0                    # Cross Dissolve from nothing, 76.433-77.433
PUMPKIN_SWAP_S = 9.1667                  # the clip's end in Bear Markets (85.600) = where the next scene came in
PUMPKIN_FADE_OUT = 1.0                   # Cross Dissolve into the next scene on the clip's handle frames
PUMPKIN_WIN_S = 10.1667                  # 305 frames @30
PUMPKIN_SCALE = 1.13                     # Scale 113 %, Position (960, 555) px at 1080p
PUMPKIN_DY = 15
