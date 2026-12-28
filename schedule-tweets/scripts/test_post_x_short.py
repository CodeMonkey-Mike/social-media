"""Pins what post_x_short.py does, step by step, before and after its `main` is split (Mike's order D3-2, roadmap D3).

THE SCRIPT POSTS FOR REAL ON MIKE'S X ACCOUNT, and a step out of place is a double post, or a post marked wrong. Here
the browser is lib/fake_browser.py, and the queue and the video are made up, in the test's own folder. Each test runs
`main` and compares the whole journal: every click, key, wait and script with its selector and its timeout, every pause
with its limits, every print and every write of the queue, in order. The selectors and the page scripts are written out
here once more on purpose, so a changed letter shows.

Run: python -m pytest -q -p no:cacheprovider schedule-tweets/scripts/test_post_x_short.py
"""
from __future__ import annotations

import importlib
import io
import json
import runpy
import shutil
import sys
from collections.abc import Generator
from pathlib import Path
from typing import Any

import pytest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "lib"))
from fake_browser import FakeBrowser, fake_browser  # noqa: E402
from fake_playwright import Error, Timeout  # noqa: E402
from fake_run import ScriptRun  # noqa: E402

# ── the page ────────────────────────────────────────────────────────────────────────────────────────────────────────
GOTO = "page.goto('https://x.com/home')"
HOME = """page.locator('[data-testid="primaryColumn"]').first.is_visible()"""
LOGIN = """page.locator('input[autocomplete="username"]').first.is_visible()"""
COMPOSE = """page.locator('[data-testid="SideNav_NewTweet_Button"]')"""
MODAL = """page.wait_for_selector('[role="dialog"] [data-testid="tweetTextarea_0"]', timeout=10000)"""
FILE_INPUT = """page.locator('[role="dialog"] input[data-testid="fileInput"]').first"""
BAR = """page.wait_for_selector('[data-testid="progressBar"], [role="progressbar"]', timeout=15000)"""
THUMBNAIL = ("""page.wait_for_selector('[role="dialog"] [data-testid="attachments"] video, """
             """[role="dialog"] [data-testid="attachments"] [role="img"]', timeout=30000)""")
TEXTAREA = """page.locator('[role="dialog"] [data-testid="tweetTextarea_0"]').first"""
READ_BACK = f"{TEXTAREA}.evaluate('el => el.innerText')"
FOCUS = f"{TEXTAREA}.evaluate('el => {{ el.focus(); el.click(); }}')"
TOAST = """page.locator('[data-testid="toast"]')"""

PROCESSED_JS = """() => {
  const bar = document.querySelector('[data-testid="progressBar"], [role="progressbar"]');
  return !bar || bar.getAttribute('aria-valuenow') === '100' ||
         getComputedStyle(bar).display === 'none';
}"""
POST_JS = """() => {
  const btns = [...document.querySelectorAll('[data-testid="tweetButton"]')];
  const btn  = btns.find(b => b.offsetParent !== null &&
                              b.getBoundingClientRect().width > 0 && !b.disabled);
  if (btn) { btn.click(); return true; }
  return false;
}"""
URL_JS = """el => {
  const a = el.querySelector('a[href*="/status/"]');
  return a ? 'https://x.com' + a.getAttribute('href') : null;
}"""
ON_TOP_JS = r"""() => {
  const el = document.querySelector('[role="dialog"] [data-testid="tweetTextarea_0"]');
  let covered_by = null;
  if (el) {
    const r = el.getBoundingClientRect();
    const top = document.elementFromPoint(r.x + r.width / 2, r.y + r.height / 2);
    if (top && !(top === el || el.contains(top)))
      covered_by = (top.getAttribute('data-testid') || top.tagName) + ' ' + (top.className || '');
  }
  return JSON.stringify({
    url: location.href,
    modal_textarea: !!el,
    covered_by,
    masks: document.querySelectorAll('[data-testid="mask"]').length,
    layers: [...document.querySelectorAll('#layers > div')]
      .map(d => (d.innerText || '').replace(/\s+/g, ' ').slice(0, 400)).filter(Boolean),
  }, null, 1);
}"""
PROCESSED = f"page.wait_for_function({PROCESSED_JS!r}, timeout=300000)"
CLICK_POST = f"page.evaluate({POST_JS!r})"
READ_URL = f"{TOAST}.evaluate({URL_JS!r})"
ON_TOP = f"page.evaluate({ON_TOP_JS!r})"

