"""The style picker page render_styles.py writes, byte for byte (order D3-2, ticket T28, 2026-12-28).

Nothing here starts a browser or touches the real whiteboard folder: the script is loaded by its path with every folder
and file it names pointed into a temp folder (one that still points elsewhere fails the test before it starts), and
render() (the browser step) replaced by one that fails the test, or by a note of what it was asked. PAGE is the whole page
for the made-up pens and vocabularies below: every badge, a pen with and without the richer sample, a vocabulary with and
without its sample. The names and blurbs hold &, <, { and }: the script puts them on the page as they are.

Run: python -m pytest -q -p no:cacheprovider video-creation/whiteboard/scripts/test_render_styles.py
"""
import importlib.util
import json
import os
import sys
from collections.abc import Callable
from pathlib import Path
from types import ModuleType

import pytest

HERE = Path(__file__).resolve().parent
Item = dict[str, object]                # one entry of styles.json or vocabularies.json

CHALK: Item = {
    "id": "chalk", "name": "Chalk & <dust>", "blurb": "White on {dark}, {{twice}}.", "mode": "rough", "fillStyle": "hachure",
    "roughness": 1.5, "bowing": 2, "inkWidth": 3, "caps": True, "fontH": "Gochi Hand", "fontL": "Kalam", "bg": "#101010",
    "ink": "#fafafa", "palette": {"gold": "#f3d27a", "red": "#e98b8b"}, "status": "current", "status_note": "the pick"}
INK: Item = {
    "id": "ink", "name": "Ink", "blurb": "Plain.", "mode": "flat", "fillStyle": "solid", "roughness": 0, "bowing": 0,
    "inkWidth": 2.2, "caps": False, "fontH": "Nunito", "fontL": "Nunito", "bg": "#ffffff", "ink": "#222222", "palette": {},
    "status": "option", "status_note": "too <b>thin</b>"}

BEAN: Item = {"id": "bean", "name": "Bean", "blurb": "No {necks}.", "status": "current", "status_note": "the pick"}
PIXEL: Item = {"id": "pixel", "name": "Pixel & co", "blurb": "Squares.", "status": "option", "status_note": "too busy"}
LINES: Item = {"id": "lines", "name": "Lines", "blurb": "Only lines."}
UNDRAWN: Item = {"id": "undrawn", "name": "Not drawn yet", "blurb": "No sample.", "status": "option"}

