"""shorts_folder.py: says which folder holds a batch's shorts in a run of run.py (cut from run.py, order D3-1)."""
from __future__ import annotations

import os
from pathlib import Path


def shorts_folder(batch: str, *, sandbox: str, given: str | None, repo: Path) -> str:
    """In a sandbox (--test-sandbox) it is the sandbox's own, else --out-base just as it was given, else the repo's."""
    if sandbox:
        return os.path.join(os.path.abspath(sandbox), "shorts", batch)
    return given or str(repo / "video-creation" / "shorts" / batch)
