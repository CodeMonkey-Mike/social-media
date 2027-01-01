"""script_common.py: the SCRIPT.md parser shared by lint_script.py and cue_script.py.

The format is documented in script.md (this folder); SCRIPT.reference.md is the lint-clean skeleton.
Nothing here judges the script: it only reads it into a structure. lint_script.py is the gate.

A SCRIPT.md is WRITTEN like a longform-edited screenplay (Mike 2026-11-16: "why make this file any different?"): the
same tags, each with its emoji and in code ticks, under the same `## CH<n> - <TITLE>` headings.
  spoken:  `[SCREENSHARE]` the recording as filmed  |  `[COVER]` a card fills the whole frame
           `[FACE]` Mike on his full-camera OBS scene, his face centred (at most FACE_SCENES_MAX scenes; 2026-11-22)
           `[FACE CIRCLE]` a cover with his webcam face in a circle over it (2027-01-01). It IS a cover everywhere: it is
           read as a `COVER` line with `face_circle` True, so its `[SHOW]` line, its window and its run work the same way
  silent:  `[SHOW]` <card>[.<state>]: what is on screen for the `[COVER]` lines ABOVE it (back to the previous `[SHOW]`
           line, `[SCREENSHARE]` line or heading)  |  `[NOTE]` a note to Mike
           `[INSERT]` CLIP-<NAME>: third-party clips, each with its OWN voice, spliced in after the spoken line above it
           (2026-11-25, longest-bear; ../clip-insert/clip-insert.md): the recording pauses, the clips play full frame
So a `[COVER]` line carries no card name: its card and state come from the `[SHOW]` line under it.

parse(text) -> {
  "settings": {key: value}            the header table (before the first `## ` heading)
  "cards":    {id: {"kind", "shows", "states": [..], "numbers", "n"}}   the `## CARDS` table
  "lines":    [ {"n", "tag", "card", "state", "text", "raw", "section"} ]   every SPOKEN line under a chapter heading
                                      (a `[COVER]` line's card / state are filled in from its `[SHOW]` line)
  "shows":    [ {"n", "card", "state", "text", "lines": [n, ..]} ]   every `[SHOW]` line + the `[COVER]` lines it covers
  "tagged":   [ (n, tag, written) ]   every known tag, and whether it is written the screenplay way (emoji + code ticks)
  "problems": [ (n, message) ]        structural problems found while reading (lint turns them into FAILs)
  "inserts":  [ {"n", "id", "text", "after", "after_tag"} ]   every `[INSERT]` line: its clip id (None on a malformed
                                      line, a problem above), what plays, and the n and tag of the last spoken line before
                                      it (None when there is none)
}
`text` is what Mike says: the line after its tag with every `(parenthesis)` direction removed.
"""
import re

from presentation_script_types import Card, Insert, Parsed, ScriptLine, Show

# `whiteboard` (2026-11-25, longest-bear): a hand-drawn beat rendered by the whiteboard-builder's Remotion comp to
# assets/whiteboard/<id>.mp4 (1920x1080, no audio); like an animated chart it is ONE clip over its lines, with no states.
KINDS = ("card", "chart-still", "animated-chart", "whiteboard")
SETTINGS = ("project", "channel", "silence", "enhance speech")
# The EXTRAS Mike may name when he starts the video (2026-11-15; script.md, "The extras"): optional header rows, a
# missing row = off. `vertical` on | off (the full 9:16 cut), `short` off | on | <seconds> (on = 30), `yt post` on | off.
EXTRAS = ("vertical", "short", "yt post")
SHORT_DEFAULT_S = 30
SPOKEN_TAGS = ("COVER", "SCREENSHARE", "FACE")
# The one tag of two words (Mike 2027-01-01; script.md, "Face circles"): parse() reads it as a `COVER` line with `face_circle`.
CIRCLE_TAG = "FACE CIRCLE"
# a FACE SCENE = consecutive `[FACE]` lines (a `[NOTE]` between them does not split it). Mike 2026-11-22: "a few screenshare
# scenes, and up to 2 face scenes" (script.md, "Face scenes"); raised to 3 on 2026-11-25 (longest-bear: "Raise the cap to 3").
FACE_SCENES_MAX = 3
SILENT_TAGS = ("SHOW", "NOTE", "INSERT")
# How each tag is WRITTEN: its emoji, then the tag in code ticks, exactly as a longform-edited screenplay writes it, so a
# script previews like a screenplay. The emoji are the screenplay lint's own table (lint_screenplay.EMOJI); this copy
# keeps the parser import-free and lint_script.py fails if the two ever differ.
EMOJI = {"SCREENSHARE": "\U0001F5A5️", "COVER": "\U0001F5E3️", "FACE": "\U0001F464", CIRCLE_TAG: "\U0001F535", "SHOW": "\U0001F3AC", "NOTE": "\U0001F4AC",
         "INSERT": "\U0001F39E️"}

