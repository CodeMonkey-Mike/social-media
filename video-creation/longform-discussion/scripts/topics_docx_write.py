"""topics_docx_write.py: writes TOPICS.docx, the document Mike narrows (cut from topics_doc.py, order D3-1, ticket T20).

build_doc() is the way in. What the document says is topics_layout.py's; here is only how it looks. python-docx is
imported inside the functions, never at the top, so discussion.py's other commands and the tests CI runs work without it.
"""
import re
from pathlib import Path
from typing import Any

from discussion_types import Json
from topics_layout import BODY, BULLET, TAB, TOPIC, layout, preface_lines, video_lines

INSPIRE_RGB, HIGHLIGHT_RGB = "0B7A53", "8A6D00"
FONT = "Calibri"
LINK_RGB, MUTED_RGB, WARN_RGB, INK_RGB = "0563C1", "595959", "9C2A00", "1F2933"


def set_font(style: Any, size: float, bold: bool | None = None, rgb: str | None = None) -> None:
    from docx.oxml.ns import qn
    from docx.shared import Pt, RGBColor

    style.font.name, style.font.size = FONT, Pt(size)
    if bold is not None:
        style.font.bold = bold
    if rgb:
        style.font.color.rgb = RGBColor.from_string(rgb)
    fonts = style.element.get_or_add_rPr().get_or_add_rFonts()
    for attr in ("asciiTheme", "hAnsiTheme", "eastAsiaTheme", "cstheme"):   # a theme font beats the named one
        fonts.attrib.pop(qn(f"w:{attr}"), None)
    fonts.set(qn("w:eastAsia"), FONT)


def set_margins(doc: Any) -> None:
    from docx.shared import Inches

    for sec in doc.sections:
        sec.left_margin = sec.right_margin = Inches(1)
        sec.top_margin = sec.bottom_margin = Inches(0.9)


def set_styles(doc: Any) -> None:
    """The four styles the document's lines are written in."""
    from docx.enum.text import WD_LINE_SPACING
    from docx.shared import Pt

    set_font(doc.styles[BODY], 11, rgb=INK_RGB)
    fmt = doc.styles[BODY].paragraph_format
    fmt.space_after, fmt.line_spacing_rule, fmt.line_spacing = Pt(6), WD_LINE_SPACING.MULTIPLE, 1.12
    set_font(doc.styles[BULLET], 11, rgb=INK_RGB)
    doc.styles[BULLET].paragraph_format.space_after = Pt(4)
    for name, size, before in ((TOPIC, 17, 26), (TAB, 12.5, 14)):
        set_font(doc.styles[name], size, bold=True, rgb=INK_RGB)
        doc.styles[name].paragraph_format.space_before, doc.styles[name].paragraph_format.space_after = Pt(before), Pt(4)
        doc.styles[name].paragraph_format.keep_with_next = True


def add_link(par: Any, text: str, url: str) -> None:
    from docx.opc.constants import RELATIONSHIP_TYPE as RT
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn

    link = OxmlElement("w:hyperlink")
    link.set(qn("r:id"), par.part.relate_to(url, RT.HYPERLINK, is_external=True))
    run = OxmlElement("w:r")
    props = OxmlElement("w:rPr")
    color, under = OxmlElement("w:color"), OxmlElement("w:u")
    color.set(qn("w:val"), LINK_RGB)
    under.set(qn("w:val"), "single")
    props.append(color)
    props.append(under)
    body = OxmlElement("w:t")
    body.text = text
    body.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
    run.append(props)
    run.append(body)
    link.append(run)
    par._p.append(link)


def add_text(par: Any, text: str, mark: str | None) -> None:
    from docx.oxml import OxmlElement
    from docx.shared import RGBColor

    run = par.add_run()
    run.bold = True if mark in ("bold", "warn", "inspire", "highlight") else None
    if mark in ("muted", "warn", "inspire", "highlight"):
        run.font.color.rgb = RGBColor.from_string({"muted": MUTED_RGB, "warn": WARN_RGB, "inspire": INSPIRE_RGB, "highlight": HIGHLIGHT_RGB}[mark])
    # A minus sign that wraps away from its number reads as a different number on camera.
    for i, chunk in enumerate(re.split(r"(?<!\w)-(?=[\d$])", text)):
        if i:
            run._r.append(OxmlElement("w:noBreakHyphen"))
        if chunk:
            run.add_text(chunk)


def add_label(doc: Any, text: str) -> None:
    from docx.shared import Pt

    par = doc.add_paragraph()
    par.add_run(text).bold = True
    par.paragraph_format.space_before, par.paragraph_format.space_after = Pt(8), Pt(3)
    par.paragraph_format.keep_with_next = True


def add_preface(doc: Any, lines: list[str]) -> None:
    from docx.shared import Pt, RGBColor

    head, *rest = lines
    par = doc.add_paragraph()
    run = par.add_run(head)
    run.bold, run.font.size = True, Pt(22)
    par.paragraph_format.space_after = Pt(8)
    for line in rest:
        par = doc.add_paragraph()
        par.add_run(line).font.color.rgb = RGBColor.from_string(MUTED_RGB)


def add_video_ideas(doc: Any, ideas: list[tuple[str, str]]) -> None:
    """The title and thumbnail ideas, each kind under its own label."""
    labelled: set[str] = set()
    for kind, text in ideas:
        if kind not in labelled:
            labelled.add(kind)
            add_label(doc, {"title": "Title ideas", "thumbnail": "Thumbnail ideas"}[kind])
        doc.add_paragraph(text, style=BULLET)


def add_topic(doc: Any, t: Json) -> None:
    doc.add_paragraph(f"{t['id']}. {t['title']}", style=TOPIC)
    for line in layout(t):
        par = doc.add_paragraph(style=line.style)
        for text, url, mark in line.pieces:
            if url:
                add_link(par, text, url)
            else:
                add_text(par, text, mark)


def build_doc(s: Json, out: Path) -> None:
    from docx import Document   # Types: the type checker's environment has no python-docx, so a docx style or paragraph is typed Any

    doc = Document()
    set_margins(doc)
    set_styles(doc)
    add_preface(doc, preface_lines(s))
    add_video_ideas(doc, video_lines(s))
    for t in s["topics"]:
        add_topic(doc, t)
    doc.core_properties.title = f"Discussion topics: {s['session']}"
    doc.core_properties.author = ""
    doc.save(str(out))
