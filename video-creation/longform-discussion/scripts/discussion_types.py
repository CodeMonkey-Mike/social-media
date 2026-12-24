"""discussion_types.py: the shapes discussion.py and topics_doc.py build (order D1-8, ticket T3, 2026-12-21).

Types only: importing this module runs nothing but definitions, and all_set() is the one function in it.
discussion.py, topics_doc.py and the modules cut out of discussion.py import it for real. discussion.py is run as a
script, so its own folder (this one) is first on sys.path when it loads, and all of them load after that. Line lives in
topics_layout.py and Section in topics_ruling.py, and topics_doc.py passes both on. They are imported here for the type
checker only, never at run time.

The dataset (circumstances.json) and a session (TOPICS.json), with every topic, tab and fact in them, are parsed JSON
whose keys are the files' own, so both scripts keep them as Json. Every other shape here is built by the scripts.
"""
from typing import TYPE_CHECKING, Any, TypeGuard, TypedDict

if TYPE_CHECKING:
    from topics_doc import Line, Section

Json = dict[str, Any]                        # a parsed JSON object: the dataset, a session, a topic, a tab, a fact
Piece = tuple[str, str | None, str | None]   # one run of a document line: (text, link or None, mark or None)


class ScanRow(TypedDict):
    """One dataset entry as `scan` read it (scan_entries), written to circumstances/last-scan.json."""
    id: str
    title: str
    state: str              # LIVE, QUIET or MANUAL
    readings: list[str]     # one line per check
    mike_flagged: bool


class NewTopic(TypedDict):
    """A topic heading Mike typed into TOPICS.docx that matches none of the session's (rule_from_doc)."""
    title: str
    notes: list[str]        # the lines he wrote under it, and his comments on it


class Ruling(TypedDict):
    """What rule_from_doc read out of the saved TOPICS.docx, for apply_ruling to write into the session."""
    order: list[int]                         # topic ids in the order their headings are left
    errors: list[str]
    general: list[str]                       # his notes above the first topic
    new_topics: list[NewTopic]
    sections: dict[int, list["Section"]]     # topic id -> its sections, in document order
    own: dict[int, list["Line"]]             # topic id -> every line the delivered document had for it
    claimed: set[int]                        # id() of every delivered Line found again in the document
    retitled: dict[int, str]                 # topic id -> the heading he reworded it to
    kept_video: list[tuple[str, str]]        # the (kind, text) title and thumbnail ideas he left in


def all_set(xs: list[str | None]) -> TypeGuard[list[str]]:
    """True when no item is None: what cmd_tabs' `missing` check has already made sure of for its tab targets."""
    return None not in xs
