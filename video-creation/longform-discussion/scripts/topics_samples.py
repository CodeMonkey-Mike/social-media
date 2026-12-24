"""topics_samples.py: made-up sessions, and saved TOPICS.docx files made from them, for the tests of topics_doc.py (order
D3-1, ticket T20). Tests only: no script of the track imports it, and nothing in it is a real session.

crypto_session() and ai_session() hold every kind of line between them. as_delivered() is the paragraphs of the document
Mike gets, a test edits that list the way he would, and save() writes what is left as a file his app could have saved:
plain zipfile and XML, because CI has no python-docx (test_topics_docx_write.py checks that this list is what the real
document holds).
"""
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape

from discussion_types import Json
from topics_doc import layout, preface_lines, video_lines

Para = tuple[str, int, list[str]]   # a paragraph: (text, heading level or 0, the comments on it), as read_doc gives it

NS = 'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"'
WORD_STYLES = {"Normal": "Normal", "Heading1": "heading 1", "Heading2": "heading 2", "ListBullet": "List Bullet"}


def fact(text: str, source: str, read: str = "2026-11-05") -> Json:
    return {"text": text, "source": source, "read": read}


def crypto_session() -> Json:
    """Three topics: a chart and a clip, then an article with four more kinds of tab, then a close with no tab."""
    chart: Json = {
        "kind": "chart", "label": "Kaspa weekly chart", "url": "https://charts.example.com/?symbol=KAS",
        "show": "We are here: scroll to June 2024 and circle it.",
        "facts": [fact("Kaspa closed at $0.12, -3.4% on the week", "https://prices.example.com/kas"),
                  fact("Ten blocks a second since May 2025", "market_data.py", "2026-10-31")],
        "careful": ["Today's candle is not closed yet."],
        "prompts": ["Look at where it stopped last time, and look at where it is now."]}
    clip: Json = {
        "kind": "clip", "id": "CLIP-1", "label": "The founder on network effects", "url": "https://video.example.com/watch?v=abc",
        "start": "1:02.5", "end": "1:17.0", "words": "Thousands of tokens never overcome it.",
        "context": "He answers a student, and the next point is a separate one.",
        "prompts": ["Even the founder says it is a trap."]}
    article: Json = {
        "kind": "article", "label": "The rate decision, explained", "url": "https://news.example.com/fed",
        "highlights": ["The committee left the door open."],
        "inspiring": ["Patience paid everyone who did the reading."],
        "facts": [fact("The market prices a hold at 82%", "https://odds.example.com/fed")]}
    post: Json = {"kind": "x-post", "label": "The exchange's post", "url": "https://posts.example.com/1",
                  "prompts": ["Read it out loud, then your take."]}
    odds: Json = {"kind": "odds", "label": "Will they cut in December?", "url": "https://odds.example.com/dec",
                  "careful": ["The number moves, so read it live."]}
    plan: Json = {"kind": "local", "label": "Every cut since 2019", "url": "pending: built after approval",
                  "prompts": ["Four cuts, four different markets."]}
    return {
        "session": "2026-11-05-made-up", "channel": "crypto", "shape": "menu", "researched": "2026-11-05",
        "note": "Prices move, so read live numbers off your own tab.",
        "video": {"titles": ["Kaspa Holds. Here's Why", "The Fed Blinks & Kaspa Doesn't"], "thumbnails": ["IT HELD (one coin)"]},
        "order": [],
        "topics": [
            {"id": 1, "title": "Kaspa holds its level", "status": "PROPOSED", "coin": "KAS",
             "why_now": "It held $0.12 while Bitcoin lost 3% in a day.", "angle": "The coin nobody owns is the one that held.",
             "no_tab": {"prompts": ["Good morning, legends."], "inspiring": ["You're early, and you did the work."]},
             "tabs": [chart, clip]},
            {"id": 2, "title": "The Fed decides on Wednesday", "status": "PROPOSED",
             "why_now": "The meeting ends on Wednesday.", "angle": "Liquidity moves markets, the calendar does not.",
             "tabs": [article, post, odds, plan]},
            {"id": 3, "title": "Close on camera", "status": "PROPOSED",
             "why_now": "Every video ends on your face.", "angle": "Back to the thesis.",
             "no_tab": {"prompts": ["See you in the next one."]}, "tabs": []}]}


