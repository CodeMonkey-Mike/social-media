#!/usr/bin/env python
"""spoken_text.py: only the words Mike SAYS in a SCRIPT.md, in order, the way a listener hears them.

Why (Mike, 2026-12-04, Architecture-decisions: "A lot of times, I'm trying to decipher your phrasing ... if I'm explaining
this to somebody in person, are they going to be wondering what the hell I'm talking about?"): a script is judged by ear,
and the page hides that. The tags, the `[SHOW]` lines and the CARDS table explain things the listener never gets. This
prints what is left: the transcript the cold reader reads (cold-read.md, this folder) and the word count the runtime
note is sized from.

  python spoken_text.py "media/standard/<p>/SCRIPT.md" [--from CH6] [--out <file>]

Each spoken line is printed as `<script line number>: <the words>` under its chapter heading. `--from CH6` marks where
the part under review starts (everything before it is printed under ALREADY HEARD, for context). The last line is the
machine line: SPOKEN-TEXT lines=N words=N chapters=N (and the words per chapter above it).
"""
import argparse
import io
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import script_common as SC  # noqa: E402

if isinstance(sys.stdout, io.TextIOWrapper):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def chapter_key(section: str | None) -> str:
    m = re.match(r"^\s*(CH\s*\d+|SLIDE\s*\d+)", section or "", re.I)
    return re.sub(r"\s+", "", m.group(1)).upper() if m else (section or "").strip()


def build(text: str, start: str | None = None) -> tuple[list[str], dict[str, int], list[str], int]:
    p = SC.parse(text)
    out, counts, order = [], {}, []
    started = start is None
    if not started:
        out.append("===== ALREADY HEARD (context only, not under review) =====")
    cur = None
    for e in p["lines"]:
        if e["tag"] not in SC.SPOKEN_TAGS or not e["text"]:
            continue
        key = chapter_key(e["section"])
        if key != cur:
            if not started and start and key == start.upper():
                started = True
                out.append("")
                out.append("===== UNDER REVIEW (report on these chapters) =====")
            out.append("")
            assert e["section"] is not None     # a spoken line only ever sits under a `## CH<n>` heading
            out.append(f"## {e['section'].strip()}")
            cur = key
            order.append(key)
        out.append(f"{e['n']}: {e['text']}")
        counts[key] = counts.get(key, 0) + len(e["text"].split())
    return out, counts, order, sum(1 for e in p["lines"] if e["tag"] in SC.SPOKEN_TAGS and e["text"])


def main() -> None:
    ap = argparse.ArgumentParser(description="The spoken words of a SCRIPT.md, as a listener hears them.")
    ap.add_argument("script")
    ap.add_argument("--from", dest="start", default=None, help="the first chapter under review, e.g. CH6")
    ap.add_argument("--out", default=None, help="also write the transcript to this file")
    a = ap.parse_args()
    sp = Path(a.script)
    if not sp.is_file():
        print(f"no such file: {sp}")
        print("SPOKEN-TEXT lines=0 words=0 chapters=0")
        sys.exit(1)
    lines, counts, order, n = build(sp.read_text(encoding="utf-8"), a.start)
    body = "\n".join(lines).strip() + "\n"
    if a.out:
        op = Path(a.out)
        op.parent.mkdir(parents=True, exist_ok=True)
        op.write_text(body, encoding="utf-8", newline="\n")
    else:
        print(body)
    print("words per chapter: " + ", ".join(f"{k} {counts[k]}" for k in order))
    print(f"SPOKEN-TEXT lines={n} words={sum(counts.values())} chapters={len(order)}")


if __name__ == "__main__":
    main()