TAG_RE = re.compile(r"^\[([A-Za-z][A-Za-z-]*)(?:[ \t]+([^\]]*))?\][ \t]*(.*)$")
LEAD = re.compile(r"^([^\x00-\x7f]+)[ \t]*")             # the tag's emoji
TICKED_TAG = re.compile(r"^`(\[[^\]`]*\])`")             # the tag in code ticks (a gray chip in the Markdown preview)
INSERT_REF = re.compile(r"^`?(CLIP-[A-Za-z0-9-]+)`?[ \t]*:[ \t]*(.*)$")        # `[INSERT]` CLIP-<NAME>: what plays
SHOW_REF = re.compile(r"^`?([A-Za-z][A-Za-z0-9_-]*?)(?:\.([A-Za-z0-9_-]+))?`?[ \t]*:[ \t]*(.*)$")
CHAPTER_RE = re.compile(r"^(?:CH[ \t]*\d|SLIDE\b)", re.I)  # `## CH3 - THE GRAPH` (the screenplay's heading); `## SLIDE 3 - ...` still reads
PAREN = re.compile(r"\([^()]*\)")
SEP_ROW = re.compile(r"^\|[\s:|-]+\|?$")
LIST_MARK = re.compile(r"^(?:[-*+]|\d+\.)[ \t]+")


def cells(row: str) -> list[str]:
    return [c.strip() for c in row.strip().strip("|").split("|")]


def spoken_text(rest: str) -> str:
    """The words Mike says: the tagged line without its `(directions)`, whitespace squeezed."""
    prev = None
    while prev != rest:                     # nested parentheses: peel from the inside out
        prev, rest = rest, PAREN.sub(" ", rest)
    return re.sub(r"\s+", " ", rest).strip()


def read_tag(m: re.Match[str]) -> tuple[str, str, str]:
    """(the tag, what else is in its brackets, the rest of the line). The tag of two words is one tag, not a tag and an argument."""
    tag, arg, rest = m.group(1).upper(), (m.group(2) or "").strip().strip("`"), m.group(3)
    return (CIRCLE_TAG, "", rest) if f"{tag} {arg.upper()}" == CIRCLE_TAG else (tag, arg, rest)


def spoken_line(n: int, tag: str, rest: str, raw: str, section: str | None) -> ScriptLine:
    """One spoken line. A `[FACE CIRCLE]` line is a cover in every way; only the circle over it is its own."""
    line: ScriptLine = {"n": n, "tag": tag, "card": None, "state": None, "text": spoken_text(rest), "raw": raw, "section": section}
    if tag == CIRCLE_TAG:
        line.update(tag="COVER", face_circle=True)
    return line


