"""recycle.py: send files and folders to the Recycle Bin. Never a hard delete (repo rule)."""
from __future__ import annotations

import subprocess
from collections.abc import Sequence
from pathlib import Path

VB = "[Microsoft.VisualBasic.FileIO.FileSystem]"


def recycle_paths(paths: Sequence[str | Path]) -> tuple[bool, str]:
    """Move every path that exists to the Recycle Bin: (it worked, the tail of what PowerShell said).

    PowerShell's VisualBasic FileSystem does the move, which is what puts a file in the bin on Windows.
    """
    cmds = ["Add-Type -AssemblyName Microsoft.VisualBasic"]
    for raw in paths:
        path = Path(raw)
        if not path.exists():
            continue
        esc = str(path).replace("'", "''")
        call = "DeleteDirectory" if path.is_dir() else "DeleteFile"
        cmds.append(f"{VB}::{call}('{esc}','OnlyErrorDialogs','SendToRecycleBin')")
    done = subprocess.run(["powershell", "-NoProfile", "-NonInteractive", "-Command", "; ".join(cmds)], capture_output=True, text=True, check=False)
    return done.returncode == 0, (done.stderr or done.stdout)[-400:]
