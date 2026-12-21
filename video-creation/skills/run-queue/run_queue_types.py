"""run_queue_types.py: the shapes run_queue.py builds itself (order D1-8, ticket T4, 2026-12-21).

Types only: importing this module runs nothing but definitions. run_queue.py imports it under TYPE_CHECKING only,
because both names annotate local variables, which Python never evaluates: the run queue every video run loads imports
nothing new at run time.

The queue file (state/queue.json) is parsed JSON, so run_queue.py keeps what it reads back from it as dict[str, Any].
A QueueEntry is the one entry turn() creates for its own run before it writes it there.
"""
from io import BufferedWriter
from typing import Literal, TypedDict


class QueueEntry(TypedDict):
    """One run in state/queue.json, as turn() creates it (run-queue.md). pstart is the process start time (0 when it
    can't be read); started_at stays None until the run takes its turn."""
    id: str
    label: str
    kind: str
    project: str
    pid: int
    pstart: int
    queued_at: str
    started_at: str | None
    status: Literal["running", "waiting"]
    skip: bool


class PopenKw(TypedDict):
    """The keyword arguments _spawn_detached passes to subprocess.Popen on both of its tries: no console input, the log
    file for both output streams, and the environment of a detached run."""
    stdin: int
    stdout: BufferedWriter
    stderr: int
    close_fds: bool
    env: dict[str, str]
