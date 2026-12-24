"""builder_jobs.py: works out which agent builds which of a cover plan's assets in this round.

The files on the disk and the verdicts of the last round come in as values. Nothing is read here, and nobody is sent.
"""
from collections.abc import Iterable, Mapping, Set
from typing import NamedTuple

from asset_expectations import Expectation
from asset_reconcile import Found
from asset_verdicts import Verdict, passed
from qa_verdicts import qa_names_id, qa_stem

BUILDER_OF = {
    "envato": "envato-sourcer", "chatgpt": "image-gen", "receipt": "receipt-capturer", "clip-insert": "receipt-capturer",
    "chart": "chart-builder", "diagram": "chart-builder", "title": "slide-builder", "card": "slide-builder",
    "whiteboard": "whiteboard-builder",   # NOT in the parallel fan-out: the whiteboard lane (whiteboard_lane) drives it
}


class Job(NamedTuple):
    """What one builder has to do."""
    todo: list[Expectation]
    done: list[str]            # its ids that are there already


def _rejected(verdict: Verdict, ident: str, stems: Set[str]) -> bool:
    """Whether the verdict failed a file of this id that is not among its files any more."""
    stem = qa_stem(verdict.get("path", ""))
    return not passed(verdict) and qa_names_id(stem, ident) and stem not in stems


def _needs_building(asset: Found, last: Mapping[str, Verdict]) -> bool:
    # a partially rejected id (a FAILED state/crop file moved aside for rebuild while a sibling file remains) rebuilds too
    stems = {f.stem for f in asset.files}
    return not asset.files or any(_rejected(verdict, asset.expected["id"], stems) for verdict in last.values())


def builder_jobs(found: Iterable[Found], last: Mapping[str, Verdict], redo: bool) -> dict[str, Job]:
    """{builder: its job}, for each builder with something to build, as the plan's list first names them. `redo` builds
    everything again."""
    jobs: dict[str, Job] = {}
    for asset in found:
        job = jobs.setdefault(BUILDER_OF[asset.expected["kind"]], Job([], []))
        if redo or _needs_building(asset, last):
            job.todo.append(asset.expected)
        else:
            job.done.append(asset.expected["id"])
    return {builder: job for builder, job in jobs.items() if job.todo}
