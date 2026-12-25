"""Guards the split of batch_graph.py (Mike's order D3-1, roadmap D3): every name the outside takes from batch_graph is
still there.

The files of OUTSIDE use batch_graph from outside: run.py, lanes_footer.py, strategist_replay.py, two checks and the
tests. Some take their names inside a function (strategist_replay.py's replay), where a missing one shows only when that
function runs. This reads each file with `ast`, collects the names it takes, and looks each one up on the imported
module. Importing batch_graph runs nothing, and nothing on it is called here.

Run: python -m pytest -q -p no:cacheprovider video-creation/livestream-repurpose/graph/test_batch_graph_outside_names.py
"""
from __future__ import annotations

import ast
from pathlib import Path

import batch_graph

ROOT = Path(__file__).resolve().parents[3]
OUTSIDE = ("video-creation/livestream-repurpose/graph/run.py",
           "video-creation/livestream-repurpose/graph/lanes_footer.py",
           "scripts/check-lane2-build.py",
           "scripts/check-fable-fallback.py",
           "video-creation/livestream-repurpose/skills/clip-evals/test_clip_evals.py",
           "video-creation/livestream-repurpose/graph/test_clip_images.py",
           "video-creation/livestream-repurpose/graph/test_batch_registry_and_lanes.py",
           "video-creation/livestream-repurpose/graph/test_batch_agent_prompts.py",
           "video-creation/livestream-repurpose/graph/test_batch_select_gates_tighten.py",
           "video-creation/livestream-repurpose/graph/fake_clip_build.py",
           "video-creation/livestream-repurpose/graph/test_clip_build_prompts.py",
           "video-creation/livestream-repurpose/graph/test_clip_build_images.py",
           "video-creation/livestream-repurpose/graph/test_clip_build_steps.py",
           "video-creation/livestream-repurpose/graph/test_clip_build_limits.py",
           "video-creation/livestream-repurpose/graph/fake_batch.py",
           "video-creation/livestream-repurpose/graph/test_batch_build_fan.py",
           "video-creation/livestream-repurpose/graph/test_batch_publish.py",
           "video-creation/livestream-repurpose/graph/test_batch_verify.py",
           "video-creation/livestream-repurpose/graph/test_batch_lane3_process.py",
           "video-creation/livestream-repurpose/graph/test_batch_lane3_graph.py",
           "video-creation/livestream-repurpose/graph/fake_processes.py",
           "video-creation/livestream-repurpose/graph/test_batch_agent_run.py",
           "video-creation/livestream-repurpose/graph/test_batch_image_generator.py",
           "video-creation/livestream-repurpose/graph/test_batch_stage_lock_and_pid.py",
           "video-creation/livestream-repurpose/graph/test_batch_segments.py",
           "video-creation/livestream-repurpose/graph/test_batch_paths.py",
           "video-creation/livestream-repurpose/graph/test_batch_whole_run.py",
           "video-creation/livestream-repurpose/skills/clip-evals/strategist_replay.py")


def names_imported(tree: ast.Module) -> set[str]:
    """The names in each `from batch_graph import ...`, at any depth."""
    return {a.name for n in ast.walk(tree) if isinstance(n, ast.ImportFrom) and n.module == "batch_graph"
            for a in n.names}


def names_off_an_alias(tree: ast.Module) -> set[str]:
    """Each `<alias>.<name>`, read or set, where `import batch_graph as <alias>` bound the alias, at any depth."""
    aliases = {a.asname or a.name for n in ast.walk(tree) if isinstance(n, ast.Import)
               for a in n.names if a.name == "batch_graph"}
    return {n.attr for n in ast.walk(tree) if isinstance(n, ast.Attribute)
            and isinstance(n.value, ast.Name) and n.value.id in aliases}


def names_taken(source: str) -> set[str]:
    """Every name `source` takes from batch_graph."""
    tree = ast.parse(source)
    return names_imported(tree) | names_off_an_alias(tree)


def test_every_name_the_outside_takes_is_still_on_batch_graph() -> None:
    taken = {path: names_taken((ROOT / path).read_text(encoding="utf-8")) for path in OUTSIDE}
    assert [path for path, names in taken.items() if not names] == [], "found no batch_graph name in these files"
    missing = [f"{name}, wanted by {path}" for path, names in taken.items() for name in sorted(names)
               if not hasattr(batch_graph, name)]
    assert not missing, "gone from batch_graph:\n  " + "\n  ".join(missing)


def test_the_collector_finds_from_imports_and_alias_names_at_any_depth() -> None:
    source = '''
import json
from batch_graph import GATE_EXIT_CODE, reg_entry as batch_reg_entry
import batch_graph as bg

bg.SHORTS = json.loads("1")
bg.DATA.mkdir()

def replay():
    import batch_graph as inner
    from batch_graph import lanes_status
    return inner.spawn_agent(json.dumps(lanes_status))
'''
    assert names_taken(source) == {"GATE_EXIT_CODE", "reg_entry", "SHORTS", "DATA", "lanes_status", "spawn_agent"}
