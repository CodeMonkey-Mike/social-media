"""Tests for strip_hashtags.py: the caption a short poster posts, and the posters' clean stop for a short with no
caption text (order D1-8, ticket T11, 2026-12-21). Plain functions on made-up text: nothing posts, nothing reads the
queue, nothing is written.

Run: python -m pytest -q -p no:cacheprovider schedule-tweets/scripts/lib/test_strip_hashtags.py
"""
import io
from contextlib import redirect_stderr, redirect_stdout

import strip_hashtags
from strip_hashtags import build_caption

PLATFORMS = ("x", "tiktok", "ig_reels", "facebook", "bitchute", "rumble", "yt_shorts")
TAGS = ["Kaspa", "Crypto", "Block DAG", "Altcoins", "Bitcoin", "Mining"]
TEXT = "Kaspa did it again #kaspa $KAS  up 20%\n\n\n\n#crypto #BTC"
NO_TEXT = (None, "", "   \n\t ", "#Kaspa #Crypto\n#BTC")    # missing, empty, whitespace, hashtags only


def test_a_missing_text_never_builds_the_word_none() -> None:
    for platform in PLATFORMS:
        for tags in (TAGS, [], None):
            caption = build_caption(None, tags, platform)
            assert caption is not None and "None" not in caption, (platform, tags, caption)


def test_a_missing_text_builds_like_an_empty_one() -> None:
    for platform in PLATFORMS:
        for tags in (None, [], TAGS):
            assert build_caption(None, tags, platform) == build_caption("", tags, platform), (platform, tags)


def test_youtubes_empty_caption_is_built_as_before() -> None:
    # post_yt_short_api.py passes "" for a short with no caption and posts its title instead: left exactly as it was.
    assert build_caption("", TAGS, "yt_shorts") == "\n\n#Kaspa #Crypto #BlockDAG"
    assert build_caption("", None, "yt_shorts") == ""


def test_a_caption_with_text_is_built_as_before() -> None:
    # master's output, 2026-12-21: hashtags out, $cashtags kept, the first N tags appended per platform.
    base = "Kaspa did it again $KAS up 20%"
    five = "\n\n#Kaspa #Crypto #BlockDAG #Altcoins #Bitcoin"
    expected = {"x": base + "\n\n#Kaspa #Crypto", "tiktok": base + five, "ig_reels": base + five,
                "facebook": base + five, "bitchute": base + "\n\n#Kaspa #Crypto #BlockDAG", "rumble": base,
                "yt_shorts": base + "\n\n#Kaspa #Crypto #BlockDAG"}
    for platform in PLATFORMS:
        assert build_caption(TEXT, TAGS, platform) == expected[platform], platform
        assert build_caption(TEXT, None, platform) == base, platform


def test_caption_text_is_what_is_left_after_the_hashtags() -> None:
    for text in NO_TEXT:
        assert not strip_hashtags.has_caption_text(text), repr(text)
    for text in ("$KAS", "Kaspa #kaspa", "x", TEXT):
        assert strip_hashtags.has_caption_text(text), repr(text)


def stop_of(text: str | None) -> tuple[str | int | None, str, str]:
    """(exit code, stderr, stdout) of caption_or_stop on a short with no caption text."""
    err, out = io.StringIO(), io.StringIO()
    with redirect_stderr(err), redirect_stdout(out):
        try:
            strip_hashtags.caption_or_stop(text, TAGS, "facebook", "p-20261221-demo", "A demo title")
        except SystemExit as stop:
            return stop.code, err.getvalue(), out.getvalue()
    raise AssertionError(f"caption_or_stop went on for the text {text!r}")


def test_no_caption_text_stops_with_exit_1_and_one_line_naming_the_short() -> None:
    for text in NO_TEXT:
        code, err, out = stop_of(text)
        assert code == 1, repr(text)
        assert out == "", repr(text)
        assert err.count("\n") == 1, err
        assert "p-20261221-demo: A demo title" in err and "facebook" in err and "caption" in err, err


def test_caption_text_gives_the_built_caption() -> None:
    for platform in PLATFORMS:
        for tags in (None, TAGS):
            for text in ("$KAS", TEXT, "Plain words"):
                got = strip_hashtags.caption_or_stop(text, tags, platform, "p-1", "Title")
                assert got == build_caption(text, tags, platform), (platform, tags, text)
