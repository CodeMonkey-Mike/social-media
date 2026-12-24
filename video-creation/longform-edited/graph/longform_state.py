"""longform_state.py: the state a longform run carries from node to node.

It is a module of its own so that a stage module can import it without importing longform_graph.py back. A module with
nodes imports it for real, never under TYPE_CHECKING: LangGraph reads each node's type hints when it builds the graph.
A checkpoint stores the state as a plain dict, never this class.
"""

from pathlib import Path
from typing import Optional, Required, TypedDict


class LongformState(TypedDict, total=False):
    # inputs (set by run.py)
    project: Required[str]  # folder name under longform-edited/media/
    project_dir: Required[str]
    brief: Optional[str]    # the concept brief (written into PROJECT-LOG by init_project)
    constraints: Optional[str]
    title: Optional[str]
    scope: str              # the recorded take's scope: ALL (single take) or CH1-CH3 ...
    face_max: Optional[int]  # mechanical gate: max [FACE] beats the screenplay may carry
    card_pause: Optional[float]  # build: title-card pause seconds (default 1.5)
    caption_windows: Optional[str]  # build: extra caption windows a-b,a-b (cold-open exception)
    envato_max: Optional[int]   # plan: Envato video budget (default scales with runtime, see _default_budgets)
    chatgpt_max: Optional[int]  # plan: ChatGPT image budget (default scales with runtime, see _default_budgets)
    coarse_sil: Optional[float]  # spine: the COARSE one-zone min-silence (default 0.7)
    sil_pre: Optional[float]     # spine: FINAL two-zone intro min-silence (default 0.25)
    sil_post: Optional[float]    # spine: FINAL two-zone body min-silence (default 0.5)
    pad_tail: Optional[float]    # spine: BOTH desilence passes, silence kept after the sentence before a cut (default 0)
    pad_head: Optional[float]    # spine: BOTH desilence passes, silence kept before the sentence after a cut (default = pad_tail)
    split: Optional[float]       # spine: the hook-end second for the two-zone pass
    bursts: Optional[str]        # spine: Mike's burst timestamps "a-b,c-d" (from the spine review)
    until: Required[str]    # stop after this gate is approved
    approve: list[str]      # gates approved on this invocation
    done: list[str]         # placeholder nodes marked done by hand on this invocation
    redo: list[str]         # nodes to re-run even if their artifact exists
    stub: Required[str]     # "" = real; ok|fail = structural test
    thread: str             # checkpoint thread (for the printed resume command)
    # bookkeeping
    steps: dict[str, dict[str, str]]
    status: str             # running | done | failed
    error: Optional[str]
    summary: dict[str, object]


def project_dir(state: LongformState) -> Path:
    """The project folder this run works in."""
    return Path(state["project_dir"])


def redo_requested(state: LongformState, node: str) -> bool:
    """True when this run was told to do `node` again (run.py --redo)."""
    return node in (state.get("redo") or [])
