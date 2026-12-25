"""Guards the split of clip_evals.py (order D3-1): every name the outside takes from clip_evals is still there, and is
called the same way.

The batch graph writes the record through evals_record.py, the dashboard reads it, seed_verdicts.py filled it once, and
test_clip_evals.py runs it all. Some of them import clip_evals inside a function, where a missing name shows only when
that function runs, at one of Mike's gates. This reads each file with `ast`, collects the names it takes, and looks each
one up. Nothing on clip_evals is called here.

Run: python -m pytest -q -p no:cacheprovider \
         video-creation/livestream-repurpose/skills/clip-evals/test_clip_evals_outside_names.py
"""
from __future__ import annotations

import ast
import inspect
from collections.abc import Iterator
from pathlib import Path

import clip_evals

ROOT = Path(__file__).resolve().parents[4]
LANE = "video-creation/livestream-repurpose"
OUTSIDE = (f"{LANE}/graph/evals_record.py", f"{LANE}/skills/clip-evals/seed_verdicts.py",
           f"{LANE}/skills/clip-evals/test_clip_evals.py", "schedule-tweets/scripts/serve_dashboard.py")
# How the functions that got a new body are called: the ones that hand the record's folder to a cut module, and the
# scores, which test_clip_evals.py and the dashboard call.
CALLED = {
    "read_record": "()",
    "save_transcripts": "(batch, sources, master_seconds=None, brief=None)",
    "stamp_selection": "(batch, plan_path, template, brief, sources, master_seconds=None, fallback_model=None)",
    "record_gate": "(batch, gate, plan, missed=None, at=None, source='gate')",
    "record_missed": "(batch, text, gate=None, at=None, source='cli')",
    "record_reasons": "(batch, text, at=None, source='cli')",
    "clip_table": "(lines, batch=None)",
    "miss_table": "(lines, batch=None)",
    "score_record": "(lines, batch=None)",
    "load_replays": "(batch=None)",
    "score_replay": "(rep, clips, misses)",
    "score_replays": "(lines, batch=None)",
    "pick_agreement": "(a, b)",
    "noise_table": "(replays, scored)",
    "dashboard_data": "()",
    "print_score": "(rec, rep, detail=True)",
    "save_score": "(rec, rep)",
    "check_replay_plan": "(plan, limit)",
}


def is_module(node: ast.AST, names: set[str], givers: set[str]) -> bool:
    """`ce`, or `_clip_evals(skill)`: a call of a function that returns the module."""
    if isinstance(node, ast.Call):
        return isinstance(node.func, ast.Name) and node.func.id in givers
    return isinstance(node, ast.Name) and node.id in names


def functions_that_return(tree: ast.Module, names: set[str]) -> set[str]:
    return {f.name for f in ast.walk(tree) if isinstance(f, ast.FunctionDef)
            for n in ast.walk(f) if isinstance(n, ast.Return) and isinstance(n.value, ast.Name) and n.value.id in names}


def assigned_from(tree: ast.Module, givers: set[str]) -> Iterator[str]:
    """`ce` in `ce = _clip_evals(skill)`."""
    for node in ast.walk(tree):
        if isinstance(node, ast.Assign) and is_module(node.value, set(), givers):
            yield from (t.id for t in node.targets if isinstance(t, ast.Name))


def names_imported(tree: ast.Module) -> set[str]:
    """The names in each `from clip_evals import ...`."""
    return {a.name for n in ast.walk(tree) if isinstance(n, ast.ImportFrom) and n.module == "clip_evals"
            for a in n.names}


def names_off_the_module(tree: ast.Module) -> set[str]:
    """Each `<the module>.<name>`."""
    imported = {a.asname or a.name for n in ast.walk(tree) if isinstance(n, ast.Import)
                for a in n.names if a.name == "clip_evals"}
    givers = functions_that_return(tree, imported)
    names = imported | set(assigned_from(tree, givers))
    return {n.attr for n in ast.walk(tree) if isinstance(n, ast.Attribute) and is_module(n.value, names, givers)}


def names_taken(source: str) -> set[str]:
    """Every name `source` takes from clip_evals, read or set, at any depth."""
    tree = ast.parse(source)
    return names_imported(tree) | names_off_the_module(tree)


def test_every_name_the_outside_takes_is_still_on_clip_evals() -> None:
    taken = {path: names_taken((ROOT / path).read_text(encoding="utf-8")) for path in OUTSIDE}
    # that the collector sees what each file takes today: an empty list would be green for nothing
    assert taken[OUTSIDE[0]] >= {"fell_back", "stamp_selection", "record_gate"}
    assert taken[OUTSIDE[1]] >= {"LSR", "REPO_ROOT", "GATES", "TRANSCRIPT_FILES", "append_jsonl", "read_record",
                                 "record_path", "save_transcripts", "transcripts_dir", "verdict_line"}
    assert taken[OUTSIDE[2]] >= {"EVALS", "LSR", "agent_model", "best_match", "parse_reasons", "save_score"}
    assert taken[OUTSIDE[3]] >= {"dashboard_data"}
    missing = [f"{name}, wanted by {path}" for path, names in taken.items() for name in sorted(names)
               if not hasattr(clip_evals, name)]
    assert not missing, "gone from clip_evals:\n  " + "\n  ".join(missing)


def test_the_functions_with_a_new_body_are_called_the_old_way() -> None:
    bare = inspect.Parameter.empty
    signatures = {name: inspect.signature(getattr(clip_evals, name)) for name in CALLED}
    assert {name: str(s.replace(parameters=[p.replace(annotation=bare) for p in s.parameters.values()],
                                return_annotation=bare)) for name, s in signatures.items()} == CALLED


def test_the_limits_of_the_score_are_still_read_there() -> None:
    assert (clip_evals.MATCH_MIN, clip_evals.MISS_NEAR_S, clip_evals.REUSE_MIN_S) == (0.5, 30.0, 10.0)


def test_the_collector_finds_every_way_a_name_is_taken() -> None:
    source = '''
import json
from clip_evals import read_record as rr

def _module(skill):
    import clip_evals
    return clip_evals

def one(skill):
    ce = _module(skill)
    ce.EVALS = json.loads("1")
    return ce.fell_back(ce.LSR)

def two(skill):
    import clip_evals as inner
    return _module(skill).record_gate(json.dumps(inner.dashboard_data()))
'''
    assert names_taken(source) == {"read_record", "EVALS", "fell_back", "LSR", "record_gate", "dashboard_data"}