def parse(text: str) -> Parsed:
    settings, cards, lines, shows, tagged, problems = {}, {}, [], [], [], []
    inserts: list[Insert] = []
    section, kind = None, "head"            # head | cards | slide | other
    pending: list[ScriptLine] = []          # the `[COVER]` lines still waiting for the `[SHOW]` line under them

    def scene_ends() -> None:
        for e in pending:
            problems.append((e["n"], "a `[COVER]` line with no `[SHOW]` line under it: the `[SHOW]` line names the card that "
                                     "covers it (`[SHOW]` <card>: what it shows) and comes before the next `[SCREENSHARE]` "
                                     "line or heading"))
        pending.clear()

    for n, raw in enumerate(text.splitlines(), 1):
        s = raw.strip()
        if re.match(r"^##\s+", s):
            scene_ends()
            section = re.sub(r"^##\s+", "", s).strip()
            up = section.upper()
            kind = "cards" if up.startswith("CARDS") else "slide" if CHAPTER_RE.match(up) else "other"
            continue
        if not s or s.startswith("#") or s.startswith(">") or s.startswith("<!--"):
            continue
        if s.startswith("|"):
            if SEP_ROW.match(s):
                continue
            c = cells(s)
            if kind == "head" and len(c) >= 2 and c[0].lower().strip("`") == "covers":
                # a cover always fills the whole frame: there is no setting for it (Mike 2026-11-14; script.md)
                problems.append((n, "remove the `covers` row from the header: a cover always fills the whole frame, there is no "
                                    "setting for it (scripted = screen-share scenes + full-screen cover scenes)"))
            elif kind == "head" and len(c) >= 2 and c[0].lower().strip("`") in SETTINGS + EXTRAS:
                settings[c[0].lower().strip("`")] = c[1]
            elif kind == "cards" and c and c[0].lower() != "id":
                cid = c[0].strip("`")
                row: Card = {"kind": (c[1].lower().strip("`") if len(c) > 1 else ""), "shows": c[2] if len(c) > 2 else "",
                       "states": [x.strip().strip("`") for x in re.split(r"[,;]", c[3]) if x.strip().strip("`- ")] if len(c) > 3 else [],
                       "numbers": c[4] if len(c) > 4 else "", "n": n}
                if cid in cards:
                    problems.append((n, f"card id {cid} is listed twice in the CARDS table"))
                cards[cid] = row
            continue
        body = LIST_MARK.sub("", s)
        lead = LEAD.match(body)
        emoji = lead.group(1) if lead else ""
        body = body[lead.end():] if lead else body
        ticked = bool(TICKED_TAG.match(body))
        m = TAG_RE.match(TICKED_TAG.sub(r"\1", body))
        if m:
            tag, arg, rest = read_tag(m)
            if kind != "slide":
                problems.append((n, f"a tagged line outside a `## CH<n>` section ({section or 'the header'}): {s[:60]}"))
                continue
            if tag in EMOJI:
                tagged.append((n, tag, ticked and emoji == EMOJI[tag]))
            if tag == "NOTE":
                continue                     # a note to Mike: never spoken, never cued
            if tag == "INSERT":
                scene_ends()                 # the covers above it need their `[SHOW]` line first
                r = None if arg else INSERT_REF.match(rest.strip())
                prev = lines[-1] if lines else None
                if not r:
                    problems.append((n, "`[INSERT]` starts with the clip's id, then a colon: `[INSERT]` CLIP-<NAME>: what plays "
                                        f"(clips with their own voice, spliced in after the line above): {s[:60]}"))
                inserts.append({"n": n, "id": r.group(1) if r else None, "text": (r.group(2) if r else rest).strip(),
                                "after": prev["n"] if prev else None, "after_tag": prev["tag"] if prev else None})
                continue
            if tag == "SHOW":
                r = None if arg else SHOW_REF.match(rest.strip())
                sh: Show = {"n": n, "card": r.group(1) if r else None, "state": r.group(2) if r else None,
                      "text": (r.group(3) if r else rest).strip(), "lines": [e["n"] for e in pending]}
                if not r:
                    problems.append((n, "`[SHOW]` starts with the card it shows, then a colon: `[SHOW]` <card>: what it shows, or "
                                        f"`[SHOW]` <card>.<state>: what is lit: {s[:60]}"))
                elif not pending:
                    problems.append((n, "a `[SHOW]` line with no `[COVER]` line above it: it names the card for the `[COVER]` lines "
                                        "since the last `[SHOW]` (what a `[SCREENSHARE]` scene shows goes in a `[NOTE]`)"))
                for e in pending:
                    e["card"], e["state"] = sh["card"], sh["state"]
                pending.clear()              # a broken `[SHOW]` is reported once, here, not again per line above it
                shows.append(sh)
                continue
            entry = spoken_line(n, tag, rest, raw, section)
            if entry["tag"] == "COVER":
                if arg:
                    problems.append((n, "`[COVER]` takes no card name: the `[SHOW]` line under it names the card, the way a "
                                        f"screenplay is written: {s[:60]}"))
                pending.append(entry)
            elif tag in ("SCREENSHARE", "FACE"):
                scene_ends()
                if arg:
                    problems.append((n, f"`[{tag}]` takes no argument (the recording plays as filmed"
                                        + (", his face centred" if tag == "FACE" else "") + f"): {s[:60]}"))
            lines.append(entry)
            continue
        if kind != "slide":
            continue                         # prose outside the chapter sections is a note
        if s.startswith("(") and s.endswith(")"):
            continue                         # a direction on its own line, never spoken
        if re.fullmatch(r"\*\*[^*]+\*\*:?", s):
            continue                         # a bold signpost label on its own line
        lines.append({"n": n, "tag": None, "card": None, "state": None, "text": spoken_text(s), "raw": raw, "section": section})
    scene_ends()
    return {"settings": settings, "cards": cards, "lines": lines, "shows": shows, "tagged": tagged, "problems": problems,
            "inserts": inserts}


