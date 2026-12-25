"""sound_rows.py: reads what one sound row of the event log says: which file, from when, how loud, which part of it. Each
function reads one thing out of the row's `body`, the text behind its tag."""
from __future__ import annotations

import re
from typing import NamedTuple

FILE_RE = re.compile(r"([A-Za-z0-9_/ .()-]+?\.(?:wav|mp3))")
PAREN_FILE_RE = re.compile(r"\(\s*([A-Za-z0-9_/ .-]+?\.(?:wav|mp3))\s*[,)]")


class InPause(NamedTuple):
    after: float                     # seconds after the pause's first frame
    at: float | None                 # the pause's source second, when the row names it


def tc(s: str) -> float:
    if ":" in s:
        m, sec = s.split(":")
        return int(m) * 60 + float(sec)
    return float(s)


def wants_no_sound(body: str) -> bool:
    return re.match(r"\s*layer:\s*none", body) is not None


def file_name(body: str) -> str | None:
    """The .wav / .mp3 the row names, without its folder."""
    # the event-log form is `name (dir/file.wav, mood_class ...)`: read the path inside the parentheses first;
    # file_re alone swallowed the label too ("Boom 2 (Boom 2.wav") and the SFX was dropped as not found
    fm = PAREN_FILE_RE.search(body) or FILE_RE.search(body)
    return fm.group(1).strip().split("(")[-1].strip().split("/")[-1] if fm else None


def sound_id(body: str) -> str | None:
    """The id the row begins with, when it names no file."""
    # a namespaced id (`kt:swoosh-4`, lets-get-rich 2026-11-01: 72 kinetic-text rows were silently dropped because
    # the id read as "kt") resolves on the part after the colon
    idm = re.match(r"\s*(?:[A-Za-z]+:)?([A-Za-z0-9_-]+)", body)
    return idm.group(1) if idm else None


def file_start(body: str) -> float | None:
    """The source second the row starts its file at."""
    # case-insensitive (2026-10-27): edit-plan-author writes `FILE START`, and the case-sensitive match silently
    # placed every such row at its row time (only-18: a downlifter peaking 1.8 s after its music drop)
    st = re.search(r"(?:file start|starts at)\s*(\d+:\d\d\.\d+|\d+(?:\.\d+)?)", body, re.I)
    return tc(st.group(1)) if st else None


def in_pause(body: str) -> InPause | None:
    # `in-pause +X s [at <source s>]` (lets-get-rich FINAL note 2026-11-01): a sound placed INSIDE a beat pause, X s after
    # its first frame (source time holds during a pause, so a `file start` cannot name a moment in it). The order Mike
    # asked for: the line ends, the riser hits (+0.10), THEN the headline + cash register (+1.0), then the next line.
    ip = re.search(r"in-pause\s*\+\s*(\d+(?:\.\d+)?)\s*s(?:\s+at\s+(\d+(?:\.\d+)?))?", body, re.I)
    return InPause(float(ip.group(1)), float(ip.group(2)) if ip.group(2) else None) if ip else None


def mix_gain(body: str) -> float | None:
    # a row-level `MIX GAIN -24 dB` overrides --sfx-db (Mike's draft note: one riser buried the VO)
    mg = re.search(r"MIX GAIN\s*(-?\d+(?:\.\d+)?)\s*dB", body)
    return float(mg.group(1)) if mg else None


def played_part(body: str, ends_on_its_peak: bool) -> list[float] | None:
    """The part of the file that is heard, [from, to]. None = all of it."""
    pm = re.search(r"play\s+(\d+(?:\.\d+)?)\s*-\s*(\d+(?:\.\d+)?)", body)
    if pm:
        return [float(pm.group(1)), float(pm.group(2))]
    pk = re.search(r"measured peak\s*(\d+(?:\.\d+)?)\s*s", body) if ends_on_its_peak and "CUT ON" in body else None
    return [0.0, float(pk.group(1)) + 0.05] if pk else None   # the riser ENDS on its peak = the hit


def fade_in(body: str) -> float | None:
    fi = re.search(r"(\d+(?:\.\d+)?)\s*s fade-in", body)
    return float(fi.group(1)) if fi else None


def fade_out(body: str) -> float | None:
    fo = re.search(r"(\d+(?:\.\d+)?)\s*s fade-out", body)
    return float(fo.group(1)) if fo else None
