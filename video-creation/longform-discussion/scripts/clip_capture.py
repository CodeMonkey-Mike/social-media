"""clip_capture.py: captures one approved clip with the capture tool, capture_clip_insert.py (cut out of discussion.py, order
D3-1, ticket T25, 2026-12-24).

discussion.py's `clips` says which clips, under Mike's gate, and saves the session after each one.
"""
import re
import subprocess
import sys
from pathlib import Path

from discussion_types import Json
from tab_target import write_player

CAPTURE = Path(__file__).resolve().parents[2] / "longform-edited" / "skills" / "clip-inserts" / "capture_clip_insert.py"


def clip_path(folder: Path, number: int, tab: Json) -> Path:
    """The file it is saved as: <its topic's number>-<its id>-<a slug of its label>.mp4."""
    slug = re.sub(r"[^a-z0-9]+", "-", tab["label"].lower()).strip("-")[:40]
    return folder / f"{number:02d}-{tab['id']}-{slug}.mp4"


def capture_command(tab: Json, out: Path) -> list[str]:
    cmd = [sys.executable, "-u", str(CAPTURE), "--url", tab["url"], "--start", tab["start"], "--end", tab["end"], "--out", str(out), "--caption", tab["caption"], "--caption-pos", tab.get("caption_pos", "bottom")]
    if tab.get("expect"):
        cmd += ["--expect", tab["expect"]]
    return cmd


def run_tool(cmd: list[str]) -> tuple[int, str]:
    """Runs it to its end -> (its exit code, what it printed)."""
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    return r.returncode, r.stdout


def ok_line(exit_code: int, printed: str) -> str | None:
    """The line the tool prints for a clip it captured, or None: it has to say so AND exit 0."""
    ok = next((x for x in printed.splitlines() if x.startswith("CLIP-INSERT-OK")), None)
    return ok if exit_code == 0 else None


def heard_words(ok: str) -> str:
    """The words Whisper heard in the clip, from the tool's OK line."""
    m = re.search(r'words="(.*)"', ok)
    return m.group(1) if m else ""


def capture_clip(tab: Json, out: Path) -> bool:
    """Captures the clip into `out`, writes its player page, and notes the file and the words in its tab. True = it is there.
    The tab of a clip that failed is left as it was."""
    cmd = capture_command(tab, out)
    print(f"CAPTURE {tab['id']} {tab['start']}-{tab['end']} from {tab['url']}", flush=True)
    exit_code, printed = run_tool(cmd)
    ok = ok_line(exit_code, printed)
    if not ok:
        print(f"CLIP-FAIL {tab['id']}: " + " | ".join(printed.strip().splitlines()[-4:]))
        return False
    tab["file"] = str(out)
    write_player(out, tab["label"])
    tab["heard"] = heard_words(ok)
    print(ok)
    return True
