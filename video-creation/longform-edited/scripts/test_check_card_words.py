"""Tests for check_card_words.py: which word it expects to hear first after a chapter card.

Run:  python -m pytest -q video-creation/longform-edited/scripts/test_check_card_words.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_card_words as ccw  # noqa: E402

ASR = '''## AS-RECORDED beats

### CH1 - THE HOOK (0.00-33.44) · card OFF · Bed A

| TC | as recorded | vs screenplay |
|---|---|---|
| 0.00 | [FACE] "I'm going to tell you" | KEPT |

### CH2 - THE RESTAURANT (33.44-136.08) · card ON "THE RESTAURANT" · Bed B

| TC | as recorded | vs screenplay |
|---|---|---|
| 33.44 | "So let's get started here." | AD-LIB |
| 36.12 | "Lauren Tan said it." | KEPT |

### CH3 - THE RULES (136.08-390.34) · card ON "THE RULES" · Bed C

| TC | as recorded | vs screenplay |
|---|---|---|
| 136.08 | [FACE] "with a process like this. You have to make sure." | KEPT |
| 140.66 | "You have to be very specific." | KEPT |

### CH4 - TAGGED (390.34-565.60) · card ON "TAGGED" · Bed D

| TC | as recorded | vs screenplay |
|---|---|---|
| 390.34 | `[SCREENSHARE]` "And here it is." | KEPT |
| 395.00 | "Next line." | KEPT |
'''


def test_plain_first_row_gives_its_first_word() -> None:
    assert ccw.chapter_first_words(ASR)["THE RESTAURANT"] == ("CH2", "So")


def test_face_tagged_first_row_is_not_skipped() -> None:
    """The kitchen failure: the tagged row was skipped, so 'You' (the next row) was expected and 'With' failed."""
    assert ccw.chapter_first_words(ASR)["THE RULES"] == ("CH3", "with")


def test_backticked_tag_is_read_too() -> None:
    assert ccw.chapter_first_words(ASR)["TAGGED"] == ("CH4", "And")


def test_chapter_with_card_off_is_left_out() -> None:
    assert set(ccw.chapter_first_words(ASR)) == {"THE RESTAURANT", "THE RULES", "TAGGED"}
