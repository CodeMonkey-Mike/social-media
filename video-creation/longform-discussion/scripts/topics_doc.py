#!/usr/bin/env python
"""
topics_doc.py - a session's topic list as a .docx Mike narrows by deleting (Mike, 2026-11-05).

Why a document: he reads the list and cuts it down to what he wants to say. Markdown reads well only in preview, and the
preview cannot be edited. So TOPICS.docx is the deliverable AND the ruling: what is still in the saved file is what he approved.
His .docx files open in LibreOffice by default, and Word works too, so both apps' saved files are read here.

The shape is the way he records: topic > tab > what to say while that tab is on screen (Mike: "If I'm on a tab, I need to
know what to talk about"). Each tab is a Heading 2, so deleting one in the Navigator takes its facts with it.

build_doc()     writes it from TOPICS.json (python-docx).
rule_from_doc() reads the saved file back into a ruling. It reads the raw XML on purpose: a tracked deletion is still in the
                file, and a library's paragraph text can miss tracked insertions. apply_ruling() writes it into the session.

What each edit means:
  a topic's heading gone        topic rejected
  order of the topic headings   the running order
  a tab's heading gone          tab dropped, with whatever was deleted along with it
  order of the tab headings     the order he opens them
  a fact / caution / line gone  dropped from the session (a deleted clip never downloads)
  a line under another tab      moved there, so "this fact belongs on that tab" is fixed by moving it
  a line above a topic's tabs   said on camera with no tab
  a line reworded               the item stays, his wording is recorded and printed for a check
  a line that matches nothing   his note on that tab or topic (a comment counts too)
  a new heading                 a new topic or tab for me to find, never auto-approved
  title ideas left at the top   the titles he is still considering

This file is the way in: discussion.py takes everything from here. Each job is in a module beside it (order D3-1, 2026-12-24):
  topics_layout.py      what the document says, as lines
  topics_docx_write.py  the .docx made from those lines
  topics_docx_read.py   a saved .docx read back as paragraphs
  topics_ruling.py      the ruling worked out of the paragraphs that are left
  topics_apply.py       the ruling written into the session
"""
from pathlib import Path

from discussion_types import Json, Ruling
from topics_apply import apply_ruling as apply_ruling
from topics_docx_read import live_text as live_text
from topics_docx_read import open_in as open_in
from topics_docx_read import read_doc as read_doc
from topics_docx_write import build_doc as build_doc
from topics_layout import Line as Line
from topics_layout import clock_s as clock_s
from topics_layout import est_minutes as est_minutes
from topics_layout import layout as layout
from topics_layout import length_line as length_line
from topics_layout import preface_lines as preface_lines
from topics_layout import short_date as short_date
from topics_layout import timestamp_link as timestamp_link
from topics_layout import video_lines as video_lines
from topics_ruling import Section as Section
from topics_ruling import delivered, ruling_from
from topics_ruling import norm as norm


def rule_from_doc(path: Path, s: Json) -> Ruling:
    """Read the saved document into a ruling, without changing the session."""
    sent = delivered(s)
    return ruling_from(sent, read_doc(path))
