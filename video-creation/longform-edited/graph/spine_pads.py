"""spine_pads.py: the sentence residual ("pads") of the two desilence passes, and their silence-zone wording.

A pad is the silence the desilencer leaves at a cut: `tail` after the sentence before it, `head` before the sentence
after it, on COVER scenes only (`video-creation/skills/desilencer/desilencer.md`). `run.py longform --pad-tail <s>
--pad-head <s>` sets one pair for the whole video. Since 2026-12-19 (Mike, kitchen: "300 ms ... and only 50 ms of
padding when it's a cover scene in the intro ... in the rest of the video, 500 ms and 100 ms of padding") the INTRO
(the hook, all of CH1) can keep a pair of its own. It is a per-video setting in GRAPH-PROGRESS.json, set here:

    python video-creation/longform-edited/graph/spine_pads.py --project <name> --intro-tail 0.05 [--intro-head 0.05]
    python video-creation/longform-edited/graph/spine_pads.py --project <name>            # what is saved
    python video-creation/longform-edited/graph/spine_pads.py --project <name> --clear    # the intro uses the video's pair again

`--pad-tail` / `--pad-head` stay the body's pair. Like them, the intro pair rides BOTH passes: the coarse pass has
to carry it, because the final pass runs on the coarse output and can only remove silence. So it is set before the
coarse pass, and a change after it means `--redo desilence_coarse` and a fresh listen.

With an intro pair the desilencer needs the hook end in BOTH passes, so each pass runs as two zones even when its
silence length is the same in both (`--split <hook-end> --sil-pre X --sil-post X --pad-pre .. --pad-head-pre ..`).
"""
from __future__ import annotations

import argparse
import sys
from dataclasses import dataclass
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as C  # noqa: E402

HOOK_END = ("The hook = the WHOLE of CH1 (the intro chapter): find the last spoken line of CH1 in SCREENPLAY.md on the input "
            "(a local Whisper pass over the first ~3 min), and split in the pause after it. NEVER a face-window or "
            "black-picture boundary (evals 2026-10-19: a split at the first face line's end, 4.2 s, left the whole intro "
            "on the body setting).")


@dataclass(frozen=True)
class Pads:
    """The video's pair (the body's), and the intro's own pair when it has one."""
    tail: float
    head: float
    intro: tuple[float, float] | None = None

    @property
    def zoned(self) -> bool:
        return self.intro is not None and self.intro != (self.tail, self.head)


def _num(value: object) -> float | None:
    return float(value) if isinstance(value, (int, float)) and not isinstance(value, bool) else None


def read(tail: object, head: object, proj: Path) -> Pads | None:
    """The pads of a video: the body pair as run.py holds it in the state, the intro pair from the saved setting.
    None = no pad anywhere (the plain pad-0 cut)."""
    t = _num(tail) or 0.0
    h = t if (hv := _num(head)) is None else hv
    if not t:
        h = 0.0     # as before: no tail pad = no pads at all for the body
    it = _num(C.setting(proj, "pad_tail_intro"))
    intro = None if it is None else (it, it if (ih := _num(C.setting(proj, "pad_head_intro"))) is None else ih)
    pads = Pads(t, h, intro)
    return pads if (t or pads.zoned) else None


def clause(pads: Pads | None) -> str:
    """What BOTH desilence passes append to their silence definition. COVER scenes only (Mike, 2026-10-19: "we can't
    add an additional 100 ms of dead silence to the face scenes"): desilence.py --pad-cover-only drops the pad on any
    cut edge inside a FACE window, so face scenes cut exactly as at pad 0."""
    if pads is None:
        return ""
    out = (f"; PLUS the sentence residual on COVER scenes only, every cut runs with `--pad {pads.tail} --pad-head "
           f"{pads.head} --pad-cover-only` ({pads.tail*1000:.0f} ms kept after the sentence before the cut, "
           f"{pads.head*1000:.0f} ms before the next, on black/cover picture only; a cut edge inside a FACE window "
           "gets no pad, exactly the normal pad-0 cut)")
    if pads.zoned and pads.intro is not None:
        it, ih = pads.intro
        out += (f"; AND the INTRO keeps its OWN residual: add `--pad-pre {it} --pad-head-pre {ih}` ({it*1000:.0f} ms "
                f"after the sentence, {ih*1000:.0f} ms before the next, for every cut BEFORE the split; cover scenes "
                "only, the same rule)")
    return out


