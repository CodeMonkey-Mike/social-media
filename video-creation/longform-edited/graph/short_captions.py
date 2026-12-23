"""short_captions.py: how the short lane picks and groups its caption words (s_captions in short_graph.py calls these).

Kept out of short_graph.py because that file and s_captions are at their code-limits size. Three jobs:

fix_words(): the timecoded mishear fixes, applied to the words before they are grouped.
caption_rows(): the caption groups, built by build_captions.py ONCE PER SPAN, so a group never crosses a span seam, from the
words each span keeps (words_in_span: a word's MIDPOINT inside the span, minus the CUT SENTENCE'S TAIL at the in-point).
merge_groups(): two clean-ups on the final groups: a FLASH joins the group before it, a LONE mid-sentence word joins the next.

Why (solana short, 2026-12-14, final visual-qa): the hook caption read 'even go live. it.' The 'it.' is the last word of the
CUT line 'building on it.' (Whisper 4.92 to 5.10 against span 2's in-point 5.00, midpoint 5.01), never heard: the in-point
sits in silence. One builder run over every span's words grouped it with span 1's last words across the seam. And '12'
showed alone mid-sentence ('on november' / '12' / '2026, it').
"""
import json
import re
import subprocess
import sys
from pathlib import Path
from typing import Any, Optional

Row = tuple[float, str]                   # (final-time t, group text)
Group = tuple[float, str, float]          # (short t, group text, short e)

SENT_END = re.compile(r"[.!?][\"')\]]*$")
RAW_ROW = re.compile(r"\{\s*t:\s*([\d.]+)\s*,\s*h:\s*'((?:[^'\\]|\\.)*)'\s*\}")
EARLY_S = 0.05      # Whisper onsets run early: a span's first word may be stamped just before the in-point ('Inflation', reset)
TAIL_S = 0.12       # a word that runs less than this past the in-point is the cut sentence's tail, not the span's first word
FLASH_S = 0.3       # a group on screen under this reads as a flash (quant 2026-11-06)
LONE_GAP_S = 0.7    # a lone mid-sentence word joins the next group when that starts within this


def words_in_span(words: list[dict[str, Any]], a: float, b: float) -> list[dict[str, Any]]:
    """The words span [a, b) says. A word belongs when its MIDPOINT lies in [a - EARLY_S, b): an onset test welded a span's last
    word to the next sentence's early-stamped 'I' (every-job 2026-10-08, 'fast i'). At the IN-POINT, a word whose onset is
    before `a` is dropped when it ends a sentence or runs less than TAIL_S past `a`: that is the cut line's tail ('it.')."""
    out: list[dict[str, Any]] = []
    for w in words:
        s = float(w["start"])
        e = float(w.get("end", w["start"]))
        if not a - EARLY_S <= (s + e) / 2 < b:
            continue
        if s < a and (SENT_END.search(str(w["word"]).strip()) or e - a < TAIL_S):
            continue
        out.append(w)
    return out


def _span_segments(full: dict[str, Any], a: float, b: float) -> list[dict[str, Any]]:
    """The transcript's segments cut down to the words span [a, b) keeps (words_in_span); segments left empty are dropped."""
    segs: list[dict[str, Any]] = []
    for sg in full.get("segments", []):
        ws = words_in_span(list(sg.get("words", [])), a, b)
        if ws:
            segs.append({**sg, "words": ws, "text": " ".join(str(w["word"]).strip() for w in ws),
                         "start": ws[0]["start"], "end": ws[-1]["end"]})
    return segs


def _plain(token: object) -> str:
    """A word as it is compared: no case, no punctuation at its ends."""
    return str(token).strip().strip(".,!?;:\"()[]").lower().replace("\u2019", "'")


def _swap(words: list[dict[str, Any]], i: int, wrong: list[str], right: list[str]) -> None:
    """Rewrite words[i : i + len(wrong)] to `right`, in place. The words both share at the start and the end stay as they are, with
    their own times; what differs in between becomes ONE token over the same seconds ("is in" -> "isn't")."""
    a = 0
    while a < min(len(wrong), len(right)) and wrong[a] == _plain(right[a]):
        a += 1
    z = 0
    while z < min(len(wrong), len(right)) - a and wrong[-1 - z] == _plain(right[len(right) - 1 - z]):
        z += 1
    old, mid = words[i + a: i + len(wrong) - z], " ".join(right[a: len(right) - z])
    if not old or not mid:
        return
    tail = str(old[-1]["word"]).rstrip()
    mark = tail[len(tail.rstrip(".,!?;:")):] if mid[-1] not in ".,!?;:" else ""
    words[i + a: i + len(wrong) - z] = [{**old[0], "word": " " + mid + mark, "end": old[-1].get("end", old[-1]["start"])}]


def _fix_segment(words: list[dict[str, Any]], wrong: str, right: str, at: list[float], tol: float) -> None:
    """Apply one timecoded fix, in place, wherever the wrong words stand at one of its moments."""
    want = [_plain(x) for x in wrong.split()]
    for i in range(len(words) - len(want), -1, -1):
        run = words[i: i + len(want)]
        if [_plain(w["word"]) for w in run] == want and any(float(run[0]["start"]) - tol <= t <= float(run[-1]["end"]) + tol for t in at):
            _swap(words, i, want, right.split())


