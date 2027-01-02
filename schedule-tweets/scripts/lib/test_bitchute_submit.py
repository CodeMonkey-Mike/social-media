"""Tests for bitchute_submit: a made-up BitChute page whose Proceed opens the error pop-up until the video is uploaded.

Run: python -m pytest -q -p no:cacheprovider schedule-tweets/scripts/lib/test_bitchute_submit.py
"""
import json
from pathlib import Path
from types import SimpleNamespace
from typing import Any
from unittest.mock import patch

import bitchute_submit as bs
import longform_queue
import pytest

UPLOAD = "https://up112.bitchute.com/videos/upload/?upload_code=abc"
CONTENT = "https://www.bitchute.com/content"
MISSING = "missing video - try upload again"


class MadeUpPage:
    """The upload page. `uploads` is what the video's box shows, poll after poll; the last one stays."""

    def __init__(self, uploads: list[tuple[str, str]], accepts: bool = True) -> None:
        self.uploads, self.accepts = uploads, accepts
        self.url, self.popup = UPLOAD, False
        self.presses = self.closed = 0

    @property
    def uploaded(self) -> bool:
        return self.uploads[0][0] == "processing-complete"

    def evaluate(self, _js: str) -> dict[str, str]:
        return dict(zip(("state", "text"), self.uploads[0]))

    def wait_for_timeout(self, _ms: float) -> None:
        if len(self.uploads) > 1:
            self.uploads.pop(0)

    def locator(self, selector: str) -> Any:
        if selector == bs.POPUP_TEXT:
            return SimpleNamespace(first=SimpleNamespace(is_visible=lambda: self.popup, inner_text=lambda: MISSING))
        return SimpleNamespace(first=SimpleNamespace(click=self.press))

    def get_by_role(self, _role: str, **_options: Any) -> Any:
        return SimpleNamespace(last=SimpleNamespace(click=self.close))

    def press(self, **_options: Any) -> None:
        if self.popup:
            raise RuntimeError("Timeout: the pop-up is over the button")
        self.presses += 1
        if self.uploaded and self.accepts:
            self.url = CONTENT
        else:
            self.popup = True

    def close(self, **_options: Any) -> None:
        self.popup = False
        self.closed += 1


def test_it_waits_for_the_video_and_then_one_press_is_enough() -> None:
    page = MadeUpPage([("processing", "Uploading 91%"), ("processing", "Uploading 99%"),
                       ("processing-complete", "Upload complete")])
    bs.wait_for_video(page)
    assert page.uploaded
    assert bs.press_proceed(page)
    assert (page.presses, page.closed) == (1, 0)


def test_the_pop_up_is_closed_and_proceed_pressed_again() -> None:
    page = MadeUpPage([("processing", "Uploading 99%"), ("processing-complete", "Upload complete")])
    assert bs.press_proceed(page)
    assert (page.presses, page.closed) == (2, 1)


def test_a_page_that_never_accepts_ends_as_not_accepted() -> None:
    page = MadeUpPage([("processing-complete", "Upload complete")], accepts=False)
    assert not bs.press_proceed(page, tries=3)
    assert page.presses == 3


def test_a_failed_or_endless_upload_stops_the_run() -> None:
    with pytest.raises(RuntimeError, match="failed video upload"):
        bs.wait_for_video(MadeUpPage([("processing-error", "Error during upload")]))
    with pytest.raises(RuntimeError, match="still not uploaded"):
        bs.wait_for_video(MadeUpPage([("processing", "Uploading 3%")]), max_s=-1)


def test_only_the_videos_own_title_counts_as_live() -> None:
    title = "Robinhood: Did They Fix It, or Build a Bigger Casino?"
    assert bs.page_shows_title(f'<meta property="og:title" content="{title}">', title)
    assert bs.page_shows_title('<meta property="og:title" content="Here&#039;s Why">', "Here's Why")
    assert not bs.page_shows_title('<meta property="og:title" content="Bitchute">', title)
    assert not bs.page_shows_title("", title)


@pytest.mark.parametrize(("accepted", "live", "status"), [
    (True, True, "posted"), (False, True, "posted"), (True, False, "posted_unverified"), (False, False, "failed")])
def test_posted_needs_proof(accepted: bool, live: bool, status: str) -> None:
    assert bs.final_status(accepted, live) == status


def test_a_failure_is_recorded_with_its_reason(tmp_path: Path) -> None:
    path = tmp_path / "longs.json"
    path.write_text(json.dumps({"longs": [{"title": "A", "platforms": {"bitchute": {"status": "pending"}}}]}),
                    encoding="utf-8")
    with patch.object(longform_queue, "LONGS_JSON", path):
        assert longform_queue.record_longform_failure("bitchute", "A", "not published")
        assert not longform_queue.record_longform_failure("bitchute", "B", "not published")
    row = json.loads(path.read_text(encoding="utf-8"))["longs"][0]["platforms"]["bitchute"]
    assert row == {"status": "failed", "error": "not published"}
