"""topics_docx_read.py: reads a saved TOPICS.docx back as paragraphs (cut from topics_doc.py, order D3-1, ticket T20).

It reads the raw XML on purpose: a tracked deletion is still in the file, and a library's paragraph text can miss tracked
insertions. Mike's .docx files open in LibreOffice by default, and Word works too, so both apps' saved files are read here.
What the paragraphs mean is topics_ruling.py's.
"""
import re
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

Paragraph = tuple[str, int, list[str]]   # (text, heading level or 0, [comment texts])

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"


def open_in(path: Path):
    """-> the app holding this file open, or None. Word locks the file. LibreOffice does not: it leaves a lock file beside it,
    so a plain lock test would call a document open in LibreOffice closed and miss its unsaved deletions."""
    if path.with_name(f".~lock.{path.name}#").is_file():
        return "LibreOffice"
    try:
        with open(path, "r+b"):
            return None
    except PermissionError:
        return "Word"


def live_text(node: ET.Element) -> str:
    """The text a reader sees: tracked deletions and the source side of a tracked move do not count."""
    out = []
    for child in node:
        if child.tag in (W + "del", W + "moveFrom", W + "pPr", W + "rPr"):
            continue
        if child.tag == W + "t":
            out.append(child.text or "")
        elif child.tag == W + "noBreakHyphen":
            out.append("-")
        elif child.tag in (W + "tab", W + "br"):
            out.append(" ")
        else:
            out.append(live_text(child))
    return "".join(out)


def comment_texts(z: zipfile.ZipFile) -> dict[str | None, str]:
    """-> comment id -> what it says."""
    notes: dict[str | None, str] = {}
    if "word/comments.xml" in z.namelist():
        for c in ET.fromstring(z.read("word/comments.xml")).iter(W + "comment"):
            notes[c.get(W + "id")] = " ".join(" ".join(live_text(p) for p in c.iter(W + "p")).split())
    return notes


def heading_levels(styles: ET.Element) -> dict[str | None, int]:
    """-> style id -> 1 or 2, for the two styles that are a topic's and a tab's heading."""
    # An app or a localized install can rename a style's id, but the name inside the file stays "heading 1".
    levels: dict[str | None, int] = {}
    for st in styles.iter(W + "style"):
        name = st.find(W + "name")
        m = re.fullmatch(r"heading ([12])", name.get(W + "val", "").lower()) if name is not None else None
        if m:
            levels[st.get(W + "styleId")] = int(m.group(1))
    return levels


def paragraphs(body: ET.Element, levels: dict[str | None, int], notes: dict[str | None, str]) -> list[Paragraph]:
    """Every non-empty paragraph under `body`, in document order."""
    out: list[Paragraph] = []
    for p in body.iter(W + "p"):
        props = p.find(W + "pPr")
        style = props.find(W + "pStyle") if props is not None else None
        level = levels.get(style.get(W + "val"), 0) if style is not None else 0
        text = " ".join(live_text(p).split())
        comments = [notes[r.get(W + "id")] for r in p.iter(W + "commentReference") if notes.get(r.get(W + "id"))]
        if text or comments:
            out.append((text, level, comments))
    return out


def read_doc(path: Path) -> list[Paragraph]:
    """-> [(text, heading level or 0, [comment texts])], every non-empty paragraph in document order."""
    with zipfile.ZipFile(path) as z:
        body = ET.fromstring(z.read("word/document.xml"))
        styles = ET.fromstring(z.read("word/styles.xml"))
        notes = comment_texts(z)
    return paragraphs(body, heading_levels(styles), notes)