def fix_words(full: dict[str, Any], fixes: list[tuple[str, str, Optional[list[float]]]], tol: float = 0.3) -> dict[str, Any]:
    """The transcript with every TIMECODED mishear fix applied to its WORDS, before they are grouped. A fix applied to finished groups
    misses a phrase the grouping splits: quantum 2026-12-23, "It is in a slope" -> "It isn't a slope" fell across 'it is in a' /
    'slope where', and the short was about to say the opposite of what he said. Untimed fixes stay with the group pass."""
    segs = [{**sg, "words": [dict(w) for w in sg.get("words", [])]} for sg in full.get("segments", [])]
    for wrong, right, at in fixes:
        for sg in segs if at and wrong.split() else []:
            _fix_segment(sg["words"], wrong, right, at or [], tol)
    return {**full, "segments": segs}


def caption_rows(builder: Path, full: dict[str, Any], spans: list[dict[str, Any]],
                 work: Path) -> tuple[list[Row], list[tuple[float, float]], Optional["subprocess.CompletedProcess[str]"]]:
    """Run `builder` (build_captions.py, montserrat 2/4) on each spoken span's words on its own. Returns the groups as
    (final-time t, text) rows, sorted, and every kept word's (start, end) (the group END is its last word's end).
    A SILENT span (a held still; its VO is generated silence) says nothing and gets no run. The third value is the FAILED
    builder run (the caller reports it), else None."""
    rows: list[Row] = []
    wl: list[tuple[float, float]] = []
    spoken = [s for s in spans if not s.get("silent")]
    for k, s in enumerate(spoken, 1):
        a, b = float(s["src_start"]), float(s["src_end"])
        segs = _span_segments(full, a, b)
        if not segs:
            continue
        wl += [(float(w["start"]), float(w.get("end", w["start"]))) for sg in segs for w in sg["words"]]
        src, raw = work / f"FINAL-TIME-words.span-{k:02d}.json", work / f"captions.raw.span-{k:02d}.ts"
        src.write_text(json.dumps({**full, "segments": segs}, ensure_ascii=False), encoding="utf-8")
        r = subprocess.run([sys.executable, str(builder), "--words", str(src), "--style", "montserrat", "--max-words", "2",
                            "--max-short", "4", "--var", "ZCAPTIONS", "--out", str(raw)], capture_output=True, text=True)
        if r.returncode != 0 or not raw.is_file():
            return sorted(rows), sorted(wl), r
        # the captured h is still JS-escaped (they\'re): unescape it, or the re-escape at write time doubles it (growth-vs-product)
        rows += [(float(t), re.sub(r"\\(.)", r"\1", h)) for t, h in RAW_ROW.findall(raw.read_text(encoding="utf-8"))]
    return sorted(rows), sorted(wl), None


def _fits_2_4(text: str) -> bool:
    """The house 2/4 rule: at most 2 words, or up to 4 when every word is 4 characters or fewer (punctuation aside)."""
    words = text.split()
    return len(words) <= 2 or (len(words) <= 4 and all(len(re.sub(r"[^\w$%]", "", w)) <= 4 for w in words))


def _window(t: float, windows: list[list[float]]) -> int:
    return next((i for i, (x, y) in enumerate(windows) if x - 0.01 <= t < y), -1)


def _merge_flashes(kept: list[Group]) -> list[Group]:
    """A FLASH (on screen under FLASH_S) joins the group before it when that one runs straight into it ('group.' for 4 frames,
    quant 2026-11-06); that group then holds until the flash's word ends."""
    out: list[Group] = []
    for i, (t, h, e) in enumerate(kept):
        nxt = kept[i + 1][0] if i + 1 < len(kept) else float("inf")
        if out and min(nxt, e) - t < FLASH_S and t - out[-1][2] < 0.1:
            out[-1] = (out[-1][0], f"{out[-1][1]} {h}", max(out[-1][2], e))
        else:
            out.append((t, h, e))
    return out


def _joins_next(g: Group, nxt: Group, windows: list[list[float]]) -> bool:
    """A LONE mid-sentence word (one word, no sentence end) joins the next group when that starts within LONE_GAP_S in the SAME
    caption window and the result still fits the 2/4 rule ('12' + '2026, it'; solana 2026-12-14)."""
    (t, h, e), (t2, h2, _) = g, nxt
    lone = len(h.split()) == 1 and not SENT_END.search(h)
    return bool(lone and t2 - e < LONE_GAP_S and _window(t, windows) == _window(t2, windows) >= 0 and _fits_2_4(f"{h} {h2}"))


def merge_groups(kept: list[Group], windows: list[list[float]]) -> list[Group]:
    """The final groups (short seconds), cleaned in two passes: the flashes (_merge_flashes), then the lone words (_joins_next)."""
    groups = _merge_flashes(kept)
    out: list[Group] = []
    i = 0
    while i < len(groups):
        if i + 1 < len(groups) and _joins_next(groups[i], groups[i + 1], windows):
            (t, h, e), (_, h2, e2) = groups[i], groups[i + 1]
            out.append((t, f"{h} {h2}", max(e, e2)))
            i += 2
        else:
            out.append(groups[i])
            i += 1
    return out