# ── the queue: the short to post is the first one that is pending for X ─────────────────────────────────────────────
TITLE = "Kaspa ✓ flips 🚀"
CAPTION = "Up 🚀 $KAS\n\n#AI #L1"                 # what is typed: no more than 2 of the tags, and no stray hashtag
POSTED_URL = "https://x.com/cryptorich/status/123"
OTHERS: list[dict[str, Any]] = [
    {"id": "s-1", "title": "no platforms"}, {"id": "s-2", "title": "none yet", "platforms": None},
    {"id": "s-3", "title": "posted", "platforms": {"x": {"status": "posted"}, "tiktok": {"status": "pending"}}},
    {"id": "s-4", "title": "not for X", "platforms": {"rumble": {"status": "pending"}}}]


def queue_text(row: dict[str, Any], **short: Any) -> str:
    """shorts.json with this X row on the short that is posted. A pending one after it waits for the next run."""
    this = {"id": "s-5", "title": TITLE, "video_path": "shorts/clip.mp4", "duration_seconds": 42,
            "caption": "Up 🚀 $KAS #stray", "tags": ["AI", "L1", "BTC"],
            "platforms": {"x": row, "tiktok": {"status": "pending"}}, **short}
    after = {"id": "s-6", "title": "the next run's", "platforms": {"x": {"status": "pending"}}}
    return json.dumps({"shorts": [*OTHERS, this, after]}, indent=2, ensure_ascii=False) + "\n"


# ── what the script does, stage by stage ────────────────────────────────────────────────────────────────────────────
def pause(label: str) -> list[str]:
    return ["random.randint(4000, 7000)", f"stdout:   ~ 5.5s ({label})", "page.wait_for_timeout(5500)"]


def long_wait(label: str) -> list[str]:
    return ["random.randint(60000, 180000)", f"stdout:   waiting 120s ({label})...", "page.wait_for_timeout(120000)"]


LAUNCH = [
    "stdout: \nLaunching Chrome...", "playwright starts",
    r"chromium.launch_persistent_context('C:\\Users\\mnede\\AppData\\Local\\Google\\Chrome\\xbot-profile', "
    "channel='chrome', headless=False, slow_mo=50, ignore_default_args=['--enable-automation'], "
    "args=['--disable-blink-features=AutomationControlled'], no_viewport=True)",
    'context.add_init_script("Object.defineProperty(navigator, \'webdriver\', {get: () => undefined})")']
OPENED = [GOTO, "page.wait_for_load_state('load')"]
FED = [*OPENED, HOME, "stdout: Home feed loaded.",
       "stdout: Pre-compose wait (60\u2013180s)...", *long_wait("before composer")]
MODAL_OPENED = [f"{COMPOSE}.bounding_box()", "page.mouse.click(10.5, 40.0)", MODAL]
COMPOSED = [*FED, *MODAL_OPENED, *pause("composer open")]
BAR_DONE = [BAR, "stdout:   Processing started...", PROCESSED, "stdout:   Video processed \u2713"]
TYPED = ["page.keyboard.press('Control+Home')", "page.wait_for_timeout(500)", "stdout: Typing caption (18 chars)...",
         *(line for char in CAPTION
           for line in (f"page.keyboard.type({char!r})", "random.randint(60, 150)", "page.wait_for_timeout(105)")),
         "page.wait_for_timeout(1000)", READ_BACK]
VERIFIED = ["stdout: Caption typed + verified \u2713", *pause("after caption"), "stdout: Pre-post wait...",
            *long_wait("before Post"), CLICK_POST]
CONFIRMED = ["stdout: Post clicked. Waiting for confirmation...", f"{TOAST}.wait_for(timeout=30000)"]
CLOSED = ["context.close()", "playwright stops"]