# \x20 is a space that ends its line: an editor would strip a real one.
PAGE = """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<title>Whiteboard style picker</title>
<style>
  :root { color-scheme: dark; }
  body { margin:0; background:#111317; color:#e6e6e6; font:15px/1.45 system-ui, Segoe UI, sans-serif; }
  header { padding:22px 28px 10px; border-bottom:1px solid #2a2d33; display:flex; gap:18px; align-items:baseline; flex-wrap:wrap; }
  header h1 { margin:0; font-size:22px; }
  header p { margin:0; color:#9aa0a6; max-width:1200px; }
  header button { margin-left:auto; background:#2b6cb0; color:#fff; border:0; padding:8px 14px; border-radius:6px; cursor:pointer; font-size:14px; }
  h1.sec { font-size:20px; margin:26px 28px 0; }
  p.sec { margin:6px 28px 0; color:#9aa0a6; max-width:1200px; }
  main { display:grid; grid-template-columns: repeat(auto-fill, minmax(560px, 1fr)); gap:22px; padding:18px 28px 10px; }
  .card { background:#191c22; border:1px solid #2a2d33; border-radius:12px; overflow:hidden; display:flex; flex-direction:column; }
  .card.fav { border-color:#f5c542; box-shadow:0 0 0 1px #f5c542 inset; }
  .card img { width:100%; aspect-ratio:16/9; display:block; background:#000; }
  .lbl { font-size:12px; color:#7f858c; padding:4px 16px 8px; }
  .meta { padding:10px 16px 16px; display:flex; flex-direction:column; gap:10px; }
  .head { display:flex; align-items:center; gap:10px; }
  h2 { margin:0; font-size:18px; flex:1; }
  h2 code { font-size:12px; color:#9aa0a6; margin-left:8px; }
  .fav { background:none; border:1px solid #444; color:#f5c542; font-size:20px; width:38px; height:38px; border-radius:8px; cursor:pointer; }
  .card.fav .fav { background:#f5c542; color:#111; }
  .blurb { margin:0; color:#c9cdd2; }
  .sw { display:flex; gap:6px; }
  .sw i { width:26px; height:26px; border-radius:6px; display:inline-block; }
  table { border-collapse:collapse; font-size:13px; color:#b8bcc2; }
  td { padding:2px 10px 2px 0; }
  td:nth-child(odd) { color:#7f858c; }
  textarea { width:100%; min-height:64px; background:#0f1115; color:#e6e6e6; border:1px solid #2a2d33; border-radius:8px; padding:8px; font:14px system-ui; box-sizing:border-box; }
  .badge { font-size:11px; background:#f5c542; color:#111; border-radius:6px; padding:2px 7px; margin-left:10px; vertical-align:middle; font-weight:600; }
  .badge.note { background:#2a2d33; color:#9aa0a6; font-weight:400; }
  p.gone { color:#6f7680; font-size:13px; }
  pre#export { display:none; margin:0 28px 28px; padding:14px; background:#0f1115; border:1px solid #2a2d33; border-radius:8px; white-space:pre-wrap; }
</style></head>
<body>
<header>
  <h1>Whiteboard style picker</h1>
  <p>Two separate decisions. <b>A. Drawing vocabulary</b>: HOW things are drawn (bodies, faces, objects), 3 candidates on one identical scene. <b>B. Pen</b>: ink, wobble, fills and fonts, 2 candidates, each shown on a simple scene and on richer drawings. Every candidate stays as an option (a multi-chapter video may want a dark pen in one chapter and a light one in another); the badge marks the current pick. Star, leave notes, Export, paste the JSON to Claude. Frames: <code>video-creation/whiteboard/samples/</code></p>
  <button id="exp">Export picks</button>
</header>
<h1 class="sec">A. Drawing vocabularies</h1>
<p class="sec">Same scene every time: a person, a horse, a vault, three coins, a tree. Only the way of drawing changes.</p>

<main>
  <section class="card" data-id="vocab:bean">
    <a href="samples/vocabulary-bean.png" target="_blank"><img src="samples/vocabulary-bean.png" alt="Bean"></a>
    <div class="meta">
      <div class="head"><h2>Bean <code>bean</code><span class="badge">current pick</span></h2><button class="fav" title="favorite">☆</button></div>
      <p class="blurb">No {necks}.</p>
      <textarea class="notes" placeholder="notes for Claude: what to keep, what to change, what to mix"></textarea>
    </div>
  </section>
  <section class="card" data-id="vocab:pixel">
    <a href="samples/vocabulary-pixel.png" target="_blank"><img src="samples/vocabulary-pixel.png" alt="Pixel & co"></a>
    <div class="meta">
      <div class="head"><h2>Pixel & co <code>pixel</code><span class="badge note">too busy</span></h2><button class="fav" title="favorite">☆</button></div>
      <p class="blurb">Squares.</p>
      <textarea class="notes" placeholder="notes for Claude: what to keep, what to change, what to mix"></textarea>
    </div>
  </section>
  <section class="card" data-id="vocab:lines">
    <a href="samples/vocabulary-lines.png" target="_blank"><img src="samples/vocabulary-lines.png" alt="Lines"></a>
    <div class="meta">
      <div class="head"><h2>Lines <code>lines</code></h2><button class="fav" title="favorite">☆</button></div>
      <p class="blurb">Only lines.</p>
      <textarea class="notes" placeholder="notes for Claude: what to keep, what to change, what to mix"></textarea>
    </div>
  </section>
</main>
<h1 class="sec">B. Pens</h1>
<p class="sec">Ink, wobble, fill style, palette and fonts. The first frame is the pen on a simple scene; the second is the same pen on the hand-drawn-with-hair vocabulary.</p>

<main>
  <section class="card" data-id="pen:ink">
    <a href="samples/ink.png" target="_blank"><img src="samples/ink.png" alt="Ink"></a>
    <div class="lbl">the pen on the simple scene</div>
   \x20
    <div class="meta">
      <div class="head"><h2>Ink <code>ink</code><span class="badge note">too <b>thin</b></span></h2><button class="fav" title="favorite">☆</button></div>
      <p class="blurb">Plain.</p>
      <div class="sw"><i title="bg" style="background:#ffffff;outline:1px solid #555"></i><i title="ink" style="background:#222222;outline:1px solid #555"></i></div>
      <table>
        <tr><td>mode</td><td>flat</td><td>fill</td><td>solid</td></tr>
        <tr><td>roughness</td><td>0</td><td>bowing</td><td>0</td></tr>
        <tr><td>ink width</td><td>2.2</td><td>caps</td><td>no</td></tr>
        <tr><td>heading font</td><td>Nunito</td><td>label font</td><td>Nunito</td></tr>
      </table>
      <textarea class="notes" placeholder="notes for Claude: what to keep, what to change"></textarea>
    </div>
  </section>
  <section class="card" data-id="pen:chalk">
    <a href="samples/chalk.png" target="_blank"><img src="samples/chalk.png" alt="Chalk & <dust>"></a>
    <div class="lbl">the pen on the simple scene</div>
    <a href="samples/vocab-chalk.png" target="_blank"><img src="samples/vocab-chalk.png" alt="Chalk & <dust> on richer drawings"></a><div class="lbl">the same pen on richer drawings (horse, people with hair, hay, tree)</div>
    <div class="meta">
      <div class="head"><h2>Chalk & <dust> <code>chalk</code><span class="badge">current pick</span></h2><button class="fav" title="favorite">☆</button></div>
      <p class="blurb">White on {dark}, {{twice}}.</p>
      <div class="sw"><i title="bg" style="background:#101010;outline:1px solid #555"></i><i title="ink" style="background:#fafafa;outline:1px solid #555"></i><i title="gold" style="background:#f3d27a"></i><i title="red" style="background:#e98b8b"></i></div>
      <table>
        <tr><td>mode</td><td>rough</td><td>fill</td><td>hachure</td></tr>
        <tr><td>roughness</td><td>1.5</td><td>bowing</td><td>2</td></tr>
        <tr><td>ink width</td><td>3</td><td>caps</td><td>yes</td></tr>
        <tr><td>heading font</td><td>Gochi Hand</td><td>label font</td><td>Kalam</td></tr>
      </table>
      <textarea class="notes" placeholder="notes for Claude: what to keep, what to change"></textarea>
    </div>
  </section>
</main>
<pre id="export"></pre>
<script>
const KEY = 'whiteboard-style-picks-v2';
const state = JSON.parse(localStorage.getItem(KEY) || '{}');
function save() { localStorage.setItem(KEY, JSON.stringify(state)); }
document.querySelectorAll('.card').forEach(card => {
  const id = card.dataset.id;
  const s = state[id] = state[id] || { fav: false, notes: '' };
  const btn = card.querySelector('.fav'), ta = card.querySelector('.notes');
  const paint = () => { card.classList.toggle('fav', s.fav); btn.textContent = s.fav ? '★' : '☆'; };
  ta.value = s.notes; paint();
  btn.onclick = () => { s.fav = !s.fav; paint(); save(); };
  ta.oninput = () => { s.notes = ta.value; save(); };
});
document.getElementById('exp').onclick = async () => {
  const picks = Object.entries(state).filter(([,v]) => v.fav || v.notes.trim()).map(([id, v]) => ({ id, favorite: v.fav, notes: v.notes.trim() }));
  const txt = JSON.stringify({ picks }, null, 2);
  const pre = document.getElementById('export'); pre.style.display = 'block'; pre.textContent = txt;
  try { await navigator.clipboard.writeText(txt); pre.textContent = '(copied to clipboard)\\n' + txt; } catch (e) {}
};
</script>
</body></html>
"""


