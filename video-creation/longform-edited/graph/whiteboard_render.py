"""whiteboard_render.py: renders the clip of a whiteboard beat, and takes it only at the length of the beat's window."""
import shutil
import sys
from pathlib import Path
from typing import Optional

import common as C
from longform_state import LongformState
from media_probe import count_frames
from whiteboard_beat import WB_FPS
from whiteboard_scene import scene_hash

# the whiteboard lane's render (whiteboard-beat.md, clip row): the minimal public dir. Work dirs stay on C:, never D:
# (D: is a removable drive, often unplugged; Mike, 2026-11-08)
CHUNKED_RENDER = C.REPO_ROOT / "video-creation" / "skills" / "chunked-render" / "chunked_render.py"
WB_PUBLIC_DIR = C.REPO_ROOT / "video-creation" / "whiteboard" / "demo" / "pub"


def _command(comp: str, out: Path, label: str) -> list[str]:
    return [sys.executable, "-u", str(CHUNKED_RENDER), "--comp", comp, "--out", str(out), "--public-dir", str(WB_PUBLIC_DIR),
            "--crf", "18", "--no-audio", "--label", label]


def _reject(clip: Path, frames: Optional[int], rej: Path) -> None:
    """Moves a clip of the wrong length out of the assets folder."""
    rej.mkdir(parents=True, exist_ok=True)
    shutil.move(str(clip), str(rej / f"{clip.stem}.frames{frames}{clip.suffix}"))


def render_clip(state: LongformState, node: str, proj: Path, wid: str, comp: str, want: int, qa_dir: Path) -> Optional[str]:
    """assets/whiteboard/<id>.mp4, `want` frames long and without sound, with its record in `qa_dir`. None, or why the beat has
    no clip."""
    out = proj / "assets" / "whiteboard" / f"{wid}.mp4"
    print(f"[longform] {node}: rendering {wid} ({comp}, {want} frames) -> {out}", flush=True)
    rc, _ = C.run_streaming(_command(comp, out, f"{proj.name}-wb-{wid}"), state, node, env_extra={})
    if rc != 0 or not out.is_file():
        return f"{wid}: chunked-render failed (rc {rc}; a re-drive resumes its chunks)"
    got = count_frames(out)
    if got is None or abs(got - want) > 1:
        _reject(out, got, proj / "_previews" / "qa" / "rejected")
        return f"{wid}: rendered {got} frames, the window is {want} ({comp}'s DUR must be round((out - in) * {WB_FPS}))"
    C.write_json_atomic(qa_dir / "render.json", {"comp": comp, "comp_sha": scene_hash(comp), "frames": got,
                                                  "out": str(out), "at": C.now_iso()})
    return None
