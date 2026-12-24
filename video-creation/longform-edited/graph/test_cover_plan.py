"""Checks the one halt of the coverage node (cover_plan.py) that no test reaches through the node: a mixed video while the plan
and build nodes don't support one.

C.MIXED_PLAN_SUPPORT says they do since 2026-11-10. No test here switches it off: a name a test replaces on `common` has to be
on the list of test_common_faked_names.py, and this one isn't. So the function that decides it is asked with both values.
What the node does in every other case is pinned in test_coverage_node.py, test_coverage_prompt.py and
test_coverage_verdict.py.

Run: python -m pytest -q -p no:cacheprovider video-creation/longform-edited/graph/test_cover_plan.py
"""
from __future__ import annotations

import sys
from collections.abc import Callable
from pathlib import Path

import pytest

GRAPH = Path(__file__).resolve().parent
sys.path.insert(0, str(GRAPH))
import cover_plan  # noqa: E402

mixed_fault: Callable[[str, bool], str | None] = getattr(cover_plan, "_mixed_fault")   # by the name the node calls it
NOT_BUILT = ("FACE MODE = mixed (canton, Mike 2026-11-09) is supported through the screenplay and the spine only; build the plan / "
             "build support (graph/common.py FACE MODE comment) before this node runs")


@pytest.mark.parametrize(("face_mode", "supported", "why"), [
    ("mixed", False, NOT_BUILT), ("mixed", True, None), ("gated", False, None), ("screenshare", False, None)])
def test_a_mixed_video_waits_for_the_nodes_that_support_it(face_mode: str, supported: bool, why: str | None) -> None:
    assert mixed_fault(face_mode, supported) == why
