"""Pins the TOPICS.docx that build_doc writes, for a made-up session of each channel (order D3-1, ticket T20).

A .docx is a zip, and python-docx stamps each part with the time it wrote it, so two files made a minute apart are never
the same bytes. The PARTS inside are, so every part is compared, whole, with the hash of what master's code wrote on
2026-12-24 with python-docx 1.2.0. If only a new python-docx changes a hash, the readable pins here still say whether the
document itself is the same.

CI has no python-docx (scripts/requirements-check.txt), so there every test here SKIPS. Each one skips by itself: a file
that skips whole leaves pytest with no tests, which it reports as a failure (exit 5).

Run: python -m pytest -q -p no:cacheprovider video-creation/longform-discussion/scripts/test_topics_docx_write.py
"""
import hashlib
import re
import zipfile
from collections.abc import Callable
from pathlib import Path

import pytest

from discussion_types import Json
from topics_doc import build_doc, read_doc
from topics_samples import ai_session, as_delivered, crypto_session

# The parts that say nothing about the session: python-docx's template, and the styles build_doc sets on top of it.
SAME_FOR_EVERY_SESSION = {
    "[Content_Types].xml": "66c84fb7a6aa3c4ead49f895e4a7044df1fb57de1ed76d09b2686e91f5bed5b4",
    "_rels/.rels": "a9ae57efe9186f07d48303bcac5d54c7e359bf3f503939c03ad2954e5c59a5c4",
    "docProps/app.xml": "be664981c3141cddfc59362beb287ebf20d0773660e2dd6faac5968a5930a081",
    "word/styles.xml": "827df3bcd87a00159bd7fc06707a35ead5d073e767e86c04e5b2163efb6afea8",
    "word/stylesWithEffects.xml": "463ae0928cf0d84775dbf8cf18d6c3029f6707c81bf590f6d6dd8757a5e93f15",
    "word/settings.xml": "51a0d348fe85965c66e4748a03c3c0d055d78455514f03cb121c334af7d73689",
    "word/webSettings.xml": "349d36de7434d09f86987ff671d8814964a0588c1e630c06e562cda7e75e9f95",
    "word/fontTable.xml": "79385fb7f60247507ecaffc292e9ebd52ea0657b8634f629ba6fccc54011d6bb",
    "word/theme/theme1.xml": "e3a8ab7db9ca7afca56f5f2820a56e8b660016c647773555b060b0a02ac76941",
    "customXml/item1.xml": "a86086ffc5d8e83ebd6c71a55d1d2efaa31b137977f5f3a752366e1023612144",
    "customXml/_rels/item1.xml.rels": "1ca6c9a64edcebe24ee703a54403611b322d96da33371779e742d2d3f7ed7a6c",
    "customXml/itemProps1.xml": "c542307b13ec29a8b546217bb37936ab4822e044b265d2952985ec3d6afed24e",
    "word/numbering.xml": "70976f19cbcd896e51890859fe6ecb3467a5a7ad0c040160fedc5a1993cb09ce",
    "docProps/thumbnail.jpeg": "96367138dc44ce09bf2c8f0f8e49348a1478d2c5c0af69bbc2bbc38b63cdcead",
}
CRYPTO = {
    "docProps/core.xml": "4cfe79333a92ec25eb706d5fb12df9ffa5f94c343c98657b33722027e5f127f3",
    "word/document.xml": "3912c4e6480cd3d8839cf4d440ae94670c0762ff8ec0ca6c588a2490f8471936",
    "word/_rels/document.xml.rels": "279b75db58b522545bda5e57d4961ce09ccb61fc2267cc4dc92084eebebb7154",
}
AI = {
    "docProps/core.xml": "d1a26f859d006b307537bae3de4039ea5a549626f3ef034279ba421935e91956",
    "word/document.xml": "82e0706d21601bb838112db60efc65b56bda55f5a69b6630fda582f9be806dae",
    "word/_rels/document.xml.rels": "acbdd586ff9f0fe3261c7bfd0d0f4cb3a8593b6bd8488edfd8774049eee1e508",
}


def parts(s: Json, out: Path) -> dict[str, bytes]:
    build_doc(s, out)
    with zipfile.ZipFile(out) as z:
        return {name: z.read(name) for name in z.namelist()}


def hashes(found: dict[str, bytes]) -> dict[str, str]:
    return {name: hashlib.sha256(data).hexdigest() for name, data in found.items()}


def test_every_part_of_a_crypto_document(tmp_path: Path) -> None:
    pytest.importorskip("docx")
    assert hashes(parts(crypto_session(), tmp_path / "TOPICS.docx")) == SAME_FOR_EVERY_SESSION | CRYPTO


def test_every_part_of_an_ai_document(tmp_path: Path) -> None:
    pytest.importorskip("docx")
    assert hashes(parts(ai_session(), tmp_path / "TOPICS.docx")) == SAME_FOR_EVERY_SESSION | AI


