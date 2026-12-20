"""The shapes the cleanup tool passes around, for the type checker: a target's plan and its entries, what the engine
reports per target, the Remotion comp tier's reading of Root.tsx and its plan, and what the tests use of cleanup.py.

Types only, no behaviour. It sits in targets/ because that is the one folder both kinds of caller can import it from
with the checker following: the targets by a relative import (pyrightconfig.json gives cleanup/targets an execution
environment of its own, which does not see cleanup/), and the files in cleanup/ as targets.cleanup_types.
"""
from collections.abc import Callable
from typing import Protocol, TypedDict


class Entry(TypedDict):
    """One path a target plans to recycle or keep, and why."""
    path: str
    reason: str


class Plan(TypedDict):
    """What a target's plan(repo_root, age_days) returns; cleanup.py reports it and does the move."""
    name: str
    recycle: list[Entry]
    skipped: list[Entry]
    prune_roots: list[str]
    prune_skip_dirs: list[str]


# logs_and_temp.plan returns the same keys as a Plan, typed as a plain dict: test_logs_and_temp.py reads that plan as
# dict[str, Any], which a TypedDict cannot be assigned to.
PlanDict = dict[str, str | list[Entry] | list[str]]


class RunResult(TypedDict):
    """What cleanup.py's run_target did for one target."""
    moved: int
    bytes: int
    failed: bool


class RootImport(TypedDict):
    """One import statement of the Remotion repo's Root.tsx, as remotion_comps.parse_root reads it. Offsets are into
    the file's text; `first` is where the statement's own comment block starts; `file` is the src/ file it names (None
    when it names a package or a file that is not there)."""
    start: int
    end: int
    first: int
    spec: str
    locals: list[str]
    file: str | None


class Composition(TypedDict):
    """One <Composition ... /> block of Root.tsx, as remotion_comps.parse_root reads it."""
    start: int
    end: int
    first: int
    id: str
    component: str
    idents: set[str]


class Element(Composition, total=False):
    """A Composition block that remotion_comps.make_plan may have worked on: it adds `reach` (every src/ file the block
    imports, directly or not) and `family` (the top-level files of its own) to each block it reads."""
    reach: set[str]
    family: list[str]


class PlannedElement(Composition):
    """A Composition block make_plan has worked on, so `reach` and `family` are there: the ones it plans to remove."""
    reach: set[str]
    family: list[str]


class CompPlan(TypedDict):
    """What remotion_comps.make_plan returns: Root.tsx before and after, and every file and block it would recycle."""
    text: str
    new_text: str
    elements: list[Element]
    remove: list[PlannedElement]
    orphans: list[str]
    recycle: list[str]
    counts: dict[str, int]
    kept_notes: list[str]
    left_alone: list[str]
    gone_imports: list[RootImport]


class Engine(Protocol):
    """What test_claude_sessions.py uses of cleanup.py: it loads it by path, so the checker cannot see its own types."""
    TARGETS: dict[str, object]
    sync_batch_status: Callable[[bool], None]
    run_comp_cleanup: Callable[[bool], bool]
    run_chat_cleanup: Callable[[bool], None]
    run_chat_open_lint: Callable[[], None]
    main: Callable[[list[str]], int]
    is_protected: Callable[[str], bool]
