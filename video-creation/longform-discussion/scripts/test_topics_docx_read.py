"""Pins how a saved TOPICS.docx is read back (order D3-1, ticket T20): read_doc's list of paragraphs, the text a reader
sees in one (live_text), and how open_in tells that an app still has the file open.

The files are written here with zipfile, the way Word and the way LibreOffice save them, so python-docx isn't needed and
these run in CI too. open_in only looks at the disk: it starts no app.

Run: python -m pytest -q -p no:cacheprovider video-creation/longform-discussion/scripts/test_topics_docx_read.py
"""
import builtins
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

import pytest

from topics_doc import live_text, open_in, read_doc
from topics_samples import NS, WORD_STYLES, write_docx


def run(text: str) -> str:
    return f'<w:r><w:t xml:space="preserve">{text}</w:t></w:r>'


def par(inside: str, style: str | None = None) -> str:
    return "<w:p>" + (f'<w:pPr><w:pStyle w:val="{style}"/></w:pPr>' if style else "") + f"{inside}</w:p>"


def test_a_file_word_saved(tmp_path: Path) -> None:
    body = (
        par(run("1. Kaspa ") + run("holds"), "Heading1")
        + par(run("Chart: ") + f'<w:hyperlink r:id="rId9" xmlns:r="urn:r">{run("Weekly chart")}</w:hyperlink>', "Heading2")
        + par(run("  two   spaces\n and a line ") + "<w:r><w:t>end</w:t><w:tab/><w:t>tab</w:t><w:br/><w:t>break</w:t></w:r>", "ListBullet")
        + par("<w:r><w:t>closed at </w:t><w:noBreakHyphen/><w:t>3.4%</w:t></w:r>")
        + par("")                                                                    # an empty paragraph
        + par(run("   "))                                                            # one with spaces only
        + par(f'<w:del w:id="1"><w:r><w:delText>gone</w:delText></w:r></w:del><w:moveFrom w:id="2">{run("moved away")}</w:moveFrom>')
        + par(f'{run("kept ")}<w:del w:id="3">{run("deleted ")}</w:del><w:ins w:id="4">{run("typed ")}</w:ins><w:moveTo w:id="5">{run("moved here")}</w:moveTo>')
        + par(run("commented") + '<w:r><w:commentReference w:id="0"/></w:r><w:r><w:commentReference w:id="1"/></w:r>')
        + par('<w:r><w:commentReference w:id="1"/></w:r>')                           # no text left, but a comment on it
        + par(run("two comments that say nothing") + '<w:r><w:commentReference w:id="2"/></w:r><w:r><w:commentReference w:id="7"/></w:r>')
        + f'<w:tbl><w:tr><w:tc>{par(run("in a table"))}</w:tc></w:tr></w:tbl>')
    comments = (f'<w:comment w:id="0">{par(run("first  line"))}{par(run("second"))}</w:comment>'
                f'<w:comment w:id="1">{par(run("check this"))}</w:comment><w:comment w:id="2">{par("")}</w:comment>')
    assert read_doc(write_docx(tmp_path / "TOPICS.docx", body, WORD_STYLES, comments)) == [
        ("1. Kaspa holds", 1, []),
        ("Chart: Weekly chart", 2, []),
        ("two spaces and a line end tab break", 0, []),
        ("closed at -3.4%", 0, []),
        ("kept typed moved here", 0, []),
        ("commented", 0, ["first line second", "check this"]),
        ("", 0, ["check this"]),
        ("two comments that say nothing", 0, []),
        ("in a table", 0, [])]


def test_a_file_libreoffice_saved(tmp_path: Path) -> None:
    """LibreOffice names the style ids its own way, and a localized install does too. The name inside decides."""
    styles = {"Standard": "Normal", "berschrift1": "Heading 1", "Titre2": "heading 2", "Heading3": "heading 3",
              "Heading1": "heading 1 char", "P1": "List Bullet"}
    body = (par(run("A topic"), "berschrift1") + par(run("A tab"), "Titre2") + par(run("Too deep to be one"), "Heading3")
            + par(run("Only the id says heading"), "Heading1") + par(run("A style nobody defined"), "P99")
            + '<w:p><w:pPr><w:jc w:val="left"/></w:pPr>' + run("No style, only a setting") + "</w:p>"
            + par(run("A line"), "P1"))
    path = write_docx(tmp_path / "TOPICS.docx", body, styles)
    assert read_doc(path) == [
        ("A topic", 1, []), ("A tab", 2, []), ("Too deep to be one", 0, []), ("Only the id says heading", 0, []),
        ("A style nobody defined", 0, []), ("No style, only a setting", 0, []), ("A line", 0, [])]


def test_a_style_without_a_name_and_a_document_with_nothing_in_it(tmp_path: Path) -> None:
    path = tmp_path / "TOPICS.docx"
    with zipfile.ZipFile(path, "w") as z:
        z.writestr("word/document.xml", f"<w:document {NS}><w:body>{par(run('A line'), 'Heading1')}</w:body></w:document>")
        z.writestr("word/styles.xml", f'<w:styles {NS}><w:style w:styleId="Heading1"/></w:styles>')
    assert read_doc(path) == [("A line", 0, [])]
    assert read_doc(write_docx(path, "", WORD_STYLES)) == []


def test_live_text_leaves_out_what_a_tracked_change_took_away() -> None:
    def text(inside: str) -> str:
        return live_text(ET.fromstring(f"<w:p {NS}>{inside}</w:p>"))
    assert text(f"{run('a')}<w:del>{run('b')}</w:del><w:moveFrom>{run('c')}</w:moveFrom>{run('d')}") == "ad"
    assert text(f"<w:ins>{run('typed')}<w:del>{run('and deleted again')}</w:del></w:ins>") == "typed"
    assert text("<w:pPr><w:t>never shown</w:t></w:pPr><w:r><w:rPr><w:t>nor this</w:t></w:rPr><w:t/><w:t>x</w:t></w:r>") == "x"
    assert text("<w:r><w:t>5</w:t><w:noBreakHyphen/><w:t>6</w:t><w:tab/><w:br/><w:t>7</w:t></w:r>") == "5-6  7"
    assert text("") == ""


def test_open_in(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    doc = write_docx(tmp_path / "TOPICS.docx", "", WORD_STYLES)
    assert open_in(doc) is None

    def locked(*_: object, **__: object) -> None:
        raise PermissionError("another process has it")
    with monkeypatch.context() as m:
        m.setattr(builtins, "open", locked)   # what Windows answers while Word has the file
        assert open_in(doc) == "Word"
    (tmp_path / ".~lock.TOPICS.docx#").write_text("", encoding="utf-8")
    assert open_in(doc) == "LibreOffice"
    with pytest.raises(FileNotFoundError):
        open_in(tmp_path / "missing.docx")