@pytest.mark.parametrize("session", [crypto_session, ai_session])
def test_it_reads_back_as_the_paragraphs_the_other_tests_edit(tmp_path: Path, session: Callable[[], Json]) -> None:
    pytest.importorskip("docx")
    build_doc(session(), tmp_path / "TOPICS.docx")
    assert read_doc(tmp_path / "TOPICS.docx") == as_delivered(session())


def paragraphs(document: bytes) -> list[str]:
    """Each paragraph's XML with the noise off, so a test can show what a line looks like."""
    body = document.decode("utf-8").replace(' xml:space="preserve"', "").replace("<w:rPr/>", "").replace("<w:pPr/>", "")
    return re.findall(r"<w:p>(.*?)</w:p>", body, re.S)


def test_what_the_lines_look_like(tmp_path: Path) -> None:
    pytest.importorskip("docx")
    found = parts(crypto_session(), tmp_path / "TOPICS.docx")
    links = dict(re.findall(r'Id="(rId\d+)" Type="[^"]+/hyperlink" Target="([^"]+)" TargetMode="External"',
                            found["word/_rels/document.xml.rels"].decode("utf-8")))
    shown = paragraphs(found["word/document.xml"])
    heading, bullet = '<w:pPr><w:pStyle w:val="Heading%d"/></w:pPr>', '<w:pPr><w:pStyle w:val="ListBullet"/></w:pPr>'
    link = '<w:hyperlink r:id="%s"><w:r><w:rPr><w:color w:val="0563C1"/><w:u w:val="single"/></w:rPr><w:t>%s</w:t></w:r></w:hyperlink>'
    muted = '<w:r><w:rPr><w:color w:val="595959"/></w:rPr><w:t>%s</w:t></w:r>'
    label = '<w:r><w:rPr><w:b/><w:color w:val="%s"/></w:rPr><w:t>%s</w:t></w:r><w:r><w:t>%s</w:t></w:r>'
    ids = {url: i for i, url in links.items()}
    assert shown[0] == ('<w:pPr><w:spacing w:after="160"/></w:pPr><w:r><w:rPr><w:b/><w:sz w:val="44"/></w:rPr>'
                        '<w:t>Discussion topics: 2026-11-05-made-up</w:t></w:r>')
    assert shown[6] == muted % "Prices move, so read live numbers off your own tab."
    assert shown[7] == ('<w:pPr><w:keepNext/><w:spacing w:before="160" w:after="60"/></w:pPr>'
                        '<w:r><w:rPr><w:b/></w:rPr><w:t>Title ideas</w:t></w:r>')
    assert shown[8] == f"{bullet}<w:r><w:t>Kaspa Holds. Here's Why</w:t></w:r>"
    assert heading % 1 + "<w:r><w:t>1. Kaspa holds its level</w:t></w:r>" in shown
    chart = link % (ids["https://charts.example.com/?symbol=KAS"], "Kaspa weekly chart")
    assert heading % 2 + "<w:r><w:t>Chart: </w:t></w:r>" + chart in shown
    # the minus sign holds on to its number, and a hyphen inside a word stays an ordinary one
    assert (f"{bullet}<w:r><w:t>Kaspa closed at $0.12, </w:t><w:noBreakHyphen/><w:t>3.4% on the week</w:t></w:r>"
            + muted % " (" + link % (ids["https://prices.example.com/kas"], "source") + muted % ", read Nov 5)") in shown
    assert bullet + label % ("0B7A53", "Inspiring: ", "You're early, and you did the work.") in shown
    assert bullet + label % ("8A6D00", "Highlight: ", '"The committee left the door open."') in shown
    assert bullet + label % ("9C2A00", "Careful: ", "Today's candle is not closed yet.") in shown
    assert f"{bullet}<w:r><w:rPr><w:b/></w:rPr><w:t>Say: </w:t></w:r><w:r><w:t>Good morning, legends.</w:t></w:r>" in shown


def test_a_hyphen_between_two_numbers_is_no_minus_sign(tmp_path: Path) -> None:
    pytest.importorskip("docx")
    s = ai_session()
    s["topics"][0]["tabs"][0]["prompts"] = ["Around 5-10 a day, or -$3 each."]
    shown = paragraphs(parts(s, tmp_path / "TOPICS.docx")["word/document.xml"])
    assert any(x.endswith("<w:r><w:t>Around 5-10 a day, or </w:t><w:noBreakHyphen/><w:t>$3 each.</w:t></w:r>") for x in shown)


def test_a_line_that_starts_with_a_minus_sign(tmp_path: Path) -> None:
    pytest.importorskip("docx")
    s = ai_session()
    s["topics"][0]["tabs"][0]["prompts"] = ["-3% in a day, and - after that - nothing."]
    shown = paragraphs(parts(s, tmp_path / "TOPICS.docx")["word/document.xml"])
    assert any(x.endswith("<w:r><w:noBreakHyphen/><w:t>3% in a day, and - after that - nothing.</w:t></w:r>") for x in shown)
