"""bearmarkets_rows.py: builds the five Bear Markets rows of library.json, each from what was measured of its asset. Cut
from _build-bearmarkets-rows.py (order D3-2), whose docstring says where each row's look comes from."""
from bearmarkets_study import (PUMPKIN_DY, PUMPKIN_FADE_IN, PUMPKIN_FADE_OUT, PUMPKIN_SCALE, PUMPKIN_SWAP_S, PUMPKIN_WIN_S,
                               PUNCH_PARAMS, PUNCH_WIN_S, SHAKE_DEMO_S, SHAKES)
from comp_grid import COMP_FPS, js_round
from transition_types import BuiltRow, ParsedRow, PumpkinMeasure, ShakeMeasure


def shake_row(m: ShakeMeasure, n: str) -> BuiltRow:
    _, used = SHAKES[n]
    return {
        "id": f"motion-shake-optics-{n}-long",
        "category": "MOTION",
        "variant": "Shake Optics",
        "intensity": f"{n} long",
        "label": f"Motion · Shake Optics · {n} long",
        "engine": "MotionShake",
        "kind": "geometric",
        "fidelity": "approximate",
        "durationSeconds": SHAKE_DEMO_S,
        "params": {
            "mode": "corner",
            "track": f"transitions/lib/shake/motion-shake-optics-{n}-60s.json",
            "trackStart": 0,
            "trackSeconds": m["dur"],
            "lensK": m["lensK"],
        },
        "sfx": None,
        "demoSameScene": True,
        "used_in": [],
        "meta": {
            "aspectRatios": ["16:9"],
            "resolution": "1920x1080",
            "family": "Motion Shake Optics",
            "engineFile": "remotion/src/transitions/engines/MotionShake.tsx",
            "description": (f"Projective camera shake through a slight barrel lens (curvature {m['lensK']:g}) over ONE "
                            f"scene, intensity {n}, running the WHOLE baked 60 s handheld master (the 2 s row "
                            f"motion-shake-optics-{n} stops at 2.08 s and freezes): a slow floaty sway with perspective "
                            f"breathing, never a jitter, up to {m['tx']:.0f} px side to side, {m['ty']:.0f} px up and "
                            f"down and {m['rot']:.1f} deg of roll over the full master. The corner pin's "
                            f"{(m['scale'] - 1) * 100:.1f} % overscan plus the lens bulge keep every edge covered for "
                            f"all 60 s (checked key by key, tightest {m['edge_margin']:.0f} px). It starts dead on "
                            f"the shot's first frame and stops dead on its last, no ease. Bear Markets held it on "
                            f"Mike's seated face {used}, right after a montage / photo cut-away."),
            "energy": "medium",
            "durationSeconds": SHAKE_DEMO_S,
            "hasSound": False,
            "fidelity": "approximate",
            "tags": ["motion", "shake", "handheld", "shake-optics", n, "long", "face", "sway", "unsettling",
                     "horror", "bear-markets"],
            "useWhen": (f"A FACE hold that should feel unsettled (tension / horror register, the Bear Markets look): "
                        f"the shake wraps the whole face shot, typically 2.5 to 6 s, any hold up to "
                        f"{m['dur']:g} s (params.trackSeconds). Not a cut: no A/B swap, no SFX. Mount the engine "
                        f"for the shot (<Sequence from={{shotStart}} durationInFrames={{hold}}>; its clock IS the "
                        f"master time, so no ping-pong) with the face as outClip: hard on at the shot's first frame "
                        f"(Bear Markets hid that start under a Glass Blocks split), hard off at its last. "
                        f"durationSeconds ({SHAKE_DEMO_S:g} s) is only the demo / default hold. Copy "
                        f"lib/shake/motion-shake-optics-{n}-60s.json into the project's public dir "
                        f"(lint_transition_assets.py checks it). params.trackStart offsets into the master "
                        f"(default 0, as the source) to vary repeated holds."),
        },
    }


