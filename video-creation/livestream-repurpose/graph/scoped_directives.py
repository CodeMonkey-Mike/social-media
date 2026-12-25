"""scoped_directives.py: refuses a finish run while a build directive doesn't say which clips it is for (cut from run.py,
order D3-1)."""
from __future__ import annotations

import os
import sys
from pathlib import Path


def require_scoped_directives(clip_plan: str, repo: Path) -> None:
    """`clip_plan`: clip-plan.json, which holds them. A batch without one has none."""
    # fail fast on unscoped build directives (clip_directives is the one
    # source of truth; finish is the last machine-owned step before Phase 7
    # dispatch, so an unscoped directive REFUSES the handoff here instead of
    # surviving to staged shorts like the 2026-08-10 tutorial scoping bug)
    sys.path.insert(0, str(repo / "video-creation" / "shorts" / "_tooling"))
    from clip_directives import validate_directives  # noqa: E402
    unscoped = validate_directives(clip_plan) if os.path.isfile(clip_plan) else []
    for d in unscoped:
        print(f"build_directives {d['id']!r} has no applies_to; scope it "
              "or the Phase 7 handoff cannot be composed. (Do NOT widen "
              "an existing directive's applies_to to silence this.)",
              file=sys.stderr)
    if unscoped:
        sys.exit(1)