def posted(url: str | None = POSTED_URL) -> list[str]:
    says = f"Posted: {url}" if url else "Posted \u2014 URL not captured from toast."
    return [READ_URL, f"stdout: \n{says}", "write shorts.json (utf-8)", "stdout: shorts.json updated. Done \u2713",
            f"stdout: POST OK platform=x url={url or ''}", *CLOSED]


class Run(ScriptRun):
    """The script, on the stand-in browser, with its queue, its video and its debug folder in the test's folder. Every
    answer of a run that posts is scripted; a test changes the one it is about."""

    def __init__(self, browser: FakeBrowser) -> None:
        super().__init__(browser, "post_x_short")
        self.queue, self.video = self.folder / "shorts.json", self.folder / "shorts/clip.mp4"
        self.poster.SHORTS_JSON, self.poster.WORKSPACE_ROOT = self.queue, str(self.folder)
        self.poster.DEBUG_DIR = self.folder / "tmp/x-short-debug"
        self.video.parent.mkdir()
        self.video.write_bytes(b"")
        self.holds(queue_text({"status": "pending"}))
        for call, answer in {
                HOME: True, LOGIN: False, f"{COMPOSE}.bounding_box()": {"x": 10, "y": 20, "width": 1, "height": 40},
                MODAL: None, f"{FILE_INPUT}.count()": 1, BAR: None, PROCESSED: True, READ_BACK: CAPTION,
                CLICK_POST: True, f"{TOAST}.wait_for()": None, READ_URL: POSTED_URL, ON_TOP: "what is on top"}.items():
            browser.answer(call, answer)

    def holds(self, text: str) -> None:
        self.queue.write_bytes(text.encode())

    def start(self, chars: int = 18) -> list[str]:
        return [f'stdout: \nShort: "{TITLE}"', f"stdout: File:  {self.video} (42s)",
                f"stdout: Caption: {chars} chars (hashtags stripped)", "write shorts.json (utf-8)", *LAUNCH]

    def attached(self, processing: list[str]) -> list[str]:
        """Up to the click into the caption box."""
        return [*self.start(), *COMPOSED, "stdout: Attaching video...", f"{FILE_INPUT}.count()",
                f"{FILE_INPUT}.set_input_files({str(self.video)!r})",
                "stdout:   Video set \u2014 waiting for processing...", *processing, *pause("after video attach"),
                f"{TEXTAREA}.click(timeout=5000)"]

    def evidence(self, label: str) -> list[str]:
        """The stamp is this PC's own time, not UTC."""
        png = self.folder / f"tmp/x-short-debug/{label}-20260102-100405.png"
        return [f"page.screenshot(path={str(png)!r}, full_page=False)", ON_TOP,
                f"write tmp/x-short-debug/{label}-20260102-100405.txt (utf-8)", f"stdout:   Evidence saved: {png}"]

    def failed(self, error: str, reason: str | None = None) -> list[str]:
        return [*self.evidence("failed"), "write shorts.json (utf-8)", f"stderr: \nFailed: {error}",
                f"stdout: POST FAIL platform=x reason={reason or error}", *CLOSED]

    def wrote(self, *rows: dict[str, Any]) -> None:
        """Every text the queue was given, whole, and what it holds at the end."""
        texts = [queue_text(row) for row in rows]
        assert self.browser.written["shorts.json"] == texts
        assert self.queue.read_text(encoding="utf-8") == texts[-1]


@pytest.fixture(name="run", autouse=True)
def stand_in(tmp_path: Path) -> Generator[Run]:
    with fake_browser(tmp_path) as browser, pytest.MonkeyPatch.context() as patch:
        for name in ("XS_ACTION_MIN", "XS_ACTION_MAX", "XS_PRE_COMPOSE_MIN", "XS_PRE_COMPOSE_MAX"):
            patch.delenv(name, raising=False)
        yield Run(browser)


# ── it posts ────────────────────────────────────────────────────────────────────────────────────────────────────────
POSTING = {"status": "posting"}
MARKED = {"status": "posted", "posted_at": "2026-01-02T03:04:05.678Z"}