def punch_row() -> BuiltRow:
    return {
        "id": "zoom-mirror-punch-in",
        "category": "ZOOM",
        "variant": "Mirror Punch",
        "intensity": "In",
        "label": "Zoom · Mirror Punch · In",
        "engine": "MirrorZoomPunch",
        "kind": "geometric",
        "fidelity": "near-1:1",
        "durationSeconds": PUNCH_WIN_S,
        "params": PUNCH_PARAMS,
        "sfx": None,
        "used_in": [],
        "meta": {
            "aspectRatios": ["16:9"],
            "resolution": "1920x1080",
            "family": "Zoom Mirror Punch",
            "engineFile": "remotion/src/transitions/engines/MirrorZoomPunch.tsx",
            "description": ("Mirror zoom punch on a cut TO the face (Finzar 'Nice Camera Shake' preset): the incoming "
                            "shot lands as a 3x3 mirror-tiled kaleidoscope grid (a 1/3-size copy in the centre, true "
                            "mirror copies around it), skewed 10 deg on the 135 deg diagonal and lifted 20 px, then "
                            "slams to full frame (100 -> 300 %, a launch-fast long-landing ease, 0.333 s) while the "
                            "skew settles to 0 and a vertical bounce (+80 / -40 / -16 px) settles by 0.417 s, all "
                            "under a 360 deg motion-blur smear. The outgoing shot is untouched: a hard cut into the "
                            "punch."),
            "energy": "high",
            "durationSeconds": PUNCH_WIN_S,
            "hasSound": False,
            "fidelity": "near-1:1",
            "tags": ["zoom", "punch", "mirror", "kaleidoscope", "tile", "skew", "bounce", "face", "cut-in",
                     "motion-blur", "finzar", "bear-markets"],
            "useWhen": ("A cover (b-roll / still) -> FACE cut-in with impact, as Bear Markets did at 0:54.3 (masked-man "
                        "b-roll -> Mike): role face-cut. The window is centred on the cut: the outgoing shot plays "
                        "untouched for 0.43 s, the face appears EXACTLY on the TransitionClip cut frame and punches "
                        "for 0.42 s. A deliberate accent: a few per video, never on every face cut, never on a text "
                        "container, chart or card. No SFX (none in the source); pair a catalog impact only if the "
                        "plan wants one. Over live video the engine draws the face 9 times per motion-blur sample "
                        "(16) for the 13 punch frames: heavier than a still, fine for one beat."),
        },
    }


def pumpkin_row(m: PumpkinMeasure) -> BuiltRow:
    return {
        "id": "scary-pumpkin-fire",
        "category": "SCARY",
        "variant": "Fire Plate",
        "intensity": "pumpkin",
        "label": "Scary · Fire Plate · Pumpkin",
        "engine": "AlphaPlate",
        "kind": "footage",
        "fidelity": "near-1:1",
        "durationSeconds": PUMPKIN_WIN_S,
        "params": {
            "plate": "transitions/lib/scary/scary-pumpkin-fire.webm",
            "plateFps": 30,
            "cut": m["cut"],
            "fadeIn": PUMPKIN_FADE_IN,
            "fadeOut": PUMPKIN_FADE_OUT,
            "opacity": 1,
            "scale": PUMPKIN_SCALE,
            "offsetX": 0,
            "offsetY": PUMPKIN_DY,
        },
        "sfx": None,
        "used_in": [],
        "meta": {
            "aspectRatios": ["16:9"],
            "resolution": "1920x1080",
            "family": "Scary Fire Plate",
            "engineFile": "remotion/src/transitions/engines/AlphaPlate.tsx",
            "description": (f"Horror act-break plate (pumpkin): real transparent footage of a carved jack-o-lantern "
                            f"whose face glows, then bursts into fire (from +0.7 s) that spreads over the frame "
                            f"({m['cov_19'] * 100:.0f} % opaque at +1.9 s, {m['cov_swap'] * 100:.0f} % at the swap), "
                            f"laid over the cut at 113 % (y +15 px) after a 1.0 s dissolve in from nothing. The scene "
                            f"underneath keeps playing around the pumpkin until the fire takes the frame; the A->B "
                            f"swap hides in the fire at +{PUMPKIN_SWAP_S:g} s, then the plate dissolves away over the "
                            f"incoming scene in 1.0 s. The source has NO sound."),
            "energy": "high",
            "durationSeconds": PUMPKIN_WIN_S,
            "hasSound": False,
            "fidelity": "near-1:1",
            "tags": ["scary", "halloween", "horror", "pumpkin", "fire-orange", "fire", "alpha", "plate",
                     "act-break", "chapter-break", "bear-markets"],
            "useWhen": (f"Halloween / horror register ONLY: the ACT BREAK into a new chapter, once per video (Bear "
                        f"Markets ran it into its 1929-crash chapter at 1:16.4 while Mike kept talking under it). "
                        f"It is LONG ({PUMPKIN_WIN_S:g} s): it fades in over the end of the outgoing chapter (the VO "
                        f"keeps running) and the chapter change happens at its fade-out, {m['flash_vs_cut_s']:+.2f} s "
                        f"from the TransitionClip cut frame (the plate starts {m['start_vs_cut_s']:+.2f} s from it): "
                        f"pass cutFrame = chapter change {-m['flash_vs_cut_s']:+.2f} s, or mount it in its own "
                        f"Sequence starting {PUMPKIN_SWAP_S:g} s before the change. Role scene-cut, bucket = the cut's "
                        f"own (face when it starts over Mike); never a card, container, chart or clip insert. Subject "
                        f"pumpkin (one subject per video: it pairs with scary-6 / scary-6-normal75). No sound in the "
                        f"source (sfx null): pair a catalog fire whoosh or impact in the plan if wanted."),
        },
    }