class Whiteboard:
    """The loaded script with a whiteboard folder of its own."""

    def __init__(self, monkeypatch: pytest.MonkeyPatch, root: Path) -> None:
        self.monkeypatch = monkeypatch
        self.root = root
        self.dashboard = root / "style-dashboard.html"
        monkeypatch.setattr(sys, "path", list(sys.path))        # the script adds to it
        monkeypatch.setitem(sys.modules, "playwright.sync_api", None)       # no browser, whatever is installed
        spec = importlib.util.spec_from_file_location("render_styles", HERE / "render_styles.py")
        assert spec is not None and spec.loader is not None
        self.script: ModuleType = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.script)
        for name, path in (("ROOT", root), ("STYLES", root / "styles" / "styles.json"), ("SAMPLES", root / "samples"),
                           ("VOCABULARIES", root / "styles" / "vocabularies.json"), ("BUILD", root / "styles" / "_build"),
                           ("DASHBOARD", self.dashboard), ("ROUGH_JS", root / "rough.js")):
            monkeypatch.setattr(self.script, name, path)
        elsewhere = [name for name, value in vars(self.script).items()
                     if isinstance(value, Path) and not value.is_relative_to(root)]
        assert elsewhere == ["HERE", "REPO"]        # only the import uses these two
        self.render_with(self.no_render)
        (root / "samples").mkdir()

    @staticmethod
    def no_render(_jobs: object) -> None:
        raise AssertionError("this test renders nothing")

    def render_with(self, render: Callable[[list[tuple[str, Item]]], None]) -> None:
        self.monkeypatch.setattr(self.script, "render", render)

    def sample(self, *names: str) -> None:
        for name in names:
            (self.root / "samples" / f"{name}.png").touch()