def ai_session() -> Json:
    """A walk through code: `code` tabs with one line and with a span, a finished slide with its own length, an article."""
    slide: Json = {"kind": "local", "word": "Slide", "label": "One agent became two", "url": "file:///C:/made-up/slides/two.html",
                   "minutes": 2, "prompts": ["Before, one agent did both jobs."]}
    whole: Json = {"kind": "code", "label": "example.py: the build step", "url": "vscode://file/C:/made-up/example.py:10",
                   "path": "src/example.py", "line": 10, "end": 26, "show": "Start on the def.",
                   "facts": [fact("The build step is 17 lines", "example.py")], "careful": ["The line numbers are from Nov 19."]}
    one: Json = {"kind": "code", "label": "example.py: the retry", "url": "vscode://file/C:/made-up/example.py:31",
                 "path": "src/example.py", "line": 31, "prompts": ["This is the whole fix: one line."]}
    docs: Json = {"kind": "article", "label": "The docs on retries", "url": "https://docs.example.com/retry",
                  "highlights": ["A node can carry its own policy."], "facts": [fact("The default is 3 tries", "https://docs.example.com/retry")]}
    return {
        "session": "made-up-agents", "channel": "ai", "shape": "plan", "researched": "2026-11-19",
        "video": {"titles": ["I Split One AI Agent Into Two"]}, "order": [],
        "topics": [
            {"id": 1, "title": "Why I split it", "status": "PROPOSED", "why_now": "It checked its own work.",
             "angle": "One agent per decision.", "tabs": [slide, docs]},
            {"id": 2, "title": "The code: two changes", "status": "PROPOSED", "why_now": "Two places changed.",
             "angle": "Open each file at the line.", "no_tab": {"careful": ["Más café ☕, never the employer's name."]},
             "tabs": [whole, one]}]}


def as_delivered(s: Json) -> list[Para]:
    """Every paragraph of the document build_doc writes, in order, with nothing deleted."""
    texts: list[tuple[str, int]] = [(x, 0) for x in preface_lines(s)]
    ideas = video_lines(s)
    for kind, label in (("title", "Title ideas"), ("thumbnail", "Thumbnail ideas")):
        mine = [(text, 0) for k, text in ideas if k == kind]
        texts += [(label, 0), *mine] if mine else []
    for t in s["topics"]:
        texts.append((f"{t['id']}. {t['title']}", 1))
        texts += [(line.text, 2 if line.kind == "tab" else 0) for line in layout(t)]
    return [(text, level, []) for text, level in texts]


def write_docx(path: Path, body: str, styles: dict[str, str], comments: str | None = None) -> Path:
    """A .docx with these paragraphs (XML) and these styles (id -> the name inside the file)."""
    names = "".join(f'<w:style w:type="paragraph" w:styleId="{i}"><w:name w:val="{name}"/></w:style>' for i, name in styles.items())
    with zipfile.ZipFile(path, "w") as z:
        z.writestr("word/document.xml", f"<w:document {NS}><w:body>{body}</w:body></w:document>")
        z.writestr("word/styles.xml", f"<w:styles {NS}>{names}</w:styles>")
        if comments is not None:
            z.writestr("word/comments.xml", f"<w:comments {NS}>{comments}</w:comments>")
    return path


def save(path: Path, paras: list[Para]) -> Path:
    """What Mike's app leaves on disk for these paragraphs, comments and all."""
    body, notes = "", ""
    for text, level, comments in paras:
        style = f'<w:pPr><w:pStyle w:val="Heading{level}"/></w:pPr>' if level else ""
        marks = ""
        for note in comments:
            i = notes.count("<w:comment ")
            notes += f'<w:comment w:id="{i}"><w:p><w:r><w:t>{escape(note)}</w:t></w:r></w:p></w:comment>'
            marks += f'<w:r><w:commentReference w:id="{i}"/></w:r>'
        body += f'<w:p>{style}<w:r><w:t xml:space="preserve">{escape(text)}</w:t></w:r>{marks}</w:p>'
    return write_docx(path, body, WORD_STYLES, notes or None)