def normal75_row(s6: ParsedRow) -> BuiltRow:
    p6 = s6["params"]
    win = js_round(s6["durationSeconds"] * COMP_FPS)
    swap = next(f for f in range(win) if f / (win - 1) >= p6["cut"])
    flash_s = round(swap / COMP_FPS, 2)
    off = round((swap - js_round(win / 2)) / COMP_FPS, 2)
    dur = s6["durationSeconds"]
    return {
        "id": "scary-6-normal75",
        "category": "SCARY",
        "variant": "Stinger",
        "intensity": "6 normal75",
        "label": "Scary · Stinger · 6 normal 75",
        "engine": "StingerPlate",
        "kind": "footage",
        "fidelity": "approximate",
        "durationSeconds": dur,
        "params": {
            "plate": p6["plate"],
            "plateFps": p6["plateFps"],
            "cut": p6["cut"],
            "blend": "normal",
            "opacity": 0.6,
            "visible": p6.get("visible"),
        },
        "sfx": s6["sfx"],
        "used_in": [],
        "meta": {
            "aspectRatios": ["16:9"],
            "resolution": "1920x1080",
            "family": "Scary Stinger",
            "engineFile": "remotion/src/transitions/engines/StingerPlate.tsx",
            "description": (f"The Bear Markets look of scary-6 (pumpkin): the same carved jack-o-lantern stinger plate "
                            f"and baked sound, laid over the cut with a NORMAL blend at 60 % (the gamma-space stand-in "
                            f"for Premiere's linear-light Normal 75 %): the plate's black head and tail DIM the footage "
                            f"for the whole {dur:g} s, the grey grin rushes in over it, the white flash blows the frame "
                            f"out with the scene still faintly showing through. The swap sits in the white-out at "
                            f"{flash_s:.2f} s."),
            "energy": "high",
            "durationSeconds": dur,
            "hasSound": True,
            "fidelity": "approximate",
            "tags": ["scary", "halloween", "horror", "pumpkin", "fire-orange", "grey", "jump-scare", "stinger",
                     "flash", "normal-blend", "dim", "bear-markets"],
            "useWhen": (f"Halloween / horror register ONLY. Pick it over scary-6 (screen, the face haunts the footage) "
                        f"when the footage should DARKEN under the stinger: a FACE-TO-FACE cut (same speaker, new set) "
                        f"on a held punch-in, exactly Bear Markets 1:44.6 (Mike zoomed 100 -> 200 % first by the effects "
                        f"theme's hw-zoom-punch, then this over the cut). The scene stays about 40 % visible through "
                        f"the flash, so a cover cut whose change must vanish wants scary-6. Same timing as scary-6: "
                        f"the flash fires {off:+.2f} s from the TransitionClip cut frame; the baked sound starts at "
                        f"the window start (the post-mix puts it at tc - duration_s / 2, so duration_s must equal "
                        f"durationSeconds). One subject per video (pumpkin)."),
        },
    }