def coarse_zone(coarse: float, pads: Pads | None) -> str:
    """The COARSE pass: one silence length. With an intro pair it still needs the hook end, for the pads."""
    if pads is None or not pads.zoned:
        return (f"ONE zone, Mike's knob: min-silence {coarse:.3f} s "
                f"(`--min-sil {coarse}`; no --split, no two-zone)")
    return (f"ONE silence length for the whole video, Mike's knob: min-silence {coarse:.3f} s, run as TWO zones "
            f"because the intro keeps its own residual: `--split <hook-end> --sil-pre {coarse} --sil-post {coarse}`, "
            f"the hook end measured by you. {HOOK_END} If no clear CH1 end exists, stop and report it (do not guess "
            "a split)")


def final_zone(pre: float, post: float, split: object, pads: Pads | None) -> str:
    """The FINAL pass: Mike's intro / body silence lengths, the hook end given (--split) or measured."""
    zoned = pads is not None and pads.zoned
    if abs(pre - post) < 1e-6 and not split and not zoned:
        return f"ONE zone: `--min-sil {pre}` (Mike gave one silence definition for the whole video, so no hook split)"
    if split:
        return (f"two-zone: `--split {split} --sil-pre {pre} --sil-post {post}` (intro {pre} s / body {post} s, "
                f"split at the measured hook end {split}s)")
    fallback = ("stop and report it (do not guess a split)" if zoned else f"ONE zone at `--min-sil {post}`")
    return (f"two-zone with the hook end measured by you: `--split <hook-end> --sil-pre {pre} --sil-post {post}`. "
            f"{HOOK_END} If no clear CH1 end exists, {fallback}")


def main() -> int:
    ap = argparse.ArgumentParser(description="Set, show or clear a video's INTRO pads (the hook's own sentence residual).")
    ap.add_argument("--project", required=True, help="folder name under longform-edited/media/ (or a path)")
    ap.add_argument("--intro-tail", type=float, default=None, help="seconds kept AFTER the sentence before a cut, in the intro")
    ap.add_argument("--intro-head", type=float, default=None, help="seconds kept BEFORE the next sentence; default = --intro-tail")
    ap.add_argument("--clear", action="store_true", help="the intro uses the video's own pair again")
    args = ap.parse_args()
    proj = C.project_dir(args.project)
    if not proj.is_dir():
        ap.error(f"no project folder {proj}")
    if args.clear:
        C.set_setting(proj, "pad_tail_intro", None)
        C.set_setting(proj, "pad_head_intro", None)
    elif args.intro_tail is not None:
        if args.intro_tail < 0 or (args.intro_head is not None and args.intro_head < 0):
            ap.error("a pad is a length of silence: 0 or more seconds")
        C.set_setting(proj, "pad_tail_intro", args.intro_tail)
        C.set_setting(proj, "pad_head_intro", args.intro_head)
    elif args.intro_head is not None:
        ap.error("--intro-head needs --intro-tail")
    pads = read(C.setting(proj, "pad_tail"), C.setting(proj, "pad_head"), proj)
    intro = "the video's own pair" if pads is None or pads.intro is None else f"tail {pads.intro[0]} s, head {pads.intro[1]} s"
    body = "none" if pads is None else f"tail {pads.tail} s, head {pads.head} s"
    print(f"SPINE-PADS project={proj.name} intro=[{intro}] body=[{body}] (saved in GRAPH-PROGRESS.json; the coarse "
          "pass carries the pads, so a change after it needs --redo desilence_coarse)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
