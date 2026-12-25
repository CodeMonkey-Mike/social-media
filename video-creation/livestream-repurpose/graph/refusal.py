"""refusal.py: refuses a run of run.py before anything has started: a sentence on stderr and exit code 1 (cut from run.py,
order D3-1)."""
from __future__ import annotations

import os
import sys
from typing import NoReturn


def refuse(why: str) -> NoReturn:
    print(why, file=sys.stderr)
    sys.exit(1)


def required_batch(batch: str | None) -> str:
    """--batch, which only a stub run goes without."""
    if not batch:
        refuse("--batch is required for a real run.")
    return batch


def require_file(path: str, why: str) -> None:
    """`why`: what to say when the file isn't there."""
    if not os.path.isfile(path):
        refuse(why)