@pytest.mark.parametrize("url", [POSTED_URL, None])
def test_it_posts_the_first_pending_short_and_writes_down_where(run: Run, url: str | None) -> None:
    run.browser.answer(READ_URL, url)
    assert run.main() == "returned"
    run.did(run.attached(BAR_DONE), TYPED, VERIFIED, CONFIRMED, posted(url))
    run.wrote(POSTING, {**MARKED, "url": url})


def test_the_queue_says_posting_before_the_browser_starts_and_is_not_read_again(run: Run) -> None:
    seen: list[str] = []

    def someone_edits_it(*_: object, **__: object) -> bool:
        seen.append(run.queue.read_text(encoding="utf-8"))
        run.holds("an edit made while it posts")
        return True
    run.browser.answer(HOME, someone_edits_it)
    assert run.main() == "returned"
    assert seen == [queue_text(POSTING)]
    run.wrote(POSTING, {**MARKED, "url": POSTED_URL})


@pytest.mark.parametrize("box", [None, {"x": 10, "y": 20, "width": 0, "height": 40}])
def test_a_compose_button_that_has_no_place_is_clicked_by_itself(run: Run, box: dict[str, int] | None) -> None:
    run.browser.answer(f"{COMPOSE}.bounding_box()", box)
    assert run.main() == "returned"
    at = run.browser.journal.index(f"{COMPOSE}.bounding_box()")
    assert run.browser.journal[at + 1:at + 3] == [f"{COMPOSE}.click()", MODAL]


NO_BAR = Timeout("no progress bar")
SHOWN = [THUMBNAIL, "stdout:   Video attached (thumbnail visible) \u2713"]


@pytest.mark.parametrize(("answers", "processing"), [
    ({BAR: NO_BAR, THUMBNAIL: None}, [BAR, *SHOWN]),
    ({BAR: NO_BAR, THUMBNAIL: Timeout("no thumbnail")},
     [BAR, THUMBNAIL, "stdout:   Warning: could not confirm video processing \u2014 continuing"]),
    ({PROCESSED: Timeout("still at 40%"), THUMBNAIL: None}, [*BAR_DONE[:3], *SHOWN])],
    ids=["no bar but the thumbnail", "neither", "a bar that never ends, and the thumbnail"])
def test_a_video_whose_processing_isnt_seen_is_posted_all_the_same(run: Run, answers: dict[str, object],
                                                                  processing: list[str]) -> None:
    for call, answer in answers.items():
        run.browser.answer(call, answer)
    assert run.main() == "returned"
    run.did(run.attached(processing), TYPED, VERIFIED, CONFIRMED, posted())


def covered(run: Run) -> list[str]:
    """The caption box can't be clicked: what the script does about it."""
    run.browser.answer(f"{TEXTAREA}.click()", Timeout("Timeout 5000ms exceeded."))
    run.browser.answer(FOCUS, None)
    return ["stdout:   caption click blocked (TimeoutError); what is on top:", ON_TOP, "stdout: what is on top",
            *run.evidence("caption-click-blocked"), "stdout:   using JS focus + click", FOCUS]


def test_a_covered_caption_box_is_focused_by_script_and_what_covers_it_is_saved(run: Run) -> None:
    focused = covered(run)
    assert run.main() == "returned"
    run.did(run.attached(BAR_DONE), focused, TYPED, VERIFIED, CONFIRMED, posted())
    assert run.browser.written["tmp/x-short-debug/caption-click-blocked-20260102-100405.txt"] == ["what is on top"]


@pytest.mark.parametrize("got", ["Up 🚀 $kas #AI #L1", "\nUp 🚀\t$Kas\n#AI\u00a0 #L1 \n\n"])
def test_blank_lines_and_the_case_of_a_cashtag_may_read_back_otherwise(run: Run, got: str) -> None:
    run.browser.answer(READ_BACK, got)
    assert run.main() == "returned"
    run.did(run.attached(BAR_DONE), TYPED, VERIFIED, CONFIRMED, posted())