@pytest.fixture
def board(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> Whiteboard:
    return Whiteboard(monkeypatch, tmp_path)


def in_bytes(page: str) -> bytes:
    return page.replace("\n", os.linesep).encode("utf-8")


def test_no_browser_is_in_reach(board: Whiteboard) -> None:
    assert sys.modules["playwright.sync_api"] is None
    with pytest.raises(AssertionError, match="this test renders nothing"):
        board.script.render([])


def test_the_whole_page_byte_for_byte(board: Whiteboard, capsys: pytest.CaptureFixture[str]) -> None:
    board.sample("vocab-chalk", "vocabulary-bean", "vocabulary-pixel", "vocabulary-lines")
    board.script.build_dashboard([INK, CHALK], [BEAN, UNDRAWN, PIXEL, LINES])
    assert board.dashboard.read_bytes() == in_bytes(PAGE)
    assert capsys.readouterr().out == f"[ok] dashboard -> {board.dashboard}\n"


def test_a_pen_without_a_status_has_no_badge(board: Whiteboard) -> None:
    board.script.build_dashboard([INK], [])
    noted = board.dashboard.read_text(encoding="utf-8")
    board.script.build_dashboard([{key: value for key, value in INK.items() if not key.startswith("status")}], [])
    badge = '<span class="badge note">too <b>thin</b></span>'
    assert badge in noted and board.dashboard.read_text(encoding="utf-8") == noted.replace(badge, "")


def test_a_page_without_a_single_candidate(board: Whiteboard) -> None:
    board.script.build_dashboard([], [UNDRAWN])
    page = board.dashboard.read_text(encoding="utf-8")
    assert page.count("\n<main>\n</main>\n") == 2
    assert ", 0 candidates on one identical scene." in page and ", 0 candidates, each shown on" in page


def test_a_candidate_set_aside_is_left_out_and_not_counted(board: Whiteboard, monkeypatch: pytest.MonkeyPatch) -> None:
    """active() sets nothing aside today (Mike, 2026-10-30), so the test gives the script one that does."""
    assert board.script.active({"id": "ink", "status": "rejected"}) is True
    board.sample("vocabulary-bean", "vocabulary-pixel")
    board.script.build_dashboard([CHALK], [BEAN])
    without = board.dashboard.read_bytes()

    def not_these(item: Item) -> bool:
        return item["id"] not in ("ink", "pixel")
    monkeypatch.setattr(board.script, "active", not_these)
    board.script.build_dashboard([CHALK, INK], [PIXEL, BEAN])
    assert board.dashboard.read_bytes() == without


@pytest.mark.parametrize("options", [[], ["--no-dashboard"]])
def test_main_writes_the_page_from_the_two_files_after_the_samples(board: Whiteboard, monkeypatch: pytest.MonkeyPatch,
                                                                  options: list[str]) -> None:
    (board.root / "styles").mkdir()
    (board.root / "styles" / "styles.json").write_text(json.dumps({"styles": [INK, CHALK]}), encoding="utf-8")
    (board.root / "styles" / "vocabularies.json").write_text(json.dumps({"vocabularies": [BEAN, PIXEL, LINES]}), encoding="utf-8")
    (board.root / "rough.js").touch()
    asked: list[tuple[str, object]] = []

    def draw(jobs: list[tuple[str, Item]]) -> None:
        asked.extend((template, item["id"]) for template, item in jobs)
        board.sample("vocab-chalk", "vocabulary-bean", "vocabulary-pixel", "vocabulary-lines")
    board.render_with(draw)
    monkeypatch.setattr(sys, "argv", ["render_styles.py", *options])
    assert board.script.main() == 0
    assert asked == [("sample", "ink"), ("sample", "chalk"), ("vocab", "ink"), ("vocab", "chalk"), ("vocabularies", "bean"),
                     ("vocabularies", "pixel"), ("vocabularies", "lines")]
    written = board.dashboard.read_bytes() if board.dashboard.exists() else None
    assert written == (None if options else in_bytes(PAGE))
