"""paused_spine_gates.py: judges a paused spine, the film with a silence wherever a video's voice pauses.

Each gate gives the halt when it refuses the film, else None. A spine without a pause goes through the speed gate only.

What comes from `common` is read off the module when a node runs (`C.run_streaming(...)`), never copied into a name here:
the checks and the tests put their stand-ins on `common`, and a copy would miss them (test_common_faked_names.py).
"""
import sys
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any, NamedTuple, Optional

import common as C
from card_waivers import waived_cards
from longform_state import LongformState, project_dir as _proj
from media_probe import probe_duration

LINT_PAUSE_SILENCE = C.SKILLS / "comp-build" / "lint-pause-silence.py"
CHECK_SPINE_FPS = C.SKILLS / "comp-build" / "check_spine_fps.py"
CHECK_CARD_WORDS = C.SCRIPTS / "check_card_words.py"   # no card splits a word (Mike 2026-10-11, retire-early "Kas|pa")


class Verdict(NamedTuple):
    """What the gates say of a paused spine."""
    halt: Optional[C.NodeUpdate]
    seconds: float   # its length, 0.0 when nobody measured it


# ── the points in the silence ───────────────────────────────────────────────────────────────────────────────────────
def _say_waived(pauses: Sequence[Any], waived: Mapping[float, tuple[str, str]]) -> None:
    """a card Mike waived (`card_cut_waivers`: the boundary has no 30 ms trough, he accepted the exact cut) is the one point
    the silence gate does not judge; it is printed so the waiver is visible in every run (tao-detailed 2026-10-17)"""
    for p in pauses:
        if round(float(p["at"]), 3) in waived:
            print(f"  WAIVED  card {waived[round(float(p['at']), 3)][0]} at {p['at']}: {waived[round(float(p['at']), 3)][1]}")


def _points(pauses: Sequence[Any], waived: Mapping[float, tuple[str, str]]) -> str:
    """The pauses the silence gate judges, as its lint reads them."""
    return ",".join(f"{p['at']}:{p['dur']}" for p in pauses if round(float(p["at"]), 3) not in waived)


def _silence_gate(state: LongformState, node: str, points: str, source: Path) -> Optional[C.NodeUpdate]:
    rc, out = C.run_streaming([sys.executable, "-u", str(LINT_PAUSE_SILENCE), "--inserts", points, str(source)], state, node)
    if rc != 0:
        return C.fail_node(state, node, "lint-pause-silence.py FAILED on the snapped insert points (see above)", out)
    return None


# ── the film ────────────────────────────────────────────────────────────────────────────────────────────────────────
def speed_gate(state: LongformState, node: str, paused: Path) -> Optional[C.NodeUpdate]:
    rc, out = C.run_streaming([sys.executable, "-u", str(CHECK_SPINE_FPS), str(paused), "30"], state, node)
    if rc != 0:
        return C.fail_node(state, node, "paused spine fps != 30 (check_spine_fps.py)", out)
    return None


def _pause_seconds(pauses: Sequence[Any], default: Any) -> float:
    """every pause's own length: title cards = pause_s, a spliced clip insert = the clip's length (bake_clip_insert.py, 2026-10-08)"""
    return sum(float(pz.get("dur") or default) for pz in pauses)


def _length_gate(state: LongformState, node: str, got: float, expect: float) -> Optional[C.NodeUpdate]:
    if abs(got - expect) > 0.15:
        return C.fail_node(state, node, f"paused spine is {got:.3f}s, expected {expect:.3f}s")
    return None


def _words_gate(state: LongformState, node: str, paused: Path) -> Optional[C.NodeUpdate]:
    """LISTEN, not just measure silence: a plosive closure inside a word is real silence and passes every silence gate.
    The first word heard after each card must start like the chapter's first word in AS-RECORDED.md."""
    rc, out = C.run_streaming([sys.executable, "-u", str(CHECK_CARD_WORDS), str(_proj(state)), "--paused", str(paused),
                               "--sidecar", str(paused.with_suffix(".json"))], state, node)
    if rc != 0:
        return C.fail_node(state, node, "a chapter card splits a word or sits after the voice (check_card_words.py): set that chapter's "
                                    "AS-RECORDED header start to the first word's TRUE onset (RMS, not Whisper) and re-drive with "
                                    "--redo card_pauses", out)
    return None


# ── all of them ─────────────────────────────────────────────────────────────────────────────────────────────────────
def judge_paused_spine(state: LongformState, node: str, paused: Path, sidecar: Any, spine: Path, pause_s: float) -> Verdict:
    """The four gates, in order. `spine` and `pause_s` are this run's, for a sidecar that doesn't name its source or a pause's length."""
    waived = waived_cards(_proj(state))
    pauses = sidecar.get("pauses") or []
    _say_waived(pauses, waived)
    points = _points(pauses, waived)
    source = Path(sidecar.get("source") or spine)
    halt = _silence_gate(state, node, points, source) or speed_gate(state, node, paused)
    if halt:
        return Verdict(halt, 0.0)
    expect = (probe_duration(source) or 0.0) + _pause_seconds(pauses, sidecar.get("pause_s") or pause_s)
    got = probe_duration(paused) or 0.0
    return Verdict(_length_gate(state, node, got, expect) or _words_gate(state, node, paused), got)