def test_it_opens_a_page_when_chrome_has_none(run: Run) -> None:
    run.browser.context.pages.clear()
    run.browser.answer("page2.goto('https://x.com/home')", Error("stop here"))
    run.browser.answer(ON_TOP.replace("page.", "page2.", 1), "")
    assert run.main() == 1
    assert run.browser.journal[len(run.start()):][:2] == ["context.new_page()", "page2.goto('https://x.com/home')"]


# ── it stops before anything happens ────────────────────────────────────────────────────────────────────────────────
def stops_untouched(run: Run, text: str, code: int, says: str) -> None:
    run.holds(text)
    assert run.main() == code
    run.did([says])
    assert run.browser.written == {}
    assert run.queue.read_bytes() == text.encode()


def test_no_pending_short_is_a_quiet_end(run: Run) -> None:
    stops_untouched(run, json.dumps({"shorts": OTHERS}), 0, "stdout: No pending X shorts. Exiting.")


def test_a_missing_video_file_stops_it_before_the_caption_is_looked_at(run: Run) -> None:
    run.video.unlink()
    stops_untouched(run, queue_text({"status": "pending"}, caption=""), 1, f"stderr: Video file not found: {run.video}")


@pytest.mark.parametrize("caption", [None, "", "#only #tags"])
def test_a_short_with_no_caption_text_stops_it(run: Run, caption: str | None) -> None:
    text = queue_text({"status": "pending"}, caption=caption)
    if caption is None:
        text = text.replace('"caption": null,', "")
    stops_untouched(run, text, 1, f"stderr: No caption text for x: s-5: {TITLE} (the caption is missing, empty or "
                    "hashtags only). Nothing posted and shorts.json unchanged: add the caption, then run again.")


# ── it fails: the evidence first, then the queue ────────────────────────────────────────────────────────────────────
def fails(run: Run, error: str, *stages: list[str], reason: str | None = None) -> None:
    assert run.main() == 1
    run.did(*stages, run.failed(error, reason))
    run.wrote(POSTING, {"status": "failed", "error": error})
    assert run.browser.written["tmp/x-short-debug/failed-20260102-100405.txt"] == ["what is on top"]


def test_a_page_that_doesnt_open_is_a_failure(run: Run) -> None:
    run.browser.answer(GOTO, Error("net::ERR_INTERNET_DISCONNECTED"))
    fails(run, "net::ERR_INTERNET_DISCONNECTED", run.start(), [GOTO])


def test_a_login_page_is_a_failure(run: Run) -> None:
    run.browser.answer(HOME, False)
    run.browser.answer(LOGIN, False, True)          # looked for again a quarter of a second later
    fails(run, "X home feed not loaded (state: login). Check xbot-profile.", run.start(), OPENED,
          [HOME, LOGIN, "page.wait_for_timeout(250)", HOME, LOGIN])


def test_neither_the_feed_nor_the_login_in_30_seconds_is_a_failure(run: Run) -> None:
    run.browser.answer(HOME, False)
    fails(run, "X home feed not loaded (state: unknown). Check xbot-profile.", run.start(), OPENED,
          [HOME, LOGIN, "page.wait_for_timeout(250)"] * 120, [HOME, LOGIN])


def test_a_compose_window_that_doesnt_open_is_a_failure(run: Run) -> None:
    run.browser.answer(MODAL, Timeout("Timeout 10000ms exceeded."))
    fails(run, "Compose modal did not open (no dialog textarea after the compose click).",
          run.start(), FED, MODAL_OPENED)


def test_a_compose_window_with_no_file_input_is_a_failure(run: Run) -> None:
    run.browser.answer(f"{FILE_INPUT}.count()", 0)
    fails(run, "fileInput not found in the compose modal.", run.start(), COMPOSED,
          ["stdout: Attaching video...", f"{FILE_INPUT}.count()"])


@pytest.mark.parametrize(("got", "shown"), [
    ("Up 🚀 $KAS #AI", '"Up 🚀 $KAS #AI"'), ("up 🚀 $KAS\n\n#AI #L1", '"up 🚀 $KAS\\n\\n#AI #L1"'),
    ("Up 🚀 $KAS\n\n#ai #L1", '"Up 🚀 $KAS\\n\\n#ai #L1"'), ("", '""'), (None, "null")])