def extras(settings: dict[str, str]) -> tuple[dict[str, bool | int], list[str]]:
    """The extras named in the header -> ({"vertical": bool, "short": seconds (0 = off), "yt_post": bool}, [problems]).
    A missing row is off. `short` takes off | on (= SHORT_DEFAULT_S) | a number of seconds ("30", "45 s")."""
    out, bad = {"vertical": False, "short": 0, "yt_post": False}, []
    for key, name in (("vertical", "vertical"), ("yt post", "yt_post")):
        v = (settings.get(key) or "off").strip().strip("`").lower()
        if v not in ("on", "off"):
            bad.append(f"header: `{key}` must be on | off, got '{settings.get(key)}'")
        out[name] = v == "on"
    v = (settings.get("short") or "off").strip().strip("`").lower()
    m = re.fullmatch(r"(\d+)\s*(?:s|sec|secs|seconds)?", v)
    if v in ("on", "off"):
        out["short"] = SHORT_DEFAULT_S if v == "on" else 0
    elif m and 15 <= int(m.group(1)) <= 60:
        out["short"] = int(m.group(1))
    else:
        bad.append(f"header: `short` must be off | on | a length in seconds from 15 to 60, got '{settings.get('short')}'")
    return out, bad


def face_scenes(lines: list[ScriptLine]) -> list[list[int]]:
    """[[line n, ...], ...]: the FACE SCENES, each a run of consecutive `[FACE]` lines (spoken lines only, so a `[NOTE]`
    or a `[SHOW]` line between two `[FACE]` lines never splits a scene)."""
    out, prev = [], None
    for e in lines:
        if e["tag"] == "FACE":
            if prev == "FACE":
                out[-1].append(e["n"])
            else:
                out.append([e["n"]])
        prev = e["tag"]
    return out


def card_file(card: str, state: str | None) -> str:
    """The still's file name for a card / state: `<id>.png` or `<id>-<state>.png` (the builders' naming)."""
    return f"{card}-{state}.png" if state else f"{card}.png"
