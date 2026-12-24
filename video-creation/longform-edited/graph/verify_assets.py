"""verify_assets.py: the node that stops a video whose assets are not what its cover plan asks for.

It starts no agent and changes nothing: it reads the plan, has asset_reconcile.py compare the disk with it, and tells the result.
longform_graph.py takes the node from here by its name.

What comes from `common` is read off the module when the node runs (`C.fail_node(...)`), never copied into a name here: the
checks and the tests put their stand-ins on `common`, and a copy would miss them (test_common_faked_names.py).
"""
import json
from typing import Any

import common as C
from asset_expectations import asset_expectations
from asset_files import asset_files
from asset_reconcile import Found, asset_problems, claimed_files
from longform_state import LongformState, project_dir as _proj


def verify_assets(state: LongformState) -> C.NodeUpdate:
    """Pure-code reconcile of BROLL-PLAN/COVER-PLAN against assets/: every id has its file, zero orphan
    renderables in the asset folders, no byte-duplicate b-roll (house rule #12), b-roll audio stripped,
    every file cleared by visual-qa."""
    node = "verify_assets"
    proj = _proj(state)
    if state.get("stub"):
        return {"steps": C.record_step(state, node, "stub")}
    plan: dict[str, Any] = json.loads(C.doc(proj, "cover_plan").read_text(encoding="utf-8"))
    found = [Found(e, asset_files(proj, e)) for e in asset_expectations(plan)]
    problems = asset_problems(proj / "assets", found, plan.get("clip_inserts") or [])
    if problems:
        return C.fail_node(state, node, f"{len(problems)} reconcile problem(s): " + " | ".join(problems[:12]))
    return {"steps": C.record_step(state, node, "ran", f"{len(found)} ids / {len(claimed_files(found))} files reconciled, zero orphans, visual-qa clean")}