def test_a_caption_that_reads_back_otherwise_is_never_posted(run: Run, got: str | None, shown: str) -> None:
    run.browser.answer(READ_BACK, got)
    first = "Caption verification failed (pre-Post, nothing published)."
    fails(run, f'{first}\nExpected: "Up 🚀 $KAS\\n\\n#AI #L1"\nGot:      {shown}', run.attached(BAR_DONE), TYPED,
          reason=first)


def test_a_covered_box_and_then_a_wrong_caption_leave_two_pieces_of_evidence(run: Run) -> None:
    focused = covered(run)
    run.browser.answer(READ_BACK, "")
    first = "Caption verification failed (pre-Post, nothing published)."
    fails(run, f'{first}\nExpected: "Up 🚀 $KAS\\n\\n#AI #L1"\nGot:      ""', run.attached(BAR_DONE), focused, TYPED,
          reason=first)


def test_no_post_button_to_click_is_a_failure(run: Run) -> None:
    run.browser.answer(CLICK_POST, False)
    fails(run, "Post button not found or disabled.", run.attached(BAR_DONE), TYPED, VERIFIED)


def test_no_confirmation_is_a_failure_and_its_reason_is_cut_to_one_short_line(run: Run) -> None:
    line = "Locator.wait_for: Timeout 30000ms exceeded. " + "x" * 100
    run.browser.answer(f"{TOAST}.wait_for()", Timeout(f"{line}\nCall log:\n  - waiting"))
    fails(run, f"{line}\nCall log:\n  - waiting", run.attached(BAR_DONE), TYPED, VERIFIED, CONFIRMED, reason=line[:120])


def test_a_page_that_gives_no_evidence_is_still_marked_failed(run: Run) -> None:
    run.browser.answer(GOTO, Error("the page is gone"))
    run.browser.answer(ON_TOP, Error("no layers"))
    shot, _, _, saved = run.evidence("failed")
    run.browser.answer(shot, Error("no picture"))
    assert run.main() == 1
    run.did(run.start(), [GOTO, shot, "stdout:   (screenshot failed: no picture)", ON_TOP,
                          "stdout:   (layer dump failed: no layers)", saved], run.failed("the page is gone")[4:])
    run.wrote(POSTING, {"status": "failed", "error": "the page is gone"})


@pytest.mark.parametrize(("clicked", "ends", "row"), [
    (True, "returned", {**MARKED, "url": POSTED_URL}),
    (False, 1, {"status": "failed", "error": "Post button not found or disabled."})])
def test_a_browser_that_doesnt_close_is_let_be(run: Run, clicked: bool, ends: object, row: dict[str, Any]) -> None:
    run.browser.answer(CLICK_POST, clicked)
    run.browser.answer("context.close()", Error("already closed"))
    assert run.main() == ends
    assert run.browser.journal[-2:] == CLOSED
    run.wrote(POSTING, row)


# ── it is cut off: the short stays "posting", so nobody posts it a second time without a look ───────────────────────
def test_a_chrome_that_doesnt_start_leaves_the_short_at_posting(run: Run) -> None:
    run.browser.answer(LAUNCH[2], Error("the profile is in use"))
    with pytest.raises(Error, match="the profile is in use"):
        run.main()
    run.did(run.start()[:-1], ["playwright stops"])
    run.wrote(POSTING)


@pytest.mark.parametrize(("pressed_at", "after_failing"), [
    (GOTO, None), (MODAL, None), (BAR, None), (THUMBNAIL, BAR), (f"{TEXTAREA}.click()", None), (CLICK_POST, None),
    ("page.screenshot()", GOTO), (ON_TOP, GOTO)])
def test_ctrl_c_closes_the_browser_and_leaves_the_short_at_posting(run: Run, pressed_at: str,
                                                                  after_failing: str | None) -> None:
    if after_failing:
        run.browser.answer(after_failing, Error("it fails"))
    run.browser.answer(pressed_at, KeyboardInterrupt())
    with pytest.raises(KeyboardInterrupt):
        run.main()
    assert run.browser.journal[-2:] == CLOSED
    assert run.browser.journal[-3].startswith(pressed_at.removesuffix(")"))
    run.wrote(POSTING)


@pytest.mark.parametrize(("clicked", "row"), [
    (True, {**MARKED, "url": POSTED_URL}), (False, {"status": "failed", "error": "Post button not found or disabled."})])
def test_ctrl_c_while_the_browser_closes_comes_through_and_the_queue_keeps_what_it_said(run: Run, clicked: bool,
                                                                                       row: dict[str, Any]) -> None:
    run.browser.answer(CLICK_POST, clicked)
    run.browser.answer("context.close()", KeyboardInterrupt())
    with pytest.raises(KeyboardInterrupt):
        run.main()
    assert run.browser.journal[-2:] == CLOSED
    run.wrote(POSTING, row)


# ── how long a caption may be, the settings, and how it is started ──────────────────────────────────────────────────
@pytest.mark.parametrize(("chars", "warning"), [
    (280, []), (281, ["stderr: Warning: caption is 281 chars (> 280). X may truncate or reject."])])
def test_a_caption_over_280_is_warned_about_and_goes_on(run: Run, chars: int, warning: list[str]) -> None:
    run.holds(queue_text({"status": "pending"}, caption="a" * chars, tags=[]))
    run.browser.answer(GOTO, Error("stop here"))
    assert run.main() == 1
    run.did(warning, run.start(chars), [GOTO], run.failed("stop here"))


def test_the_pauses_can_be_set_from_outside(run: Run, monkeypatch: pytest.MonkeyPatch) -> None:
    for name, ms in (("ACTION_MIN", 100), ("ACTION_MAX", 300), ("PRE_COMPOSE_MIN", 1000), ("PRE_COMPOSE_MAX", 4000)):
        monkeypatch.setenv(f"XS_{name}", str(ms))
    poster = importlib.reload(run.poster)
    poster.action_pause(run.browser.page, "a")
    poster.long_wait(run.browser.page, poster.PRE_COMPOSE_MIN, poster.PRE_COMPOSE_MAX, "b")
    run.did(["random.randint(100, 300)", "stdout:   ~ 0.2s (a)", "page.wait_for_timeout(200)",
             "random.randint(1000, 4000)", "stdout:   waiting 3s (b)...", "page.wait_for_timeout(2500)"])   # 2.5: up


def test_an_empty_setting_is_no_setting(run: Run, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("XS_ACTION_MIN", "")
    assert importlib.reload(run.poster).ACTION_MIN == 4000


def test_an_import_names_the_files_and_lets_the_console_print_all(run: Run, monkeypatch: pytest.MonkeyPatch) -> None:
    out, err = (io.TextIOWrapper(io.BytesIO(), encoding="cp1252") for _ in range(2))
    monkeypatch.setattr(sys, "stdout", out)
    monkeypatch.setattr(sys, "stderr", err)
    poster = importlib.reload(run.poster)
    assert [(stream.encoding, stream.errors) for stream in (out, err)] == [("utf-8", "replace")] * 2
    assert sys.path[0] == str(HERE / "lib")
    root = r"C:\Users\mnede\Documents\Claude\social-media\schedule-tweets"
    assert (poster.SHORTS_JSON, poster.WORKSPACE_ROOT) == (HERE.parent / "data/shorts.json", root)
    assert poster.DEBUG_DIR == Path(root) / "tmp/x-short-debug"


def test_it_runs_by_its_path_on_the_queue_in_the_folder_beside_it(run: Run) -> None:
    script = run.folder / "scripts/post_x_short.py"
    for file, text in ((script, ""), (run.folder / "data/shorts.json", json.dumps({"shorts": OTHERS}))):
        file.parent.mkdir()
        file.write_bytes(text.encode())
    shutil.copy(HERE / "post_x_short.py", script)
    with pytest.raises(SystemExit) as stop:
        runpy.run_path(str(script), run_name="__main__")
    assert stop.value.code == 0
    run.did(["stdout: No pending X shorts. Exiting."])
